"""Drive Xschem inside the container: headless netlisting and GUI launch."""

from __future__ import annotations

from pathlib import Path
from typing import Mapping, Sequence

from .config import Config, get_config
from .container import Container

__all__ = ["Xschem", "XschemError"]


class XschemError(RuntimeError):
    """Raised when Xschem fails or produces no netlist."""


class Xschem:
    """Xschem driver.

    >>> xs = Xschem()
    >>> xs.open("topologies/example_ota_5t.sch")          # GUI on the host display
    >>> nl = xs.netlist("topologies/example_ota_5t.sch")  # headless -> .spice on host
    """

    def __init__(
        self,
        container: Container | None = None,
        config: Config | None = None,
        library_dirs: Sequence[str | Path] = (),
    ) -> None:
        self.cfg = config or get_config()
        self.container = container or Container(self.cfg)
        #: Searched for symbols on every netlist: a project's topology/ and
        #: testbenches/ folders, and the project folder itself.
        self.library_dirs = tuple(library_dirs)

    # ------------------------------------------------------------------
    @property
    def rcfile(self) -> str:
        """Container path of the PDK's ``xschemrc``."""
        return f"{self.container.pdk_path}/libs.tech/xschem/xschemrc"

    def library_env(self, *extra: str | Path) -> dict[str, str]:
        """``XSCHEM_USER_LIBRARY_PATH`` covering the project's directories.

        The PDK's xschemrc appends this variable to the symbol search path, so
        a schematic copied into the results directory still finds the symbols
        and sub-schematics that live next to the original.
        """
        dirs: list[str] = []
        for item in (*extra, *self.library_dirs, *self.cfg.workflow.library_paths):
            if not item:
                continue
            path = Path(item)
            if not path.is_absolute():
                path = self.cfg.repo_root / path
            if not path.is_dir():
                continue
            entry = self.container.to_container(path)
            if entry not in dirs:
                dirs.append(entry)
        return {"XSCHEM_USER_LIBRARY_PATH": ":".join(dirs)} if dirs else {}

    def netlist(
        self,
        schematic: str | Path,
        *,
        outdir: str | Path | None = None,
        flat: bool = False,
        rcfile: str | None = None,
        args: Sequence[str] = (),
        env: Mapping[str, str] | None = None,
    ) -> Path:
        """Netlist ``schematic`` headlessly and return the host path of the
        generated ``.spice`` file.

        ``outdir`` defaults to the schematic's own directory.
        """
        sch = self._resolve(schematic)
        if not sch.is_file():
            raise XschemError(f"schematic not found: {sch}")
        out = self.cfg.check_writable(outdir if outdir else sch.parent)
        out.mkdir(parents=True, exist_ok=True)

        c = self.container
        argv = [
            self.cfg.tools.xschem,
            "-n",  # netlist
            "-s",  # spice format
            "-q",  # quit when done
            "-x",  # no GUI
            "--rcfile", rcfile or self.rcfile,
            "-o", c.to_container(out),
        ]
        if flat:
            argv.append("--flat_netlist")
        argv += [*args, c.to_container(sch)]

        produced = out / f"{sch.stem}.spice"
        # Remove any previous netlist first, so "the file is there afterwards"
        # is an unambiguous success signal. Comparing timestamps instead is
        # unreliable in a tight sizing loop, where two runs can land inside one
        # filesystem timestamp tick.
        produced.unlink(missing_ok=True)

        run_env = {**self.library_env(sch.parent), **(env or {})}
        res = c.run(argv, workdir=out, env=run_env, check=False)
        if not produced.is_file():
            raise XschemError(
                f"xschem produced no netlist for {sch.name}\n"
                f"--- stdout ---\n{res.stdout}\n--- stderr ---\n{res.stderr}"
            )
        return produced

    def open(
        self,
        schematic: str | Path | None = None,
        *,
        display: str | None = None,
        wait: bool = False,
        args: Sequence[str] = (),
    ) -> None:
        """Open the Xschem GUI on the given schematic.

        The container already carries whatever ``DISPLAY`` the host set up when
        it was created (WSLg on Windows, the host X socket on Linux), so
        ``display`` only needs passing to override that.

        With ``wait=False`` (default) the call returns immediately and Xschem
        keeps running in the background.
        """
        c = self.container
        argv: list[str] = [self.cfg.tools.xschem, "--rcfile", self.rcfile, *args]
        workdir: Path | str = self.cfg.repo_root
        extra_libs: list[Path] = []
        if schematic is not None:
            sch = self._resolve(schematic)
            if not sch.is_file():
                raise XschemError(f"schematic not found: {sch}")
            argv.append(c.to_container(sch))
            workdir = sch.parent
            extra_libs.append(sch.parent)
        gui_env = dict(self.library_env(*extra_libs))
        if display:
            gui_env["DISPLAY"] = display
        c.run(
            argv,
            workdir=workdir,
            env=gui_env,
            check=wait,
            detach=not wait,
            capture=wait,
        )

    def version(self) -> str:
        res = self.container.run([self.cfg.tools.xschem, "-v"], check=False)
        return (res.stdout or res.stderr).strip().splitlines()[0] if (
            res.stdout or res.stderr
        ) else "unknown"

    # ------------------------------------------------------------------
    def _resolve(self, path: str | Path) -> Path:
        return self.cfg.resolve(path)
