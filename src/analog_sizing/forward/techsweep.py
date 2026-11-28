"""Level 0's input: a gm/ID lookup table, swept in SPICE.

One table per transistor type -- every small-signal quantity of a W = 5 um
device over a grid of L, VGS, VDS and VSB -- in the format of the tables the
repository started with (Jespers & Murmann's techsweep, as PyGMID reads it): a
``.mat`` file holding one struct named after the device, arrays indexed
``(L, VGS, VDS, VSB)``, pfet quantities as magnitudes (VSG, VSD, VBS). The
capacitances combine ngspice's intrinsic, overlap and junction terms exactly
as those tables do::

    CGG = cgg + cgdo + cgso        CGB = -cgb
    CGD = cgdo - cgd               CGS = cgso - cgs
    CDD = cdd + cgdo + capbd       CSS = css + cgso + capbs

(checked against ``nfet_01v8.mat`` point by point: :func:`check`). Four more
complete BSIM's capacitance matrix, which is not reciprocal -- in saturation the
drain's charge follows the gate (dQd/dVg ~ 0.4 x the channel's) while the gate's
does not follow the drain (dQg/dVd ~ the overlap alone)::

    CDG = cgdo - cdg               CSG = cgso - csg
    CDS = -cds                     CSD = -csd

each, like CGD and CGS, minus the derivative of a terminal's charge by another
terminal's voltage, overlap included. And one current that is not the channel's::

    ISUB = |isub| + |igidl|

what flows from drain to bulk -- impact ionization and gate-induced drain
leakage. ``ID`` (``@m[id]``) is the channel alone; ISUB rises steeply with VDS,
so for a 5 V device at a few volts its slope can exceed gds. Tables without
these (the 1.8 V ones) give the model the reciprocal network and no ISUB.

Each length is a separate ngspice run, in parallel in the container. A run
steps (VGS, VDS, VSB) and takes a one-point noise analysis at 1 Hz at each
step, which gives the operating point and both noise densities of the drain
current (thermal ``STH`` and flicker-at-1-Hz ``SFL``, A^2/Hz).

**Over temperature** (:func:`sweep_temperatures`): the currents again -- ``ID``
and ``ISUB`` on the table's own grid -- at each of a set of temperatures, into
``<device>_temp.npz`` beside the table. What a temperature sweep's DC solution
needs, and nothing more: a nested ``dc`` sweep per (length, temperature, VSB)
takes seconds where the noise steps take minutes, and two arrays per
temperature are a tenth of a table. The small-signal ratios stay the table's
(27 C).
"""

from __future__ import annotations

import shlex
from pathlib import Path

import numpy as np

from ..container import Container
from .lut import PDK_PREFIX

#: ngspice operating-point quantities the table is built from
OP = ("id", "vth", "gm", "gmbs", "gds", "cgg", "cgb", "cgd", "cgs", "cgdo", "cgso",
      "cdd", "css", "capbd", "capbs", "cdg", "cds", "csg", "csd", "isub", "igidl")
WIDTH = 5.0          # um, the tables' width
DIFF = 0.29          # um, Xschem's diffusion extension for sky130 symbols (ad = 0.29 W)


def grid(start: float, stop: float, step: float) -> np.ndarray:
    n = int(round((stop - start) / step))
    return np.round(start + step * np.arange(n + 1), 6)


def deck(device: str, length: float, vgs, vds, vsb, out: str, *, lib: str, corner: str = "tt",
         width: float = WIDTH) -> str:
    """The ngspice deck for one length of ``device`` (``nfet_g5v0d10v5``). Voltages
    are magnitudes; a pfet's sources are turned around so that they apply."""
    model = PDK_PREFIX + device
    p = "pfet" in device
    a = (lambda n: f"0 {n}") if p else (lambda n: f"{n} 0")
    area, perim, sq = DIFF * width, 2 * (width + DIFF), DIFF / width
    probe = f"m.xm1.m{model}"

    def values(name, vals):
        # parenthesised: ngspice reads "0 -0.2" as the difference 0 - 0.2
        body = " ".join(f"({v:g})" for v in vals)
        return f"compose {name} values {body}"

    return "\n".join([
        f"* techsweep {device} L={length:g}",
        f"vg {a('g')} DC 0 AC 1",
        f"vd {a('d')} 0",
        f"vb {a('b')} 0",
        f"Hn {'0 n' if p else 'n 0'} vd 1",
        f"XM1 d g 0 b {model} L={length:g} W={width:g} nf=1 ad={area:g} as={area:g} "
        f"pd={perim:g} ps={perim:g} nrd={sq:g} nrs={sq:g} sa=0 sb=0 sd=0 mult=1 m=1",
        f".lib {lib} {corner}",
        ".noise v(n) vg lin 1 1 1 1",
        *[f".save @{probe}[{q}]" for q in OP],
        f".save onoise.{probe}.id onoise.{probe}.1overf",
        ".control",
        "option numdgt=8",
        "set wr_singlescale",
        "set wr_vecnames",
        values("vg_vec", vgs),
        values("vd_vec", vds),
        # the body below the source by VSB for an nfet, above it for a pfet
        values("vb_vec", [-v for v in vsb]),
        "foreach vgv $&vg_vec",
        "  alter vg $vgv",
        "  foreach vdv $&vd_vec",
        "    alter vd $vdv",
        "    foreach vbv $&vb_vec",
        "      alter vb $vbv",
        "      run",
        f"      wrdata {out} noise1.all",
        "      destroy all",
        "      set appendwrite",
        "      unset wr_vecnames",
        "    end",
        "  end",
        "end",
        "quit",
        ".endc",
        ".end",
        "",
    ])


#: the temperatures the current tables are swept at, C: -55..165 in ~35 C steps,
#: the table's own 27 among them
TEMPS = (-55.0, -20.0, 27.0, 60.0, 95.0, 130.0, 165.0)


def dc_deck(device: str, length: float, temp_c: float, vgs, vds, vsb, out: str, quantities, *,
            pdk=None, corner: str = "tt", width: float = WIDTH) -> str:
    """A deck for one (length, temperature): a nested DC sweep of VGS (inner) and
    VDS at each VSB, op parameters ``quantities`` written per point. Voltages are
    magnitudes; a p-channel device's sources are turned around."""
    from ..pdk import SKY130

    pdk = pdk or SKY130
    model = pdk.model(device)
    p = pdk.is_pmos(model)
    a = (lambda n: f"0 {n}") if p else (lambda n: f"{n} 0")
    g0, g1, gs = vgs[0], vgs[-1], vgs[1] - vgs[0]
    d0, d1, ds = vds[0], vds[-1], vds[1] - vds[0]
    probes = [pdk.probe_of("xm1", model, q) for q in quantities]
    return "\n".join([
        f"* techsweep {device} L={length:g} T={temp_c:g}: dc",
        f"vg {a('g')} 0",
        f"vd {a('d')} 0",
        f"vb {a('b')} 0",
        pdk.device_line("XM1", ["d", "g", "0", "b"], model, length, width, 1, 1),
        *pdk.lib_lines(corner),
        f".temp {temp_c:g}",
        *[f".save {q}" for q in probes],
        ".control",
        "option numdgt=8",
        "set wr_singlescale",
        "set wr_vecnames",
        "compose vb_vec values " + " ".join(f"({-v:g})" for v in vsb),
        "foreach vbv $&vb_vec",
        "  alter vb $vbv",
        f"  dc vg {g0:g} {g1 + gs / 4:g} {gs:g} vd {d0:g} {d1 + ds / 4:g} {ds:g}",
        f"  wrdata {out} " + " ".join(probes),
        "  destroy all",
        "  set appendwrite",
        "  unset wr_vecnames",
        "end",
        "quit",
        ".endc",
        ".end",
        "",
    ])


def _run_dc(device, pdk, lengths, temps, vgs, vds, vsb, quantities, work, container, jobs, corner, skip=()):
    """Run :func:`dc_deck` for every (temperature, length) not in ``skip``; return a
    reader ``(a, b) -> {q: (VGS, VDS, VSB)}``."""
    c = container or Container()
    work.mkdir(parents=True, exist_ok=True)
    pdk.prepare(work)
    for old in work.glob(f"{device}_T*"):
        old.unlink()
    names = {}
    for a, T in enumerate(temps):
        for b, L in enumerate(lengths):
            if (a, b) in skip:
                continue
            stem = f"{device}_T{a}_L{b:02d}"
            (work / f"{stem}.spice").write_text(
                dc_deck(device, L, T, vgs, vds, vsb, f"{stem}.txt", quantities, pdk=pdk, corner=corner),
                encoding="utf-8")
            names[(a, b)] = stem
    if jobs is None:
        jobs = max(1, int(c.run_script("nproc", check=False).stdout.strip() or 4))
    script = (f"ls {device}_T*.spice | xargs -P {jobs} -I{{}} sh -c "
              f"{shlex.quote('ngspice -b {} > {}.out 2>&1')}")
    c.run_script(script, workdir=work, check=False)
    model = pdk.model(device)

    def read(key):
        path = work / f"{names[key]}.txt"
        if not path.is_file():
            raise RuntimeError(f"{work / names[key]}.spice wrote nothing; see its .out")
        lines = path.read_text().splitlines()
        cols = lines[0].split()
        data = np.array([[float(x) for x in ln.split()] for ln in lines[1:] if ln.strip()])
        if data.shape[0] != len(vsb) * len(vds) * len(vgs):
            raise RuntimeError(f"{path}: {data.shape[0]} points, expected {len(vsb) * len(vds) * len(vgs)}")
        col = {n: data[:, k] for k, n in enumerate(cols)}
        # rows: VSB outer, VDS, VGS inner -> (VGS, VDS, VSB)
        return {q: col[pdk.probe_of("xm1", model, q)].reshape(len(vsb), len(vds), len(vgs)).transpose(2, 1, 0)
                for q in quantities}

    return names, read


def sweep_temperatures(device: str, out: Path, temps=TEMPS, *, work: Path, lengths=None,
                       container: Container | None = None, jobs: int | None = None,
                       corner: str = "tt") -> Path:
    """The currents of ``device``'s table, on its own grid (L, VGS, VDS, VSB), at
    each of ``temps``, into ``out`` (``<device>_temp.npz``; copy it beside the
    table by hand): ``TEMP`` (C), the axes, and ``LOGJ`` and ``LOGISUB`` -- log of
    the density, A/um -- as (T, L, VGS, VDS, VSB). ``lengths``: a subset of the
    table's (a check)."""
    from ..config import get_config
    from .lut import TABLE_TEMP, resolve, table

    pdk, device = resolve(device)
    base = table(device)
    lengths = base.lengths if lengths is None else np.asarray(lengths, float)
    vgs, vds, vsb = base.vgs, base.vds, base.vsb
    out = get_config().check_writable(out)      # lookup_tables/ is curated
    own = abs(np.asarray(temps) - TABLE_TEMP) < 1e-9
    full = np.array_equal(lengths, base.lengths)
    skip = {(a, b) for a in np.flatnonzero(own) for b in range(len(lengths))} if full else set()
    quantities = (pdk.channel, *pdk.bulk)
    names, read = _run_dc(device, pdk, lengths, temps, vgs, vds, vsb, quantities, work, container, jobs,
                          corner, skip)
    shape = (len(temps), len(lengths), len(vgs), len(vds), len(vsb))
    logj = np.empty(shape, np.float32)
    logisub = np.empty(shape, np.float32)
    for a in range(len(temps)):
        if full and own[a]:              # the table's own temperature: its currents, as they are
            logj[a] = base._logj
            logisub[a] = base._logisub if base.has_isub else np.log(1e-30)
    for key in names:
        a, b = key
        r = read(key)
        with np.errstate(all="ignore"):
            logj[a, b] = np.log(np.maximum(np.abs(r[pdk.channel]) / WIDTH, 1e-30))
            logisub[a, b] = np.log(np.maximum(sum(np.abs(r[q]) for q in pdk.bulk) / WIDTH, 1e-30))
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out, TEMP=np.asarray(temps, float), L=lengths, VGS=vgs, VDS=vds, VSB=vsb,
                        W=WIDTH, LOGJ=logj, LOGISUB=logisub)
    return out


def sweep_dc(device: str, lengths, vgs, vds, vsb, out: Path, *, work: Path,
             container: Container | None = None, jobs: int | None = None, corner: str = "tt",
             info: str = "") -> Path:
    """A whole table from DC sweeps, for a PDK whose compact model reports its noise
    in the operating point (PSP: ``sid``, ``sfl`` at 1 Hz) -- seconds a length,
    where the noise steps of :func:`sweep` take minutes. Same format as :func:`sweep`."""
    from scipy.io import savemat

    from ..config import get_config
    from ..pdk import pdk_of

    pdk = pdk_of(device)
    if pdk is None or pdk.thermal is None:
        raise ValueError(f"{device}: sweep_dc needs a PDK whose model reports its noise (PSP)")
    out = get_config().check_writable(out)
    comp = pdk.composition
    quantities = sorted({pdk.channel, "vth", pdk.thermal, pdk.flicker, *pdk.bulk,
                         *[q for parts in comp.values() for q, _ in parts]})
    names, read = _run_dc(device, pdk, list(lengths), [27.0], vgs, vds, vsb, quantities, work, container,
                          jobs, corner)
    per = []
    for b in range(len(lengths)):
        r = read((0, b))
        q = {"ID": np.abs(r[pdk.channel]), "VT": np.abs(r["vth"]),
             **{k: sum(s * r[o] for o, s in parts) for k, parts in comp.items()},
             "ISUB": sum(np.abs(r[o]) for o in pdk.bulk),
             "STH": np.abs(r[pdk.thermal]), "SFL": np.abs(r[pdk.flicker])}
        for k in ("GM", "GMB", "GDS"):
            q[k] = np.abs(q[k])
        per.append(q)
    table = {k: np.stack([p[k] for p in per]).astype(np.float32) for k in per[0]}
    struct = {"INFO": info or f"{pdk.name}, {device}", "CORNER": corner.upper() if corner != "tt" else "NOM",
              "TEMP": 300.15, "VGS": np.asarray(vgs, float), "VDS": np.asarray(vds, float),
              "VSB": np.asarray(vsb, float), "L": np.asarray(lengths, float), "W": WIDTH, "NFING": 1, **table}
    out.parent.mkdir(parents=True, exist_ok=True)
    savemat(out, {device: struct}, do_compression=True)
    return out


def read_sweep(path: Path, device: str, shape: tuple[int, int, int]) -> dict[str, np.ndarray]:
    """One length's sweep, as the table's quantities over (VGS, VDS, VSB)."""
    model = PDK_PREFIX + device
    lines = path.read_text().splitlines()
    names = lines[0].split()
    data = np.array([[float(x) for x in ln.split()] for ln in lines[1:] if ln.strip()])
    if data.shape[0] != int(np.prod(shape)):
        raise RuntimeError(f"{path}: {data.shape[0]} points, expected {int(np.prod(shape))}")
    col = {n: data[:, k] for k, n in enumerate(names)}

    def op(q):
        return col[f"@m.xm1.m{model}[{q}]"].reshape(shape)

    def noise(kind):
        # ngspice keeps each contribution as a density (A/sqrt(Hz) here, through
        # the unit transresistance Hn); the tables hold its square
        return col[f"onoise.m.xm1.m{model}.{kind}"].reshape(shape) ** 2

    return {
        "ID": np.abs(op("id")), "VT": np.abs(op("vth")),
        "GM": np.abs(op("gm")), "GMB": np.abs(op("gmbs")), "GDS": np.abs(op("gds")),
        "CGG": op("cgg") + op("cgdo") + op("cgso"),
        "CGB": -op("cgb"),
        "CGD": op("cgdo") - op("cgd"),
        "CGS": op("cgso") - op("cgs"),
        "CDD": op("cdd") + op("cgdo") + op("capbd"),
        "CSS": op("css") + op("cgso") + op("capbs"),
        "CDG": op("cgdo") - op("cdg"), "CSG": op("cgso") - op("csg"),
        "CDS": -op("cds"), "CSD": -op("csd"),
        "ISUB": np.abs(op("isub")) + np.abs(op("igidl")),
        "STH": noise("id"), "SFL": noise("1overf"),
    }


def sweep(device: str, lengths, vgs, vds, vsb, out: Path, *, work: Path,
          container: Container | None = None, jobs: int | None = None,
          corner: str = "tt", temp_k: float = 300.0, info: str = "SkyWater, 130nm CMOS, BSIM4") -> Path:
    """Sweep ``device`` and write its table to ``out`` (a .mat file)."""
    from scipy.io import savemat

    from ..config import get_config

    out = get_config().check_writable(out)     # lookup_tables/ is curated: copy a table in by hand
    c = container or Container()
    lib = f"{c.pdk_path}/libs.tech/combined/sky130.lib.spice"
    work.mkdir(parents=True, exist_ok=True)
    for old in work.glob(f"{device}_L*"):
        old.unlink()
    names = []
    for L in lengths:
        stem = f"{device}_L{L:g}"
        (work / f"{stem}.spice").write_text(
            deck(device, L, vgs, vds, vsb, f"{stem}.txt", lib=lib, corner=corner), encoding="utf-8")
        names.append(stem)
    if jobs is None:
        jobs = max(1, int(c.run_script("nproc", check=False).stdout.strip() or 4))
    script = (f"ls {device}_L*.spice | xargs -P {jobs} -I{{}} sh -c "
              f"{shlex.quote('ngspice -b {} > {}.out 2>&1')}")
    c.run_script(script, workdir=work, check=False)

    shape = (len(vgs), len(vds), len(vsb))
    per = [read_sweep(work / f"{n}.txt", device, shape) for n in names]
    # float32: seven digits, twice the original tables' (numdgt=3) and half the file
    table = {q: np.stack([p[q] for p in per]).astype(np.float32) for q in per[0]}
    struct = {"INFO": info, "CORNER": corner.upper() if corner != "tt" else "NOM", "TEMP": temp_k,
              "VGS": np.asarray(vgs, float), "VDS": np.asarray(vds, float),
              "VSB": np.asarray(vsb, float), "L": np.asarray(lengths, float),
              "W": WIDTH, "NFING": 1, **table}
    out.parent.mkdir(parents=True, exist_ok=True)
    savemat(out, {device: struct}, do_compression=True)
    return out


def check(table_path: Path, swept: Path) -> dict[str, float]:
    """Largest relative difference per quantity between a table and a fresh
    sweep of some of its points (same device, lengths and voltages a subset)."""
    from scipy.io import loadmat

    def load(p):
        d = loadmat(p, squeeze_me=True, struct_as_record=False)
        return d[[k for k in d if not k.startswith("__")][0]]

    a, b = load(table_path), load(swept)
    idx = [np.searchsorted(np.round(getattr(a, ax), 6), np.round(np.atleast_1d(getattr(b, ax)), 6))
           for ax in ("L", "VGS", "VDS", "VSB")]
    out = {}
    for q in ("ID", "VT", "GM", "GMB", "GDS", "CGG", "CGB", "CGD", "CGS", "CDD", "CSS", "STH", "SFL",
              "CDG", "CSG", "CDS", "CSD", "ISUB"):
        if not (hasattr(a, q) and hasattr(b, q)):
            continue
        ref = getattr(a, q)[np.ix_(*idx)]
        new = np.asarray(getattr(b, q)).reshape(ref.shape)
        out[q] = float(np.max(np.abs(new / ref - 1)))
    return out


def extend(device: str, lengths, out: Path, *, work: Path, container: Container | None = None,
           jobs: int | None = None, corner: str = "tt") -> Path:
    """The table of ``device`` with more lengths: the new ones swept on its own
    (VGS, VDS, VSB) grid by :func:`sweep`, merged in L order, every length it
    already had bit-identical -- so nothing sized on the old lengths moves. Only
    the quantities the table holds are kept. Written to ``out``; copy it in by hand."""
    from scipy.io import loadmat, savemat

    from ..config import get_config
    from .lut import resolve, table_dir

    pdk, device = resolve(device)
    out = get_config().check_writable(out)
    src = table_dir(pdk) / f"{device}.mat"
    base = loadmat(src, squeeze_me=True, struct_as_record=False)[device]
    have = np.atleast_1d(np.asarray(base.L, float))
    lengths = [float(L) for L in lengths if not np.any(np.isclose(have, float(L)))]
    if not lengths:
        raise ValueError(f"{device}: the table already has every length asked for")
    vgs, vds, vsb = (np.atleast_1d(np.asarray(getattr(base, k), float)) for k in ("VGS", "VDS", "VSB"))
    work.mkdir(parents=True, exist_ok=True)
    added = sweep(device, lengths, vgs, vds, vsb, work / f"{device}_added.mat", work=work,
                  container=container, jobs=jobs, corner=corner)
    new = loadmat(added, squeeze_me=True, struct_as_record=False)[device]
    allL = np.concatenate([have, np.asarray(lengths)])
    order = np.argsort(allL)
    struct = {k: getattr(base, k) for k in ("INFO", "CORNER", "TEMP", "W", "NFING", "VGS", "VDS", "VSB")}
    struct["L"] = allL[order]
    for q in base._fieldnames:
        if q in struct or q == "L":
            continue
        a = np.asarray(getattr(base, q))
        b = np.asarray(getattr(new, q)).astype(a.dtype)
        if a.ndim == 3:                       # a table of one length is squeezed
            a = a[None]
        if b.ndim == 3:
            b = b[None]
        struct[q] = np.concatenate([a, b])[order]
    savemat(out, {device: struct}, do_compression=True)
    return out


def sweep_like(device: str, out: Path, *, corner: str, work: Path, lengths=None,
               container: Container | None = None, jobs: int | None = None) -> Path:
    """``device``'s table at another process corner, made to differ from the
    reference table by the corner alone: swept by :func:`sweep` on the reference
    table's own grid (its lengths, VGS, VDS and VSB), and keeping only the
    quantities the reference holds -- a table swept today also has the
    transcapacitances and ISUB, which the 1.8 V tables do not, and a corner table
    with them would change the model's form, not just its devices. ``lengths``: a
    subset of the reference's (a check: at ``corner="tt"`` the result must
    reproduce the reference, :func:`check`). Written to ``out``; copy it into the
    PDK's table folder's ``<corner>/`` by hand (``lookup_tables/`` is read-only)."""
    from scipy.io import loadmat, savemat

    from ..config import get_config
    from ..pdk import SKY130
    from .lut import resolve, table_dir

    pdk, device = resolve(device)
    if pdk is not SKY130:
        raise NotImplementedError(f"{device}: corner tables are swept for sky130 only so far")
    out = get_config().check_writable(out)
    base = loadmat(table_dir(pdk) / f"{device}.mat", squeeze_me=True, struct_as_record=False)[device]
    have = np.atleast_1d(np.asarray(base.L, float))
    L = have if lengths is None else np.array(
        [have[np.argmin(np.abs(have - float(x)))] for x in lengths], float)
    vgs, vds, vsb = (np.atleast_1d(np.asarray(getattr(base, k), float)) for k in ("VGS", "VDS", "VSB"))
    work.mkdir(parents=True, exist_ok=True)
    swept = sweep(device, L, vgs, vds, vsb, work / f"{device}_{corner}_full.mat", work=work,
                  container=container, jobs=jobs, corner=corner)
    new = loadmat(swept, squeeze_me=True, struct_as_record=False)[device]
    struct = {k: getattr(base, k) for k in ("INFO", "TEMP", "W", "NFING", "VGS", "VDS", "VSB")}
    struct["L"] = L
    struct["CORNER"] = "NOM" if corner == "tt" else corner.upper()
    shape = (len(L), len(vgs), len(vds), len(vsb))
    for q in base._fieldnames:
        if q in struct:
            continue
        a = np.asarray(getattr(base, q))
        struct[q] = np.asarray(getattr(new, q)).astype(a.dtype).reshape(shape)
    out.parent.mkdir(parents=True, exist_ok=True)
    savemat(out, {device: struct}, do_compression=True)
    return out
