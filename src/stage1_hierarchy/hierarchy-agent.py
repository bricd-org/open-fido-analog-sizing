"""Stage 1, steps 1 to 3, by an agent: Claude decomposes the circuit, runs steps 2 and 3, and
checks every result, the way an expert would.

    python src/stage1_hierarchy/hierarchy-agent.py 5t-ota           # a topology, by name or path
    python src/stage1_hierarchy/stage1-run.py 5t-ota --agent        # then steps 4 to 6 as usual

Claude runs through the Claude Code CLI, headless, on its login, with one command it may
run: hierarchy-tools.py, the toolbox. It can read the repository, but writes only through
the toolbox, whose place command checks a decomposition against the matching rules before
writing step 1. It creates no primitive: transistors that fit none come back as a warning.
Writes results/<design>/agent/report.json and transcript.jsonl. Exits 0 when steps 1 to 3
are done and nothing is wrong, 2 when a primitive is missing, and 1 otherwise.
README.md, beside this file, says more.
"""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from collections import Counter
from pathlib import Path

from analog_sizing.fsutil import write_text

from netlist import PRIMITIVES, RAILS, REPO, RESULTS, read_subckt, shown, topology

HERE = Path(__file__).parent


def _load(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    module = sys.modules[name] = importlib.util.module_from_spec(spec)  # dataclasses need it
    spec.loader.exec_module(module)
    return module


xp = _load("extract_primitives", "extract-primitives.py")  # the matcher, to compare with
bh = _load("build_hierarchy", "build-hierarchy.py")        # the rules, to compare with

MODEL = "claude-opus-5-5"
EFFORT = "high"
TIMEOUT = 3600  # seconds for the whole run
FOLDER = "agent"  # in results/<design>/
ROLES = ["gm-structure", "load-structure", "bias-structure"]

SYSTEM = """\
You are an analog design expert running the first three steps of a hierarchical
small-signal analysis flow on one circuit, the way a careful human expert would:
decide, run the tools, and check every result before trusting it.

## The flow

1. Decompose the transistor-level circuit into instances of a primitive library
   (a differential pair, a current mirror, ...), each in a role:
   - gm-structure: the transconductor. Its gates are an amplifier's inputs, its
     drains the amplifier's outputs, its sources the amplifier's tail.
   - load-structure: sits on a gm-structure's drains.
   - bias-structure: supplies a gm-structure's tail or bias current.
2. netlist-gen.py writes each primitive's small-signal model in differential
   mode (DM). Every transistor becomes mosfet-ssm.spice (C1 Cgb, C2 Cgs, C3 Cgd,
   C4 Cdb, C5 Csb, G1 gm, G2 gmb, R1 ro, each named <element>_<transistor>), and
   the rails go to GND. For a symmetric primitive (ports pairing as ...p/...n,
   and every transistor having a mirror image), the nodes on the symmetry axis
   go to GND as virtual grounds, and a mirror image's elements take its twin's
   values, written {{C1_M1}}. Elements left with nothing to do are pruned.
3. You group step 1's instances, the level-1 units, into amplifiers. Each
   amplifier has exactly one gm-structure as its core, plus the loads, biases
   and passives that belong to it; every gm-structure is the core of one
   amplifier. Amplifiers whose stages act as one amplifier can form a
   multi-stage amplifier, together with any unit that belongs to the whole,
   such as a compensation capacitor. Python then writes level 0 (every
   primitive from its DM model, transistors renamed to the circuit's), level 1
   (each primitive's abstract model), level 2 (each amplifier as a
   transconductance-amplifier template: its core's gates are its inputs, its
   core's drains that leave the amplifier its outputs; a single input on Vinn,
   a single output on Ioutp with Ioutn open) and hierarchy.json. A multi-stage
   amplifier, like the root above everything, has no model of its own: the
   circuit is built from its amplifiers' models, connected as the circuit
   connects them. What you leave out of every amplifier stays at the top, and
   the root gathers what is left.

## Your toolbox

Run each command exactly as shown, with the topology as given to you:

{toolbox}

A PRIMITIVE is named by its folder under primitives/, e.g.
gm-structure/nmos-differential-pair; ROLE=DEVICE maps each of its transistors
onto a circuit transistor. In `group`, NAME is any name you give an amplifier,
CORE its gm-structure unit, and MEMBERs the other level-1 units in it, by the
names `units` shows (X1, X2, ..., and passives by their own names). A
--multistage takes no name of its own: it lists two or more amplifiers by the
NAMEs you gave them (AMP), then any level-1 unit outside them that belongs to
the whole (UNIT). You can also read any file under {repo}: the scripts in
src/stage1_hierarchy/, the library in primitives/, and the outputs in
results/<design>/. Earlier outputs for this design have been moved aside, so
results/<design>/ holds only what this run writes.

## How to work

- Start with `circuit` and `library`. Work out what each transistor does.
- Step 1. Choose the decomposition yourself: the supply rails, by their function
  and whatever they are called; which transistors form which primitive, in which
  role; and the orientation, a differential pair's Vinp on the circuit's
  non-inverting input. {decide1}
- If some transistors fit no library primitive under the matching rules, do not
  invent a primitive, do not force them into one that does not fit, and do not
  place a partial decomposition. Stop, and report status missing_primitive,
  naming the transistors, the structure they form and the role it would play.
- `place` checks the decomposition and writes step 1. If it rejects it, fix the
  decomposition and place it again.
- Step 2. Run `netlist-gen`, then review its output. Read each
  results/<design>/primitive-models/<primitive>_DM.spice and check the symmetry
  it found, the virtual grounds, the twins and the pruned elements against what
  the primitive should give. Run `check-models`: any mismatch it shows is an
  error in step 2.
- Step 3. Run `units`, and decide the grouping yourself: which loads, biases and
  passives belong to which gm core's amplifier, and whether amplifiers form a
  multi-stage one. {decide3} `group` checks only what the flow needs (one core
  per amplifier, members connected, nothing in two places) and that the
  amplifier models can represent the result; it does not tell you what to
  choose. If it rejects a grouping, read why, and decide again.
- Review the result with `show-hierarchy`: each amplifier's type, its inputs and
  outputs, and the node each open port stands for. Run `check-level0` and
  interpret it. Level 0 grounds every differential pair's tail as a virtual
  ground. When a pair is driven differentially and its amplifier is nearly
  symmetric about the tail, the tail moves only a little (a mirror load moves
  it some, and level 0 loses some gain, more for devices with low gm*ro, as the
  dummy values are): that is a known, accepted approximation. When a tail moves
  as much as the signal, for instance a pair driven from one side against a
  fixed reference, the virtual ground does not hold and level 0 misrepresents
  that stage: that is a finding, a warning, with the numbers. So is a mismatch
  with any other cause.
- If a review shows a decision was wrong, correct it: group again, or place a
  corrected decomposition and run steps 2 and 3 again.

## Rules

- The only command you can run is the toolbox, exactly as above. Pipes,
  redirection, `cd` and other commands are denied. Its output is short; you do
  not need head or grep.
- You cannot edit files. Every write goes through the toolbox.
- Known and accepted, so not findings: the small tail movement described above;
  a bias input port (such as Iref) that nothing connects to in differential
  mode; a bias mirror whose output lands on a grounded tail and so does nothing
  in differential mode.

Finish with the report: the status; the rails; the decomposition, with what each
instance does; any missing primitive; your verdict on each step-2 model; the
grouping you chose and why, and your verdict on step 3, with the evidence; the
issues you found; and a short summary.
"""


# The toolbox commands, as the briefing lists them: (command, arguments, what it does).
COMMANDS = [
    ("library", "", "the primitive library"),
    ("circuit", "TOPOLOGY", "the netlist, polarities, what touches each node"),
    ("candidates", "TOPOLOGY [--rails NODE ...]",
     "every placement the deterministic matcher finds, and the cover it would pick"),
    ("place", "TOPOLOGY --rails NODE ... --instance PRIMITIVE M1=XM3 M2=XM4 [--instance ...]",
     "check your decomposition against the matching rules; if it passes, write step 1's "
     "outputs"),
    ("netlist-gen", "TOPOLOGY", "step 2"),
    ("check-models", "TOPOLOGY",
     "step 2, checked numerically against each primitive's full transistor-level "
     "small-signal model"),
    ("units", "TOPOLOGY",
     "level 1's units, the things you group: their nodes, and each gm core's inputs "
     "(gates), outputs (drains) and tail (sources)"),
    ("rule-grouping", "TOPOLOGY", "how build-hierarchy.py's rules would group level 1"),
    ("group", "TOPOLOGY --amplifier NAME CORE [MEMBER ...] [--amplifier ...] "
              "[--multistage AMP AMP [UNIT ...]]",
     "check your grouping and, if it holds, write step 3's outputs"),
    ("show-hierarchy", "TOPOLOGY", "step 3's result, summarised"),
    ("check-level0", "TOPOLOGY",
     "step 3, checked numerically: level 0 against the whole circuit's full "
     "transistor-level model")]
# Commands that show Python's own answer, each only when its option is given.
HINTS = {"candidates": "with_candidates", "rule-grouping": "with_rules"}
DECIDE1 = {
    True: "`candidates` shows what the deterministic matcher finds. Use it as "
          "evidence, but decide for yourself, and say where you disagree.",
    False: "Decide from the circuit and the library alone: no matcher output is "
           "available to you, and `place` only tells you whether a decomposition "
           "breaks a rule, not what to choose."}
DECIDE3 = {
    True: "`rule-grouping` shows how build-hierarchy.py's rules would group them. "
          "Use it as evidence, but decide for yourself, and say where you disagree.",
    False: "Decide from the circuit and the units alone: no rule-based grouping is "
           "available to you."}


def briefing(tool: str, hints: dict[str, bool]) -> tuple[str, list[str]]:
    """The system prompt, and the allow rules for the commands it lists. `hints` says
    which of Python's own answers (HINTS) the agent may see."""
    commands = [c for c in COMMANDS if c[0] not in HINTS or hints[HINTS[c[0]]]]
    toolbox = "\n".join(f"{tool} {name} {args}".rstrip() + f"\n    {what}"
                        for name, args, what in commands)
    rules = [f"Bash({tool} {name})" if not args else f"Bash({tool} {name} *)"
             for name, args, _ in commands]
    return SYSTEM.format(toolbox=toolbox, decide1=DECIDE1[hints["with_candidates"]],
                         decide3=DECIDE3[hints["with_rules"]], repo=REPO), rules


def obj(properties: dict) -> dict:
    return {"type": "object", "properties": properties, "required": list(properties),
            "additionalProperties": False}


TEXT = {"type": "string"}
REPORT = obj({
    "status": {"type": "string", "enum": ["complete", "missing_primitive", "failed"]},
    "rails": {"type": "array", "items": TEXT},
    "decomposition": {"type": "array", "items": obj({
        "primitive": TEXT, "transistors": {**TEXT, "description": "M1=XM3, M2=XM4"},
        "function": TEXT})},
    "disagrees_with_matcher": {**TEXT, "description": "where and why your decomposition differs "
                                                      "from the matcher's candidates; empty if it "
                                                      "does not, or if you had none"},
    "disagrees_with_rules": {**TEXT, "description": "where and why your grouping differs from "
                                                    "rule-grouping's; empty if it does not, or if "
                                                    "you had none"},
    "missing": {"type": "array", "items": obj({
        "transistors": {"type": "array", "items": TEXT}, "structure": TEXT,
        "role": {"type": "string", "enum": [*ROLES, "unknown"]}, "why": TEXT})},
    "step2": {"type": "array", "items": obj({
        "primitive": TEXT, "verdict": {"type": "string", "enum": ["correct", "suspect", "wrong"]},
        "evidence": TEXT})},
    "step3": obj({"verdict": {"type": "string",
                              "enum": ["correct", "suspect", "wrong", "not_run"]},
                  "grouping": TEXT, "evidence": TEXT}),
    "issues": {"type": "array", "items": obj({
        "severity": {"type": "string", "enum": ["error", "warning", "note"]},
        "step": {"type": "string", "enum": ["1", "2", "3"]}, "finding": TEXT})},
    "summary": TEXT})


def report_schema(hints: dict[str, bool]) -> dict:
    """REPORT, without a field for disagreeing with an answer of Python's it was not shown."""
    drop = {"disagrees_with_matcher": not hints["with_candidates"],
            "disagrees_with_rules": not hints["with_rules"]}
    schema = json.loads(json.dumps(REPORT))
    for field, gone in drop.items():
        if gone:
            del schema["properties"][field]
            schema["required"].remove(field)
    return schema


# ----------------------------------------------------------------------
# running the agent
# ----------------------------------------------------------------------
def one_line(text: str, width: int = 160) -> str:
    text = " ".join(text.split())
    return text if len(text) <= width else text[:width - 1] + "…"


class Progress:
    """Prints what the agent does as its events stream in, and counts its tool calls."""

    def __init__(self, tool: str):
        self.tool, self.calls = tool, Counter()

    def __call__(self, event: dict) -> None:
        kind = event.get("type")
        if kind == "assistant":
            for block in event["message"]["content"]:
                if block["type"] == "text" and block["text"].strip():
                    print(f"  · {one_line(block['text'])}", flush=True)
                elif block["type"] == "tool_use":
                    self.tool_use(block["name"], block["input"])
        elif kind == "user":
            content = event["message"]["content"]
            for block in content if isinstance(content, list) else []:
                if block.get("type") == "tool_result" and block.get("is_error"):
                    text = block["content"] if isinstance(block["content"], str) else \
                        " ".join(c.get("text", "") for c in block["content"])
                    first = next((l for l in text.splitlines() if l.strip()), "")
                    print(f"      ✗ {one_line(first)}", flush=True)

    def tool_use(self, name: str, given: dict) -> None:
        if name == "Bash":
            command = given.get("command", "")
            shown_as = command[len(self.tool):].strip() if command.startswith(self.tool) \
                else command
            self.calls[(shown_as.split() or ["?"])[0] if command.startswith(self.tool)
                       else "other"] += 1
            print(f"  → {one_line(shown_as)}", flush=True)
        elif name == "StructuredOutput":
            print("  → writing the report", flush=True)
        else:
            self.calls[name.lower()] += 1
            target = given.get("file_path") or given.get("pattern") or ""
            print(f"  → {name.lower()} {shown(Path(target)) if name == 'Read' else target}",
                  flush=True)


def run_agent(arg: str, design: str, model: str, effort: str, binary: str, timeout: int,
              hints: dict[str, bool]) -> tuple[dict | None, list[str], Progress]:
    """Run the agent to its report; return the final event, every event, and its progress."""
    tool = f"{sys.executable} {HERE / 'hierarchy-tools.py'}"
    system, rules = briefing(tool, hints)
    prompt = (f"Run steps 1 to 3 on the topology `{arg}`: pass `{arg}` as TOPOLOGY to every "
              f"toolbox command. Its outputs go to {shown(RESULTS / design)}/.")
    command = [binary, "-p", "--output-format", "stream-json", "--verbose",
               "--tools", "Read,Grep,Glob,Bash",
               "--allowedTools", "Read", "Grep", "Glob", *rules,
               "--permission-mode", "dontAsk", "--add-dir", str(REPO),
               "--json-schema", json.dumps(report_schema(hints)), "--model", model,
               "--effort", effort,
               "--system-prompt", system, prompt]
    progress, events, final = Progress(tool), [], None
    folder = tempfile.mkdtemp(prefix="hierarchy-agent-")  # no project's CLAUDE.md here
    try:
        proc = subprocess.Popen(command, cwd=folder, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, text=True)
    except FileNotFoundError:
        raise SystemExit(f"{binary}: not found; pass --claude <path>")
    watchdog = threading.Timer(timeout, proc.kill)
    watchdog.start()
    try:
        for line in proc.stdout:
            events.append(line.rstrip("\n"))
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            progress(event)
            if event.get("type") == "result":
                final = event
        proc.wait()
    finally:
        watchdog.cancel()
    if final is None:
        why = "it ran out of time" if proc.returncode in (-9, 137) else \
            proc.stderr.read().strip()[-1500:] or f"exit {proc.returncode}"
        print(f"  the agent stopped without a report: {why}")
    return final, events, progress


def claude_binary(given: str | None) -> str:
    """The Claude Code CLI: `given`, else `claude` on the PATH, else the newest one a
    VS Code extension bundles."""
    if given:
        return given
    found = shutil.which("claude")
    if found:
        return found

    def version(path: Path) -> tuple[int, ...]:
        found = re.search(r"claude-code-(\d+(?:\.\d+)*)", str(path))
        return tuple(map(int, found.group(1).split("."))) if found else ()

    bundled = sorted(Path.home().glob(".vscode*/extensions/anthropic.claude-code-*/resources/"
                                      "native-binary/claude*"), key=version)
    if not bundled:
        raise SystemExit("no Claude Code CLI found: put `claude` on the PATH, or pass "
                         "--claude <path>")
    return str(bundled[-1])


def set_aside(design: str) -> Path | None:
    """Move results/<design>/ out of the repository, so the agent cannot read an earlier
    run's answer; return where it went."""
    out = RESULTS / design
    if not out.exists():
        return None
    aside = Path(tempfile.mkdtemp(prefix="hierarchy-agent-earlier-")) / design
    shutil.move(str(out), str(aside))
    return aside


def put_back(design: str, aside: Path | None) -> list[str]:
    """Return to results/<design>/ whatever of the earlier outputs this run did not write
    again; list what came back."""
    if aside is None:
        return []
    out = RESULTS / design
    out.mkdir(parents=True, exist_ok=True)
    back = []
    for item in sorted(aside.iterdir()):
        if not (out / item.name).exists():
            shutil.move(str(item), str(out / item.name))
            back.append(item.name)
    shutil.rmtree(aside.parent, ignore_errors=True)
    return back


# ----------------------------------------------------------------------
# checking what it did, independently of what it says
# ----------------------------------------------------------------------
def fresh(path: Path, since: float) -> bool:
    return path.exists() and path.stat().st_mtime >= since


def outputs(design: str, since: float) -> dict[str, bool]:
    """Which steps' outputs this run wrote."""
    out = RESULTS / design
    models = list((out / "primitive-models").glob("*_DM.spice"))
    return {"step 1": fresh(out / "primitives.json", since),
            "step 2": bool(models) and all(fresh(m, since) for m in models),
            "step 3": fresh(out / "hierarchy.json", since)}


def matcher_agrees(design: str, path: Path, given_rails: bool = False) -> bool | None:
    """Whether the deterministic matcher picks the same cover as the agent; None if it finds
    none. As extract-primitives.py runs, it knows rails only by name (RAILS); with
    `given_rails` it is also told the rails the agent found."""
    record = json.loads((RESULTS / design / "primitives.json").read_text(encoding="utf-8"))
    circuit = read_subckt(path)
    rails = {r.lower() for r in RAILS}
    if given_rails:
        rails |= set(record.get("extractor", {}).get("rails", []))
    found = []
    for folder in sorted(p.parent for p in PRIMITIVES.rglob(xp.MODEL)):
        found += xp.matches(folder, circuit, rails)
    theirs = xp.cover(found, [e.name for e in circuit.elements if e.kind == "M"])
    if theirs is None:
        return None
    mine = {(i["primitive"], tuple(sorted(i["transistors"].items())))
            for i in record["instances"]}
    return mine == {(m.primitive, tuple(sorted(m.transistors.items()))) for m in theirs}


def rules_agree(design: str) -> bool | None:
    """Whether build-hierarchy.py's rules group the agent's level 1 as the agent did; None
    if they fail on it."""
    record = json.loads((RESULTS / design / "hierarchy.json").read_text(encoding="utf-8"))
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            levels, _, _ = bh.group(design)
    except SystemExit:
        return None
    theirs = [{"top": bh.summary(units)} for units in levels]
    return bh.groupings(theirs) == bh.groupings(record["levels"])


def print_report(r: dict) -> None:
    print(f"\nstatus: {r['status'].upper().replace('_', ' ')}")
    if r["rails"]:
        print(f"rails: {', '.join(r['rails'])}")
    if r["decomposition"]:
        print("decomposition:")
        for d in r["decomposition"]:
            print(f"  {d['primitive']}  {d['transistors']}\n      {one_line(d['function'], 150)}")
    if r.get("disagrees_with_matcher", "").strip():
        print(f"differs from the matcher: {r['disagrees_with_matcher'].strip()}")
    if r.get("disagrees_with_rules", "").strip():
        print(f"differs from the rules' grouping: {r['disagrees_with_rules'].strip()}")
    for m in r["missing"]:
        print(f"WARNING: no library primitive fits {', '.join(m['transistors'])}: "
              f"{m['structure']} ({m['role']}). {m['why']}")
    if r["step2"]:
        print("step 2:")
        for s in r["step2"]:
            print(f"  {s['primitive']}: {s['verdict']}\n      {one_line(s['evidence'], 150)}")
    if r["step3"]["verdict"] != "not_run":
        print(f"step 3: {r['step3']['verdict']}\n"
              f"  grouping: {one_line(r['step3']['grouping'], 150)}"
              f"\n  evidence: {one_line(r['step3']['evidence'], 150)}")
    if r["issues"]:
        print("issues:")
        for i in r["issues"]:
            print(f"  [{i['severity']}] step {i['step']}: {one_line(i['finding'], 150)}")
    print(f"summary: {r['summary'].strip()}")


# ----------------------------------------------------------------------
def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("topology", help="a topology, by name (5t-ota) or path")
    parser.add_argument("--model", default=MODEL, help=f"the Claude model (default {MODEL})")
    parser.add_argument("--effort", default=EFFORT,
                        choices=["low", "medium", "high", "xhigh", "max"],
                        help=f"how hard Claude thinks (default {EFFORT})")
    parser.add_argument("--claude", help="the Claude Code CLI, if not `claude` on the PATH or "
                                         "the one a VS Code extension bundles")
    parser.add_argument("--timeout", type=int, default=TIMEOUT,
                        help=f"seconds before the run is stopped (default {TIMEOUT})")
    parser.add_argument("--with-candidates", action="store_true",
                        help="let the agent see the deterministic matcher's placements "
                             "(the candidates command); by default step 1 is its own")
    parser.add_argument("--with-rules", action="store_true",
                        help="let the agent see how build-hierarchy.py's rules would group "
                             "(the rule-grouping command); by default step 3 is its own")
    args = parser.parse_args(argv[1:])

    design, path = topology(args.topology)
    arg = str(Path(args.topology).resolve()) if Path(args.topology).exists() else args.topology
    binary = claude_binary(args.claude)
    start = time.time()
    hints = {"with_candidates": args.with_candidates, "with_rules": args.with_rules}
    print(f"{design}: steps 1 to 3 by {args.model} through Claude Code, effort {args.effort}; "
          + ("with" if args.with_candidates else "without") + " the matcher's candidates, "
          + ("with" if args.with_rules else "without") + " the rules' grouping", flush=True)
    aside = set_aside(design)
    if aside:
        print(f"  earlier outputs moved out of {shown(RESULTS / design)}/ for the run",
              flush=True)
    try:
        final, events, progress = run_agent(arg, design, args.model, args.effort, binary,
                                            args.timeout, hints)
    finally:
        back = put_back(design, aside)
    if back:
        print(f"  put back, not written again by this run: {', '.join(back)}")
    out = RESULTS / design / FOLDER
    out.mkdir(parents=True, exist_ok=True)
    write_text(out / "transcript.jsonl", "\n".join(events) + "\n")
    elapsed = time.time() - start

    report = (final or {}).get("structured_output")
    if not report:
        if final:
            print(f"  the agent failed ({final.get('subtype')}): "
                  f"{one_line(str(final.get('result', '')), 400)}")
        print(f"  transcript: {shown(out / 'transcript.jsonl')}")
        return 1
    written = outputs(design, start)
    agrees = matcher_agrees(design, path) if written["step 1"] else None
    # The same, told the agent's rails: differs only where the rails' names are not RAILS.
    helped = matcher_agrees(design, path, given_rails=True) if written["step 1"] else None
    same_groups = rules_agree(design) if written["step 3"] else None
    problems = []
    if report["status"] == "complete":
        problems = [f"the agent reports the run complete, but {step}'s outputs were not "
                    f"written in this run" for step, done in written.items() if not done]
    report["run"] = {"model": args.model, "effort": args.effort,
                     "candidates": args.with_candidates, "rules": args.with_rules,
                     "seconds": round(elapsed),
                     "turns": final.get("num_turns"), "tool_calls": dict(progress.calls),
                     "cost_usd_notional": final.get("total_cost_usd"),
                     "outputs_written": written, "matcher_agrees": agrees,
                     "matcher_agrees_given_rails": helped,
                     "rules_agree": same_groups,
                     "runner_problems": problems}
    write_text(out / "report.json", json.dumps(report, indent=2) + "\n")

    print_report(report)
    print("\nagainst pure Python, worked out by this script after the agent finished:")
    print("  step 1, matcher_agrees: " + {
        True: "extract-primitives.py picks the same decomposition",
        False: "extract-primitives.py would pick a DIFFERENT decomposition",
        None: "no decomposition was written, or extract-primitives.py finds none"}[agrees])
    if helped != agrees:
        print("          told the agent's rails, it " + {
            True: "would pick the same decomposition", False: "would pick a DIFFERENT one",
            None: "still finds none"}[helped])
    print("  step 3, rules_agree:    " + {
        True: "build-hierarchy.py's rules group it the same way",
        False: "build-hierarchy.py's rules would group it DIFFERENTLY",
        None: "no grouping was written, or build-hierarchy.py's rules fail on it"}[same_groups])
    for p in problems:
        print(f"runner: {p}")
    print(f"run: {elapsed:.0f} s, {final.get('num_turns')} turns, "
          f"{sum(progress.calls.values())} tool calls; {shown(out / 'report.json')}, "
          f"{shown(out / 'transcript.jsonl')}")

    if report["status"] == "missing_primitive":
        print("WARNING: a matching primitive is missing from the library; steps 1 to 3 were "
              "not completed" + (f", and what is in {shown(RESULTS / design)}/ is from an "
                                 f"earlier run" if (RESULTS / design / "hierarchy.json").exists()
                                 else ""))
        return 2
    errors = [i for i in report["issues"] if i["severity"] == "error"]
    return 0 if report["status"] == "complete" and not errors and not problems else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
