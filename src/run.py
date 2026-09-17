"""The flow: a drawn circuit in, a signed-off sized circuit out.

    python src/run.py all                    # every stage, in order
    python src/run.py sizing                 # 2. write and refine the script
    python src/run.py optimize               # 3. search it
    python src/run.py signoff                # 4. simulate the winner
    python src/run.py status                 # where the run has got to

Four stages, and the reason there are four:

1. **read** -- ``src/config.yaml`` names a circuit; its folder supplies the
   ``.sch`` the sizing script is written against and the specs everything is
   judged by. ``status`` is this stage on its own.

2. **size** (:mod:`gmid_generation`) -- Claude Code reads that netlist and
   derives a gm/ID sizing script for it. The framework runs the sizes the
   script produces through the real testbenches, and hands the difference
   between predicted and measured back so the next attempt can correct it.
   Repeats until they agree.

3. **search** (:mod:`optimizer`) -- a particle swarm minimises the objective
   over the script. No simulation: the whole point of stage 2 was to make a
   lookup-table verdict trustworthy enough to optimise against. Claude Code
   steers the search, choosing between exploration and exploitation and
   narrowing the space, on the swarm's own telemetry.

4. **sign off** -- the optimised sizes go back into the schematic and through
   every testbench. Prediction and measurement sit side by side in the report;
   the simulated column is the one that counts.

Stages 2 and 3 need an agent. When Claude Code cannot be reached as a
subprocess -- which is the normal case when you are *inside* Claude Code
already -- each writes its brief to ``results/<design>/agent/`` and stops,
naming the file to answer. Answer it and re-run the stage: it resumes.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# the flow lives alongside the analog_sizing package, not inside it
sys.path.insert(0, str(Path(__file__).resolve().parent))

# Everything this flow prints is, sooner or later, text an agent wrote: a
# script quoted back inside a SyntaxError, a spec name, a note explaining
# itself. That text is arbitrary Unicode, and on Windows the console codec is
# cp1252 -- so a single non-breaking hyphen in an agent's reply ends the run
# with UnicodeEncodeError while it is in the middle of *reporting* a different
# problem, which is the worst possible moment to lose the message. Print it as
# UTF-8 and let anything unmappable degrade to a replacement character.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):  # already wrapped, or not a real stream
        pass

from agent import SESSION, AgentError, AgentReplyPending  # noqa: E402
from analog_sizing.units import format_value  # noqa: E402
from settings import DEFAULT_CONFIG, RunSettings, SettingsError  # noqa: E402
from sizing_script import ScriptError, SizingScript  # noqa: E402

__all__ = ["main"]

_RULE = "=" * 72


# ----------------------------------------------------------------------
# 1. read
# ----------------------------------------------------------------------
def stage_status(settings: RunSettings) -> int:
    """Where this run has got to, and what it would do next."""
    design = settings.design
    agent = settings.agent()
    print(f"{_RULE}\nrun configuration : {settings.path}")
    print(f"design            : {design.name}  ({design.folder})")
    print(f"testbenches       : {', '.join(design.testbenches)}")
    print(f"run directory     : {settings.rundir}")
    print(f"agent             : {agent.describe()}")

    # Whether an unattended `run.py all` can actually finish is worth knowing
    # before it spends twenty minutes discovering otherwise.
    configured = settings.section("agent").get("backend", "auto")
    if agent.resolved_backend() == "cli":
        print("                    -> 'all' can run unattended")
    elif agent.resolved_backend() == "manual":
        wanted = f"{configured!r} " if configured == "cli" else ""
        print(f"                    -> 'all' will STOP at each brief: "
              f"{agent.command[0]!r} is not on PATH{', though ' + wanted + 'was asked for' if configured == 'cli' else ''}.")
        print("                       Answer the brief it names and re-run, or "
              "put the CLI on PATH.")
        print("                       A terminal opened before the install "
              "still has the old PATH.")
    else:
        print(f"                    -> agent.backend is {configured!r}: stage 2 "
              f"cannot run, stage 3 uses its built-in rules")

    print("\nspecifications")
    for key, bound in settings.specs().items():
        limits = "  ".join(f"{k} {v}" for k, v in bound.items())
        predicted = "" if key in settings.predicted_specs() else "   (not predicted)"
        print(f"  {key:<16} {limits}{predicted}")

    print("\ndesign variables -> instances")
    for variable, targets in settings.sizing.targets.items():
        shown = ", ".join(
            f"{i}.{p}" + (f"x{s:g}" if s != 1.0 else "") for i, p, s in targets
        )
        print(f"  {variable:<8} -> {shown}")

    print("\nstage 2: the sizing script")
    script_path = settings.script_path
    state = settings.flow_dir / "gmid_state.json"
    if not script_path.is_file():
        print(f"  not written yet; 'sizing' will create {script_path}")
    else:
        try:
            script = SizingScript.load(script_path)
        except ScriptError as exc:
            print(f"  {script_path.name} does not load: {exc}")
        else:
            print(f"  {script_path}")
            for variable in script.variables:
                print(f"    {variable.describe()}")
    if state.is_file():
        data = json.loads(state.read_text(encoding="utf-8"))
        verdict = "accepted" if data.get("accepted") else "still refining"
        print(f"  attempt {data.get('attempt')}, {verdict}")

    run_log = settings.reasoning_dir / "log.md"
    if run_log.is_file():
        print(f"\n  run log: {run_log}")

    print("\nstage 3: the search")
    best = settings.rundir / "best_sizes.json"
    if best.is_file():
        data = json.loads(best.read_text(encoding="utf-8"))
        print(f"  {best}")
        print(f"    best {data.get('objective')}: "
              f"{format_value(str(data.get('objective')), float(data.get('fitness', 0)))}")
    else:
        print("  not run yet")
    print(_RULE)
    return 0


# ----------------------------------------------------------------------
# 2. size
# ----------------------------------------------------------------------
def stage_sizing(settings: RunSettings, *, restart: bool = False) -> int:
    from gmid_generation import GmidGeneration

    stage = GmidGeneration(settings)
    if restart:
        stage.reset()
        print("  previous attempts forgotten; starting from attempt 1")
    comparison = stage.run()
    if comparison is None:
        print("  nothing to report")
        return 1
    if comparison.accepted:
        return 0
    print("\n  the script and SPICE still disagree:")
    for key, score in comparison.worst_by_spec().items():
        if score > 1.0:
            print(f"    {key:<16} {score:.2f}x tolerance")
    print(f"  reports: {settings.flow_dir}")
    return 1


# ----------------------------------------------------------------------
# 3. search
# ----------------------------------------------------------------------
def stage_optimize(settings: RunSettings) -> int:
    from optimizer import optimize

    result = optimize(settings)
    if not result.usable:
        print("\n  the search produced nothing sizable -- see "
              f"{settings.flow_dir / 'optimization_log.txt'}")
        return 1
    print(f"\n  {result.best.summary()} -> {result.best_sizes_path}")
    if not result.found:
        print("  It does not meet every specification the script predicts.\n"
              "  Sign-off will measure what the circuit really does there.")
        return 1
    return 0


# ----------------------------------------------------------------------
# 4. sign off
# ----------------------------------------------------------------------
def stage_signoff(settings: RunSettings) -> int:
    """Apply the optimised sizes and run every testbench for real."""
    from optimizer.reporting import write_results

    best_path = settings.rundir / "best_sizes.json"
    if not best_path.is_file():
        print(f"  no {best_path.name} -- run the search first")
        return 1
    best = json.loads(best_path.read_text(encoding="utf-8"))
    sizes = dict(best.get("sizes") or {})
    predicted = dict(best.get("predicted_specs") or {})

    print(f"{_RULE}\nsign-off: {settings.design_name}")
    print(f"  applying the sizes from {best_path.name}")
    design = settings.design
    design.set_sizes(settings.sizing.to_instances(sizes))
    measured = design.measure(check=False)
    verdict = design.specs_met()

    print(f"\n  {'spec':<18}{'simulated':>18}{'predicted':>18}   verdict")
    for key in sorted(set(measured) | set(predicted)):
        sim = format_value(key, measured[key]) if key in measured else "-"
        pre = format_value(key, predicted[key]) if key in predicted else "-"
        # a spec no testbench measures -- active area, say -- has no verdict to
        # give here; the search is what checked it
        mark = "" if key not in verdict else ("PASS" if verdict[key] else "FAIL")
        print(f"  {key:<18}{sim:>18}{pre:>18}   {mark}")

    missed = [k for k, ok in verdict.items() if not ok]
    settings.run_log().signoff(
        measured=measured, predicted=predicted, verdict=verdict, missed=missed,
    )
    sized = design.save()
    print(f"\n  sized circuit: {sized}")

    if settings.section("signoff").get("plots", True):
        for path in design.plot():
            print(f"  plot: {path}")

    write_results(
        settings.flow_dir / "signoff_results.md",
        design=settings.design_name,
        objective=str(best.get("objective") or "area_um2"),
        best=_AsCandidate(best), specs=settings.specs(),
        space_description="(see optimization_results.md)",
        seconds=float(best.get("seconds") or 0.0),
        evaluations=str(best.get("evaluations") or ""),
        interventions=(), signoff=measured, signoff_verdict=verdict,
    )
    print(f"  report: {settings.flow_dir / 'signoff_results.md'}")

    if missed:
        print(f"\n  MISSES {', '.join(missed)} once simulated.")
        print("  The sizing script predicted this design would meet them, so "
              "the disagreement belongs in the next refinement: re-run the "
              "sizing stage with these numbers.")
        print(_RULE)
        return 1 if settings.section("signoff").get("strict") else 0
    print(f"\n  every spec met in simulation.\n{_RULE}")
    return 0


class _AsCandidate:
    """Adapts best_sizes.json to what the report writer expects."""

    def __init__(self, data: dict) -> None:
        self.fitness = float(data.get("fitness") or 0.0)
        self.params = dict(data.get("params") or {})
        self.sizes = dict(data.get("sizes") or {})
        self.specs = dict(data.get("predicted_specs") or {})
        self.verdict = dict(data.get("specs_met_predicted") or {})


# ----------------------------------------------------------------------
STAGES = {
    "status": lambda s, a: stage_status(s),
    "sizing": lambda s, a: stage_sizing(s, restart=a.restart),
    "optimize": lambda s, a: stage_optimize(s),
    "signoff": lambda s, a: stage_signoff(s),
}


def _log_usage_limit(settings: RunSettings, stage: str) -> None:
    """Record a budget stop in the run log, without ever masking the real one.

    Whatever goes wrong here matters less than the error already on its way to
    the user, so a failure to write the entry must not replace it.
    """
    try:
        settings.run_log().usage_limit(stage, SESSION.limits[-1][1])
    except Exception:  # noqa: BLE001 - the original AgentError is the story
        pass


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="run.py", description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "stage", nargs="?", default="status",
        choices=[*STAGES, "all"],
        help="which stage to run; 'all' runs sizing, optimize and signoff",
    )
    parser.add_argument(
        "-c", "--config", default=DEFAULT_CONFIG,
        help=f"run configuration (default: {DEFAULT_CONFIG})",
    )
    parser.add_argument(
        "--restart", action="store_true",
        help="forget previous sizing attempts and start from attempt 1",
    )
    args = parser.parse_args(argv)

    try:
        settings = RunSettings.load(args.config)
    except SettingsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    stages = ["sizing", "optimize", "signoff"] if args.stage == "all" else [args.stage]
    for name in stages:
        try:
            code = STAGES[name](settings, args)
        except AgentReplyPending as pending:
            print(f"\n{_RULE}")
            print(f"stage '{name}' is waiting for Claude Code.\n")
            print(f"  brief  : {pending.request}")
            print(f"  answer : {pending.reply}")
            print("\nRead the brief, write the answer to that path, then run")
            print(f"  python src/run.py {name}")
            print("again -- the stage resumes where it stopped.")
            print(_RULE)
            return 3
        except AgentError as exc:
            # a missing CLI or a failed agent call is an operating condition
            # with a fix, not a crash -- the message already says what to do
            if SESSION.limits:
                # running out of budget is the one failure that says nothing
                # about the circuit, so the log has to distinguish it from a
                # run that stopped because the method was not working
                _log_usage_limit(settings, name)
            print(f"\n{_RULE}\nstage '{name}' could not reach the agent.\n",
                  file=sys.stderr)
            print(f"{exc}\n{_RULE}", file=sys.stderr)
            return 3
        except (SettingsError, ScriptError) as exc:
            print(f"error in stage '{name}': {exc}", file=sys.stderr)
            return 2
        if code != 0 and args.stage == "all":
            print(f"\n{_RULE}")
            print(f"stopping: stage '{name}' did not complete.")
            if name == "sizing":
                print(
                    "\nThe gm/ID script still disagrees with SPICE by more than\n"
                    "gmid.tolerance allows, so the later stages are not run: a\n"
                    "search over a script that mispredicts is a search for the\n"
                    "wrong thing, and it would look like a result.\n"
                    "\nThe attempt budget is what ran out, so running 'sizing'\n"
                    "again on its own does nothing -- it has no attempts left\n"
                    "to spend. From here, either:\n"
                    "  * raise gmid.max_attempts and run 'sizing' again: it\n"
                    "    resumes at the next attempt and still gets every\n"
                    "    previous comparison, so nothing is relearned;\n"
                    "  * loosen gmid.tolerance *as well*, if the script is\n"
                    "    wrong about one spec you can live with -- on its own\n"
                    "    it changes nothing, because tolerance is not what\n"
                    "    stopped the loop;\n"
                    "  * go ahead anyway with 'optimize' and let 'signoff'\n"
                    "    measure what the circuit really does. The reports in\n"
                    f"    {settings.flow_dir}\n"
                    "    say which specs are still wrong, and by how much;\n"
                    "  * or start over with 'sizing --restart', which discards\n"
                    "    the history and re-spends the whole budget. Only worth\n"
                    "    it if the circuit or its specs have changed."
                )
            print(_RULE)
            return code
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
