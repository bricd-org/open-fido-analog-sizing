"""Command line front-end: ``asz <command>`` (or ``python -m analog_sizing``).

Commands
--------
  status    show container / tool / PDK state
  doctor    run end-to-end checks (docker, mount, ngspice, xschem, PDK)
  up/down   start / stop the container
  shell     interactive shell inside the container, at the repo root
  exec      run an arbitrary command inside the container
  ngspice   simulate a netlist and summarise the raw output
  netlist   netlist a schematic with Xschem (headless)
  xschem    open the Xschem GUI
  raw       inspect a .raw file

Projects -- one folder per circuit under projects/, holding project.yaml, the
topology and its testbenches; everything after the drawing is headless:

  projects  list the projects
  devices   show a project's interface, devices, bias sources and specs
  size      apply sizes and write the sized schematic
  run       netlist + simulate a project's testbenches
  plot      simulate and write annotated measurement plots
  open      open a project's sized schematic in the GUI at the end
  forward   build the calibrated forward (analytical) model of a project
  inverse   size a project for its specs on that model, confirmed in SPICE
  campaign  size for many spec sets on that model, each checked in SPICE
  readme    write a project's README: drawings, baseline, testbenches, surrogate
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .config import ReadOnlyPathError, get_config
from .container import Container, ContainerError
from .ngspice import Ngspice, NgspiceError
from .rawfile import read_raw
from .schematic import SchematicError
from .units import format_value, unit_for
from .connector import ConnectorError
from .workflow import PROJECT_FILE, Design, DesignError, list_projects
from .xschem import Xschem, XschemError


def _container() -> Container:
    return Container(get_config())


# ----------------------------------------------------------------------
# commands
# ----------------------------------------------------------------------
def cmd_status(args: argparse.Namespace) -> int:
    cfg = get_config()
    c = _container()
    state = c.state()
    print(f"container      : {c.name} [{state}]")
    print(f"image          : {cfg.docker.image}")
    try:
        print(f"host mount     : {c.host_mount}")
        print(f"  -> container : {c.container_mount}")
        print(f"repo (host)    : {cfg.repo_root}")
        print(f"repo (in cont.): {c.to_container(cfg.repo_root)}")
    except ContainerError as exc:
        print(f"mount          : unavailable ({exc})")
    if state == "running":
        print(f"pdk            : {cfg.pdk.name} at {c.pdk_root}")
    else:
        print(f"pdk            : {cfg.pdk.name}")
    print(f"sim workdir    : {cfg.sim_workdir}")
    if state == "running":
        for tool in (cfg.tools.ngspice, cfg.tools.xschem):
            print(f"{tool:<15}: {c.which(tool) or 'NOT FOUND'}")
    else:
        print("(start the container with `asz up` for tool details)")
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    cfg = get_config()
    failures = 0

    def check(label: str, fn):
        nonlocal failures
        try:
            detail = fn()
        except Exception as exc:  # noqa: BLE001 - diagnostics
            failures += 1
            print(f"[FAIL] {label}: {exc}")
        else:
            print(f"[ ok ] {label}: {detail}")

    c = _container()
    check("docker", lambda: Container._docker(["version", "--format", "{{.Server.Version}}"]).check().stdout.strip())
    check("container running", lambda: (c.ensure_running(), c.state())[1])
    check("bind mount", lambda: f"{c.host_mount}  ->  {c.container_mount}")
    check("pdk root", lambda: c.pdk_root)
    check("repo visible in container",
          lambda: c.run_script(f"test -f {c.to_container(cfg.repo_root)}/README.md && echo yes").stdout.strip())
    check("ngspice", lambda: Ngspice(c).version().splitlines()[1].strip())
    check("xschem", lambda: Xschem(c).version())
    check("pdk models",
          lambda: c.run_script(
              f"test -f {c.pdk_path}/libs.tech/combined/sky130.lib.spice "
              f"&& echo {c.pdk_path}/libs.tech/combined/sky130.lib.spice").stdout.strip()
          or "missing sky130.lib.spice")
    check("xschemrc", lambda: c.run_script(f"test -f {Xschem(c).rcfile} && echo {Xschem(c).rcfile}").stdout.strip())

    print()
    print("all checks passed" if failures == 0 else f"{failures} check(s) failed")
    return 1 if failures else 0


def cmd_up(args: argparse.Namespace) -> int:
    c = _container()
    c.start()
    print(f"{c.name}: {c.state()}")
    return 0


def cmd_down(args: argparse.Namespace) -> int:
    c = _container()
    c.stop()
    print(f"{c.name}: {c.state()}")
    return 0


def cmd_shell(args: argparse.Namespace) -> int:
    return _container().shell()


def cmd_exec(args: argparse.Namespace) -> int:
    c = _container()
    command = list(args.command)
    if command and command[0] == "--":  # `asz exec -- ls topologies`
        command = command[1:]
    if not command:
        print("error: nothing to execute", file=sys.stderr)
        return 2
    res = c.run(command, workdir=args.workdir or get_config().repo_root, check=False)
    sys.stdout.write(res.stdout)
    sys.stderr.write(res.stderr)
    return res.returncode


def cmd_ngspice(args: argparse.Namespace) -> int:
    sim = Ngspice(_container())
    try:
        res = sim.run(args.netlist, rawfile=args.raw, check=not args.no_check)
    except NgspiceError as exc:
        print(exc, file=sys.stderr)
        return 1
    print(f"netlist : {res.netlist}")
    print(f"raw     : {res.rawfile}")
    print(f"log     : {res.logfile}")
    print(f"exit    : {res.returncode}")
    for p in res.plots:
        print(f"plot    : {p.plotname}  ({p.npoints} points, {len(p.variables)} vars)")
        for v, u in zip(p.variables, p.units):
            print(f"          {v:<24} [{u}]")
    if args.verbose:
        print("--- log ---")
        print(res.stdout)
    return 0 if res.ok else 1


def cmd_netlist(args: argparse.Namespace) -> int:
    xs = Xschem(_container())
    try:
        out = xs.netlist(args.schematic, outdir=args.outdir, flat=args.flat)
    except XschemError as exc:
        print(exc, file=sys.stderr)
        return 1
    print(out)
    return 0


def cmd_xschem(args: argparse.Namespace) -> int:
    Xschem(_container()).open(args.schematic)
    print("Xschem launched in the container (GUI via WSLg).")
    return 0


def _parse_assignments(assignments: list[str]) -> dict[str, dict[str, str]]:
    """Turn ``["M1.W=12", "M1.L=0.5"]`` into ``{"M1": {"W": "12", "L": "0.5"}}``."""
    sizes: dict[str, dict[str, str]] = {}
    for item in assignments:
        target, sep, value = item.partition("=")
        instance, dot, param = target.partition(".")
        if not (sep and dot and instance and param):
            raise DesignError(
                f"bad assignment {item!r}; expected INSTANCE.PARAM=VALUE, e.g. M1.W=12"
            )
        sizes.setdefault(instance, {})[param] = value
    return sizes


def cmd_projects(args: argparse.Namespace) -> int:
    cfg = get_config()
    projects = list_projects(cfg)
    if not projects:
        print(f"no projects in {cfg.projects_dir}")
        print(f"Each project is a folder holding {PROJECT_FILE}, topology/ and testbenches/.")
        return 0
    print(f"projects: {cfg.projects_dir}")
    print()
    for folder in projects:
        try:
            design = Design(folder)
        except (DesignError, ConnectorError) as exc:
            print(f"  {folder.name:<16} INCOMPLETE ({str(exc).splitlines()[0]})")
            continue
        forward = folder / "results" / "forward" / "surrogate.json"
        notes = [f"topology {design.cell}", f"{len(design.testbenches)} testbenches",
                 "forward model built" if forward.is_file() else "no forward model yet"]
        print(f"  {folder.name:<16} {', '.join(notes)}")
    return 0


def cmd_devices(args: argparse.Namespace) -> int:
    print(Design(args.design).describe())
    return 0


def _report(design: Design, runs) -> None:
    for name, run in runs.items():
        status = "ok" if run.ok else f"FAILED (exit {run.result.returncode})"
        print(f"  {name:<20} {status}")
        for key, value in run.measurements.items():
            unit = unit_for(key)
            print(f"    {key:<20} {value:>13.6g} {unit.symbol if unit else ''}")
    verdict = design.specs_met()
    if verdict:
        print("  specs:")
        for key, met in verdict.items():
            bound = " ".join(
                format_value(key, float(v)) + f" {k}"
                for k, v in design.topology.specs[key].items()
            )
            print(f"    {key:<20} {'PASS' if met else 'FAIL'}   "
                  f"(measured {format_value(key, design.measurements()[key])}, "
                  f"limit {bound})")


def cmd_size(args: argparse.Namespace) -> int:
    design = Design(args.design)
    sizes = _parse_assignments(args.set or [])
    if sizes:
        design.set_sizes(sizes)
    sized = design.save()
    print(design.describe())
    print()
    print(f"sized circuit : {sized}")
    print(f"run directory : {design.workdir}")
    print(f"open it with  : asz open {design.name}")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    design = Design(args.design)
    if args.set:
        design.set_sizes(_parse_assignments(args.set))
    testbenches = args.testbench or design.testbenches
    if not testbenches:
        print(f"error: {design.name}'s project.yaml selects no analyses",
              file=sys.stderr)
        return 1
    runs = {tb: design.run(tb, check=not args.no_check) for tb in testbenches}
    design.save()
    print(f"design : {design.name}")
    _report(design, runs)
    print(f"sized  : {design.sized_path}")
    print(f"run dir: {design.workdir}")
    if args.verbose:
        for run in runs.values():
            print(f"--- {run.testbench} log ---")
            print(run.result.stdout)
    return 0 if all(r.ok for r in runs.values()) else 1


def cmd_plot(args: argparse.Namespace) -> int:
    design = Design(args.design)
    testbenches = args.testbench or design.testbenches
    runs = {tb: design.run(tb, check=not args.no_check) for tb in testbenches}
    design.save()
    _report(design, runs)
    written = design.plot(dpi=args.dpi)
    if not written:
        print("no plots produced -- no analysis with a plotter reported data",
              file=sys.stderr)
        return 1
    print(f"plots  : {design.plot_dir}")
    for path in written:
        print(f"         {path.name}")
    return 0


def cmd_forward(args: argparse.Namespace) -> int:
    from .forward.flow import ForwardFlow

    flow = ForwardFlow(args.design)
    if args.report_only:
        print(f"report: {flow.report()}")
        return 0
    flow.run(passes=args.passes, initial=args.initial, per_pass=args.per_pass, jobs=args.jobs)
    return 0


def cmd_tables(args: argparse.Namespace) -> int:
    """Sweep one transistor type into a gm/ID lookup table."""
    from .forward import techsweep
    from .forward.lut import table_dir
    from .paths import REPO_ROOT

    # lookup_tables/ is read-only to the framework: the table lands in scratch/,
    # and copying it in is a deliberate step
    work = REPO_ROOT / "scratch" / "techsweep"
    if args.corner and args.temperatures is None:   # an existing table, at another process corner
        out = Path(args.out) if args.out else work / args.corner / f"{args.device}.mat"
        path = techsweep.sweep_like(args.device, out, corner=args.corner, work=work / args.corner,
                                    lengths=args.lengths or None, container=_container(), jobs=args.jobs)
        print(f"table at {args.corner}: {path}")
        print(f"to use it, copy it into {table_dir(corner=args.corner)}")
        return 0
    if args.temperatures is not None:          # the currents of an existing table, over temperature
        temps = args.temperatures or techsweep.TEMPS
        out = Path(args.out) if args.out else work / f"{args.device}_temp.npz"
        path = techsweep.sweep_temperatures(args.device, out, temps, work=work, container=_container(),
                                            jobs=args.jobs)
        print(f"currents over temperature: {path}")
        print(f"to use them, copy the file into {table_dir()}, beside {args.device}.mat")
        return 0
    if not args.lengths:
        raise SystemExit("tables: --lengths is required (except with --temperatures)")
    out = Path(args.out) if args.out else work / f"{args.device}.mat"
    path = techsweep.sweep(args.device, args.lengths, techsweep.grid(*args.vgs), techsweep.grid(*args.vds),
                           techsweep.grid(*args.vsb), out, work=work, container=_container(),
                           jobs=args.jobs)
    print(f"table: {path}")
    print(f"to use it, copy it into {table_dir()}")
    return 0


def cmd_inverse(args: argparse.Namespace) -> int:
    from .inverse import InverseFlow

    InverseFlow(args.design).run(screen_n=args.screen, generations=args.generations,
                                 candidates=args.candidates, rounds=args.rounds, jobs=args.jobs)
    return 0


def cmd_campaign(args: argparse.Namespace) -> int:
    from .inverse.campaign import Campaign

    c = Campaign(args.design)
    if args.report_only:
        print(f"report: {c.report()}")
        return 0
    c.run(only=args.only, jobs=args.jobs)
    return 0


def cmd_readme(args: argparse.Namespace) -> int:
    from .project_readme import write_readme

    print(f"readme: {write_readme(args.design, render=not args.no_render)}")
    return 0


def cmd_open(args: argparse.Namespace) -> int:
    design = Design(args.design)
    target = design.open(source=args.source)
    print(f"Xschem opened {target} (GUI via WSLg).")
    return 0


def cmd_raw(args: argparse.Namespace) -> int:
    plots = read_raw(Path(args.rawfile))
    for i, p in enumerate(plots):
        print(f"[{i}] {p.plotname}  flags={' '.join(p.flags)}  "
              f"points={p.npoints}  vars={len(p.variables)}")
        for v, u in zip(p.variables, p.units):
            print(f"      {v:<24} [{u}]")
    return 0


# ----------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="asz",
        description="Drive the IIC-OSIC-TOOLS container (ngspice, Xschem) from the host.",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="show container/tool/PDK state").set_defaults(func=cmd_status)
    sub.add_parser("doctor", help="run end-to-end environment checks").set_defaults(func=cmd_doctor)
    sub.add_parser("up", help="start the container").set_defaults(func=cmd_up)
    sub.add_parser("down", help="stop the container").set_defaults(func=cmd_down)
    sub.add_parser("shell", help="interactive shell inside the container").set_defaults(func=cmd_shell)

    e = sub.add_parser("exec", help="run a command inside the container")
    e.add_argument("-w", "--workdir")
    e.add_argument("command", nargs=argparse.REMAINDER)
    e.set_defaults(func=cmd_exec)

    n = sub.add_parser("ngspice", help="simulate a netlist")
    n.add_argument("netlist")
    n.add_argument("-r", "--raw", help="output raw file path")
    n.add_argument("-v", "--verbose", action="store_true", help="print the ngspice log")
    n.add_argument("--no-check", action="store_true", help="do not fail on ngspice errors")
    n.set_defaults(func=cmd_ngspice)

    nl = sub.add_parser("netlist", help="netlist a schematic with Xschem (headless)")
    nl.add_argument("schematic")
    nl.add_argument("-o", "--outdir")
    nl.add_argument("--flat", action="store_true")
    nl.set_defaults(func=cmd_netlist)

    x = sub.add_parser("xschem", help="open the Xschem GUI")
    x.add_argument("schematic", nargs="?")
    x.set_defaults(func=cmd_xschem)

    r = sub.add_parser("raw", help="summarise an ngspice raw file")
    r.add_argument("rawfile")
    r.set_defaults(func=cmd_raw)

    # -- projects (schematic in, sized schematic out) ----------------------
    sub.add_parser("projects", help="list the projects").set_defaults(func=cmd_projects)

    dv = sub.add_parser("devices", help="show a project: interface, devices, specs")
    dv.add_argument("design", metavar="project", help="project name, e.g. 5t-ota-zoom")
    dv.set_defaults(func=cmd_devices)

    sz = sub.add_parser(
        "size",
        help="apply sizes to a topology and write the sized circuit",
    )
    sz.add_argument("design", metavar="project")
    sz.add_argument(
        "-s", "--set", action="append", metavar="INST.PARAM=VALUE",
        help="e.g. -s M1.W=12 -s M1.L=0.5 (repeatable)",
    )
    sz.set_defaults(func=cmd_size)

    rn = sub.add_parser("run", help="connect a topology to its testbenches and simulate")
    rn.add_argument("design", metavar="project")
    rn.add_argument(
        "-s", "--set", action="append", metavar="INST.PARAM=VALUE",
        help="sizes to apply before running (repeatable)",
    )
    rn.add_argument(
        "-t", "--testbench", action="append",
        help="run only this testbench (default: those project.yaml selects)",
    )
    rn.add_argument("-v", "--verbose", action="store_true")
    rn.add_argument("--no-check", action="store_true")
    rn.set_defaults(func=cmd_run)

    pl = sub.add_parser(
        "plot", help="simulate a design and write annotated measurement plots")
    pl.add_argument("design", metavar="project")
    pl.add_argument(
        "-t", "--testbench", action="append",
        help="plot only this testbench (default: those project.yaml selects)")
    pl.add_argument("--dpi", type=int, default=200)
    pl.add_argument("--no-check", action="store_true")
    pl.set_defaults(func=cmd_plot)

    fw = sub.add_parser(
        "forward", help="build a project's forward model and calibrate it against SPICE")
    fw.add_argument("design", metavar="project")
    fw.add_argument("--passes", type=int, help="most calibration passes (default: project.yaml)")
    fw.add_argument("--initial", type=int, help="SPICE points in the first pass")
    fw.add_argument("--per-pass", type=int, help="fresh SPICE points in each later pass")
    fw.add_argument("--jobs", type=int, help="parallel ngspice runs (default: the container's CPUs)")
    fw.add_argument("--report-only", action="store_true",
                    help="rebuild report.md and its figures from the saved results; no SPICE")
    fw.set_defaults(func=cmd_forward)

    tb = sub.add_parser(
        "tables", help="sweep a PDK transistor in SPICE into a gm/ID lookup table (level 0)")
    tb.add_argument("device", help="e.g. nfet_g5v0d10v5")
    tb.add_argument("--lengths", type=float, nargs="+", metavar="um")
    tb.add_argument("--temperatures", type=float, nargs="*", metavar="C",
                    help="instead of a table: the currents of the existing one, on its grid, at these "
                         "temperatures (none given: -55 -20 27 60 95 130 165), into <device>_temp.npz")
    tb.add_argument("--vgs", type=float, nargs=3, default=(0, 1.8, 0.025), metavar=("START", "STOP", "STEP"),
                    help="|VGS| grid [V] (default 0 1.8 0.025)")
    tb.add_argument("--vds", type=float, nargs=3, default=(0, 1.8, 0.025), metavar=("START", "STOP", "STEP"),
                    help="|VDS| grid [V] (default 0 1.8 0.025)")
    tb.add_argument("--vsb", type=float, nargs=3, default=(0, 0.4, 0.2), metavar=("START", "STOP", "STEP"),
                    help="|VSB| grid [V] (default 0 0.4 0.2)")
    tb.add_argument("--out", help="the .mat to write (default: scratch/techsweep/<device>.mat; copy it "
                                  "into lookup_tables/sky130_lookup/ to use it)")
    tb.add_argument("--corner", help="instead of a new table: the existing one, at this process corner "
                                     "(ss, ff, sf, fs), on its own grid and quantities, into "
                                     "scratch/techsweep/<corner>/<device>.mat; with --lengths, only those "
                                     "(a check: --corner tt must reproduce the table)")
    tb.add_argument("--jobs", type=int, help="parallel ngspice runs (default: the container's CPUs)")
    tb.set_defaults(func=cmd_tables)

    iv = sub.add_parser(
        "inverse", help="size a project for its specs: search the forward model, confirm in SPICE")
    iv.add_argument("design", metavar="project")
    iv.add_argument("--screen", type=int, help="designs in the first, global look (default: project.yaml)")
    iv.add_argument("--generations", type=int, help="differential-evolution generations")
    iv.add_argument("--candidates", type=int, help="distinct designs checked in SPICE per round")
    iv.add_argument("--rounds", type=int, help="most SPICE re-anchoring rounds")
    iv.add_argument("--jobs", type=int, help="parallel ngspice runs (default: the container's CPUs)")
    iv.set_defaults(func=cmd_inverse)

    cp = sub.add_parser(
        "campaign", help="test the forward model on many spec sets: size each, check each in SPICE")
    cp.add_argument("design", metavar="project")
    cp.add_argument("--only", nargs="+", metavar="case", help="run only these cases")
    cp.add_argument("--jobs", type=int, help="parallel ngspice runs (default: the container's CPUs)")
    cp.add_argument("--report-only", action="store_true",
                    help="rebuild report.md and its figures from the saved results; no SPICE")
    cp.set_defaults(func=cmd_campaign)

    rd = sub.add_parser(
        "readme", help="write a project's README: drawings, baseline circuit, testbenches, surrogate")
    rd.add_argument("design", metavar="project")
    rd.add_argument("--no-render", action="store_true", help="keep the existing drawing images")
    rd.set_defaults(func=cmd_readme)

    op = sub.add_parser("open", help="open a design's sized schematic in the GUI")
    op.add_argument("design", metavar="project")
    op.add_argument(
        "--source", action="store_true", help="open the original drawing instead"
    )
    op.set_defaults(func=cmd_open)

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (
        ContainerError,
        NgspiceError,
        XschemError,
        SchematicError,
        DesignError,
        ConnectorError,
        ReadOnlyPathError,
        ValueError,
    ) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
