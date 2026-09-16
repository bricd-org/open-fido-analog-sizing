"""Judging a candidate, without simulating it.

This is the step the old flow called the *survivability test*: take a design
point, size it from the lookup tables, and decide whether it is a working
circuit that meets every specification -- all in a few milliseconds, so a swarm
can afford tens of thousands of them.

Stage 2 is what earns the right to do this. The sizing script was refined until
what it predicts agrees with what the testbenches measure, so a verdict here
stands in for a simulation rather than merely preceding one. Stage 4 re-runs the
winner through SPICE to confirm it.

A candidate is **feasible** when the script accepted the point and every spec it
predicted is inside the bounds in the circuit's ``config.yaml``. Its **fitness**
is the objective -- active area by default -- and infinite when infeasible, so
the swarm's comparisons need no special cases.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Mapping

from settings import RunSettings, SizingMap
from sizing_script import SizingScript

__all__ = ["Evaluator", "Candidate"]


@dataclass
class Candidate:
    """One design point, judged against the specifications."""

    params: dict[str, float]
    feasible: bool = False
    reason: str = ""
    fitness: float = math.inf
    sizes: dict[str, float] = field(default_factory=dict)
    specs: dict[str, float] = field(default_factory=dict)
    #: spec -> met?, for every spec the script predicted
    verdict: dict[str, bool] = field(default_factory=dict)

    @property
    def misses(self) -> list[str]:
        return [key for key, ok in self.verdict.items() if not ok]

    def summary(self) -> str:
        if not self.feasible:
            return f"infeasible: {self.reason}"
        return f"fitness {self.fitness:.4g}"


class Evaluator:
    """Calls the sizing script and checks the result against the specs."""

    def __init__(
        self,
        script: SizingScript,
        settings: RunSettings,
        *,
        objective: str = "area_um2",
    ) -> None:
        self.script = script
        self.sizing: SizingMap = settings.sizing
        self.specs = settings.specs()
        self.objective = objective
        #: every point ever judged, so a re-visit costs nothing
        self._cache: dict[tuple, Candidate] = {}
        self.calls = 0
        self.cache_hits = 0

    # ------------------------------------------------------------------
    def evaluate(self, params: Mapping[str, float]) -> Candidate:
        key = tuple(round(float(params[name]), 9) for name in sorted(params))
        cached = self._cache.get(key)
        if cached is not None:
            self.cache_hits += 1
            return cached
        candidate = self._evaluate(params)
        self._cache[key] = candidate
        return candidate

    # ------------------------------------------------------------------
    def _evaluate(self, params: Mapping[str, float]) -> Candidate:
        self.calls += 1
        sized = self.script.size(params)
        if not sized.feasible:
            return Candidate(dict(params), reason=sized.reason)

        # a width the PDK cannot draw is not a design, whatever the specs say
        floor = self.sizing.min_width_um
        if floor:
            widths = self.sizing.widths(sized.sizes)
            narrow = [f"{k}={v:.3g}" for k, v in widths.items() if v < floor]
            if narrow:
                return Candidate(
                    dict(params),
                    reason=f"below the {floor} um minimum width: {', '.join(narrow[:4])}",
                )

        specs = dict(sized.specs)
        specs.setdefault("area_um2", self.sizing.area_um2(sized.sizes))

        verdict = self._check(specs)
        misses = [key for key, ok in verdict.items() if not ok]
        if misses:
            return Candidate(
                dict(params), reason=f"misses {', '.join(misses)}",
                sizes=dict(sized.sizes), specs=specs, verdict=verdict,
            )

        fitness = specs.get(self.objective)
        if fitness is None or not math.isfinite(float(fitness)):
            return Candidate(
                dict(params),
                reason=f"the objective {self.objective!r} was not predicted",
                sizes=dict(sized.sizes), specs=specs, verdict=verdict,
            )

        return Candidate(
            params=dict(params), feasible=True, fitness=float(fitness),
            sizes=dict(sized.sizes), specs=specs, verdict=verdict,
        )

    def _check(self, specs: Mapping[str, float]) -> dict[str, bool]:
        """``{spec: met?}`` for every spec the script predicted a value for."""
        out: dict[str, bool] = {}
        for key, bound in self.specs.items():
            if key not in specs:
                continue  # not predicted; stage 4 is what checks those
            value = float(specs[key])
            ok = True
            if "min" in bound:
                ok = ok and value >= float(bound["min"])
            if "max" in bound:
                ok = ok and value <= float(bound["max"])
            out[key] = ok
        return out

    # ------------------------------------------------------------------
    @property
    def stats(self) -> str:
        total = self.calls + self.cache_hits
        return (f"{self.calls} evaluations"
                + (f" ({self.cache_hits} of {total} served from cache)"
                   if self.cache_hits else ""))
