"""Steering the swarm: explore, exploit, or shrink the space.

The reference flow made these decisions two ways, both blind. Exploration and
exploitation were fixed for the whole run -- ``w=0.7, c1=1.7, c2=1.7`` from the
first generation to the last -- and the search space was reduced by one rule:
whenever a new global best appeared, every gm/ID window jumped to
``best +/- 1.0``. That rule cannot tell a genuine convergence from a lucky draw,
it never widens again, and a single early outlier can lock the search into the
wrong corner for the rest of the run.

This module replaces both with a decision taken each time on the evidence:

* how much of the swarm is still feasible,
* how far apart the particles are,
* how long since the incumbent improved,
* how the best and the mean have moved,
* which specifications the near-misses are failing, and by how much.

That evidence goes to Claude Code, which answers with a small JSON object: what
to do with the three coefficients, whether to scatter part of the swarm, and
which variables to narrow or re-widen -- **with a reason**. The reason is the
useful part: it is written into the log, so the shape of the search is
reconstructable afterwards instead of being an emergent property of one
hard-coded constant.

Nothing here is trusted blindly. :func:`sanitise` clamps every suggestion
against ``pso.strategy`` in ``src/config.yaml`` -- a coefficient may not jump
more than a step, a window may not collapse below a fraction of its original
width, and no window may ever exceed the script's declared physical range. A bad
suggestion costs an iteration, not the run.

When no agent is reachable, :func:`heuristic` decides instead, on the same
evidence. The flow never requires an agent to complete.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

import numpy as np

from agent import AgentBridge, AgentError, Brief
from analog_sizing.units import format_value

from .evaluator import Evaluator
from .space import DesignSpace
from .swarm import Coefficients, Swarm

__all__ = ["Advice", "Strategy", "heuristic", "sanitise"]

_CONTRACT = """\
Answer with one JSON object and nothing else:

```json
{
  "mode": "explore" | "exploit" | "hold",
  "inertia": 0.7,
  "cognitive": 1.7,
  "social": 1.7,
  "perturb": 0.0,
  "narrow": {"<a continuous variable, named exactly as listed above>": [17.5, 19.5]},
  "reason": "one or two sentences: what in the evidence led here"
}
```

Every field is optional except `reason`. Omit a coefficient to leave it where it
is. `perturb` is the fraction of the swarm to scatter to fresh random points,
0 to 0.5; use it only when diversity has collapsed and the best has stopped
moving. `narrow` gives new [low, high] windows for continuous variables -- both
tightening and widening are allowed, but nothing goes past the script's declared
range, and a window that would collapse to almost nothing is refused.
"""


@dataclass
class Advice:
    """What to do next, and why."""

    mode: str = "hold"
    coefficients: Coefficients | None = None
    perturb: float = 0.0
    narrow: dict[str, tuple[float, float]] = field(default_factory=dict)
    reason: str = ""
    source: str = "heuristic"

    def describe(self) -> str:
        parts = [f"{self.source}: {self.mode}"]
        if self.coefficients:
            parts.append(self.coefficients.describe())
        if self.perturb:
            parts.append(f"perturb {self.perturb:.0%}")
        if self.narrow:
            parts.append("narrow " + ", ".join(
                f"{k} -> [{v[0]:.3g}, {v[1]:.3g}]" for k, v in self.narrow.items()
            ))
        line = " | ".join(parts)
        return f"{line}\n      {self.reason}" if self.reason else line


# ----------------------------------------------------------------------
# guard rails
# ----------------------------------------------------------------------
def sanitise(
    raw: Mapping[str, Any],
    *,
    current: Coefficients,
    space: DesignSpace,
    limits: Mapping[str, Any],
    source: str = "agent",
) -> Advice:
    """Turn a suggestion into something it is safe to apply."""
    step = float(limits.get("max_coefficient_step", 0.6))
    floor = float(limits.get("min_bound_fraction", 0.15))
    allow_widening = bool(limits.get("allow_widening", True))

    def moved(key: str, now: float) -> float:
        try:
            wanted = float(raw[key])
        except (KeyError, TypeError, ValueError):
            return now
        return float(np.clip(wanted, now - step, now + step))

    coefficients = Coefficients(
        inertia=moved("inertia", current.inertia),
        cognitive=moved("cognitive", current.cognitive),
        social=moved("social", current.social),
    ).clamped()

    try:
        perturb = float(np.clip(float(raw.get("perturb", 0.0)), 0.0, 0.5))
    except (TypeError, ValueError):
        perturb = 0.0

    narrow: dict[str, tuple[float, float]] = {}
    for name, pair in dict(raw.get("narrow") or {}).items():
        limit = space.limit_of(str(name))
        if limit is None or limit.discrete:
            continue                      # discrete slots move by distribution
        try:
            low, high = float(pair[0]), float(pair[1])
        except (TypeError, ValueError, IndexError):
            continue
        low, high = min(low, high), max(low, high)
        low = max(low, limit.low)
        high = min(high, limit.high)
        if high - low < floor * (limit.high - limit.low):
            continue                      # would collapse the variable
        if not allow_widening:
            here = space[str(name)]
            low, high = max(low, here.low), min(high, here.high)
            if high <= low:
                continue
        narrow[str(name)] = (low, high)

    mode = str(raw.get("mode") or "hold").lower()
    if mode not in ("explore", "exploit", "hold"):
        mode = "hold"

    return Advice(
        mode=mode, coefficients=coefficients, perturb=perturb,
        narrow=narrow, reason=str(raw.get("reason") or "").strip(), source=source,
    )


# ----------------------------------------------------------------------
# the fallback: the same decision, made on rules
# ----------------------------------------------------------------------
def heuristic(swarm: Swarm, *, limits: Mapping[str, Any]) -> Advice:
    """Decide without an agent, on the same evidence an agent would see."""
    state = swarm.state
    current = swarm.coefficients
    feasible = state.feasible_count / max(swarm.n, 1)

    # No feasible particle *right now* is not the same as nothing working. Two
    # quite different situations look alike from the feasible count alone, and
    # both want the swarm pulled in rather than scattered:
    #   - the incumbent is a near miss, so there is a violation to walk down;
    #   - the incumbent is feasible and the swarm has simply wandered off it.
    # The reference flow could tell neither apart, because an infeasible
    # particle scored infinity whether it was close or hopeless.
    if feasible == 0.0 and (state.best_feasible or state.best_violation < 1.0):
        raw = {
            "mode": "exploit",
            "inertia": current.inertia - 0.1,
            "social": max(current.social, 1.2) + 0.2,
            "reason": (
                f"no particle is feasible at the moment, but the incumbent "
                + (f"already meets every specification"
                   if state.best_feasible else
                   f"is only {state.best_violation:.1%} outside its "
                   f"specifications")
                + f"; the swarm has wandered off it rather than failed, so it "
                  f"is pulled back towards it rather than scattered."
            ),
        }
    elif state.stagnation >= 8 and state.diversity < 0.12:
        raw = {
            "mode": "explore", "perturb": 0.3,
            "inertia": current.inertia + 0.15,
            "cognitive": current.cognitive + 0.2,
            "social": current.social - 0.3,
            "reason": (f"the swarm has collapsed (diversity {state.diversity:.2f}) "
                       f"and the best has not moved for {state.stagnation} "
                       f"iterations, so a third of it is scattered and the pull "
                       f"towards the incumbent is eased off."),
        }
    elif feasible < 0.4:
        raw = {
            "mode": "explore",
            "inertia": current.inertia + 0.1,
            # never below 0.5: with no social pull at all the swarm stops being
            # a swarm and becomes an expensive random search
            "social": max(0.5, current.social - 0.2),
            "reason": (f"only {feasible:.0%} of the swarm is feasible, so the "
                       f"space is thin here; loosening the pull towards the "
                       f"incumbent to find more of it."),
        }
    elif state.stagnation >= 4:
        raw = {
            "mode": "exploit",
            "inertia": current.inertia - 0.1,
            "social": current.social + 0.2,
            "reason": (f"no improvement for {state.stagnation} iterations with "
                       f"{feasible:.0%} feasible and diversity "
                       f"{state.diversity:.2f}; tightening around the incumbent."),
        }
    else:
        raw = {"mode": "hold",
               "reason": "the search is still improving; nothing to change."}

    return sanitise(raw, current=current, space=swarm.space,
                    limits=limits, source="heuristic")


# ----------------------------------------------------------------------
class Strategy:
    """Asks the agent how to steer, and falls back to the rules if it cannot."""

    def __init__(
        self,
        settings,
        *,
        agent: AgentBridge | None = None,
        verbose: bool = True,
    ) -> None:
        self.settings = settings
        self.limits = dict(settings.section("pso").get("strategy") or {})
        self.every = int(self.limits.get("every", 5))
        self.verbose = verbose
        self.agent = agent if agent is not None else settings.agent("strategy")
        self._asked = 0

    def due(self, iteration: int) -> bool:
        return self.every > 0 and iteration > 0 and iteration % self.every == 0

    # ------------------------------------------------------------------
    def advise(self, swarm: Swarm, evaluator: Evaluator, iteration: int) -> Advice:
        if not self.due(iteration):
            return Advice(mode="hold", reason="", source="none")
        try:
            self._asked += 1
            raw = self.agent.ask_json(self._brief(swarm, evaluator, iteration))
        except AgentError as exc:
            if self.verbose:
                print(f"    strategy: no agent ({type(exc).__name__}); "
                      f"using the built-in rules")
            return heuristic(swarm, limits=self.limits)
        return sanitise(raw, current=swarm.coefficients, space=swarm.space,
                        limits=self.limits, source="agent")

    # ------------------------------------------------------------------
    def _brief(self, swarm: Swarm, evaluator: Evaluator, iteration: int) -> Brief:
        state = swarm.state
        specs = self.settings.specs()
        objective = swarm.evaluator.objective

        body = [
            f"A particle swarm is sizing **{self.settings.design_name}** against "
            f"its specifications, minimising `{objective}`. Every candidate is "
            f"judged by the gm/ID sizing script -- no simulation -- so an "
            f"evaluation is cheap and the swarm can afford to move.",
            "",
            "Decide what to do for the next few iterations: push the swarm out "
            "to explore, pull it in to exploit what it has found, scatter part "
            "of it to escape a collapse, or narrow the space around the "
            "incumbent. Say why, on this evidence.",
            "",
            "## Where the search is",
            "",
            "```",
            f"iteration          {iteration} of {self.settings.section('pso').get('iterations')}",
            f"best {objective:<14} {_fmt(objective, state.best_fitness)}",
            f"mean of feasible   {_fmt(objective, state.mean_fitness)}",
            f"feasible particles {state.feasible_count} of {swarm.n}",
            f"diversity          {state.diversity:.3f}   "
            f"(0 = every particle on one point, 1 = spread right across)",
            f"stagnation         {state.stagnation} iterations since the best improved",
            f"coefficients       {swarm.coefficients.describe()}",
            f"evaluations        {evaluator.stats}",
            "```",
            "",
            self._trend(state.history),
            "",
            "## The space right now",
            "",
            "```",
            swarm.space.describe(),
            "```",
            "",
            "A window shown as narrowed has already been reduced from the "
            "script's declared range. Nothing may go outside that range.",
            "",
            self._incumbent(state, specs, objective),
            "",
            self._near_misses(evaluator),
            "",
            "## What the guard rails will allow",
            "",
            f"* a coefficient may move at most "
            f"{self.limits.get('max_coefficient_step', 0.6)} in one step;",
            f"* a window may not shrink below "
            f"{float(self.limits.get('min_bound_fraction', 0.15)) * 100:.0f} % "
            f"of its original width;",
            f"* widening is "
            f"{'allowed' if self.limits.get('allow_widening', True) else 'refused'}, "
            f"but never past the declared range;",
            "* anything outside these is clipped, not rejected -- so suggest "
            "what you mean and it will be applied as far as it is safe.",
        ]
        return Brief(
            stage="strategy", attempt=iteration,
            title=f"Steer the swarm sizing {self.settings.design_name} "
                  f"(iteration {iteration})",
            body="\n".join(body), suffix=".json", contract=_CONTRACT,
        )

    # ------------------------------------------------------------------
    @staticmethod
    def _trend(history: Sequence[float]) -> str:
        finite = [h for h in history if np.isfinite(h)]
        if len(finite) < 2:
            return "The incumbent has not settled yet."
        recent = finite[-12:]
        first, last = recent[0], recent[-1]
        change = (first - last) / abs(first) * 100 if first else 0.0
        return (f"Over the last {len(recent)} iterations the best went "
                f"{first:.4g} -> {last:.4g} ({change:+.2f} %).")

    @staticmethod
    def _incumbent(state, specs: Mapping[str, Any], objective: str) -> str:
        if not state.best_params:
            return "## The incumbent\n\nThere is none yet: nothing feasible has been found."
        lines = ["## The incumbent", "", "```"]
        for key, value in state.best_params.items():
            lines.append(f"{key:<10} = {value:.6g}")
        lines.append("```")
        if state.best_specs:
            lines += ["", "What the script predicts for it, and the margin "
                      "against each spec:", "", "```"]
            for key, value in state.best_specs.items():
                bound = specs.get(key) or {}
                margin = _margin(value, bound)
                lines.append(f"{key:<16} {_fmt(key, value):>18}   {margin}")
            lines.append("```")
            lines += ["", "A spec sitting exactly on its limit is where the "
                      "objective is being bought from -- that is the constraint "
                      "worth relieving if the search has stalled."]
        return "\n".join(lines)

    @staticmethod
    def _near_misses(evaluator: Evaluator, limit: int = 6) -> str:
        counts: dict[str, int] = {}
        reasons: dict[str, int] = {}
        for candidate in evaluator._cache.values():
            if candidate.feasible:
                continue
            for key in candidate.misses:
                counts[key] = counts.get(key, 0) + 1
            if not candidate.misses and candidate.reason:
                head = candidate.reason.split(":")[0][:60]
                reasons[head] = reasons.get(head, 0) + 1
        if not counts and not reasons:
            return "## Why candidates are being rejected\n\nNothing has been rejected."
        lines = ["## Why candidates are being rejected", "",
                 "Across every point evaluated so far:", "", "```"]
        for key, count in sorted(counts.items(), key=lambda kv: -kv[1])[:limit]:
            lines.append(f"{count:>6}  missed {key}")
        for key, count in sorted(reasons.items(), key=lambda kv: -kv[1])[:limit]:
            lines.append(f"{count:>6}  {key}")
        lines.append("```")
        lines += ["", "The specification rejected most often is the binding "
                  "one; a window that relieves it is usually worth more than "
                  "one that tightens around the incumbent."]
        return "\n".join(lines)


def _fmt(key: str, value: float) -> str:
    if value is None or not np.isfinite(value):
        return "none"
    return format_value(key, float(value))


def _margin(value: float, bound: Mapping[str, Any]) -> str:
    parts = []
    if "min" in bound:
        low = float(bound["min"])
        parts.append(f"min {low:g} ({(value - low) / max(abs(low), 1e-12):+.1%})")
    if "max" in bound:
        high = float(bound["max"])
        parts.append(f"max {high:g} ({(high - value) / max(abs(high), 1e-12):+.1%} to spare)")
    return "  ".join(parts) if parts else "no spec"
