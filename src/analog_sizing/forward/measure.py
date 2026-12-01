"""Level 3 -- the metrics, measured on the model the way each testbench
measures them in SPICE.

Each testbench's ``.control`` block is the definition. An op or ac testbench's
code is run as it is (:mod:`.control`); a noise testbench's sweep, output,
input source and spot frequency are read from it and measured here, with
ngspice's own integration. Differences between the model and SPICE are then
the model's, never the measurement's.
"""

from __future__ import annotations

import re

import numpy as np

from .circuit import Circuit
from .dc import Network, OperatingPoint
from .smallsignal import SmallSignal

NOISE_KEYS = ("vnoise_nv_rthz", "vnoise_rms_uv_rms")    # what a noise testbench may report


def noise_spots(circuit: Circuit) -> dict[str, tuple[float, float]]:
    """Every spot density the noise testbench's code reads: ``key -> (frequency,
    scale)`` for each ``let <key> = inoise_spectrum[$&<idx>] * <scale>`` whose index
    is ``let <idx> = npd * log10(<fspot>/fstart)`` and ``let <fspot> = <number>`` --
    so a testbench may report the input noise at several frequencies (CS6: 1 Hz and
    1 MHz) under its own keys. The default key reads ``fspot`` as before."""
    c = circuit.control
    out = {}
    for key, idx, scale in re.findall(
            r"^\s*let\s+(\w+)\s*=\s*inoise_spectrum\[\s*\$&(\w+)\s*\]\s*\*\s*(\S+)\s*$", c, re.I | re.M):
        m = re.search(rf"^\s*let\s+{idx}\s*=\s*npd\s*\*\s*log10\(\s*(\w+)\s*/\s*fstart\s*\)\s*$", c, re.I | re.M)
        if m:
            out[key] = (circuit.let(m.group(1), np.nan), float(scale))
    return out


def noise_keys(circuit: Circuit) -> set[str]:
    """What a noise testbench may report on the model: the default keys and its spots."""
    return set(NOISE_KEYS) | set(noise_spots(circuit))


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


def noise_metrics(net: Network, ss: SmallSignal, circuit: Circuit) -> dict[str, np.ndarray]:
    ppd, f1, f2 = circuit.sweep("noise")
    (node, ref), source = circuit.noise_setup()
    freqs = decade_grid(ppd, f1, f2)
    probe = (node_named(net, node), node_named(net, ref) if ref else None)
    S_out, gain = ss.noise(freqs, probe, source, circuit.temp_c)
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
    # a point whose operating point did not converge can carry a negative PSD (a device's
    # current of the wrong sign); its NaN marks it invalid, so the sqrt need not warn
    with np.errstate(invalid="ignore"):
        out = {"vnoise_nv_rthz": np.sqrt(S_in[:, idx]) * 1e9,
               "vnoise_rms_uv_rms": np.sqrt(np.nansum(seg, axis=1)) * 1e6}
        for key, (f, scale) in noise_spots(circuit).items():
            if np.isfinite(f):
                out[key] = np.sqrt(S_in[:, int(round(ppd * np.log10(f / f1)))]) * scale
    return out


def measure(net: Network, op: OperatingPoint, circuit: Circuit, keys) -> dict[str, np.ndarray]:
    """Every requested key this testbench reports, on the model: an op or ac
    testbench by running its own control code (:mod:`.control`), a noise one here."""
    from . import control

    wanted = [k for k in circuit.reports if k in keys]
    if not wanted:
        return {}
    if control.handles(circuit):
        return control.run(net, op, circuit, wanted)
    out: dict[str, np.ndarray] = {}
    if any(k in noise_keys(circuit) for k in wanted) and circuit.sweep("noise"):
        out.update(noise_metrics(net, SmallSignal(net, op), circuit))
    return {k: v for k, v in out.items() if k in wanted}
