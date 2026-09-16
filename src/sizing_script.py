"""Load and call a generated gm/ID sizing script.

The scripts in ``src/gmid_scripts/`` are written by Claude Code, not by hand, so
the framework treats them as an interface rather than as code it owns: it loads
the module, checks that it declares what the contract requires, and wraps every
call so that a script which misbehaves costs one candidate instead of the run.

The contract is in ``src/gmid_scripts/INSTRUCTIONS.md``:

``VARIABLES``
    the design variables, in the order the optimiser packs them.
``size(params) -> dict``
    sizes and predicted specs for one design point, never raising.
``feasible_region(specs, conditions) -> dict``
    optional: bounds that follow arithmetically from the specifications.
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping, Sequence

__all__ = ["SizingScript", "ScriptError", "Variable", "Sized"]


class ScriptError(RuntimeError):
    """The generated script does not honour its contract."""


@dataclass(frozen=True)
class Variable:
    """One design variable the script declares."""

    name: str
    kind: str = "continuous"
    low: float = 0.0
    high: float = 1.0
    values: tuple[float, ...] = ()
    units: str = ""
    about: str = ""

    @property
    def discrete(self) -> bool:
        return self.kind == "discrete"

    @classmethod
    def parse(cls, raw: Mapping[str, Any], index: int) -> "Variable":
        name = str(raw.get("name") or "").strip()
        if not name:
            raise ScriptError(f"VARIABLES[{index}] has no 'name'")
        kind = str(raw.get("kind") or "continuous")
        if kind not in ("continuous", "discrete"):
            raise ScriptError(f"{name}: kind must be continuous or discrete, not {kind!r}")
        if kind == "discrete":
            values = tuple(float(v) for v in (raw.get("values") or ()))
            if not values:
                raise ScriptError(f"{name} is discrete but declares no 'values'")
            return cls(name, kind, min(values), max(values), values,
                       str(raw.get("units", "")), str(raw.get("about", "")))
        if "low" not in raw or "high" not in raw:
            raise ScriptError(f"{name} is continuous but has no 'low'/'high'")
        low, high = float(raw["low"]), float(raw["high"])
        if not high > low:
            raise ScriptError(f"{name}: high ({high}) must exceed low ({low})")
        return cls(name, kind, low, high, (),
                   str(raw.get("units", "")), str(raw.get("about", "")))

    def narrowed(self, low: float, high: float) -> "Variable":
        """A copy clipped to ``[low, high]``, never wider than this one."""
        if self.discrete:
            kept = tuple(v for v in self.values if low <= v <= high) or self.values
            return Variable(self.name, self.kind, min(kept), max(kept), kept,
                            self.units, self.about)
        lo = max(self.low, min(low, high))
        hi = min(self.high, max(low, high))
        if not hi > lo:  # a degenerate window is worse than no window
            return self
        return Variable(self.name, self.kind, lo, hi, (), self.units, self.about)

    def describe(self) -> str:
        if self.discrete:
            span = f"{len(self.values)} values {self.values[0]:g}..{self.values[-1]:g}"
        else:
            span = f"{self.low:g} .. {self.high:g}"
        unit = f" {self.units}" if self.units else ""
        about = f"  ({self.about})" if self.about else ""
        return f"{self.name:<10} {self.kind:<10} {span}{unit}{about}"


@dataclass
class Sized:
    """What :meth:`SizingScript.size` returned for one design point."""

    feasible: bool
    reason: str = ""
    sizes: dict[str, float] = field(default_factory=dict)
    specs: dict[str, float] = field(default_factory=dict)
    extras: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def rejected(cls, reason: str) -> "Sized":
        return cls(False, reason)


def _finite(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


@dataclass
class SizingScript:
    """A loaded sizing script, with its contract checked."""

    path: Path
    module: Any
    variables: tuple[Variable, ...]

    # ------------------------------------------------------------------
    @classmethod
    def load(cls, path: str | Path, *, name: str = "gmid_sizing") -> "SizingScript":
        target = Path(path)
        if not target.is_file():
            raise ScriptError(
                f"no sizing script at {target}.\n"
                f"Run the sizing stage first -- it is what writes this file."
            )
        spec = importlib.util.spec_from_file_location(name, target)
        if spec is None or spec.loader is None:
            raise ScriptError(f"{target} is not importable as a Python module")
        module = importlib.util.module_from_spec(spec)
        # a generated script may import helpers next to itself
        sys.path.insert(0, str(target.parent))
        try:
            spec.loader.exec_module(module)
        except Exception as exc:  # noqa: BLE001 - report, do not crash the stage
            raise ScriptError(f"{target.name} failed to import: {exc!r}") from exc
        finally:
            if sys.path and sys.path[0] == str(target.parent):
                sys.path.pop(0)

        raw = getattr(module, "VARIABLES", None)
        if not isinstance(raw, Sequence) or not raw:
            raise ScriptError(f"{target.name} declares no VARIABLES list")
        variables = tuple(Variable.parse(v, i) for i, v in enumerate(raw))
        if not callable(getattr(module, "size", None)):
            raise ScriptError(f"{target.name} defines no size(params) function")
        seen: set[str] = set()
        for variable in variables:
            if variable.name in seen:
                raise ScriptError(f"{target.name}: VARIABLES repeats {variable.name!r}")
            seen.add(variable.name)
        return cls(path=target, module=module, variables=variables)

    # ------------------------------------------------------------------
    @property
    def names(self) -> list[str]:
        return [v.name for v in self.variables]

    def feasible_region(
        self, specs: Mapping[str, Any], conditions: Mapping[str, Any]
    ) -> dict[str, tuple[float, float]]:
        """Bounds that follow from the specifications, if the script offers any."""
        hook = getattr(self.module, "feasible_region", None)
        if not callable(hook):
            return {}
        try:
            raw = hook(dict(specs), dict(conditions)) or {}
        except Exception:  # noqa: BLE001 - optional hook, never fatal
            return {}
        out: dict[str, tuple[float, float]] = {}
        for key, value in dict(raw).items():
            try:
                low, high = (float(value[0]), float(value[1]))
            except (TypeError, ValueError, IndexError):
                continue
            if math.isfinite(low) and math.isfinite(high) and high > low:
                out[str(key)] = (low, high)
        return out

    def size(self, params: Mapping[str, float]) -> Sized:
        """Call ``size()`` and normalise whatever comes back.

        The contract says the script never raises, but a generated script is
        exactly the kind of code that eventually does. One bad candidate must
        not end a search, so a raised exception becomes an infeasible point.

        Stdout is swallowed for the same reason. PyGMID prints a line every
        time an interpolation falls off the end of a table -- which is a normal
        outcome of probing the edge of the feasible region, and at tens of
        thousands of candidates would bury everything else.
        """
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                raw = self.module.size(dict(params))
        except Exception as exc:  # noqa: BLE001 - a bad point, not a bad run
            return Sized.rejected(f"size() raised {type(exc).__name__}: {exc}")
        if not isinstance(raw, Mapping):
            return Sized.rejected(f"size() returned {type(raw).__name__}, not a dict")

        if not bool(raw.get("feasible", False)):
            return Sized.rejected(str(raw.get("reason") or "rejected by the script"))

        sizes: dict[str, float] = {}
        for key, value in dict(raw.get("sizes") or {}).items():
            number = _finite(value)
            if number is None:
                return Sized.rejected(f"size {key} came back as {value!r}")
            sizes[str(key)] = number
        if not sizes:
            return Sized.rejected("feasible, but no sizes were returned")

        specs: dict[str, float] = {}
        for key, value in dict(raw.get("specs") or {}).items():
            number = _finite(value)
            if number is not None:
                specs[str(key)] = number

        extras = dict(raw.get("extras") or {})
        return Sized(True, "", sizes, specs, extras)

    def describe(self) -> str:
        lines = [f"{self.path.name}", "  variables:"]
        lines += [f"    {v.describe()}" for v in self.variables]
        doc = (self.module.__doc__ or "").strip()
        if doc:
            lines += ["  docstring:"]
            lines += [f"    {line}" for line in doc.splitlines()[:12]]
        return "\n".join(lines)
