"""The run log: what the model decided, why, and what it cost.

Every other artifact a run leaves behind records *what happened* -- the decks
that were simulated, the numbers that came back, the sizes that won.
``results/<design>/reasoning/`` records *why*, in the order it was decided, in
prose a person can read straight through.

That is worth keeping separate for one reason: an automated sizing run is only
trustworthy if you can reconstruct the argument behind it. A search that reports
"1349 um^2" tells you nothing about whether it was lucky. A log saying the
input pair's window was narrowed because the tables stop at VSB = 0.4 V, that
the swarm was pulled in rather than scattered because its incumbent was a 2 %
near miss, and that the noise prediction stayed 2x optimistic through three
attempts, tells you exactly how much to believe.

Each entry also carries what the agent spent reaching it -- tokens, cost and
wall time for the calls made since the previous entry, and the running total
for the run. That is the one number here that is not an argument, and it earns
its place: eight refinement attempts that each cost real budget is a fact about
whether this flow is worth running again, and a run stopped by the session
usage limit has to say so or it reads as a modelling failure.

Five kinds of entry, one per act:

``sizing``
    one per attempt at the gm/ID script. What the model was asked, the
    reasoning it recorded in the script's own docstring, the design variables
    it chose, and what the simulator then said about it.
``exhausted``
    every attempt was spent and none was accepted. The per-attempt entries
    already say what went wrong each time; this one states the outcome, so a
    reader does not have to count entries to find out there was not one.
``search``
    one per search. Every steering decision with the evidence that prompted it,
    and -- honestly labelled -- whether the model or the built-in rules made it.
``signoff``
    one per sign-off. Predicted against measured, and what the gap means for
    the next attempt.
``usage_limit``
    the run stopped because the session ran out of budget, with what it had
    spent by then. Not a failure of the method, and the log should not let it
    look like one.

Nothing here is read back by the flow. It exists to be read by a person.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Mapping, Sequence

from agent import SESSION, UsageLedger, describe_usage
from analog_sizing.fsutil import write_text
from analog_sizing.units import format_value

__all__ = ["RunLog"]

_README = """\
# Reasoning

What the model decided while sizing **{design}**, why, and what it cost.

Read [log.md](log.md) top to bottom. It is written as a narrative, in
the order things were decided, so it can be followed without knowing the
framework.

Each entry names who decided:

| label | means |
| --- | --- |
| **agent** | Claude Code answered a brief; the reasoning quoted is its own |
| **heuristic** | no agent was reachable, so the built-in rules decided on the same evidence |

Each entry also ends with what the agent spent reaching it, and the running
total for the run. Those numbers only exist when `agent.command` uses
`--output-format json`; under `text` the calls are counted but their cost is
recorded as unknown rather than guessed.

The briefs themselves, with the exact replies, are in `../agent/`. The numbers
behind each entry are in `../flow/`. This folder is the argument that connects
them, and nothing in the flow reads it back -- it exists to be read by a person.
"""

_HEADER = """\
# Run log — {design}

Why this circuit ended up sized the way it did, in the order it was decided,
and what reaching each decision cost.

Written by `src/reasoning.py` as the flow runs. Newest entries are at the
bottom. See [README.md](README.md) for how to read it.
"""


class RunLog:
    """Appends to ``results/<design>/reasoning/log.md``."""

    def __init__(self, settings, *, enabled: bool = True,
                 ledger: UsageLedger | None = None) -> None:
        self.settings = settings
        self.enabled = enabled
        self.dir = settings.reasoning_dir
        self.path = self.dir / "log.md"
        self.ledger = ledger if ledger is not None else SESSION
        #: where the ledger stood when the last entry was written, so each one
        #: reports the calls that produced *it* rather than the whole run
        self._mark = self.ledger.mark()

    # ------------------------------------------------------------------
    def _append(self, body: str) -> None:
        if not self.enabled:
            return
        self.dir.mkdir(parents=True, exist_ok=True)
        readme = self.dir / "README.md"
        if not readme.is_file():
            write_text(readme, _README.format(design=self.settings.design_name))
        existing = (
            self.path.read_text(encoding="utf-8") if self.path.is_file()
            else _HEADER.format(design=self.settings.design_name)
        )
        entry = body.rstrip() + self._cost_footer()
        write_text(self.path, existing.rstrip() + "\n\n" + entry.rstrip() + "\n")

    def _cost_footer(self) -> str:
        """What the agent spent on this entry, and on the run so far."""
        here = self.ledger.since(self._mark)
        self._mark = self.ledger.mark()
        if not here:
            return ""
        total = self.ledger.total
        if not here.measured:
            line = (f"{here.calls} agent call{'s' if here.calls != 1 else ''}, "
                    f"cost not reported — `agent.command` is not using "
                    f"`--output-format json`")
        else:
            line = describe_usage(here)
            if total.calls != here.calls:
                line += f". Run so far: {describe_usage(total)}"
        return f"\n\n**Cost.** {line}.\n"

    @staticmethod
    def _stamp() -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M")

    def _heading(self, stage: str, detail: str, source: str) -> str:
        who = {"agent": "**agent**", "heuristic": "**heuristic**"}.get(
            source, f"**{source}**")
        return f"## {self._stamp()} · {stage} · {detail} · {who}"

    # ------------------------------------------------------------------
    def sizing_attempt(
        self,
        attempt: int,
        *,
        source: str,
        script: Any | None,
        comparison: Any,
        accepted: bool,
    ) -> None:
        """One attempt at the gm/ID sizing script."""
        design = self.settings.design_name
        lines = [self._heading("sizing", f"attempt {attempt}", source), ""]

        if attempt == 1:
            lines += [
                f"**Asked to** derive a gm/ID sizing script for `{design}` from "
                f"its netlist and its specifications — no recipe, no existing "
                f"script to translate.", ""]
        else:
            lines += [
                f"**Asked to** correct the script from attempt {attempt - 1}, "
                f"given the signed difference between what it predicted and "
                f"what the testbenches measured.", ""]

        if script is None:
            lines += ["The reply could not be loaded as a sizing script.", ""]
            if getattr(comparison, "note", ""):
                lines += [f"> {comparison.note}", ""]
            self._append("\n".join(lines))
            return

        doc = (getattr(script.module, "__doc__", "") or "").strip()
        if doc:
            lines += ["**Its reasoning**, as recorded in the script's own "
                      "docstring:", ""]
            lines += [_quote(doc), ""]

        variables = getattr(script, "variables", ())
        if variables:
            lines += ["**The design variables it chose to search:**", "", "```"]
            lines += [f"  {v.describe()}" for v in variables]
            lines += ["```", ""]

        lines += self._sizing_evidence(comparison)

        lines += [
            "**Verdict:** " + (
                "accepted — every prediction agrees with SPICE inside tolerance."
                if accepted else
                "not accepted; the disagreements above go back to the model."
            ), ""]
        self._append("\n".join(lines))

    def _sizing_evidence(self, comparison: Any) -> list[str]:
        probes = list(getattr(comparison, "probes", []) or [])
        usable = list(getattr(comparison, "usable", []) or [])
        lines = ["**What the simulator said.** "]
        if not probes:
            lines[-1] += ("No design point could be sized at all, so there was "
                          "nothing to simulate.")
            if getattr(comparison, "note", ""):
                lines += ["", _quote(comparison.note)]
            return lines + [""]

        skipped = len(probes) - len(usable)
        lines[-1] += (
            f"{len(usable)} of {len(probes)} probe points were sized and run "
            f"through every testbench"
            + (f"; {skipped} could not be" if skipped else "") + "."
        )
        lines += [""]

        worst = comparison.worst_by_spec() if hasattr(comparison, "worst_by_spec") else {}
        if worst:
            lines += ["Worst disagreement per specification, in units of its "
                      "tolerance — `1.00x` is exactly at the limit:", "",
                      "| spec | worst | |", "| --- | --- | --- |"]
            for key, score in worst.items():
                lines.append(f"| `{key}` | {score:.2f}x | "
                             f"{'ok' if score <= 1.0 else '**off**'} |")
            lines += [""]
            off = [k for k, s in worst.items() if s > 1.0]
            if off:
                lines += [
                    f"The model is trustworthy on "
                    f"{', '.join(f'`{k}`' for k, s in worst.items() if s <= 1.0) or 'nothing yet'}"
                    f" and not yet on {', '.join(f'`{k}`' for k in off)}.", ""]
        return lines

    # ------------------------------------------------------------------
    def search(
        self,
        *,
        objective: str,
        space_before: str,
        population: Any,
        decisions: Sequence[tuple[int, Any]],
        best: Any | None,
        seconds: float,
        evaluations: str,
    ) -> None:
        """One search, with every steering decision that shaped it."""
        sources = {getattr(a, "source", "heuristic") for _, a in decisions}
        source = ("agent" if sources == {"agent"}
                  else "heuristic" if sources <= {"heuristic", "none"}
                  else "mixed")
        lines = [self._heading("search", f"minimising {objective}", source), ""]

        lines += [
            f"**Asked to** steer a particle swarm over the sizing script — when "
            f"to explore, when to exploit, when to scatter the swarm, and how to "
            f"narrow the space — from the swarm's own telemetry. No simulation "
            f"runs here.", "",
            "**Where it started.** " + str(getattr(population, "describe", lambda: "")()),
        ]
        why = getattr(population, "why_not", lambda: "")()
        if why:
            lines += ["", "Why the other draws were rejected:", "",
                      "```", why, "```"]
        lines += ["", "**The space it was given to search.** A window shown as "
                  "narrowed was already reduced before the search began, by the "
                  "specifications or by `pso.bounds`:", "",
                  "```", space_before.rstrip(), "```", ""]

        if decisions:
            lines += ["**The decisions it took.**", ""]
            for iteration, advice in decisions:
                who = getattr(advice, "source", "heuristic")
                head = f"*Iteration {iteration}* — {getattr(advice, 'mode', 'hold')}"
                bits = []
                if getattr(advice, "coefficients", None):
                    bits.append(advice.coefficients.describe())
                if getattr(advice, "perturb", 0):
                    bits.append(f"scatter {advice.perturb:.0%}")
                if getattr(advice, "narrow", None):
                    bits.append("narrow " + ", ".join(
                        f"{k} to [{v[0]:.3g}, {v[1]:.3g}]"
                        for k, v in advice.narrow.items()))
                lines.append(f"{head}" + (f" ({', '.join(bits)})" if bits else "")
                             + f" — *{who}*")
                if getattr(advice, "reason", ""):
                    lines += ["", f"> {advice.reason}", ""]
                else:
                    lines.append("")
        else:
            lines += ["**No steering was needed**: the search finished before "
                      "the first decision point, or steering is disabled.", ""]

        lines += [f"**Where it ended.** {seconds:.0f} s, {evaluations}.", ""]
        if best is None:
            lines += ["Nothing sizable came back.", ""]
        elif getattr(best, "feasible", False):
            lines += [
                f"Best: **{format_value(objective, best.fitness)}**, meeting "
                f"every specification the script predicts.", "",
                "What it predicts for that design:", "", "```"]
            lines += [f"  {k:<16} {format_value(k, v)}" for k, v in best.specs.items()]
            lines += ["```", ""]
        else:
            lines += [
                f"Nothing met every specification. The closest approach "
                f"{best.summary()}.", "",
                "That is a statement about the *script*, not necessarily about "
                "the circuit — a specification it mispredicts will look "
                "unreachable here whether or not it is. Sign-off measures what "
                "the circuit really does.", ""]
        self._append("\n".join(lines))

    # ------------------------------------------------------------------
    def signoff(
        self,
        *,
        measured: Mapping[str, float],
        predicted: Mapping[str, float],
        verdict: Mapping[str, bool],
        missed: Sequence[str],
    ) -> None:
        """The simulated verdict on the design the search chose."""
        lines = [self._heading("sign-off", "the optimised sizes, simulated",
                               "framework"), ""]
        lines += [
            "**Asked of nobody** — this stage has no judgement in it. The sizes "
            "the search chose go back into the schematic and through every "
            "testbench, and the numbers are whatever they are.", ""]

        shared = [k for k in sorted(set(measured) & set(predicted))]
        if shared:
            lines += ["| spec | predicted | simulated | |",
                      "| --- | --- | --- | --- |"]
            for key in shared:
                mark = ("" if key not in verdict
                        else ("meets" if verdict[key] else "**MISSES**"))
                lines.append(
                    f"| `{key}` | {format_value(key, predicted[key])} "
                    f"| {format_value(key, measured[key])} | {mark} |")
            lines += [""]

        if missed:
            lines += [
                f"**{len(missed)} specification(s) missed once simulated:** "
                f"{', '.join(f'`{k}`' for k in missed)}.", "",
                "The sizing script predicted this design would meet them, so the "
                "gap belongs to the model rather than to the search. It is the "
                "next sizing attempt's input: run `python src/run.py sizing` "
                "again and these numbers go into the brief.", ""]
        else:
            lines += ["**Every specification met in simulation.** The design is "
                      "signed off.", ""]
        self._append("\n".join(lines))

    # ------------------------------------------------------------------
    def exhausted(self, attempts: int, comparison: Any) -> None:
        """Every attempt was spent and none was accepted.

        The per-attempt entries already say what went wrong each time, but a
        log that simply stops after the last one never states the outcome —
        a reader has to count entries and infer it. This closes the argument:
        how far the model got, on what it is still wrong, and what the whole
        thing cost.
        """
        lines = [self._heading("sizing", f"gave up after {attempts} attempts",
                               "framework"), ""]
        lines += [
            f"**No script was accepted.** {attempts} attempts were allowed and "
            f"all {attempts} were spent, so the loop stopped on its budget "
            f"rather than on a verdict — the model was still correcting itself "
            f"when it ran out of turns.", ""]

        worst = (comparison.worst_by_spec()
                 if hasattr(comparison, "worst_by_spec") else {})
        off = {k: s for k, s in worst.items() if s > 1.0}
        if off:
            lines += ["Still outside tolerance at the last attempt:", "",
                      "| spec | worst |", "| --- | --- |"]
            lines += [f"| `{k}` | {s:.2f}x |" for k, s in off.items()]
            lines += [""]
            near = [k for k, s in off.items() if s < 2.0]
            if near:
                lines += [
                    f"{', '.join(f'`{k}`' for k in near)} came within twice the "
                    f"tolerance, which usually means more attempts would have "
                    f"closed it. A spec still several times out is a sign the "
                    f"model has the wrong mechanism, not the wrong coefficient.",
                    ""]
        elif getattr(comparison, "note", ""):
            lines += ["The last attempt did not get far enough to compare:", "",
                      _quote(comparison.note, limit=12), ""]

        lines += [
            "**What this does not say.** That the circuit cannot meet its "
            "specifications — only that the *script* does not yet predict it "
            "well enough to be searched. Sign-off measures the circuit itself, "
            "and can be run on the last script for a real answer.", ""]

        spent = self.ledger.total
        if spent.measured:
            lines += [f"**Spent getting here:** {describe_usage(spent)}.", ""]
        elif spent:
            lines += [f"**{spent.calls} agent call(s) getting here**; their "
                      f"cost was not reported.", ""]
        self._append("\n".join(lines))

    # ------------------------------------------------------------------
    def usage_limit(self, stage: str, said: str) -> None:
        """The run stopped because the session ran out of budget.

        Worth its own entry rather than a silent exit: a reader coming back to
        a half-finished log otherwise cannot tell a run that ran out of money
        from one that ran out of ideas, and the two say opposite things about
        whether to try again.
        """
        lines = [self._heading(stage, "stopped by the session usage limit",
                               "framework"), ""]
        lines += [
            "**Not a failure of the method.** The agent had budget when the "
            "run started and did not when it reached this point, so the stage "
            "stopped with its brief already written. Re-running it when the "
            "limit resets carries on from here — nothing is lost and nothing "
            "needs redoing.", ""]
        if said:
            lines += ["What the CLI said:", "", _quote(said, limit=12), ""]
        spent = self.ledger.total
        if spent.measured:
            lines += [f"**Spent before stopping:** {describe_usage(spent)}.", ""]
        elif spent:
            lines += [f"**{spent.calls} agent call(s) before stopping**; their "
                      f"cost was not reported.", ""]
        self._append("\n".join(lines))


# ----------------------------------------------------------------------
def _quote(text: str, limit: int = 120) -> str:
    """Markdown block quote, trimmed so one entry cannot swamp the log."""
    lines = text.strip().splitlines()
    if len(lines) > limit:
        lines = lines[:limit] + ["", f"[... {len(text.splitlines()) - limit} "
                                     f"more lines in the script itself]"]
    return "\n".join(f"> {line}".rstrip() for line in lines)
