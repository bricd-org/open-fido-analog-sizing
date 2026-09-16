"""The search space: which variables exist, and what a particle is.

The old flow hard-coded the layout -- six gm/ID values at indices 0..5, seven
channel lengths at 6..12, the tail current at 13. That works exactly once. Here
the layout comes from whatever ``VARIABLES`` the generated sizing script
declares, so a different circuit, or a refined script that adds a variable,
needs no change anywhere else.

A **particle** is a plain float vector, one slot per variable. A continuous slot
holds the value; a discrete slot holds an *index* into that variable's list of
allowed values, which is what lets one velocity update serve both kinds.

Bounds have three sources, narrowest last:

1. the script's own declared range -- the physical limit, never exceeded;
2. ``feasible_region()``, what the specifications imply arithmetically;
3. ``pso.bounds`` in ``src/config.yaml``, the operator's window.

:class:`DesignSpace` is immutable; :meth:`narrowed` returns a new one, which is
how the strategy shrinks the search around an incumbent without ever losing the
original limits.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import Iterable, Mapping, Sequence

import numpy as np

from sizing_script import SizingScript, Variable

__all__ = ["DesignSpace"]


@dataclass(frozen=True)
class DesignSpace:
    """The variables a search moves in, and the packing of a particle."""

    variables: tuple[Variable, ...]
    #: the widest each variable may ever be -- the script's own declaration
    limits: tuple[Variable, ...]

    # ------------------------------------------------------------------
    @classmethod
    def build(
        cls,
        script: SizingScript,
        *,
        specs: Mapping[str, object] | None = None,
        conditions: Mapping[str, object] | None = None,
        overrides: Mapping[str, Sequence[float]] | None = None,
    ) -> "DesignSpace":
        narrowing: dict[str, tuple[float, float]] = {}
        narrowing.update(script.feasible_region(specs or {}, conditions or {}))
        for name, pair in (overrides or {}).items():
            try:
                low, high = float(pair[0]), float(pair[1])
            except (TypeError, ValueError, IndexError):
                continue
            if math.isfinite(low) and math.isfinite(high) and high > low:
                narrowing[str(name)] = (low, high)

        variables = tuple(
            v.narrowed(*narrowing[v.name]) if v.name in narrowing else v
            for v in script.variables
        )
        return cls(variables=variables, limits=tuple(script.variables))

    # ------------------------------------------------------------------
    @property
    def names(self) -> list[str]:
        return [v.name for v in self.variables]

    @property
    def size(self) -> int:
        return len(self.variables)

    @property
    def continuous_indices(self) -> list[int]:
        return [i for i, v in enumerate(self.variables) if not v.discrete]

    @property
    def discrete_indices(self) -> list[int]:
        return [i for i, v in enumerate(self.variables) if v.discrete]

    def limit_of(self, name: str) -> Variable | None:
        return next((v for v in self.limits if v.name == name), None)

    def unmatched(self, overrides: Mapping[str, Sequence[float]] | None) -> list[str]:
        """Override names that no declared variable answers to.

        ``pso.bounds`` is keyed by the *script's* variable names, and the script
        is rewritten whenever the circuit changes. Pointing ``design:`` at
        another topology therefore leaves the old circuit's bounds behind, where
        they would otherwise be ignored in silence.
        """
        known = set(self.names)
        return sorted(str(k) for k in (overrides or {}) if str(k) not in known)

    def __getitem__(self, name: str) -> Variable:
        found = next((v for v in self.variables if v.name == name), None)
        if found is None:
            raise KeyError(f"{name!r} is not a design variable; have {self.names}")
        return found

    # ------------------------------------------------------------------
    # particles
    # ------------------------------------------------------------------
    def bounds(self, index: int) -> tuple[float, float]:
        """The slot's numeric range -- values, or indices for a discrete one."""
        variable = self.variables[index]
        if variable.discrete:
            return 0.0, float(len(variable.values) - 1)
        return variable.low, variable.high

    def sample(self, rng: np.random.Generator) -> np.ndarray:
        """One uniformly random particle."""
        out = np.empty(self.size, dtype=float)
        for i, variable in enumerate(self.variables):
            if variable.discrete:
                out[i] = float(rng.integers(0, len(variable.values)))
            else:
                out[i] = float(rng.uniform(variable.low, variable.high))
        return out

    def clip(self, particle: np.ndarray) -> np.ndarray:
        """Bring a particle back inside the space, rounding discrete slots."""
        out = np.array(particle, dtype=float, copy=True)
        for i, variable in enumerate(self.variables):
            low, high = self.bounds(i)
            out[i] = float(np.clip(out[i], low, high))
            if variable.discrete:
                out[i] = float(int(round(out[i])))
        return out

    def to_params(self, particle: Iterable[float]) -> dict[str, float]:
        """A particle as the ``{variable: value}`` dict ``size()`` takes."""
        values = np.asarray(list(particle), dtype=float)
        params: dict[str, float] = {}
        for i, variable in enumerate(self.variables):
            if variable.discrete:
                index = int(np.clip(round(values[i]), 0, len(variable.values) - 1))
                params[variable.name] = float(variable.values[index])
            else:
                params[variable.name] = float(
                    np.clip(values[i], variable.low, variable.high)
                )
        return params

    def spread(self, particles: np.ndarray) -> float:
        """Swarm diversity: mean per-slot spread, as a fraction of each range.

        0 means every particle sits on the same point, 1 means they are spread
        right across the space. This is what tells the strategy whether the
        swarm has collapsed and needs pushing back out.
        """
        if len(particles) < 2:
            return 0.0
        total = 0.0
        for i in range(self.size):
            low, high = self.bounds(i)
            width = high - low
            if width <= 0:
                continue
            total += float(np.std(particles[:, i])) / width
        # std of a uniform spread over [0,1] is ~0.29, so scale to roughly 0..1
        return min(1.0, total / max(self.size, 1) / 0.29)

    # ------------------------------------------------------------------
    def narrowed(self, windows: Mapping[str, Sequence[float]]) -> "DesignSpace":
        """A copy with some variables narrowed, never past :attr:`limits`."""
        by_name = {v.name: v for v in self.variables}
        for name, pair in windows.items():
            variable = by_name.get(str(name))
            limit = self.limit_of(str(name))
            if variable is None or limit is None:
                continue
            try:
                low, high = float(pair[0]), float(pair[1])
            except (TypeError, ValueError, IndexError):
                continue
            if not (math.isfinite(low) and math.isfinite(high) and high > low):
                continue
            # widening is allowed, but only back towards the script's own range
            by_name[name] = limit.narrowed(low, high)
        return replace(self, variables=tuple(by_name[v.name] for v in self.variables))

    def describe(self) -> str:
        lines = []
        for variable, limit in zip(self.variables, self.limits):
            text = f"  {variable.describe()}"
            if not variable.discrete and (
                variable.low > limit.low or variable.high < limit.high
            ):
                text += f"   [narrowed from {limit.low:g} .. {limit.high:g}]"
            elif variable.discrete and len(variable.values) < len(limit.values):
                text += f"   [narrowed from {len(limit.values)} values]"
            lines.append(text)
        return "\n".join(lines)
