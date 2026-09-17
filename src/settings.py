"""Run settings: ``src/config.yaml`` plus the circuit it names.

One object every stage takes, so no stage has to know how the other found its
design, its lookup tables or its agent.

The division of knowledge is the point:

* ``src/config.yaml`` -- which circuit, and how hard to search. Run knobs.
* ``topologies/<design>/config.yaml`` -- what the circuit *is*: ports,
  conditions, specs, and the map from a design variable to the instances it
  drives. Circuit knowledge.
* the generated sizing script -- which design variables exist at all, and what
  they mean. Method knowledge.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping

from analog_sizing.config import Config, get_config
from analog_sizing.workflow import Design

__all__ = ["RunSettings", "SizingMap", "SettingsError", "DEFAULT_CONFIG"]

DEFAULT_CONFIG = "src/config.yaml"

#: ``MP9.W*0.5`` -> instance, parameter, scale
_TARGET_RE = re.compile(
    r"^\s*(?P<inst>[A-Za-z_]\w*)\s*\.\s*(?P<param>\w+)\s*(?:\*\s*(?P<scale>[-+0-9.eE]+))?\s*$"
)


class SettingsError(RuntimeError):
    """Raised when the run configuration cannot be used as written."""


@dataclass(frozen=True)
class SizingMap:
    """The circuit's ``sizing.apply`` block, resolved.

    ``targets`` is ``variable -> [(instance, param, scale), ...]``. A variable
    that drives several instances is how a matched pair stays matched; the
    scale is how a device that carries half the current stays half as wide.
    """

    targets: Mapping[str, tuple[tuple[str, str, float], ...]]
    min_width_um: float = 0.0
    max_width_um: float = 0.0

    @classmethod
    def load(cls, topology_sizing: Mapping[str, Any]) -> "SizingMap":
        apply = dict(topology_sizing.get("apply") or {})
        targets: dict[str, tuple[tuple[str, str, float], ...]] = {}
        for variable, entries in apply.items():
            if isinstance(entries, str):
                entries = [entries]
            resolved = []
            for entry in entries:
                match = _TARGET_RE.match(str(entry))
                if not match:
                    raise SettingsError(
                        f"sizing.apply[{variable}]: {entry!r} is not "
                        f"'INSTANCE.PARAM' or 'INSTANCE.PARAM*factor'"
                    )
                resolved.append((
                    match.group("inst"),
                    match.group("param"),
                    float(match.group("scale") or 1.0),
                ))
            targets[str(variable)] = tuple(resolved)
        return cls(
            targets=targets,
            min_width_um=float(topology_sizing.get("min_width_um") or 0.0),
            max_width_um=float(topology_sizing.get("max_width_um") or 0.0),
        )

    @property
    def variables(self) -> list[str]:
        return list(self.targets)

    def to_instances(
        self, values: Mapping[str, float]
    ) -> dict[str, dict[str, float]]:
        """``{W_1: 12.0, ...}`` -> ``{MP1: {W: 12.0}, MP2: {W: 12.0}, ...}``."""
        sizes: dict[str, dict[str, float]] = {}
        unknown = [k for k in values if k not in self.targets]
        if unknown:
            raise SettingsError(
                f"the sizing script returned {sorted(unknown)}, which "
                f"sizing.apply does not map. It knows: {sorted(self.targets)}"
            )
        for variable, value in values.items():
            for instance, param, scale in self.targets[variable]:
                sizes.setdefault(instance, {})[param] = float(value) * scale
        return sizes

    # -- area ---------------------------------------------------------
    def area_terms(self) -> list[tuple[str, str, float]]:
        """``(W variable, L variable, device count)`` for each matched group.

        The count is the sum of the scale factors on the width targets, which
        is exactly the number of minimum-sized equivalents the group costs.
        """
        terms = []
        for variable, targets in self.targets.items():
            if not variable.startswith("W_"):
                continue
            length = "L_" + variable[2:]
            if length not in self.targets:
                continue
            terms.append((variable, length, sum(scale for _, _, scale in targets)))
        return terms

    def area_um2(self, values: Mapping[str, float]) -> float:
        """Active area of a sized design, in square microns."""
        return sum(
            count * float(values[w]) * float(values[l])
            for w, l, count in self.area_terms()
            if w in values and l in values
        )

    def widths(self, values: Mapping[str, float]) -> dict[str, float]:
        """Every drawn width the values imply, per instance."""
        out: dict[str, float] = {}
        for variable, value in values.items():
            for instance, param, scale in self.targets.get(variable, ()):
                if param.upper() == "W":
                    out[instance] = float(value) * scale
        return out

    def width_violations(self, values: Mapping[str, float]) -> list[str]:
        """Instances whose drawn width falls outside what the PDK will bin."""
        out = []
        for instance, width in self.widths(values).items():
            if self.min_width_um and width < self.min_width_um:
                out.append(f"{instance}={width:.3g} < {self.min_width_um}")
            elif self.max_width_um and width > self.max_width_um:
                out.append(f"{instance}={width:.4g} > {self.max_width_um}")
        return out


@dataclass
class RunSettings:
    """Everything a stage needs, loaded once."""

    path: Path
    data: Mapping[str, Any]
    framework: Config
    design_name: str
    sizing: SizingMap
    _design: Design | None = field(default=None, repr=False)

    # ------------------------------------------------------------------
    @classmethod
    def load(cls, path: str | Path | None = None) -> "RunSettings":
        import yaml

        framework = get_config()
        target = Path(path) if path else Path(DEFAULT_CONFIG)
        if not target.is_absolute():
            target = framework.repo_root / target
        if not target.is_file():
            raise SettingsError(f"no run configuration at {target}")
        try:
            data = yaml.safe_load(target.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as exc:
            # The usual cause is a Windows path pasted into agent.command: a
            # backslash inside a double-quoted YAML scalar is an escape, so
            # "C:\Users\..." fails on \U. Single quotes or forward slashes both
            # work, and the traceback alone does not say that.
            raise SettingsError(
                f"{target} is not valid YAML.\n\n{exc}\n\n"
                f"If the offending line holds a Windows path, that is why: a "
                f"backslash\ninside \"double quotes\" is an escape character. "
                f"Use forward slashes\n  command: [\"C:/path/to/claude.exe\", "
                f"\"-p\"]\nor single quotes\n  command: ['C:\\path\\to\\claude.exe', "
                f"'-p']"
            ) from exc

        name = data.get("design")
        if not name:
            raise SettingsError(f"{target} names no 'design:' to size")

        design = Design(str(name), config=framework)
        sizing = SizingMap.load(design.topology.sizing)
        if not sizing.targets:
            raise SettingsError(
                f"topologies/{design.name}/config.yaml has no 'sizing.apply' "
                f"block, so nothing says which instances a design variable "
                f"drives. topologies/README.md has the shape, and every "
                f"shipped circuit's config.yaml is an example of it."
            )
        return cls(
            path=target, data=data, framework=framework,
            design_name=design.name, sizing=sizing, _design=design,
        )

    # ------------------------------------------------------------------
    @property
    def design(self) -> Design:
        if self._design is None:
            self._design = Design(self.design_name, config=self.framework)
        return self._design

    def fresh_design(self) -> Design:
        """A design with no sizes applied yet -- one per evaluation thread."""
        return Design(self.design_name, config=self.framework)

    def section(self, name: str) -> dict[str, Any]:
        value = self.data.get(name) or {}
        if not isinstance(value, Mapping):
            raise SettingsError(f"{self.path}: '{name}:' must be a mapping")
        return dict(value)

    def resolve(self, path: str | Path) -> Path:
        return self.framework.resolve(path)

    # -- the places a run writes to ------------------------------------
    @property
    def rundir(self) -> Path:
        return self.framework.check_writable(
            self.framework.output_dir / self.design_name
        )

    @property
    def agent_dir(self) -> Path:
        return self.rundir / "agent"

    @property
    def flow_dir(self) -> Path:
        """Where stage state and reports live."""
        return self.rundir / "flow"

    @property
    def script_path(self) -> Path:
        """Where the generated sizing script lives.

        Derived from the design name unless ``gmid.script`` overrides it, so
        pointing ``design:`` at another circuit is genuinely a one-line change
        and never silently reuses the previous circuit's script.
        """
        return self.resolve(
            self.section("gmid").get("script")
            or f"src/gmid_scripts/{self.design_name}_sizing.py"
        )

    @property
    def reasoning_dir(self) -> Path:
        """Where the design journal lives -- the argument, not the numbers."""
        return self.rundir / "reasoning"

    # -- lookup tables -------------------------------------------------
    def lookup_tables(self) -> dict[str, Path]:
        tables = self.section("lookup_tables")
        if not tables:
            raise SettingsError(f"{self.path} lists no 'lookup_tables:'")
        out: dict[str, Path] = {}
        for key, value in tables.items():
            resolved = self.resolve(str(value))
            if not resolved.is_file():
                raise SettingsError(
                    f"lookup table {key} is not at {resolved}.\n"
                    f"lookup_tables/ is read-only input -- check the path in "
                    f"{self.path}."
                )
            out[str(key)] = resolved
        return out

    # -- the agent -----------------------------------------------------
    def journal(self, *, enabled: bool = True):
        """The design journal for this run."""
        from reasoning import Journal

        return Journal(self, enabled=enabled)

    def agent(self, stage_dir: str = ""):
        from agent import AgentBridge

        cfg = self.section("agent")
        workdir = self.agent_dir / stage_dir if stage_dir else self.agent_dir
        return AgentBridge(
            workdir=workdir,
            backend=str(cfg.get("backend", "auto")),
            command=list(cfg.get("command") or ["claude", "-p", "--output-format", "text"]),
            wait_seconds=float(cfg.get("wait_seconds") or 0.0),
            timeout=float(cfg.get("timeout_seconds") or 3600.0),
            heartbeat_seconds=float(cfg.get("heartbeat_seconds") or 30.0),
        )

    # -- specs ---------------------------------------------------------
    def specs(self) -> dict[str, dict[str, float]]:
        return {k: dict(v) for k, v in self.design.topology.specs.items()}

    def predicted_specs(self) -> list[str]:
        """Specs the sizing script is expected to predict."""
        skip = set(self.section("gmid").get("skip_specs") or [])
        return [k for k in self.specs() if k not in skip]
