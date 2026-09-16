"""Building the starting population.

The reference project's ``particle_generation.py`` did this by rejection
sampling *and simulated every accepted particle*, which is why generating
twenty of them took hours. The sizing script now predicts the same verdict from
the lookup tables, so the whole population is drawn in under a second and the
simulator is not touched until sign-off.

Rejection sampling is still the right method -- the feasible set is a thin,
awkwardly shaped region and there is nothing to invert -- but a swarm that
cannot fill its population is a fact worth reporting rather than an error:
:func:`initial_population` returns what it found and says how hard it was, so
the caller can widen the bounds instead of failing.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .evaluator import Candidate, Evaluator
from .space import DesignSpace

__all__ = ["Population", "initial_population"]


@dataclass
class Population:
    """A starting swarm, and how much work it took to draw."""

    positions: np.ndarray
    candidates: list[Candidate] = field(default_factory=list)
    draws: int = 0
    #: how often each specification was the one that rejected a draw
    blocked_by: dict[str, int] = field(default_factory=dict)
    #: how often a draw never reached the specs at all, by reason
    rejected_by: dict[str, int] = field(default_factory=dict)

    @property
    def size(self) -> int:
        return len(self.candidates)

    @property
    def feasible(self) -> list[Candidate]:
        return [c for c in self.candidates if c.feasible]

    @property
    def hit_rate(self) -> float:
        return len(self.feasible) / self.draws if self.draws else 0.0

    @property
    def best(self) -> Candidate | None:
        return min(self.candidates, key=lambda c: c.score, default=None)

    def describe(self) -> str:
        if not self.candidates:
            return f"nothing usable in {self.draws} draws"
        feasible = len(self.feasible)
        head = (f"{self.size} particles from {self.draws} draws, "
                f"{feasible} of them feasible ({self.hit_rate:.2%})")
        return f"{head}; best is {self.best.summary()}"

    def why_not(self, limit: int = 6) -> str:
        """What stopped the draws, most common first.

        Worth more than the count alone: "nothing was feasible" is a dead end,
        but "9,900 of 10,000 draws were sized fine and then missed one
        specification" says exactly which constraint to argue with.
        """
        lines = []
        if self.blocked_by:
            total = sum(self.blocked_by.values())
            lines.append(f"{total} draws sized successfully and then missed a "
                         f"specification:")
            for key, count in sorted(self.blocked_by.items(),
                                     key=lambda kv: -kv[1])[:limit]:
                lines.append(f"    {count:>7}  {key}")
        if self.rejected_by:
            total = sum(self.rejected_by.values())
            lines.append(f"{total} draws were rejected before that:")
            for key, count in sorted(self.rejected_by.items(),
                                     key=lambda kv: -kv[1])[:limit]:
                lines.append(f"    {count:>7}  {key}")
        return "\n".join(lines)


def initial_population(
    space: DesignSpace,
    evaluator: Evaluator,
    *,
    n_particles: int,
    rng: np.random.Generator,
    max_draws: int | None = None,
    verbose: bool = True,
) -> Population:
    """Draw *n_particles* feasible design points, or as many as can be found."""
    limit = int(max_draws or n_particles * 500)
    positions: list[np.ndarray] = []
    candidates: list[Candidate] = []
    blocked: dict[str, int] = {}
    rejected: dict[str, int] = {}
    draws = 0

    near: list[tuple[float, np.ndarray, Candidate]] = []

    while len(candidates) < n_particles and draws < limit:
        draws += 1
        position = space.sample(rng)
        candidate = evaluator.evaluate(space.to_params(position))
        if not candidate.feasible:
            if candidate.misses:
                for key in candidate.misses:
                    blocked[key] = blocked.get(key, 0) + 1
                # keep the near misses: if nothing is feasible anywhere, these
                # are what the swarm starts from, and their violations are the
                # only gradient it has to walk down
                near.append((candidate.score, position, candidate))
            else:
                head = candidate.reason.split(":")[0][:64] or "no reason given"
                rejected[head] = rejected.get(head, 0) + 1
            continue
        positions.append(position)
        candidates.append(candidate)
        if verbose and len(candidates) % 5 == 0:
            print(f"    {len(candidates)}/{n_particles} feasible "
                  f"after {draws} draws")

    # fill any shortfall with the closest approaches found along the way
    if len(candidates) < n_particles and near:
        near.sort(key=lambda item: item[0])
        for _, position, candidate in near[: n_particles - len(candidates)]:
            positions.append(position)
            candidates.append(candidate)

    return Population(
        positions=np.array(positions, dtype=float) if positions
        else np.zeros((0, space.size)),
        candidates=candidates,
        draws=draws,
        blocked_by=blocked,
        rejected_by=rejected,
    )
