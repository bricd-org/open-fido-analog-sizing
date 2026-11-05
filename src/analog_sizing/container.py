"""Thin, dependable wrapper around the IIC-OSIC-TOOLS docker container.

All tool invocations (ngspice, xschem, ...) go through :class:`Container`, which
takes care of

* starting (or creating) the container on demand,
* **discovering** how the host filesystem is shared with it and translating host
  paths to container paths accordingly,
* setting PATH/PDK_ROOT so the FOSS tools are found, without the noisy login
  shell banner.

Nothing about the layout of a particular machine is assumed. The bind mount and
the PDK location are read back from the running container, so the same
repository works wherever it is checked out and however the container was
started.
"""

from __future__ import annotations

import json
import os
import platform
import re
import shlex
import subprocess
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Iterable, Mapping, Sequence

from .config import Config, get_config


class ContainerError(RuntimeError):
    """Raised when the container is unusable or a docker command fails."""


@dataclass
class ExecResult:
    """Result of a command executed inside the container."""

    argv: list[str]
    returncode: int
    stdout: str
    stderr: str

    @property
    def ok(self) -> bool:
        return self.returncode == 0

    def check(self) -> "ExecResult":
        if not self.ok:
            raise ContainerError(
                f"command failed (exit {self.returncode}): {shlex.join(self.argv)}\n"
                f"--- stdout ---\n{self.stdout}\n--- stderr ---\n{self.stderr}"
            )
        return self


@dataclass(frozen=True)
class Mount:
    """One bind mount shared between the host and the container."""

    host: Path
    container: str
    #: The source exactly as docker reported it, for diagnostics.
    source: str = ""

    def contains(self, path: Path) -> bool:
        return _is_relative_to(path, self.host)

    def describe(self) -> str:
        shown = self.source or str(self.host)
        if self.source and str(self.host) != self.source:
            shown = f"{self.host}  [{self.source}]"
        return f"{shown}  ->  {self.container}"


# Docker Desktop sometimes reports host sources in its own WSL namespace,
# e.g. /run/desktop/mnt/host/c/Users/... for C:\Users\...
_DESKTOP_HOST_RE = re.compile(r"^/run/desktop/mnt/host/([a-zA-Z])/(.*)$")
_WSL_MNT_RE = re.compile(r"^/mnt/([a-zA-Z])/(.*)$")


def _normalize_host_path(source: str) -> Path:
    """Turn a docker-reported mount source into a path this OS understands."""
    for pattern in (_DESKTOP_HOST_RE, _WSL_MNT_RE):
        match = pattern.match(source)
        if match and os.name == "nt":
            drive, rest = match.groups()
            return Path(f"{drive.upper()}:/{rest}")
    return Path(source)


def _is_relative_to(path: Path, base: Path) -> bool:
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


def _relative_parts(path: Path, base: Path) -> tuple[str, ...]:
    """Parts of *path* below *base*, tolerating Windows case differences."""
    try:
        return path.relative_to(base).parts
    except ValueError:
        if os.name != "nt":
            raise
        return Path(str(path).lower()).relative_to(Path(str(base).lower())).parts


class Container:
    """Handle to the docker container that hosts the EDA tools."""

    def __init__(self, config: Config | None = None) -> None:
        self.cfg = config or get_config()
        self.name = self.cfg.docker.container
        self._mount: Mount | None = None
        self._pdk_root: str | None = None

    # ------------------------------------------------------------------
    # docker plumbing
    # ------------------------------------------------------------------
    @staticmethod
    def _docker(args: Sequence[str], capture: bool = True) -> ExecResult:
        argv = ["docker", *[str(a) for a in args]]
        try:
            proc = subprocess.run(
                argv,
                capture_output=capture,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
        except FileNotFoundError as exc:  # pragma: no cover - depends on host
            raise ContainerError(
                "`docker` was not found on PATH. Is Docker installed and running?"
            ) from exc
        return ExecResult(argv, proc.returncode, proc.stdout or "", proc.stderr or "")

    def state(self) -> str:
        """One of ``running``, ``exited``/``created``/``paused``, or ``absent``."""
        res = self._docker(["inspect", "--format", "{{.State.Status}}", self.name])
        if not res.ok:
            return "absent"
        return res.stdout.strip() or "absent"

    def is_running(self) -> bool:
        return self.state() == "running"

    def inspect(self) -> dict:
        res = self._docker(["inspect", self.name]).check()
        return json.loads(res.stdout)[0]

    # ------------------------------------------------------------------
    # lifecycle
    # ------------------------------------------------------------------
    def start(self) -> None:
        """Start the container, creating it first if it does not exist."""
        state = self.state()
        if state == "running":
            return
        if state == "absent":
            self.create()
            return
        self._docker(["start", self.name]).check()

    def stop(self) -> None:
        if self.state() in ("running", "paused"):
            self._docker(["stop", self.name]).check()

    def remove(self, force: bool = False) -> None:
        if self.state() != "absent":
            args = ["rm", self.name]
            if force:
                args.insert(1, "-f")
            self._docker(args).check()

    def _gui_args(self) -> list[str]:
        """Host-specific plumbing that lets container GUIs reach a display.

        Best effort: if the host has no display server wired up the container
        still runs, and only the (optional) Xschem GUI is unavailable.
        """
        system = platform.system()
        if system == "Windows":
            # Docker Desktop on WSL2 exposes the WSLg display.
            return [
                "-v", "/usr/lib/wsl:/usr/lib/wsl",
                "-v", "/run/desktop/mnt/host/wslg:/mnt/wslg",
                "-v", "/run/desktop/mnt/host/wslg/.X11-unix:/tmp/.X11-unix",
                "--device", "/dev/dxg",
                "-e", "DISPLAY=:0",
                "-e", "WAYLAND_DISPLAY=wayland-0",
                "-e", "XDG_RUNTIME_DIR=/mnt/wslg/runtime-dir",
                "-e", "PULSE_SERVER=/mnt/wslg/PulseServer",
            ]
        if system == "Linux" and Path("/tmp/.X11-unix").exists():
            return [
                "-v", "/tmp/.X11-unix:/tmp/.X11-unix",
                "-e", f"DISPLAY={os.environ.get('DISPLAY', ':0')}",
            ]
        if system == "Darwin":
            # XQuartz over TCP; harmless if it is not running.
            return ["-e", "DISPLAY=host.docker.internal:0"]
        return []

    def create(self) -> None:
        """Create the container, sharing the host directory this repo lives in.

        The mount source is ``docker.host_mount`` if configured, otherwise the
        repository root, so a fresh machine needs no configuration at all.
        """
        configured = self.cfg.docker.host_mount.strip()
        host_dir = (
            Path(configured).expanduser().resolve() if configured else self.cfg.repo_root
        )
        if not host_dir.is_dir():
            raise ContainerError(f"cannot mount {host_dir}: not a directory")
        dest = (
            self.cfg.docker.container_mount.strip()
            or self.cfg.docker.default_container_mount
        )
        base = [
            "run", "-d",
            "--init",
            "--name", self.name,
            "-u", "1000:1000",
            "-v", f"{host_dir}:{dest}",
        ]
        # Skip the image's own UI. By default it starts a terminal on the
        # host's display (VNC if DISPLAY is unset) and lives only as long as
        # that does: with no X server listening, as on a Mac without XQuartz,
        # the container exits seconds after every start. Nothing here needs
        # it -- `asz open` runs Xschem with `docker exec` and DISPLAY -- so
        # the container just idles; --init lets `docker stop` end it at once.
        command = ["--skip", "sleep", "infinity"]
        res = self._docker([*base, *self._gui_args(), self.cfg.docker.image, *command])
        if not res.ok:
            # Retry without the display plumbing: on a host without it, those
            # mounts/devices are what fails, and headless is all we need.
            self._docker(["rm", "-f", self.name])
            res = self._docker([*base, self.cfg.docker.image, *command])
        res.check()
        self._mount = Mount(host=host_dir, container=dest)

    def ensure_running(self) -> None:
        """Make sure the container is up, honouring ``docker.autostart``."""
        if self.is_running():
            return
        if not self.cfg.docker.autostart:
            raise ContainerError(
                f"container '{self.name}' is not running and autostart is disabled "
                f"(state: {self.state()})"
            )
        self.start()
        if not self.is_running():
            raise ContainerError(f"failed to start container '{self.name}'")

    # ------------------------------------------------------------------
    # mount discovery
    # ------------------------------------------------------------------
    def mounts(self) -> list[Mount]:
        """Every bind mount of the container, with host paths normalized."""
        if self.state() == "absent":
            return []
        out: list[Mount] = []
        for mount in self.inspect().get("Mounts", []):
            source = mount.get("Source")
            dest = mount.get("Destination")
            if not source or not dest:
                continue
            out.append(
                Mount(host=_normalize_host_path(source), container=dest, source=source)
            )
        return out

    @property
    def mount(self) -> Mount:
        """The bind mount this repository is shared through.

        Discovered from the container unless pinned in the configuration. The
        mount that *contains the repository* wins, so it does not matter what
        the destination is called or where the checkout lives.
        """
        if self._mount is not None:
            return self._mount

        cfg_host = self.cfg.docker.host_mount.strip()
        cfg_dest = self.cfg.docker.container_mount.strip()
        if cfg_host and cfg_dest:
            self._mount = Mount(Path(cfg_host).expanduser().resolve(), cfg_dest)
            return self._mount

        candidates = self.mounts()
        if not candidates:
            self.ensure_running()
            candidates = self.mounts()

        if cfg_host:
            host = Path(cfg_host).expanduser().resolve()
            for candidate in candidates:
                if candidate.host == host:
                    self._mount = candidate
                    return self._mount
            self._mount = Mount(host, self.cfg.docker.default_container_mount)
            return self._mount

        if cfg_dest:
            for candidate in candidates:
                if candidate.container == cfg_dest:
                    self._mount = candidate
                    return self._mount

        # The mount containing this repository; deepest match wins so a nested
        # mount is preferred over a broader one.
        containing = [c for c in candidates if c.contains(self.cfg.repo_root)]
        if containing:
            self._mount = max(containing, key=lambda c: len(c.host.parts))
            return self._mount

        listing = "\n".join(f"    {c.describe()}" for c in candidates) or "    (none)"
        raise ContainerError(
            f"container '{self.name}' does not share this repository.\n"
            f"  repository: {self.cfg.repo_root}\n"
            f"  its bind mounts:\n{listing}\n"
            "Start the container with a mount covering the repository, or set "
            "docker.host_mount / docker.container_mount in config.local.toml."
        )

    @property
    def host_mount(self) -> Path:
        return self.mount.host

    @property
    def container_mount(self) -> str:
        return self.mount.container

    # ------------------------------------------------------------------
    # path translation
    # ------------------------------------------------------------------
    def to_container(self, host_path: str | Path) -> str:
        """Translate a host path into its path inside the container."""
        p = Path(host_path).expanduser()
        if not p.is_absolute():
            p = self.cfg.repo_root / p
        p = p.resolve()
        mount = self.mount
        if not mount.contains(p):
            raise ContainerError(
                f"path is outside the shared directory:\n  path : {p}\n"
                f"  mount: {mount.host}  ->  {mount.container}\n"
                "Move the file under the mounted directory, or start the "
                "container with a mount that covers it."
            )
        base = PurePosixPath(mount.container)
        return str(base.joinpath(*_relative_parts(p, mount.host)))

    def to_host(self, container_path: str) -> Path:
        """Translate a container path back to a host path."""
        mount = self.mount
        base = PurePosixPath(mount.container)
        p = PurePosixPath(container_path)
        try:
            rel = p.relative_to(base)
        except ValueError as exc:
            raise ContainerError(
                f"container path '{container_path}' is not under '{base}'."
            ) from exc
        return mount.host.joinpath(*rel.parts)

    # ------------------------------------------------------------------
    # container environment
    # ------------------------------------------------------------------
    def env_var(self, name: str) -> str | None:
        """Read an environment variable from inside the container."""
        res = self.run_script(f"printf %s \"${name}\"", check=False, _bare=True)
        value = res.stdout.strip()
        return value or None

    @property
    def pdk_root(self) -> str:
        """PDK root inside the container.

        Configured value wins; otherwise the container's own ``$PDK_ROOT``;
        otherwise the documented default for the IIC-OSIC-TOOLS image.
        """
        if self._pdk_root is None:
            configured = self.cfg.pdk.root.strip()
            self._pdk_root = (
                configured or self.env_var("PDK_ROOT") or self.cfg.pdk.fallback_root
            )
        return self._pdk_root

    @property
    def pdk_path(self) -> str:
        """Container path of the selected PDK, e.g. ``/foss/pdks/sky130A``."""
        return f"{self.pdk_root.rstrip('/')}/{self.cfg.pdk.name}"

    # ------------------------------------------------------------------
    # execution
    # ------------------------------------------------------------------
    def _env_prelude(self, env: Mapping[str, str] | None, bare: bool = False) -> str:
        lines = [f"export PATH={shlex.quote(self.cfg.tools.path)}:$PATH"]
        if not bare:
            # Only override PDK_ROOT when it was configured explicitly; the
            # image already sets a correct value for itself.
            lines.append(f"export PDK_ROOT={shlex.quote(self.pdk_root)}")
            lines.append(f"export PDK={shlex.quote(self.cfg.pdk.name)}")
        for key, value in (env or {}).items():
            lines.append(f"export {key}={shlex.quote(str(value))}")
        return "\n".join(lines)

    def run_script(
        self,
        script: str,
        *,
        workdir: str | Path | None = None,
        env: Mapping[str, str] | None = None,
        check: bool = True,
        capture: bool = True,
        detach: bool = False,
        _bare: bool = False,
    ) -> ExecResult:
        """Run a shell snippet inside the container.

        ``workdir`` may be a host path (translated automatically) or an absolute
        container path.  With ``detach=True`` the command keeps running in the
        background (used for GUI tools such as Xschem).
        """
        self.ensure_running()
        args: list[str] = ["exec"]
        if detach:
            args.append("-d")
        if workdir is not None:
            args += ["-w", self._as_container_dir(workdir)]
        args += [
            self.name,
            "bash",
            "-c",
            f"{self._env_prelude(env, bare=_bare)}\n{script}",
        ]
        res = self._docker(args, capture=capture)
        return res.check() if check else res

    def run(
        self,
        argv: Sequence[str],
        *,
        workdir: str | Path | None = None,
        env: Mapping[str, str] | None = None,
        check: bool = True,
        capture: bool = True,
        detach: bool = False,
    ) -> ExecResult:
        """Run a command (given as an argv list) inside the container."""
        return self.run_script(
            shlex.join([str(a) for a in argv]),
            workdir=workdir,
            env=env,
            check=check,
            capture=capture,
            detach=detach,
        )

    def shell(self, extra: Iterable[str] = ()) -> int:
        """Drop the user into an interactive login shell in the container."""
        self.ensure_running()
        argv = [
            "docker", "exec", "-it",
            "-w", self.to_container(self.cfg.repo_root),
            self.name, "bash", "-l", *extra,
        ]
        return subprocess.call(argv)

    def _as_container_dir(self, path: str | Path) -> str:
        s = str(path)
        # On a POSIX host, host paths start with "/" too: one under the shared
        # directory is a host path to translate, any other is a container path.
        if (s.startswith("/") and not Path(s).drive
                and not self.mount.contains(Path(s).resolve())):
            return s
        return self.to_container(path)

    def which(self, tool: str) -> str | None:
        res = self.run_script(f"command -v {shlex.quote(tool)}", check=False)
        return res.stdout.strip() or None
