"""Level 3 -- the metrics, measured on the model the way each testbench
measures them in SPICE.

Each testbench's ``.control`` block is the definition: its sweep, its probe
node, its spot frequency and the MEAS keys it echoes are read from the deck,
and each key below reproduces that testbench's arithmetic, interpolation
included (``meas ... when`` interpolates linearly between sweep points, so the
model does too). Differences between the model and SPICE are then the model's,
never the measurement's.

A key the model does not know is reported as missing, not guessed.
"""

from __future__ import annotations

import re

import numpy as np

from .circuit import Circuit
from .dc import Network, OperatingPoint
from .smallsignal import SmallSignal

AC_KEYS = ("gain_db", "gbw_mhz", "pm_deg")
OP_KEYS = ("isup_ua", "power_uw", "vout_v")
NOISE_KEYS = ("vnoise_nv_rthz", "vnoise_rms_uv_rms")
KNOWN = AC_KEYS + OP_KEYS + NOISE_KEYS


def decade_grid(ppd: int, fstart: float, fstop: float) -> np.ndarray:
    """ngspice's ``dec`` sweep points."""
    n = int(np.floor(ppd * np.log10(fstop / fstart) + 1e-9)) + 1
    return fstart * 10.0 ** (np.arange(n) / ppd)


def node_named(net: Network, name: str) -> str:
    for n in net.nodes:
        if n.lower() == name.lower():
            return n
    raise KeyError(f"node {name!r} is not in the deck")


def _first_crossing(x: np.ndarray, level: float = 0.0):
    """Index k and fraction t of the first crossing of ``level`` between
    samples k and k+1 of each row; k = -1 where there is none."""
    s = np.sign(x - level)
    cross = (s[:, :-1] * s[:, 1:] <= 0) & (s[:, :-1] != 0)
    any_ = cross.any(axis=1)
    k = np.where(any_, cross.argmax(axis=1), -1)
    kk = np.clip(k, 0, x.shape[1] - 2)
    rows = np.arange(x.shape[0])
    x0, x1 = x[rows, kk], x[rows, kk + 1]
    with np.errstate(all="ignore"):
        t = np.where(x1 != x0, (level - x0) / (x1 - x0), 0.0)
    return k, t


def ac_metrics(net: Network, ss: SmallSignal, circuit: Circuit) -> dict[str, np.ndarray]:
    ppd, f1, f2 = circuit.sweep("ac")
    freqs = decade_grid(ppd, f1, f2)
    node = node_named(net, circuit.probe_node())
    H = ss.ac(freqs, node)
    vdb = 20 * np.log10(np.maximum(np.abs(H), 1e-300))
    phase = np.degrees(np.unwrap(np.angle(H), axis=1))
    at1 = np.array([np.interp(1.0, freqs, row) for row in vdb]) if f1 != 1.0 else vdb[:, 0]
    ph1 = np.array([np.interp(1.0, freqs, row) for row in phase]) if f1 != 1.0 else phase[:, 0]
    k, t = _first_crossing(vdb)
    rows = np.arange(vdb.shape[0])
    kk = np.clip(k, 0, freqs.size - 2)
    fu = freqs[kk] + t * (freqs[kk + 1] - freqs[kk])
    ph_u = phase[rows, kk] + t * (phase[rows, kk + 1] - phase[rows, kk])
    none = k < 0
    return {"gain_db": at1,
            "gbw_mhz": np.where(none, np.nan, fu / 1e6),
            "pm_deg": np.where(none, np.nan, 180.0 + (ph_u - ph1))}


def op_metrics(net: Network, op: OperatingPoint, circuit: Circuit) -> dict[str, np.ndarray]:
    ctl = circuit.control
    out: dict[str, np.ndarray] = {}
    m = re.search(r"i\((\w+)\)", ctl, re.I)
    if m:
        b = None
        for n, si in enumerate(net.vsrc):
            if net.c.sources[si].name.lower() == m.group(1).lower():
                b = n
        if b is not None:
            isup = np.abs(op.J[:, b])
            out["isup_ua"] = isup * 1e6
            mp = re.search(r"power_uw\s*=.*?v\((\w+)\)", ctl, re.I)
            if mp:
                out["power_uw"] = isup * net._v(op.V, node_named(net, mp.group(1))) * 1e6
    mv = re.search(r"vout_v\s*=\s*v\((\w+)\)", ctl, re.I)
    if mv:
        out["vout_v"] = net._v(op.V, node_named(net, mv.group(1)))
    return out


def noise_metrics(net: Network, ss: SmallSignal, circuit: Circuit) -> dict[str, np.ndarray]:
    ppd, f1, f2 = circuit.sweep("noise")
    node, source = circuit.noise_setup()
    freqs = decade_grid(ppd, f1, f2)
    S_out, gain = ss.noise(freqs, node_named(net, node), source, circuit.temp_c)
    S_in = S_out / np.maximum(np.abs(gain) ** 2, 1e-300)
    fspot = circuit.let("fspot", 1e3)
    idx = int(round(ppd * np.log10(fspot / f1)))
    # integrate as ngspice does, assuming a power law between sweep points
    s1, s2 = S_in[:, :-1], S_in[:, 1:]
    fa, fb = freqs[None, :-1], freqs[None, 1:]
    with np.errstate(all="ignore"):
        a = np.log(s2 / s1) / np.log(fb / fa)
        seg = np.where(np.abs(a + 1) > 1e-6,
                       s1 * fa / (a + 1) * ((fb / fa) ** (a + 1) - 1),
                       s1 * fa * np.log(fb / fa))
    return {"vnoise_nv_rthz": np.sqrt(S_in[:, idx]) * 1e9,
            "vnoise_rms_uv_rms": np.sqrt(np.nansum(seg, axis=1)) * 1e6}


def measure(net: Network, op: OperatingPoint, circuit: Circuit, keys) -> dict[str, np.ndarray]:
    """Every requested key this testbench reports, on the model."""
    wanted = [k for k in circuit.reports if k in keys]
    out: dict[str, np.ndarray] = {}
    if any(k in OP_KEYS for k in wanted):
        out.update(op_metrics(net, op, circuit))
    if any(k in AC_KEYS + NOISE_KEYS for k in wanted):
        ss = SmallSignal(net, op)
        if any(k in AC_KEYS for k in wanted) and circuit.sweep("ac"):
            out.update(ac_metrics(net, ss, circuit))
        if any(k in NOISE_KEYS for k in wanted) and circuit.sweep("noise"):
            out.update(noise_metrics(net, ss, circuit))
    return {k: v for k, v in out.items() if k in wanted}
