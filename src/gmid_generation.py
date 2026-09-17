"""Stage 2: write the gm/ID sizing script, then refine it against SPICE.

The loop is the point of this module::

    generate ->  size a few design points  ->  simulate them  ->  compare
        ^                                                            |
        +------------------ what the difference was -----------------+

Claude Code reads the circuit's netlist and its specifications and derives the
sizing flow; the framework then takes the sizes that flow produces, runs them
through the real testbenches, and hands the signed difference between predicted
and measured back to the agent so the next attempt can correct it. It stops when
every spec agrees inside the tolerance in ``src/config.yaml``, at every probe
point.

The script is never written by hand and never translated from anywhere. What is
stored in ``src/gmid_scripts/`` is the brief (``INSTRUCTIONS.md``) and whatever
the loop last produced.

Because an agent turn may need a human -- or another Claude Code session -- to
take it, the loop is **resumable**. State lives in
``results/<design>/flow/gmid_state.json``; a stage that stops waiting for a
reply picks up where it left off.
"""

from __future__ import annotations

import json
import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping, Sequence

from agent import AgentBridge, Brief
from analog_sizing.fsutil import write_text
from analog_sizing.units import format_value
from settings import RunSettings
from sizing_script import ScriptError, SizingScript, Variable

__all__ = ["GmidGeneration", "Comparison", "compare"]

_CONTRACT = """\
Write the complete Python module and nothing else -- no prose around it, no
explanation before or after. The answer is the module itself, never a
description of it.

It must define `VARIABLES`, `size(params)` and, if the specifications imply any
bounds, `feasible_region(specs, conditions)`, exactly as INSTRUCTIONS.md sets
out. Load the lookup tables at import, from the absolute paths given above.
"""


# ----------------------------------------------------------------------
# comparing a prediction with a simulation
# ----------------------------------------------------------------------
@dataclass
class SpecDelta:
    """One spec, at one probe point."""

    key: str
    predicted: float | None
    measured: float | None
    tolerance: float
    mode: str  # "db", "deg" or "relative"
    #: smallest magnitude a relative comparison may divide by -- see _floor()
    floor: float = 0.0

    @property
    def error(self) -> float | None:
        if self.predicted is None or self.measured is None:
            return None
        return self.predicted - self.measured

    @property
    def scale(self) -> float:
        return max(abs(self.measured or 0.0), self.floor, 1e-12)

    @property
    def score(self) -> float | None:
        """How far off, in units of the tolerance. 1.0 is exactly at the edge."""
        if self.error is None:
            return None
        if self.mode == "relative":
            return abs(self.error) / self.scale / self.tolerance
        return abs(self.error) / self.tolerance

    @property
    def ok(self) -> bool:
        """Whether this spec counts as agreeing.

        A spec the script was asked for and did not answer is a failure: the
        contract is that ``size()`` returns every key in ``predicted_specs()``.
        A spec *nothing measured* is not. ``area_um2`` is derived from the
        circuit's sizing.apply map and no testbench echoes it, so there is no
        second opinion to disagree with -- treating that silence as a
        disagreement made acceptance unreachable for every circuit carrying
        such a spec, however right the script was about the rest.
        """
        if self.predicted is None:
            return False
        if self.measured is None:
            return True
        score = self.score
        return score is not None and score <= 1.0

    def line(self) -> str:
        if self.predicted is None:
            return f"| {self.key} | not predicted | " \
                   f"{_fmt(self.key, self.measured)} | - | MISSING |"
        if self.measured is None:
            return f"| {self.key} | {_fmt(self.key, self.predicted)} | " \
                   f"not measured | - | - |"
        if self.mode == "relative":
            rel = self.error / self.scale * 100.0
            err = f"{self.error:+.4g} ({rel:+.1f} %)"
        else:
            err = f"{self.error:+.4g}"
        return (f"| {self.key} | {_fmt(self.key, self.predicted)} | "
                f"{_fmt(self.key, self.measured)} | {err} | "
                f"{'ok' if self.ok else 'OFF'} |")


@dataclass
class ProbeResult:
    """One design point, sized and then simulated."""

    index: int
    params: dict[str, float]
    feasible: bool = True
    reason: str = ""
    sizes: dict[str, float] = field(default_factory=dict)
    predicted: dict[str, float] = field(default_factory=dict)
    measured: dict[str, float] = field(default_factory=dict)
    deltas: list[SpecDelta] = field(default_factory=list)
    error: str = ""

    @property
    def ok(self) -> bool:
        return (self.feasible and not self.error and bool(self.deltas)
                and all(d.ok for d in self.deltas))

    @property
    def worst(self) -> SpecDelta | None:
        scored = [d for d in self.deltas if d.score is not None]
        return max(scored, key=lambda d: d.score) if scored else None


@dataclass
class Comparison:
    """Everything one attempt learned."""

    attempt: int
    probes: list[ProbeResult] = field(default_factory=list)
    note: str = ""

    @property
    def usable(self) -> list[ProbeResult]:
        return [p for p in self.probes if p.feasible and not p.error]

    @property
    def accepted(self) -> bool:
        return bool(self.usable) and all(p.ok for p in self.usable)

    def worst_by_spec(self) -> dict[str, float]:
        out: dict[str, float] = {}
        for probe in self.usable:
            for delta in probe.deltas:
                score = delta.score
                if score is not None:
                    out[delta.key] = max(out.get(delta.key, 0.0), score)
        return dict(sorted(out.items(), key=lambda kv: -kv[1]))

    # ------------------------------------------------------------------
    def report(self) -> str:
        lines = [f"## Attempt {self.attempt}: predicted against simulated", ""]
        if self.note:
            lines += [self.note, ""]
        for probe in self.probes:
            lines.append(f"### Probe {probe.index}")
            lines.append("")
            lines.append("Design point:")
            lines.append("")
            lines.append("```")
            for key, value in probe.params.items():
                lines.append(f"{key:<10} = {value:.6g}")
            lines.append("```")
            lines.append("")
            if not probe.feasible:
                lines += [f"The script called this point infeasible: "
                          f"*{probe.reason}*", ""]
                continue
            if probe.error:
                lines += [f"Simulation failed here: *{probe.error}*", ""]
                continue
            lines.append("Sizes it produced:")
            lines.append("")
            lines.append("```")
            for key, value in probe.sizes.items():
                lines.append(f"{key:<10} = {value:.6g}")
            lines.append("```")
            lines.append("")
            lines.append("| spec | predicted | simulated | error | |")
            lines.append("| --- | --- | --- | --- | --- |")
            lines += [d.line() for d in probe.deltas]
            lines.append("")
        worst = self.worst_by_spec()
        if worst:
            lines.append("Worst disagreement per spec, in units of its tolerance "
                         "(1.0 is exactly at the limit):")
            lines.append("")
            for key, score in worst.items():
                mark = "ok " if score <= 1.0 else "OFF"
                lines.append(f"* `{key}` {mark} {score:.2f}x")
            lines.append("")
        return "\n".join(lines)


def _fmt(key: str, value: float | None) -> str:
    return "-" if value is None else format_value(key, value)


def compare(
    predicted: Mapping[str, float],
    measured: Mapping[str, float],
    keys: Sequence[str],
    tolerance: Mapping[str, float],
    specs: Mapping[str, Mapping[str, float]] | None = None,
) -> list[SpecDelta]:
    """One :class:`SpecDelta` per spec the script was asked to predict."""
    out: list[SpecDelta] = []
    for key in keys:
        if key.endswith("_db"):
            mode, tol = "db", float(tolerance.get("db", 4.0))
        elif key.endswith("_deg"):
            mode, tol = "deg", float(tolerance.get("deg", 12.0))
        else:
            mode, tol = "relative", float(tolerance.get("relative", 0.30))
        out.append(SpecDelta(
            key=key,
            predicted=_get(predicted, key),
            measured=_get(measured, key),
            tolerance=tol,
            mode=mode,
            floor=_floor(key, (specs or {}).get(key)),
        ))
    return out


def _floor(key: str, bound: Mapping[str, float] | None) -> float:
    """Smallest magnitude a relative comparison is allowed to divide by.

    A spec whose target value is *zero* -- an output offset, a residual error --
    has no meaningful relative error: predicting 0 against a simulated 4e-12 is
    a perfect agreement, but dividing one by the other reads as 100 % off. The
    spec's own window is the natural scale, so a fraction of it becomes the
    floor. For every other spec the measured value is far larger than the floor
    and nothing changes.
    """
    if not bound:
        return 0.0
    limits = [abs(float(v)) for v in bound.values()]
    return 0.02 * max(limits) if limits else 0.0


def _get(values: Mapping[str, float], key: str) -> float | None:
    value = values.get(key)
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def _draw(rng: random.Random, variable: Variable) -> float:
    """One random value of a design variable, inside its bounds."""
    if variable.discrete:
        return float(rng.choice(list(variable.values)))
    return rng.uniform(variable.low, variable.high)


# ----------------------------------------------------------------------
# the loop
# ----------------------------------------------------------------------
class GmidGeneration:
    """Generate and refine the sizing script for one design."""

    def __init__(self, settings: RunSettings, *, verbose: bool = True) -> None:
        self.settings = settings
        self.verbose = verbose
        self.cfg = settings.section("gmid")
        self.script_path = settings.script_path
        self.instructions_path = settings.resolve(
            self.cfg.get("instructions") or "src/gmid_scripts/INSTRUCTIONS.md"
        )
        self.agent: AgentBridge = settings.agent("gmid")
        self.log = settings.run_log()
        self.state_path = settings.flow_dir / "gmid_state.json"

    # ------------------------------------------------------------------
    # persistent state, so an agent turn can be taken out of process
    # ------------------------------------------------------------------
    def _load_state(self) -> dict[str, Any]:
        if self.state_path.is_file():
            try:
                return json.loads(self.state_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                pass
        return {"attempt": 1, "history": []}

    def _save_state(self, state: Mapping[str, Any]) -> None:
        write_text(self.state_path, json.dumps(dict(state), indent=2))

    def reset(self) -> None:
        """Forget previous attempts, so the next run starts from attempt 1."""
        if self.state_path.is_file():
            self.state_path.unlink()

    # ------------------------------------------------------------------
    def run(self, *, max_attempts: int | None = None) -> Comparison | None:
        """Iterate until the script agrees with SPICE, or attempts run out."""
        limit = int(max_attempts or self.cfg.get("max_attempts") or 6)
        state = self._load_state()
        last: Comparison | None = None

        while state["attempt"] <= limit:
            attempt = int(state["attempt"])
            self._say(f"\n=== gm/ID script, attempt {attempt}/{limit} "
                      f"(agent: {self.agent.describe()}) ===")

            brief = self._brief(attempt, state.get("history") or [])
            answer = self.agent.ask(brief)          # may raise AgentReplyPending
            write_text(self.script_path, answer)
            self._say(f"  script written to {self.script_path}")

            script = None
            try:
                script = SizingScript.load(self.script_path)
            except ScriptError as exc:
                last = Comparison(attempt, note=f"The script could not be loaded: {exc}")
                self._say(f"  ! {exc}")
            else:
                last = self._evaluate(attempt, script)

            self._write_report(attempt, last)
            self.log.sizing_attempt(
                attempt,
                source=self.agent.resolved_backend_label(),
                script=script, comparison=last, accepted=last.accepted,
            )
            state["history"] = list(state.get("history") or []) + [{
                "attempt": attempt,
                "accepted": last.accepted,
                "report": last.report(),
            }]
            if last.accepted:
                state["attempt"] = attempt        # accepted: do not advance
                state["accepted"] = True
                self._save_state(state)
                self._say(f"\n  accepted at attempt {attempt}: every spec agrees "
                          f"with SPICE inside tolerance.")
                return last
            state["attempt"] = attempt + 1
            state["accepted"] = False
            self._save_state(state)
            self._say(f"  not accepted yet; refining.")

        if last is None:
            # The loop never ran: an earlier run already spent every attempt.
            # Saying "gave up after N attempts" here would describe something
            # that did not just happen, and sends the reader looking for a
            # report that is already hours old.
            self._say(
                f"\n  nothing to do: all {limit} attempts were used by an "
                f"earlier run, and none was accepted.\n"
                f"  Raise gmid.max_attempts to carry on refining with that "
                f"history, or use --restart\n"
                f"  to begin again from attempt 1. The reports are in "
                f"{self.settings.flow_dir}."
            )
            return None

        self._say(f"\n  gave up after {limit} attempts. The last report is in "
                  f"{self.settings.flow_dir}.")
        self.log.exhausted(limit, last)
        return last

    # ------------------------------------------------------------------
    def _evaluate(self, attempt: int, script: SizingScript) -> Comparison:
        """Size a few points with the script, simulate them, and compare."""
        keys = self.settings.predicted_specs()
        tolerance = dict(self.cfg.get("tolerance") or {})
        wanted = int(self.cfg.get("probes") or 3)
        comparison = Comparison(attempt)

        points = self._probe_points(script, wanted)
        if not points:
            comparison.note = (
                "No feasible design point could be found anywhere in the declared "
                "bounds -- 200 random draws were all rejected by size(). Either "
                "the bounds are wrong or the feasibility checks are too strict."
            )
            return comparison

        design = self.settings.design
        for index, (params, sized) in enumerate(points, start=1):
            probe = ProbeResult(index=index, params=dict(params),
                                sizes=dict(sized.sizes),
                                predicted=dict(sized.specs))
            self._say(f"  probe {index}/{len(points)}: simulating ...")
            try:
                design.set_sizes(self.settings.sizing.to_instances(sized.sizes))
                probe.measured = design.measure()
            except Exception as exc:  # noqa: BLE001 - a bad point, not a bad run
                probe.error = f"{type(exc).__name__}: {exc}"
                self._say(f"    ! {probe.error}")
            else:
                probe.deltas = compare(probe.predicted, probe.measured, keys,
                                       tolerance, self.settings.specs())
                worst = probe.worst
                self._say(
                    f"    {'agrees' if probe.ok else 'differs'}"
                    + (f"; worst {worst.key} at {worst.score:.2f}x tolerance"
                       if worst else "")
                )
            comparison.probes.append(probe)
        return comparison

    def _probe_points(self, script: SizingScript, wanted: int):
        """Feasible design points spread across the declared bounds."""
        rng = random.Random(20260916)
        variables = self._bounded(script)
        found = []
        for _ in range(200):
            params = {v.name: _draw(rng, v) for v in variables}
            sized = script.size(params)
            if not sized.feasible:
                continue
            # a width the PDK will not bin would only make ngspice stop with
            # "could not find a valid modelname"; that is a rejected point, not
            # a simulation to spend a minute on
            if self.settings.sizing.width_violations(sized.sizes):
                continue
            found.append((params, sized))
            if len(found) >= wanted:
                break
        return found

    def _bounded(self, script: SizingScript) -> list[Variable]:
        """The script's variables, narrowed by pso.bounds and feasible_region."""
        overrides: dict[str, tuple[float, float]] = {}
        overrides.update(script.feasible_region(
            self.settings.specs(), self.settings.design.topology.conditions))
        for name, pair in (self.settings.section("pso").get("bounds") or {}).items():
            try:
                overrides[str(name)] = (float(pair[0]), float(pair[1]))
            except (TypeError, ValueError, IndexError):
                continue
        return [
            v.narrowed(*overrides[v.name]) if v.name in overrides else v
            for v in script.variables
        ]

    # ------------------------------------------------------------------
    # the brief
    # ------------------------------------------------------------------
    def _brief(self, attempt: int, history: Sequence[Mapping[str, Any]]) -> Brief:
        body = [self._instructions(), "", "---", "", self._circuit_context()]
        if history:
            body += ["", "---", "", "# What the last attempt did", ""]
            # the most recent report in full, earlier ones as a one-line summary
            for entry in list(history)[:-1]:
                body.append(f"* attempt {entry['attempt']}: not accepted")
            body += ["", str(history[-1].get("report") or "")]
            body += [
                "",
                "Rewrite the script so these disagreements go away. Change the "
                "*model* -- a missing term, a lookup at the wrong operating "
                "point, a per-device versus per-pair factor. Do not add a "
                "correction factor to make one number line up.",
            ]
        return Brief(
            stage="gmid",
            attempt=attempt,
            title=f"gm/ID sizing script for {self.settings.design_name} "
                  f"(attempt {attempt})",
            body="\n".join(body),
            suffix=".py",
            contract=_CONTRACT,
        )

    def _instructions(self) -> str:
        if self.instructions_path.is_file():
            return self.instructions_path.read_text(encoding="utf-8")
        return "(INSTRUCTIONS.md is missing; follow the contract in the code.)"

    def _circuit_context(self) -> str:
        settings = self.settings
        design = settings.design
        topology = design.topology
        lines = [f"# The circuit: {design.name}", ""]
        if topology.description:
            lines += [topology.description.strip(), ""]

        lines += ["## Netlist", "",
                  "This is the circuit exactly as drawn, at its default sizes. "
                  "Derive the sizing flow from it.", "", "```spice"]
        lines += [self._netlist().rstrip(), "```", ""]

        lines += ["## Ports", "", f"`{', '.join(design.ports)}`", ""]

        lines += ["## Operating conditions", "",
                  "Reaching the testbenches as `.param` names.", "", "```"]
        lines += [f"{k:<10} = {v}" for k, v in topology.conditions.items()]
        lines += ["```", ""]

        lines += ["## Specifications to predict", "",
                  "Every one of these has to come back in `specs`, already in "
                  "the unit its key names.", "", "```"]
        wanted = set(settings.predicted_specs())
        for key, bound in topology.specs.items():
            limits = "  ".join(f"{k} {v}" for k, v in bound.items())
            mark = "" if key in wanted else "   (not required -- see skip_specs)"
            lines.append(f"{key:<16} {limits}{mark}")
        lines += ["```", ""]

        lines += ["## Sizes to return", "",
                  "`size()` must return exactly these keys under `sizes`. The "
                  "framework maps each one onto the instances shown, so the "
                  "script never names an instance itself. A group with several "
                  "instances is a matched set; a `x0.5` is a device that "
                  "carries half the current and is drawn half as wide.", "", "```"]
        for variable, targets in settings.sizing.targets.items():
            shown = ", ".join(
                f"{inst}.{param}" + (f" x{scale:g}" if scale != 1.0 else "")
                for inst, param, scale in targets
            )
            lines.append(f"{variable:<8} -> {shown}")
        lines += ["```", ""]
        if settings.sizing.min_width_um or settings.sizing.max_width_um:
            lines += [
                f"Drawn width must stay between "
                f"**{settings.sizing.min_width_um} um** and "
                f"**{settings.sizing.max_width_um} um** -- that is the window "
                f"the PDK model cards are binned over. A point that needs a "
                f"device outside it is infeasible, not a device to clamp: "
                f"above the maximum ngspice stops with \"could not find a "
                f"valid modelname\" and there is no circuit to measure.", ""]

        terms = settings.sizing.area_terms()
        if terms:
            formula = " + ".join(f"{c:g}*{w}*{l}" for w, l, c in terms)
            lines += ["Active area, which stage 3 minimises, follows from that "
                      "map:", "", f"```\narea_um2 = {formula}\n```", ""]

        tables = settings.lookup_tables()
        lines += ["## Lookup tables", "",
                  "Load these once, at import, by absolute path.", "", "```python"]
        for key, path in tables.items():
            lines.append(f'{key.upper()} = lk(r"{path}")')
        lines += ["```", ""]

        tol = dict(self.cfg.get("tolerance") or {})
        lines += ["## When this is accepted", "",
                  f"Every predicted spec must agree with SPICE within "
                  f"{tol.get('relative', 0.3) * 100:.0f} % "
                  f"(relative), {tol.get('db', 4)} dB (anything in dB) or "
                  f"{tol.get('deg', 12)} degrees (a phase), at "
                  f"{self.cfg.get('probes', 3)} independent design points.", ""]
        return "\n".join(lines)

    def _netlist(self) -> str:
        """The topology alone, netlisted -- the circuit, with nothing around it."""
        design = self.settings.design
        try:
            path = design.xschem.netlist(design.source, outdir=self.settings.flow_dir)
            text = path.read_text(encoding="utf-8", errors="replace")
        except Exception as exc:  # noqa: BLE001 - fall back to the drawing
            return f"* could not netlist ({exc}); the schematic is at {design.source}"
        # keep the subcircuit, drop xschem's path comment
        return "\n".join(
            line for line in text.splitlines()
            if not line.startswith("** sch_path:")
        )

    # ------------------------------------------------------------------
    def _write_report(self, attempt: int, comparison: Comparison) -> None:
        write_text(
            self.settings.flow_dir / f"gmid_attempt_{attempt:02d}.md",
            comparison.report(),
        )

    def _say(self, text: str) -> None:
        if self.verbose:
            print(text, flush=True)
