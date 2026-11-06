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

    def render(self, schematic: str | Path, out: str | Path, *, png: bool = True,
               scale: float = 2.0) -> list[Path]:
        """An image of a schematic or symbol, headless: Xschem prints it as SVG in
        its light colour scheme, zoomed to fit; ``png`` also rasterises that
        (cairosvg, inside the container). ``out`` is the SVG's host path.
        Returns the files written."""
        sch = self._resolve(schematic)
        if not sch.is_file():
            raise XschemError(f"schematic not found: {sch}")
        svg = Path(self.cfg.check_writable(Path(out)))
        svg.parent.mkdir(parents=True, exist_ok=True)
        svg.unlink(missing_ok=True)
        c = self.container
        # a canvas the drawing's own shape, so a wide schematic is not shrunk to fit 10:7
        xs, ys = [], []
        for line in sch.read_text(encoding="utf-8", errors="replace").splitlines():
            tok = line.split()
            if line.startswith("C {") and len(tok) > 3:
                pos = line.split("}", 1)[1].split()
                xs.append(float(pos[0])); ys.append(float(pos[1]))
            elif line.startswith(("N ", "L ", "B ")) and len(tok) > 5:
                xs += [float(tok[-5 if line.startswith("N") else 2]), float(tok[3 if line.startswith("N") else 4])]
                ys += [float(tok[2 if line.startswith("N") else 3]), float(tok[4 if line.startswith("N") else 5])]
        aspect = ((max(xs) - min(xs) + 300) / (max(ys) - min(ys) + 300)) if xs else 10 / 7
        aspect = min(max(aspect, 0.8), 3.0)
        w, h = 1400, int(1400 / aspect)
        cmd = (f"set dark_colorscheme 0; xschem build_colors; xschem zoom_full; xschem zoom_out; "
               f"xschem print svg {c.to_container(svg)} {w} {h}")
        argv = [self.cfg.tools.xschem, "-q", "-x", "--rcfile", self.rcfile, "--command", cmd,
                c.to_container(sch)]
        res = c.run(argv, workdir=svg.parent, env=self.library_env(sch.parent), check=False)
        if not svg.is_file():
            raise XschemError(f"xschem printed no image of {sch.name}\n{res.stderr}")
        written = [svg]
        if png:
            target = svg.with_suffix(".png")
            script = ("import sys, cairosvg; cairosvg.svg2png(url=sys.argv[1], write_to=sys.argv[2], "
                      f"scale={scale}, background_color='white')")
            c.run(["python3", "-c", script, c.to_container(svg), c.to_container(target)],
                  workdir=svg.parent, check=False)
            if target.is_file():
                written.append(target)
        return written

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
