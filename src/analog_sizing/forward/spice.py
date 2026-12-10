"""The reference: SPICE on the same decks, at the sizes the model chose.

For a batch of design points, each testbench deck the model reads is copied
with the topology's devices and bias sources rewritten to the point's sizes
-- drawn as the finger plan has them (nf fingers, m instances), with drain/source
areas and perimeters recomputed exactly as Xschem (and the lookup-table sweep)
compute them -- and all decks run in the container in parallel. The bias testbench also reports every transistor's SPICE operating
point (gm, gds, ID, VDSsat, Vth), so a model error can be traced to a device.

Nothing here touches the drawings: the decks are copies under
``results/forward/spice/``.
"""

from __future__ import annotations

import re
import shlex
from pathlib import Path

import numpy as np

from ..connector import parse_measurements
from ..container import Container
from ..ngspice import DECK_TIMEOUT_S
from ..pdk import SKY130, pdk_of
from .circuit import Circuit, cell_of, mim_side, rppd_length, xhigh_po_length, _kv
from .fingers import MAX_INSTANCE_W
from .model import Evaluation

PROBES = ("id", "gm", "gds", "gmbs", "vdsat", "vth", "vgs", "vds", "vbs")
#: ngspice's own words for "the operating point did not converge" -- after which it
#: may still run the AC analysis on a meaningless bias and print numbers
NO_CONVERGENCE = re.compile(r"source stepping failed|timestep too small|singular matrix|"
                            r"no convergence|iteration limit reached", re.I)
SANE_ID_RATIO = 3.0   # a probed |ID| this far from the model's means SPICE's bias is not the circuit's
#: ... among the transistors that conduct: one carrying less than this fraction of
#: the point's largest current in both model and SPICE is off (a bandgap's startup
#: device: 1e-18 A against 1e-30 A), and its ratio says nothing
SANE_ID_FLOOR = 1e-6


def split_width(W: float) -> tuple[float, int]:
    """A total width as (width of each, count) of parallel instances that the
    PDK's model bins cover."""
    m = max(1, int(-(-W // MAX_INSTANCE_W)))
    return W / m, m


def _device_line(name, nodes, model, L, W, nf=None, m=None) -> str:
    """A PDK transistor line W wide in total, drawn as m instances of nf fingers
    (sky130: with Xschem's, and the tables', geometry rules; without nf, one
    finger, a width beyond one instance's reach split into ``m`` parallel ones)."""
    return (pdk_of(model) or SKY130).device_line(name, nodes, model, L, W, nf, m)


def supply_probe(source: str, node: str, metrics) -> list[str]:
    """Control lines that report the supply's DC current and power as MEAS keys,
    for a testbench that does not measure them itself."""
    lines = ["  op", f"  let probe_isup = abs(i({source}))"]
    if "isup_ua" in metrics:
        lines += ["  let probe_isup_ua = probe_isup * 1e6", "  echo MEAS isup_ua $&probe_isup_ua"]
    if "power_uw" in metrics:
        lines += [f"  let probe_power_uw = probe_isup * v({node}) * 1e6",
                  "  echo MEAS power_uw $&probe_power_uw"]
    return lines


def rewrite_deck(text: str, dut_subckt: str, sizes: dict[str, dict[str, float]],
                 probes: list[tuple[str, str, str]] = (), inject: list[str] = ()) -> str:
    """The deck with the DUT's devices and bias sources at ``sizes``, no raw
    file written, optional ``MEAS dev_<cell>_<param>`` probes, and ``inject``
    lines run first in its control block."""
    lines = text.splitlines()
    joined: list[str] = []
    for line in lines:                       # join continuations, so a device is one line
        if line.startswith("+") and joined:
            joined[-1] += " " + line[1:].strip()
        else:
            joined.append(line)
    out: list[str] = []
    in_dut = False
    for line in joined:
        low = line.strip().lower()
        if low.startswith(".subckt") and line.split()[1].lower() == dut_subckt.lower():
            in_dut = True
        elif low.startswith(".ends"):
            in_dut = False
        elif in_dut and line.strip() and not line.startswith("*"):
            tok = line.split()
            name = tok[0]
            cell = cell_of(name)
            if cell in sizes:
                s = sizes[cell]
                pos, kv = _kv(tok[1:])
                model = pos[-1] if pos else ""
                if "res_xhigh_po" in model.lower() and "value" in s:
                    # a resistor the design varies: the length that gives its value
                    pins = tok[1:tok.index(model)]
                    line = f"{name} {' '.join(pins)} {model} L={xhigh_po_length(model, float(s['value'])):.6g} mult=1 m=1"
                elif model.lower() == "rppd" and "value" in s:
                    kv["l"] = f"{rppd_length(kv, float(s['value'])):.6g}"
                    line = f"{name} {' '.join(pos)} " + " ".join(f"{k}={v}" for k, v in kv.items())
                elif "cap_mim_m3" in model.lower() and "value" in s:
                    # a capacitor the design varies: the square that gives its value
                    side = mim_side(float(s["value"]))
                    pins = tok[1:tok.index(model)]
                    line = f"{name} {' '.join(pins)} {model} W={side:.6g} L={side:.6g} MF=1"
                elif name[0].upper() == "R" and "value" in s:
                    line = f"{name} {tok[1]} {tok[2]} {float(s['value']):.9g}"
                elif name[0].upper() == "X" and pdk_of(model) is not None:
                    line = _device_line(name, pos[:4], model, s["L"], s["W"], s.get("nf"), s.get("m"))
                elif name[0].upper() in "VI":
                    line = f"{name} {tok[1]} {tok[2]} {s['value']:.9g}"
        if low == "write" or low.startswith("write ") or low == "set appendwrite":
            continue
        if inject and low == ".control":
            out.append(line)
            out.extend(inject)
            continue
        if probes and low.startswith("quit"):
            for cell, flat, model in probes:
                pdk = pdk_of(model) or SKY130
                for p in PROBES:
                    var = f"dev_{cell}_{p}".lower()
                    q = pdk.op[p]
                    # PSP reports VSB where BSIM reports VBS
                    sign = "-" if p == "vbs" and q == "vsb" else ""
                    out.append(f"  let {var} = {sign}{pdk.probe_of(flat, model, q)}")
                    out.append(f"  echo MEAS {var} $&{var}")
        out.append(line)
    return "\n".join(out) + "\n"


def swap_corner(text: str, old: str, new: str) -> str:
    """A deck's ``.lib`` sections moved from one process corner to another --
    sky130's ``... sky130.lib.spice tt`` (or the fixed library's), IHP's
    ``... mos_tt`` -- every other line as it is."""
    out = []
    for line in text.splitlines(keepends=True):
        tok = line.split()
        if tok and tok[0].lower() == ".lib" and tok[-1] in (old, f"mos_{old}"):
            tok[-1] = tok[-1][: len(tok[-1]) - len(old)] + new
            line = " ".join(tok) + "\n"
        out.append(line)
    return "".join(out)


class SpiceBatch:
    """Runs a model evaluation's points through SPICE -- at the decks' own
    process corner (``corner``), or another one per run."""

    def __init__(self, model_dir: Path, work_dir: Path, dut_subckt: str,
                 decks: dict[str, Circuit], bias_tb: str, container: Container | None = None,
                 testbenches=None, corner: str = "tt"):
        self.corner = corner
        self.model_dir = model_dir
        self.work_dir = work_dir
        self.dut = dut_subckt
        self.decks = decks
        self.bias_tb = bias_tb
        self.container = container or Container()
        #: the testbenches each point runs: those given (the bias testbench always), else all
        keep = None if testbenches is None else {bias_tb, *testbenches}
        self.texts = {tb: (model_dir / f"{tb}.spice").read_text(encoding="utf-8")
                      for tb in decks if keep is None or tb in keep}
        self.probes = [(m.cell, m.name, m.model) for m in decks[bias_tb].mosfets if m.cell]
        #: control lines to run first in a testbench (e.g. a supply probe), per testbench
        self.inject: dict[str, list[str]] = {}
        self._home_init: str | None = None       # the container user's .spiceinit, once read

    def run(self, ev: Evaluation, label: str, jobs: int | None = None,
            corner: str | None = None) -> dict[str, np.ndarray]:
        """Every testbench at every point of ``ev``. Returns ``{key: (N,)}`` with
        NaN where SPICE reported nothing, the device probes as ``dev_<cell>_<p>``,
        and ``spice_status`` (0 ok, 1 no DC convergence, 2 a bias SPICE cannot have
        meant). A point that is not ok has every measurement set to NaN."""
        run_dir = self.work_dir / label
        run_dir.mkdir(parents=True, exist_ok=True)
        mos = self.decks[self.bias_tb].mosfets
        (pdk_of(mos[0].model) if mos else SKY130).prepare(run_dir)
        for old in run_dir.glob("p*/*"):
            old.unlink()
        N = len(ev)
        for i in range(N):
            point = run_dir / f"p{i:04d}"
            point.mkdir(exist_ok=True)
            sizes = ev.sizes_of(i)
            for tb, text in self.texts.items():
                if corner not in (None, self.corner):
                    text = swap_corner(text, self.corner, corner)
                probes = self.probes if tb == self.bias_tb else ()
                (point / f"{tb}.spice").write_text(
                    rewrite_deck(text, self.dut, sizes, probes, self.inject.get(tb, ())),
                    encoding="utf-8", newline="\n")
        c = self.container
        if jobs is None:
            res = c.run_script("nproc", check=False)
            jobs = max(1, int(res.stdout.strip() or 4))
        # one OpenMP thread per ngspice: xargs already runs ``jobs`` of them, and
        # each would otherwise take every core (the image's spinit sets num_threads=8,
        # which OMP_NUM_THREADS does not override -- a local .spiceinit does); a deck
        # that runs past DECK_TIMEOUT_S is stopped and reports nothing (its point reads NaN)
        self._single_thread(run_dir)
        script = (f"ls p*/*.spice | xargs -P {jobs} -I{{}} sh -c "
                  f"{shlex.quote(f'timeout {DECK_TIMEOUT_S} ngspice -b {{}} > {{}}.out 2>&1')}")
        c.run_script(script, workdir=run_dir, check=False)
        out: dict[str, np.ndarray] = {}
        status = np.zeros(N, dtype=int)
        for i in range(N):
            for tb in self.texts:
                log = run_dir / f"p{i:04d}" / f"{tb}.spice.out"
                text = log.read_text(errors="replace") if log.is_file() else ""
                if NO_CONVERGENCE.search(text):
                    status[i] = 1
                for k, v in parse_measurements(text).items():
                    out.setdefault(k, np.full(N, np.nan))[i] = v
        # the silent failure: a bias SPICE settled on wrongly (a transistor that
        # conducts -- in the model or in SPICE -- far from the model's current)
        on = SANE_ID_FLOOR * np.max([np.abs(d["id"]) for d in ev.devices.values()], axis=0) \
            if ev.devices else np.zeros(N)
        for cell, d in ev.devices.items():
            sid = out.get(f"dev_{cell}_id".lower())
            if sid is not None:
                with np.errstate(all="ignore"):
                    ratio = np.abs(sid) / np.maximum(d["id"], 1e-18)
                conducts = (np.abs(d["id"]) > on) | (np.abs(sid) > on)
                bad = conducts & np.isfinite(ratio) & ((ratio > SANE_ID_RATIO) | (ratio < 1 / SANE_ID_RATIO))
                status[(status == 0) & bad] = 2
        # the gate area of what SPICE simulated -- geometry, so exact
        cells = [c for c, p in ev.sizes.items() if "W" in p and "L" in p]
        if cells:
            out["area_um2"] = np.sum([ev.sizes[c]["W"] * ev.sizes[c]["L"] for c in cells], axis=0)
        for k in out:
            out[k] = np.where(status == 0, out[k], np.nan)
        out["spice_status"] = status
        return out


    def _single_thread(self, run_dir: Path) -> None:
        """A ``.spiceinit`` in the run directory that sets ``num_threads=1``. ngspice
        reads a local one in place of the home one, so it starts from the PDK's own
        (IHP's, written by ``prepare``) or else the container user's."""
        init = run_dir / ".spiceinit"
        base = init.read_text(encoding="utf-8") if init.is_file() else None
        if base is None:
            if self._home_init is None:
                self._home_init = self.container.run_script("cat ~/.spiceinit 2>/dev/null", check=False).stdout
            base = self._home_init
        if "num_threads" not in base:
            base = base.rstrip("\n") + "\n* analog_sizing: one OpenMP thread per ngspice in a parallel batch\nset num_threads=1\n"
        init.write_text(base, encoding="utf-8", newline="\n")


def device_errors(ev: Evaluation, spice: dict[str, np.ndarray]) -> dict[str, dict[str, np.ndarray]]:
    """Per transistor, the model's |ID| and gm/ID against SPICE's, relative."""
    out = {}
    for cell, d in ev.devices.items():
        sid, sgm = spice.get(f"dev_{cell}_id".lower()), spice.get(f"dev_{cell}_gm".lower())
        if sid is None or sgm is None:
            continue
        with np.errstate(all="ignore"):
            out[cell] = {"id": d["id"] / np.abs(sid) - 1,
                         "gm_id": d["gm_id"] / (sgm / np.abs(sid)) - 1}
    return out
