"""The design journal: what the model decided, and why.

Every other artifact a run leaves behind records *what happened* -- the decks
that were simulated, the numbers that came back, the sizes that won.
``results/<design>/reasoning/`` records *why*, in the order it was decided, in
prose a person can read straight through.

That is worth keeping separate for one reason: an automated sizing run is only
trustworthy if you can reconstruct the argument behind it. A search that reports
"1349 um^2" tells you nothing about whether it was lucky. A journal saying the
input pair's window was narrowed because the tables stop at VSB = 0.4 V, that
the swarm was pulled in rather than scattered because its incumbent was a 2 %
near miss, and that the noise prediction stayed 2x optimistic through three
attempts, tells you exactly how much to believe.

Three kinds of entry, one per act:

``sizing``
    one per attempt at the gm/ID script. What the model was asked, the
    reasoning it recorded in the script's own docstring, the design variables
    it chose, and what the simulator then said about it.
``search``
    one per search. Every steering decision with the evidence that prompted it,
    and -- honestly labelled -- whether the model or the built-in rules made it.
``signoff``
    one per sign-off. Predicted against measured, and what the gap means for
    the next attempt.

Nothing here is read back by the flow. It exists to be read by a person.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Mapping, Sequence

from analog_sizing.fsutil import write_text
from analog_sizing.units import format_value

__all__ = ["Journal"]

_README = """\
# Reasoning

What the model decided while sizing **{design}**, and why.

Read [journal.md](journal.md) top to bottom. It is written as a narrative, in
the order things were decided, so it can be followed without knowing the
framework.

Each entry names who decided:

| label | means |
| --- | --- |
| **agent** | Claude Code answered a brief; the reasoning quoted is its own |
| **heuristic** | no agent was reachable, so the built-in rules decided on the same evidence |

The briefs themselves, with the exact replies, are in `../agent/`. The numbers
behind each entry are in `../flow/`. This folder is the argument that connects
them, and nothing in the flow reads it back -- it exists to be read by a person.
"""

_HEADER = """\
# Design journal — {design}

Why this circuit ended up sized the way it did, in the order it was decided.

Written by `src/reasoning.py` as the flow runs. Newest entries are at the
bottom. See [README.md](README.md) for how to read it.
"""


class Journal:
    """Appends to ``results/<design>/reasoning/journal.md``."""

    def __init__(self, settings, *, enabled: bool = True) -> None:
        self.settings = settings
        self.enabled = enabled
        self.dir = settings.reasoning_dir
        self.path = self.dir / "journal.md"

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
        write_text(self.path, existing.rstrip() + "\n\n" + body.rstrip() + "\n")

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


# ----------------------------------------------------------------------
def _quote(text: str, limit: int = 120) -> str:
    """Markdown block quote, trimmed so one entry cannot swamp the journal."""
    lines = text.strip().splitlines()
    if len(lines) > limit:
        lines = lines[:limit] + ["", f"[... {len(text.splitlines()) - limit} "
                                     f"more lines in the script itself]"]
    return "\n".join(f"> {line}".rstrip() for line in lines)
