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

    @property
    def size(self) -> int:
        return len(self.candidates)

    @property
    def hit_rate(self) -> float:
        return self.size / self.draws if self.draws else 0.0

    @property
    def best(self) -> Candidate | None:
        return min(self.candidates, key=lambda c: c.fitness, default=None)

    def describe(self) -> str:
        if not self.candidates:
            return f"no feasible point in {self.draws} draws"
        best = self.best
        return (f"{self.size} particles from {self.draws} draws "
                f"({self.hit_rate:.1%} feasible), best {best.fitness:.4g}")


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
    draws = 0

    while len(candidates) < n_particles and draws < limit:
        draws += 1
        position = space.sample(rng)
        candidate = evaluator.evaluate(space.to_params(position))
        if not candidate.feasible:
            continue
        positions.append(position)
        candidates.append(candidate)
        if verbose and len(candidates) % 5 == 0:
            print(f"    {len(candidates)}/{n_particles} feasible "
                  f"after {draws} draws")

    return Population(
        positions=np.array(positions, dtype=float) if positions
        else np.zeros((0, space.size)),
        candidates=candidates,
        draws=draws,
    )
