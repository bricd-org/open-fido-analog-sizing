"""Mixed discrete/continuous particle swarm.

Ported from the reference project's ``pso.py`` and generalised: the layout of a
particle comes from :class:`~optimizer.space.DesignSpace` rather than from
hard-coded slot indices, and the coefficients are held in one place so the
strategy can move them between iterations.

Two kinds of variable, two kinds of update:

* **continuous** slots (a gm/ID, a bias current) get the classical velocity
  update -- inertia, a pull towards the particle's own best, a pull towards the
  swarm's best -- then a clip back into bounds.
* **discrete** slots (a channel length, which the lookup tables only carry at
  sixteen values) have no meaningful velocity: the distance between L = 0.19 and
  L = 0.20 is not the distance between L = 2 and L = 3. They are drawn instead
  from a **distribution learned from the better half of the swarm**, blended
  with its own history so it moves rather than jumps. That is what makes this a
  mixed-variable PSO rather than a continuous one with rounding.

The swarm proposes; it does not judge. Every particle it produces is handed to
:class:`~optimizer.evaluator.Evaluator`, which is the only thing that decides
whether a design point is worth anything, and it ranks by
:attr:`~optimizer.evaluator.Candidate.score` -- feasible candidates by their
objective, infeasible ones behind them but ordered by how far outside the
specifications they fell. That ordering is what lets a swarm which starts with
nothing feasible still move somewhere useful, where the reference flow could
not begin at all until rejection sampling had found a full feasible population.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import numpy as np

from .evaluator import Candidate, Evaluator
from .space import DesignSpace

__all__ = ["Swarm", "SwarmState", "Coefficients"]


@dataclass
class Coefficients:
    """The three PSO weights, and what they trade off.

    High ``inertia`` and ``cognitive`` keep particles moving and exploring; high
    ``social`` pulls the swarm onto the incumbent and exploits it. The strategy
    moves these; nothing else does.
    """

    inertia: float = 0.7
    cognitive: float = 1.7
    social: float = 1.7

    def clamped(self) -> "Coefficients":
        return Coefficients(
            inertia=float(np.clip(self.inertia, 0.1, 1.2)),
            cognitive=float(np.clip(self.cognitive, 0.0, 3.0)),
            social=float(np.clip(self.social, 0.0, 3.0)),
        )

    def describe(self) -> str:
        return (f"w={self.inertia:.2f} c1={self.cognitive:.2f} "
                f"c2={self.social:.2f}")


@dataclass
class SwarmState:
    """What the swarm knows right now -- also what the strategy is shown."""

    iteration: int = 0
    best_fitness: float = float("inf")
    #: whether the incumbent actually meets every predicted specification
    best_feasible: bool = False
    #: its total normalised violation when it does not
    best_violation: float = float("inf")
    best_params: dict[str, float] = field(default_factory=dict)
    best_specs: dict[str, float] = field(default_factory=dict)
    feasible_count: int = 0
    mean_fitness: float = float("inf")
    diversity: float = 0.0
    #: iterations since the global best last improved
    stagnation: int = 0
    history: list[float] = field(default_factory=list)


class Swarm:
    """One swarm, over one design space."""

    #: how much of the discrete distribution is carried over each iteration
    MEMORY = 0.7

    def __init__(
        self,
        space: DesignSpace,
        evaluator: Evaluator,
        *,
        n_particles: int = 20,
        coefficients: Coefficients | None = None,
        max_velocity_updates: int = 5,
        rng: np.random.Generator | None = None,
    ) -> None:
        self.space = space
        self.evaluator = evaluator
        self.n = int(n_particles)
        self.coefficients = coefficients or Coefficients()
        self.max_velocity_updates = int(max_velocity_updates)
        self.rng = rng if rng is not None else np.random.default_rng()

        self.positions = np.zeros((self.n, space.size))
        self.velocities = np.zeros((self.n, space.size))
        #: what the swarm ranks by -- see Candidate.score
        self.scores = np.full(self.n, np.inf)
        self.candidates: list[Candidate | None] = [None] * self.n

        self.pbest = np.zeros((self.n, space.size))
        self.pbest_scores = np.full(self.n, np.inf)

        self.gbest: np.ndarray | None = None
        self.gbest_score = np.inf
        self.gbest_candidate: Candidate | None = None

        # one probability row per discrete variable, over its allowed values
        self._discrete_probs: dict[int, np.ndarray] = {
            i: np.ones(len(space.variables[i].values)) / len(space.variables[i].values)
            for i in space.discrete_indices
        }
        self.state = SwarmState()

    # ------------------------------------------------------------------
    @property
    def gbest_fitness(self) -> float:
        """The incumbent's objective, which is not the same as its score."""
        return (self.gbest_candidate.fitness if self.gbest_candidate is not None
                else float("inf"))

    @property
    def gbest_feasible(self) -> bool:
        return bool(self.gbest_candidate is not None and self.gbest_candidate.feasible)

    # ------------------------------------------------------------------
    # seeding
    # ------------------------------------------------------------------
    def seed(
        self,
        positions: np.ndarray,
        candidates: list[Candidate],
        *,
        on_best: Callable[[Candidate], None] | None = None,
    ) -> None:
        """Start from an already-evaluated population."""
        self.positions = np.array(positions, dtype=float, copy=True)
        self.scores = np.array([c.score for c in candidates], dtype=float)
        self.candidates = list(candidates)
        self.pbest = self.positions.copy()
        self.pbest_scores = self.scores.copy()

        for variable_index in self.space.continuous_indices:
            low, high = self.space.bounds(variable_index)
            width = high - low
            self.velocities[:, variable_index] = self.rng.uniform(
                -0.1 * width, 0.1 * width, self.n
            )
        best = int(np.argmin(self.scores))
        if np.isfinite(self.scores[best]):
            self._adopt(self.positions[best], candidates[best], on_best)
        self._refresh_state()

    def _adopt(self, position, candidate, on_best=None) -> None:
        self.gbest = np.array(position, dtype=float, copy=True)
        self.gbest_score = float(candidate.score)
        self.gbest_candidate = candidate
        if on_best is not None:
            on_best(candidate)

    # ------------------------------------------------------------------
    # updates
    # ------------------------------------------------------------------
    def _learn_discrete(self) -> None:
        """Re-weight each discrete variable from the better half of the swarm."""
        finite = np.isfinite(self.pbest_scores)
        if finite.sum() < 2:
            return
        order = np.argsort(np.where(finite, self.pbest_scores, np.inf))
        superior = order[: max(2, int(finite.sum()) // 2)]

        for index, probs in self._discrete_probs.items():
            counts = np.zeros(len(probs))
            for particle in superior:
                slot = int(np.clip(round(self.pbest[particle, index]),
                                   0, len(probs) - 1))
                counts[slot] += 1.0
            current = counts / max(len(superior), 1)
            blended = self.MEMORY * probs + (1.0 - self.MEMORY) * current
            total = blended.sum()
            self._discrete_probs[index] = (
                blended / total if total > 0 else np.ones_like(probs) / len(probs)
            )

    def _move_continuous(self, particle: int, position: np.ndarray) -> np.ndarray:
        out = np.array(position, dtype=float, copy=True)
        c = self.coefficients
        for index in self.space.continuous_indices:
            r1, r2 = self.rng.random(), self.rng.random()
            cognitive = c.cognitive * r1 * (self.pbest[particle, index] - out[index])
            social = 0.0
            if self.gbest is not None:
                social = c.social * r2 * (self.gbest[index] - out[index])
            self.velocities[particle, index] = (
                c.inertia * self.velocities[particle, index] + cognitive + social
            )
            out[index] += self.velocities[particle, index]
        return out

    def _draw_discrete(self, position: np.ndarray) -> np.ndarray:
        out = np.array(position, dtype=float, copy=True)
        for index, probs in self._discrete_probs.items():
            out[index] = float(self.rng.choice(len(probs), p=probs))
        return out

    def offspring(self, particle: int) -> np.ndarray:
        """One proposed move for a particle, both kinds of variable together."""
        moved = self._move_continuous(particle, self.positions[particle])
        moved = self._draw_discrete(moved)
        return self.space.clip(moved)

    # ------------------------------------------------------------------
    def step(self, *, on_best: Callable[[Candidate], None] | None = None) -> None:
        """One generation: move every particle, judge it, update the bests."""
        self._learn_discrete()
        improved = False

        for particle in range(self.n):
            proposal = self.offspring(particle)
            candidate = self.evaluator.evaluate(self.space.to_params(proposal))

            # A point the script could not size at all carries no information --
            # not even a violation to walk down -- so it is worth a few more
            # draws before the particle is scattered. A point that merely misses
            # a specification is kept: that miss is the gradient.
            attempts = 0
            while not candidate.sizes and attempts < self.max_velocity_updates:
                proposal = self.offspring(particle)
                candidate = self.evaluator.evaluate(self.space.to_params(proposal))
                attempts += 1
            if not candidate.sizes:
                proposal = self.space.sample(self.rng)
                candidate = self.evaluator.evaluate(self.space.to_params(proposal))

            self.positions[particle] = proposal
            self.scores[particle] = candidate.score
            self.candidates[particle] = candidate

            if candidate.score < self.pbest_scores[particle]:
                self.pbest_scores[particle] = candidate.score
                self.pbest[particle] = proposal.copy()
            if candidate.score < self.gbest_score:
                self._adopt(proposal, candidate, on_best)
                improved = True

        self.state.iteration += 1
        self.state.stagnation = 0 if improved else self.state.stagnation + 1
        self._refresh_state()

    # ------------------------------------------------------------------
    def perturb(self, fraction: float, *, keep_best: bool = True) -> int:
        """Scatter a fraction of the swarm to fresh random points.

        The escape hatch the strategy reaches for when the swarm has collapsed
        onto one point and stopped improving. The incumbent is never thrown
        away, so an escape attempt can cost progress but not the result.
        """
        span = self.n - 1 if keep_best else self.n
        count = int(np.clip(round(fraction * self.n), 0, span))
        if count <= 0:
            return 0
        order = np.argsort(np.where(np.isfinite(self.scores), self.scores, np.inf))
        for particle in order[::-1][:count]:      # the worst ones go first
            self.positions[particle] = self.space.sample(self.rng)
            self.scores[particle] = np.inf
            self.candidates[particle] = None
            self.velocities[particle] *= 0.0
        self._refresh_state()
        return count

    def resize_space(self, space: DesignSpace) -> None:
        """Adopt a narrowed (or re-widened) space, pulling particles into it."""
        self.space = space
        for particle in range(self.n):
            self.positions[particle] = space.clip(self.positions[particle])
            self.pbest[particle] = space.clip(self.pbest[particle])
        if self.gbest is not None:
            self.gbest = space.clip(self.gbest)
        for index in space.discrete_indices:
            allowed = len(space.variables[index].values)
            probs = self._discrete_probs.get(index)
            if probs is None or len(probs) != allowed:
                self._discrete_probs[index] = np.ones(allowed) / allowed

    # ------------------------------------------------------------------
    def _refresh_state(self) -> None:
        objectives = np.array(
            [c.fitness for c in self.candidates if c is not None and c.feasible],
            dtype=float,
        )
        best = self.gbest_candidate
        self.state.best_fitness = self.gbest_fitness
        self.state.best_feasible = self.gbest_feasible
        self.state.best_violation = best.violation if best is not None else float("inf")
        self.state.feasible_count = int(objectives.size)
        self.state.mean_fitness = (float(objectives.mean()) if objectives.size
                                   else float("inf"))
        self.state.diversity = self.space.spread(self.positions)
        if best is not None:
            self.state.best_params = dict(best.params)
            self.state.best_specs = dict(best.specs)
        self.state.history.append(self.gbest_fitness)
