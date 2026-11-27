"""Level 0 for bipolar transistors: a table swept in SPICE, like the gm/ID tables.

One table per PDK bipolar (``pnp_05v5_W3p40L3p40``): the collector and base
currents and every small-signal quantity ngspice reports for the device, over a
grid of (VBE, VBC, temperature). Voltages are *oriented* so that a forward-active
transistor of either polarity has VBE > 0 and VBC <= 0 (a pnp's VEB and VCB);
currents likewise (``IC``, ``IB`` > 0 in forward active). A transistor of ``m``
in parallel carries ``m`` times each quantity.

The model reads the currents as ``exp`` of a bilinear interpolation of their
logarithm in (VBE, VBC) -- exact for the exponential -- and linearly in
temperature (:mod:`.bjt`). Temperature is a table axis because a bandgap's
whole point is its temperature behaviour, which the PDK's Gummel-Poon cards
(``xti``, ``eg``, sky130's ``tnf1``/``tikf1`` extensions) describe in detail.
"""

from __future__ import annotations

import shlex
from pathlib import Path

import numpy as np

from ..container import Container
from .lut import PDK_PREFIX

#: ngspice's BJT operating-point quantities (sky130's pnp reports no ccs)
OP = ("ic", "ib", "gm", "gpi", "gmu", "go", "cpi", "cmu", "cbx")


def polarity(device: str) -> int:
    return -1 if device.lower().startswith("pnp") else 1


def deck(device: str, vbe, vbc, temps, out: str, *, lib: str, corner: str = "tt") -> str:
    """The deck: base grounded, emitter and collector driven so that the oriented
    VBE and VBC sweep their grids, one dc sweep per temperature."""
    model = PDK_PREFIX + device
    p = polarity(device)
    probe = f"q.x1.q{model}".lower()
    four = "npn" in device.lower()          # sky130's npn has a substrate pin
    step = lambda a: a[1] - a[0]            # noqa: E731
    # oriented VBE = p (vb - ve) with vb = 0  ->  ve = -p VBE; likewise vc = -p VBC
    ve0, ve1 = sorted((-p * vbe[0], -p * vbe[-1]))
    vc0, vc1 = sorted((-p * vbc[0], -p * vbc[-1]))
    return "\n".join([
        f"* bjtsweep {device}",
        "vb b 0 0",
        "ve e 0 0",
        "vc c 0 0",
        f"X1 c b e {'0 ' if four else ''}{model} m=1 mult=1",
        f".lib {lib} {corner}",
        *[f".save @{probe}[{q}]" for q in OP],
        ".control",
        "option numdgt=8",
        "set wr_singlescale",
        "set wr_vecnames",
        "foreach t " + " ".join(f"{t:g}" for t in temps),
        "  option temp=$t",
        f"  dc ve {ve0:g} {ve1:g} {step(vbe):g} vc {vc0:g} {vc1:g} {step(vbc):g}",
        f"  wrdata {out} all",
        "  set appendwrite",
        "  unset wr_vecnames",
        "  destroy all",
        "end",
        "quit",
        ".endc",
        ".end",
        "",
    ])


def sweep(device: str, vbe, vbc, temps, out: Path, *, work: Path, container: Container | None = None,
          corner: str = "tt") -> Path:
    """Sweep ``device`` and write its table to ``out`` (.npz)."""
    from ..config import get_config

    out = get_config().check_writable(out)     # lookup_tables/ is curated: copy a table in by hand
    c = container or Container()
    lib = f"{c.pdk_path}/libs.tech/combined/sky130.lib.spice"
    work.mkdir(parents=True, exist_ok=True)
    stem = f"bjt_{device}"
    txt = work / f"{stem}.txt"
    if txt.exists():
        txt.unlink()
    (work / f"{stem}.spice").write_text(deck(device, vbe, vbc, temps, txt.name, lib=lib, corner=corner),
                                        encoding="utf-8")
    c.run_script(f"ngspice -b {shlex.quote(stem)}.spice > {shlex.quote(stem)}.spice.out 2>&1",
                 workdir=work, check=False)
    lines = txt.read_text().splitlines()
    names = lines[0].split()
    data = np.array([[float(x) for x in ln.split()] for ln in lines[1:] if ln.strip()])
    p = polarity(device)
    probe = f"q.x1.q{PDK_PREFIX + device}".lower()
    nb, nc, nt = len(vbe), len(vbc), len(temps)
    if data.shape[0] != nb * nc * nt:
        raise RuntimeError(f"{txt}: {data.shape[0]} points, expected {nb * nc * nt}")
    col = {n.lower(): data[:, k] for k, n in enumerate(names)}

    def q(name):
        # rows: temperature outermost, then vc, then ve (the inner sweep)
        a = col[f"@{probe}[{name}]"].reshape(nt, nc, nb)
        a = np.transpose(a, (2, 1, 0))                     # (VBE, VBC, T)
        # the sweep runs in source voltage; orient it: VBE = -p ve, VBC = -p vc
        if -p < 0:
            a = a[::-1, ::-1, :]
        return a

    table = {
        "IC": p * q("ic"), "IB": p * q("ib"),
        "GM": q("gm"), "GPI": q("gpi"), "GMU": q("gmu"), "GO": q("go"),
        "CPI": q("cpi"), "CMU": q("cmu"), "CBX": q("cbx"),
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out, device=device, polarity=p, VBE=np.asarray(vbe, float),
                        VBC=np.asarray(vbc, float), T=np.asarray(temps, float),
                        **{k: v.astype(np.float64) for k, v in table.items()})
    return out
