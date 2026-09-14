"""Configuration loading for the framework.

Settings are resolved in increasing order of priority:

1. built-in defaults (nothing machine-specific);
2. ``config.toml`` at the repository root -- shared, committed;
3. ``config.local.toml`` next to it -- per-machine, git-ignored;
4. ``ANALOG_SIZING_*`` environment variables -- per-shell/CI overrides.

Anything still unset that depends on the machine (where the container mounts the
host filesystem, where the PDKs are) is *discovered at runtime* from the
container rather than guessed. See :mod:`analog_sizing.container`.
"""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

from .paths import CONFIG_FILE, LOCAL_CONFIG_FILE, REPO_ROOT

#: Environment overrides: variable -> (section, key).
ENV_OVERRIDES: dict[str, tuple[str, str]] = {
    "ANALOG_SIZING_CONTAINER": ("docker", "container"),
    "ANALOG_SIZING_IMAGE": ("docker", "image"),
    "ANALOG_SIZING_HOST_MOUNT": ("docker", "host_mount"),
    "ANALOG_SIZING_CONTAINER_MOUNT": ("docker", "container_mount"),
    "ANALOG_SIZING_PDK_ROOT": ("pdk", "root"),
    "ANALOG_SIZING_PDK": ("pdk", "name"),
    "ANALOG_SIZING_INPUT_DIR": ("workflow", "input_dir"),
    "ANALOG_SIZING_TESTBENCH_DIR": ("workflow", "testbench_dir"),
    "ANALOG_SIZING_OUTPUT_DIR": ("workflow", "output_dir"),
}


def _deep_merge(base: dict[str, Any], overlay: dict[str, Any]) -> dict[str, Any]:
    out = dict(base)
    for key, value in overlay.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = _deep_merge(out[key], value)
        else:
            out[key] = value
    return out


def _is_inside(path: Path, base: Path) -> bool:
    """``path.is_relative_to(base)``, case-insensitive on Windows."""
    try:
        path.relative_to(base)
        return True
    except ValueError:
        pass
    if os.name != "nt":
        return False
    try:
        Path(str(path).lower()).relative_to(Path(str(base).lower()))
        return True
    except ValueError:
        return False


def _env_overrides() -> dict[str, dict[str, str]]:
    data: dict[str, dict[str, str]] = {}
    for variable, (section, key) in ENV_OVERRIDES.items():
        value = os.environ.get(variable)
        if value is not None and value.strip():
            data.setdefault(section, {})[key] = value.strip()
    return data


@dataclass(frozen=True)
class DockerConfig:
    """How to reach the IIC-OSIC-TOOLS container.

    ``host_mount``/``container_mount`` describe the bind mount the repository is
    shared through. Both default to empty, meaning "ask the container": the
    actual mounts are read with ``docker inspect`` and the one containing this
    repository wins. Set them only if that discovery cannot work.
    """

    container: str = "iic-osic-tools_xserver"
    image: str = "hpretl/iic-osic-tools:latest"
    host_mount: str = ""
    container_mount: str = ""
    autostart: bool = True
    #: Where a newly created container mounts the host directory.
    default_container_mount: str = "/foss/designs"


@dataclass(frozen=True)
class PdkConfig:
    """Which PDK to use, inside the container.

    ``root`` defaults to empty, meaning "read ``$PDK_ROOT`` from the container",
    so an image that installs the PDKs elsewhere still works.
    """

    root: str = ""
    name: str = "sky130A"
    fallback_root: str = "/foss/pdks"
    #: Model library, relative to the PDK directory. The "combined" one is the
    #: one that parses in ngspice 47; libs.tech/ngspice/ does not.
    model_library: str = "combined/sky130.lib.spice"


@dataclass(frozen=True)
class ToolsConfig:
    path: str = "/foss/tools/bin:/foss/tools/sak"
    ngspice: str = "ngspice"
    xschem: str = "xschem"


@dataclass(frozen=True)
class SimConfig:
    """Fallback output directory for raw-netlist runs that name no design."""

    workdir: str = "results"


class ReadOnlyPathError(RuntimeError):
    """Raised when something tries to write into a read-only directory."""


@dataclass(frozen=True)
class WorkflowConfig:
    """Where hand-drawn schematics come in and sized ones go out."""

    input_dir: str = "topologies"
    testbench_dir: str = "testbenches"
    output_dir: str = "results"
    sized_suffix: str = "_sized"
    #: Directories the framework must never write into. Relative to the repo
    #: root. Enforced by :meth:`Config.check_writable`.
    read_only_dirs: tuple[str, ...] = ("lookup_tables",)
    # extra directories added to XSCHEM_USER_LIBRARY_PATH, so symbols and
    # sub-schematics of a design still resolve once a copy is netlisted from
    # the output directory. Relative to the repository root.
    library_paths: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class Config:
    docker: DockerConfig = field(default_factory=DockerConfig)
    pdk: PdkConfig = field(default_factory=PdkConfig)
    tools: ToolsConfig = field(default_factory=ToolsConfig)
    sim: SimConfig = field(default_factory=SimConfig)
    workflow: WorkflowConfig = field(default_factory=WorkflowConfig)
    repo_root: Path = REPO_ROOT

    # -- repo-relative directories -------------------------------------
    def resolve(self, path: str | Path) -> Path:
        """Absolute host path for something given relative to the repo root."""
        p = Path(path).expanduser()
        return p.resolve() if p.is_absolute() else (self.repo_root / p).resolve()

    @property
    def read_only_dirs(self) -> list[Path]:
        """Absolute paths the framework refuses to write into."""
        return [self.resolve(d) for d in self.workflow.read_only_dirs]

    def check_writable(self, path: str | Path) -> Path:
        """Return *path* resolved, or raise if it is inside a read-only directory.

        ``lookup_tables/`` holds curated sweep data that the framework only ever
        reads; every write the framework performs goes through here so that
        cannot be broken by accident or by a mis-set output directory.
        """
        target = self.resolve(path)
        for protected in self.read_only_dirs:
            if target == protected or _is_inside(target, protected):
                raise ReadOnlyPathError(
                    f"refusing to write inside the read-only directory "
                    f"{protected}:\n  {target}\n"
                    "Write generated files under the output or simulation "
                    "directory instead (see [workflow] read_only_dirs in "
                    "config.toml)."
                )
        return target

    @property
    def sim_workdir(self) -> Path:
        return self.check_writable(self.sim.workdir)

    @property
    def input_dir(self) -> Path:
        return self.resolve(self.workflow.input_dir)

    @property
    def testbench_dir(self) -> Path:
        return self.resolve(self.workflow.testbench_dir)

    @property
    def output_dir(self) -> Path:
        return self.check_writable(self.workflow.output_dir)

    def with_pdk_root(self, root: str) -> "Config":
        """Copy with the PDK root filled in (used after container discovery)."""
        return replace(self, pdk=replace(self.pdk, root=root))

    @classmethod
    def load(cls, path: Path | None = None, repo_root: Path | None = None) -> "Config":
        data: dict[str, Any] = {}
        primary = path or CONFIG_FILE
        if primary.is_file():
            data = tomllib.loads(primary.read_text(encoding="utf-8"))
        if path is None and LOCAL_CONFIG_FILE.is_file():
            data = _deep_merge(
                data, tomllib.loads(LOCAL_CONFIG_FILE.read_text(encoding="utf-8"))
            )
        data = _deep_merge(data, _env_overrides())
        return cls(
            docker=DockerConfig(**data.get("docker", {})),
            pdk=PdkConfig(**data.get("pdk", {})),
            tools=ToolsConfig(**data.get("tools", {})),
            sim=SimConfig(**data.get("sim", {})),
            workflow=WorkflowConfig(**data.get("workflow", {})),
            repo_root=repo_root or REPO_ROOT,
        )


_cached: Config | None = None


def get_config(reload: bool = False) -> Config:
    """Return the (cached) framework configuration."""
    global _cached
    if _cached is None or reload:
        _cached = Config.load()
    return _cached
