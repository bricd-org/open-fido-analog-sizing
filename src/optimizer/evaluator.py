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
is the objective -- active area by default.

An infeasible candidate is not simply thrown away, though, and that is a
deliberate departure from the reference flow. There, a design point that missed
any specification was worth exactly as much as one that missed all of them: both
scored infinity, so the swarm could not tell "nearly there" from "hopeless" and
could not even start until rejection sampling had found twenty fully feasible
points by luck. On a circuit whose specifications are tight that search never
begins.

Instead every candidate carries a **violation**: how far outside its bound each
missed specification sits, as a fraction of that bound, summed. Ranking is then
the standard feasibility rule -- any feasible candidate beats any infeasible
one; among infeasible ones, less violation wins; among feasible ones, the
better objective wins -- which lets the swarm start anywhere and walk towards
the feasible region. When nothing feasible exists at all, the search still
returns its closest approach and says which specification it could not reach,
which is a far more useful answer than "no feasible design point".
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
    #: how far outside its bound each missed spec sits, as a fraction of it
    violations: dict[str, float] = field(default_factory=dict)

    #: Score offsets, one per tier. Any real objective -- an area in square
    #: microns, a power in microwatts -- is far below the first, so the tiers
    #: never overlap and the swarm needs no special cases.
    #:
    #: The order matters: a point that could not be sized at all must rank
    #: *behind* one that was sized and merely missed a specification. The
    #: second carries a violation the swarm can walk down; the first carries
    #: nothing, and letting it win means the swarm chases a hole.
    INFEASIBLE_BASE = 1e12
    UNSIZABLE = 1e18

    @property
    def misses(self) -> list[str]:
        return [key for key, ok in self.verdict.items() if not ok]

    @property
    def violation(self) -> float:
        return sum(self.violations.values())

    @property
    def score(self) -> float:
        """What the swarm ranks by. Lower is better.

        Three tiers: a feasible candidate scores its objective; one that was
        sized but misses a specification scores the offset plus how far it
        missed by; one the script could not size at all scores worst of all,
        because it says nothing about which way to move.
        """
        if self.feasible and math.isfinite(self.fitness):
            return float(self.fitness)
        if self.sizes:
            return self.INFEASIBLE_BASE + min(self.violation, 1e6)
        return self.UNSIZABLE

    def summary(self) -> str:
        if self.feasible:
            return f"fitness {self.fitness:.4g}"
        if self.violations:
            worst = max(self.violations.items(), key=lambda kv: kv[1])
            return (f"violates {len(self.violations)} spec(s) by "
                    f"{self.violation:.1%}, worst {worst[0]} at {worst[1]:.1%}")
        return f"infeasible: {self.reason}"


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

        # a width the PDK will not bin is not a design, whatever the specs say
        bad = self.sizing.width_violations(sized.sizes)
        if bad:
            return Candidate(
                dict(params),
                reason=f"drawn width outside the PDK window: {', '.join(bad[:4])}",
            )

        specs = dict(sized.specs)
        specs.setdefault("area_um2", self.sizing.area_um2(sized.sizes))

        verdict, violations = self._check(specs)
        raw = specs.get(self.objective)
        fitness = float(raw) if raw is not None and math.isfinite(float(raw)) else math.inf

        if violations:
            return Candidate(
                dict(params), reason=f"misses {', '.join(sorted(violations))}",
                fitness=fitness, sizes=dict(sized.sizes), specs=specs,
                verdict=verdict, violations=violations,
            )
        if not math.isfinite(fitness):
            return Candidate(
                dict(params),
                reason=f"the objective {self.objective!r} was not predicted",
                sizes=dict(sized.sizes), specs=specs, verdict=verdict,
            )

        return Candidate(
            params=dict(params), feasible=True, fitness=fitness,
            sizes=dict(sized.sizes), specs=specs, verdict=verdict,
        )

    def _check(
        self, specs: Mapping[str, float]
    ) -> tuple[dict[str, bool], dict[str, float]]:
        """Which specs are met, and how far outside the rest sit.

        A violation is normalised by the bound itself, so a gain 6 dB short of
        72 dB and a power 6 uW over 40 uW are comparable numbers and summing
        them means something.
        """
        verdict: dict[str, bool] = {}
        violations: dict[str, float] = {}
        for key, bound in self.specs.items():
            if key not in specs:
                continue  # not predicted; stage 4 is what checks those
            value = float(specs[key])
            short = 0.0
            if "min" in bound:
                low = float(bound["min"])
                short = max(short, (low - value) / max(abs(low), 1e-12))
            if "max" in bound:
                high = float(bound["max"])
                short = max(short, (value - high) / max(abs(high), 1e-12))
            verdict[key] = short <= 0.0
            if short > 0.0:
                violations[key] = short
        return verdict, violations

    # ------------------------------------------------------------------
    @property
    def stats(self) -> str:
        total = self.calls + self.cache_hits
        return (f"{self.calls} evaluations"
                + (f" ({self.cache_hits} of {total} served from cache)"
                   if self.cache_hits else ""))
