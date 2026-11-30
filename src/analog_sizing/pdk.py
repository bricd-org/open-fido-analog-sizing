"""What the framework knows of each PDK: which subcircuits are its transistors,
how a deck loads its models, the units and finger parameter of its instances,
where SPICE keeps a transistor's operating point, and how the lookup tables'
quantities are made of it.

Two PDKs, the case studies' (docs/case-studies.md):

* **sky130A** -- BSIM4, binned; instances in um (the PDK sets ``scale = 1e-6``),
  fingers ``nf``, the drain and source geometry written by the netlister
  (Xschem's ``ad = int((nf+1)/2) W/nf 0.29``...);
* **ihp-sg13g2** -- PSP 103 through OSDI, not binned; instances in metres,
  fingers ``ng``, the geometry computed by the PDK's own subcircuit from ``ng``.
  ngspice needs the OSDI models loaded, so every run directory gets IHP's
  ``.spiceinit`` (one in the run directory is read in place of the home one).

A transistor's PDK follows from its model name (:func:`pdk_of`), so a circuit
needs no flag; a *project's* PDK (``pdk:`` in project.yaml, default sky130A)
sets the netlister's symbol library and the testbenches' model lines.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Pdk:
    name: str                          # the PDK's directory under $PDK_ROOT
    tables: str                        # lookup_tables/<tables>/
    mos_prefixes: tuple[str, ...]      # model names of its transistors start so
    pmos_tag: str                      # ... and a p-channel one's contains this
    unit: float                        # an instance's W, L in its deck, per um
    finger: str                        # the finger-count parameter
    sd: float                          # um, a contacted source/drain strip (the finger pitch beyond L)
    width_range: tuple[float, float]   # um, the widths the characterization covers
    #: the model card's width bins: True -- read from the PDK (sky130); else these edges
    width_edges: tuple[float, ...] | None = None
    #: where SPICE keeps an instance's operating point: '{x}' the instance's flat
    #: name (x1.xdut.xm1), '{model}' its model
    probe: str = "@m.{x}.m{model}"
    #: the probe names of SpiceBatch's quantities, as expressions of the device's own
    op: dict = field(default_factory=dict)
    #: the lookup tables' quantities, as (op parameter, sign) sums
    composition: dict = field(default_factory=dict)
    #: one diffusion strip's junction capacitance (drain, source) op parameters
    junctions: tuple[str, str] = ("capbd", "capbs")
    #: the channel's own current, and the drain-to-bulk current, as op parameters
    channel: str = "id"
    bulk: tuple[str, ...] = ("isub", "igidl")
    thermal: str | None = None         # a thermal-noise op parameter (A^2/Hz), if the model has one
    flicker: str | None = None         # flicker noise at 1 Hz (A^2/Hz), if the model has one
    lib: tuple[str, ...] = ()          # model-library lines, '{corner}' the MOS corner
    mos_corner: str = "{corner}"       # tt -> the PDK's own name for the MOS corner
    spiceinit: str | None = None

    # ------------------------------------------------------------------
    def is_mos(self, model: str) -> bool:
        low = model.lower()
        return any(low.startswith(p) for p in self.mos_prefixes)

    def is_pmos(self, model: str) -> bool:
        return self.pmos_tag in model.lower()

    def device(self, model: str) -> str:
        """The table name of a model: sky130's without its prefix."""
        low = model.lower()
        return low.removeprefix(SKY130_PREFIX) if self.name == "sky130A" else low

    def model(self, device: str) -> str:
        """The model name of a table name (:meth:`device` inverted)."""
        return (device if device.startswith(SKY130_PREFIX) else SKY130_PREFIX + device) \
            if self.name == "sky130A" else device

    def probe_of(self, instance: str, model: str, q: str) -> str:
        """The vector holding op parameter ``q`` of an instance."""
        return self.probe.format(x=instance.lower(), model=self.model(model).lower()) + f"[{q}]"

    def lib_lines(self, corner: str = "tt", root: str = "$PDK_ROOT") -> list[str]:
        c = self.mos_corner.format(corner=corner)
        return [".lib " + line.format(root=root, corner=c, pdk=self.name) for line in self.lib]

    def prepare(self, run_dir: Path) -> None:
        """Make a directory ready for ngspice runs of this PDK's decks."""
        if self.spiceinit:
            run_dir.mkdir(parents=True, exist_ok=True)
            (run_dir / ".spiceinit").write_text(self.spiceinit, encoding="utf-8", newline="\n")

    def schematic_sizes(self, W, L, nf=None, m=None) -> dict:
        """A transistor's size as its schematic symbol takes it: total width W and
        length L in um, drawn as m instances of nf fingers."""
        nf = 1 if nf is None else int(round(nf))
        m = 1 if m is None else int(round(m))
        if self.name == "sky130A":
            return {"W": W / m, "L": L, "nf": nf, "mult": m}
        return {"w": f"{W / m:.6g}u", "l": f"{L:.6g}u", self.finger: nf, "m": m}

    def device_line(self, name, nodes, model, L, W, nf=None, m=None) -> str:
        """A transistor instance of total width W (um) and length L, drawn as m
        instances of nf fingers."""
        from .forward.fingers import MAX_INSTANCE_W, geometry

        if self.name == "sky130A":
            if nf is None:
                nf, m = 1, max(1, int(-(-W // MAX_INSTANCE_W)))
            x = geometry(float(W), int(round(nf)), int(round(m or 1)), self.sd)
            return (f"{name} {' '.join(nodes)} {model} L={L:.6g} W={x['W']:.6g} nf={x['nf']} ad={x['ad']:.6g} "
                    f"as={x['as']:.6g} pd={x['pd']:.6g} ps={x['ps']:.6g} nrd={x['nrd']:.6g} nrs={x['nrs']:.6g} "
                    f"sa=0 sb=0 sd=0 mult={x['m']} m={x['m']}")
        nf = 1 if nf is None else int(round(nf))
        m = 1 if m is None else int(round(m))
        # the subcircuit computes the drain and source geometry from ng itself
        return f"{name} {' '.join(nodes)} {model} w={W / m:.6g}u l={L:.6g}u {self.finger}={nf} m={m}"


SKY130_PREFIX = "sky130_fd_pr__"
#: BSIM4 (ngspice): intrinsic + overlap, + junction for Cdd and Css -- the gm/ID
#: starter kit's convention, checked against its tables
_BSIM4 = {
    "GDS": (("gds", 1),), "GM": (("gm", 1),), "GMB": (("gmbs", 1),),
    "CGG": (("cgg", 1), ("cgdo", 1), ("cgso", 1)),
    "CGS": (("cgs", -1), ("cgso", 1)), "CGD": (("cgd", -1), ("cgdo", 1)), "CGB": (("cgb", -1), ("cgbo", 1)),
    "CDD": (("cdd", 1), ("cgdo", 1), ("capbd", 1)), "CSS": (("css", 1), ("cgso", 1), ("capbs", 1)),
    "CDG": (("cdg", -1), ("cgdo", 1)), "CSG": (("csg", -1), ("cgso", 1)),
    "CDS": (("cds", -1),), "CSD": (("csd", -1),),
}
#: PSP 103 (OSDI): its matrix is intrinsic, Cij = -dQi/dVj off the diagonal; the
#: overlaps (cgsol, cgdol) and the junctions (cjs, cjd) are its own entries
_PSP = {
    "GDS": (("gds", 1),), "GM": (("gm", 1),), "GMB": (("gmb", 1),),
    "CGG": (("cgg", 1), ("cgsol", 1), ("cgdol", 1)),
    "CGS": (("cgs", 1), ("cgsol", 1)), "CGD": (("cgd", 1), ("cgdol", 1)), "CGB": (("cgb", 1),),
    "CDD": (("cdd", 1), ("cgdol", 1), ("cjd", 1)), "CSS": (("css", 1), ("cgsol", 1), ("cjs", 1)),
    "CDG": (("cdg", 1), ("cgdol", 1)), "CSG": (("csg", 1), ("cgsol", 1)),
    "CDS": (("cds", 1),), "CSD": (("csd", 1),),
}

SKY130 = Pdk(
    name="sky130A", tables="sky130_lookup", mos_prefixes=(SKY130_PREFIX + "nfet", SKY130_PREFIX + "pfet"),
    pmos_tag="pfet", unit=1.0, finger="nf", sd=0.29, width_range=(0.42, 500.0), width_edges=None,
    probe="@m.{x}.m{model}",
    op={"id": "id", "gm": "gm", "gds": "gds", "gmbs": "gmbs", "vdsat": "vdsat", "vth": "vth",
        "vgs": "vgs", "vds": "vds", "vbs": "vbs"},
    composition=_BSIM4, junctions=("capbd", "capbs"), channel="id", bulk=("isub", "igidl"),
    lib=("{root}/{pdk}/libs.tech/combined/sky130.lib.spice {corner}",),
)

_IHP_OSDI = "/foss/pdks/ihp-sg13g2/libs.tech/ngspice/osdi"
SG13G2 = Pdk(
    name="ihp-sg13g2", tables="sg13g2_lookup", mos_prefixes=("sg13_lv_", "sg13_hv_"),
    pmos_tag="pmos", unit=1e6, finger="ng", sd=0.38, width_range=(0.15, 500.0),
    width_edges=(0.15, 0.5, 2.0, 5.0, 10.0, 50.0, 500.0),
    probe="@n.{x}.n{model}",
    op={"id": "ids", "gm": "gm", "gds": "gds", "gmbs": "gmb", "vdsat": "vdss", "vth": "vth",
        "vgs": "vgs", "vds": "vds", "vbs": "vsb"},
    composition=_PSP, junctions=("cjd", "cjs"), channel="ids", bulk=("iavl", "igidl"),
    thermal="sid", flicker="sfl",
    lib=("{root}/{pdk}/libs.tech/ngspice/models/cornerMOSlv.lib {corner}",
         "{root}/{pdk}/libs.tech/ngspice/models/cornerMOShv.lib {corner}",
         "{root}/{pdk}/libs.tech/ngspice/models/cornerRES.lib res_typ",
         "{root}/{pdk}/libs.tech/ngspice/models/cornerCAP.lib cap_typ"),
    mos_corner="mos_{corner}",
    spiceinit=("* IHP SG13G2: its compact models, loaded through OSDI (written by analog_sizing.pdk)\n"
               f"osdi '{_IHP_OSDI}/psp103.osdi'\n"
               f"osdi '{_IHP_OSDI}/psp103_nqs.osdi'\n"
               f"osdi '{_IHP_OSDI}/r3_cmc.osdi'\n"
               f"osdi '{_IHP_OSDI}/mosvar.osdi'\n"),
)

PDKS = {p.name: p for p in (SKY130, SG13G2)}
DEFAULT = SKY130


def get(name: str | None) -> Pdk:
    """A PDK by name (None: sky130A)."""
    if not name:
        return DEFAULT
    try:
        return PDKS[name]
    except KeyError:
        raise ValueError(f"PDK {name!r} is not known; known: {', '.join(PDKS)}") from None


def pdk_of(model: str) -> Pdk | None:
    """The PDK a transistor model belongs to, or None if it is no PDK's transistor."""
    for p in PDKS.values():
        if p.is_mos(model):
            return p
    return None


# ----------------------------------------------------------------------
# fixes a project can ask for: project.yaml's ``pdk_fixes:``
# ----------------------------------------------------------------------
#: ``xhigh_po_tc`` (sky130A) -- the xhigh_po resistor with its temperature
#: coefficients. The PDK gives the resistor's body a behavioural value,
#: ``r = {... v(t1,t2) ...}``, and puts tc1/tc2 on a ``.model`` card for it and
#: for the heads -- which ngspice 47 applies to neither: in SPICE an xhigh_po
#: resistor does not move with temperature at all (-1.5 %/10 C in silicon).
#: A later definition of the subcircuit cannot replace the PDK's (ngspice keeps
#: the first and spills the second's body into the netlist), so the fix is a copy
#: of the PDK's library, made from the container's PDK by :func:`fixed_library`,
#: whose body and heads carry their coefficients through ``temper`` -- which
#: ngspice re-evaluates in a temperature sweep. Everything else is the PDK's own
#: file. The body's tc1 is SkyWater's: -1.47e-3 at nominal, its 5e-7 term
#: multiplying a *deviation* of the sheet resistance (SkyWater's
#: sky130_fd_pr__res_xhigh_po.model.spice: ``-5e-7*..._var_mult*rsheet``, a
#: Monte Carlo variable of mean 0). open_pdks' combined library carries it as
#: ``-1.47e-3-5e-7*rs`` with the whole 2 kohm/sq, -2.47e-3 -- read here as a
#: conversion slip, kept as ``-5e-7*(rs - 2000)``. A deck built with the fix
#: carries ``.param asz_xhigh_po_tc=1``, by which the forward model applies the
#: same coefficients (``circuit.XHIGH_PO_TC``).
#:
#: ``pd2nw_rs0`` (sky130A) -- the pd2nw_11v0 diode without its series resistance.
#: Its card gives it ``rs_int = 600e-12`` (about 600 ohm at 1 um^2), an internal node
#: of ~1 fF: a femtosecond time constant. In a supply-ramp transient that diode
#: conducts while the supply passes 0.8-1.1 V (a self-biased reference's startup
#: diode, CS3), and ngspice's time step collapses to ~1e-15 s -- the run creeps for
#: hours (no option fixes it; rs = 0 runs in seconds). Neglecting it costs at most
#: 600 ohm x 0.1 uA = 60 uV; the forward model's diode (circuit.PDK_DIODES) has no
#: series resistance either. Several fixes combine into one library copy.
FIXES = ("xhigh_po_tc", "pd2nw_rs0")
XHIGH_PO_TC_PARAM = "asz_xhigh_po_tc"
#: where the fixed libraries are kept (made on first use; committed)
FIX_DIR = Path(__file__).resolve().parent / "models"

#: the edits to the PDK's models_resistors.spice, (original, fixed); each original
#: must occur exactly once
_XHIGH_PO_EDITS = (
    ("+ rbody = {rbody0*(1+sw_mm_sky130_fd_pr__res_xhigh_po*mismatch_factor*MC_MM_SWITCH"
     "*AGAUSS(0,1.0,1)/sqrt(w*l*mult))}\n",
     "+ rbody = {rbody0*(1+sw_mm_sky130_fd_pr__res_xhigh_po*mismatch_factor*MC_MM_SWITCH"
     "*AGAUSS(0,1.0,1)/sqrt(w*l*mult))}\n"
     "* temperature coefficients of resbody and reshead (analog_sizing: applied below;\n"
     "* the body's tc1 as SkyWater's model source has it, -1.47e-3 at 2 kohm/sq)\n"
     "+ tcb1 = {-1.47e-3-5e-7*(sw_sky130_fd_pr__res_xhigh_po_rs-2000)}\n"
     "+ tcb2 = 2.7e-6\n"
     "+ tch1 = -4.3e-4\n"
     "+ tch2 = -1.3e-5\n"),
    ("rend1 r0 t1 reshead r = {rhead}\nrend2 t2 r1 reshead r = {rhead}\n",
     "rend1 r0 t1 r = {rhead*(1+tch1*(temper-25)+tch2*(temper-25)**2)}\n"
     "rend2 t2 r1 r = {rhead*(1+tch1*(temper-25)+tch2*(temper-25)**2)}\n"),
    ("rbody t1 t2 resbody r = {rbody*(1-bp2",
     "rbody t1 t2 r = {rbody*(1+tcb1*(temper-25)+tcb2*(temper-25)**2)*(1-bp2"),
)


#: the pd2nw_11v0 subcircuit's series resistance, (original, fixed), inside that subcircuit only
_PD2NW_HEAD = ".subckt  sky130_fd_pr__diode_pd2nw_11v0 a c mult=1"
_PD2NW_EDIT = (".param  rs_int = {600*1e-12}",
               ".param  rs_int = {0*1e-12}\n* analog_sizing (pd2nw_rs0): series resistance removed -- "
               "its femtosecond node stalls ngspice's transients")


def _fix_resistors(text: str) -> str:
    for old, new in _XHIGH_PO_EDITS:
        if text.count(old) != 1:
            raise RuntimeError("PDK fix xhigh_po_tc: the PDK's models_resistors.spice has changed "
                               f"(expected once: {old.splitlines()[0]!r})")
        text = text.replace(old, new)
    return text


def _fix_diodes(text: str) -> str:
    i = text.find(_PD2NW_HEAD)
    j = text.find(".ends", i)
    old, new = _PD2NW_EDIT
    if i < 0 or j < 0 or text[i:j].count(old) != 1:
        raise RuntimeError("PDK fix pd2nw_rs0: the PDK's models_diodes.spice has changed "
                           f"(expected {old!r} once inside {_PD2NW_HEAD!r})")
    return text[:i] + text[i:j].replace(old, new) + text[j:]


#: what each fix edits: the library file it swaps, and the edit
_FIX_FILES = {"xhigh_po_tc": ("continuous/models_resistors.spice", "models_resistors", _fix_resistors),
              "pd2nw_rs0": ("continuous/models_diodes.spice", "models_diodes", _fix_diodes)}


def fixed_library(fixes, container, pdk: str = "sky130A",
                  model_library: str = "combined/sky130.lib.spice") -> Path:
    """The host path of the model library with ``fixes`` applied (one fix or several;
    ``.lib <it> <corner>`` in place of the PDK's), made from the container's PDK the
    first time: the PDK's library with its includes made absolute, and each fixed
    model file (a copy of the PDK's, edited) beside it."""
    import re

    fixes = (fixes,) if isinstance(fixes, str) else tuple(sorted(set(fixes)))
    for fix in fixes:
        if fix not in FIXES:
            raise ValueError(f"unknown PDK fix {fix!r}; known: {', '.join(FIXES)}")
    if pdk != "sky130A":
        raise ValueError(f"PDK fixes {list(fixes)} are for sky130A, not {pdk}")
    tag = "_".join(fixes)
    lib = FIX_DIR / f"{pdk}_{tag}.lib.spice"
    copies = {_FIX_FILES[f][0]: FIX_DIR / f"{pdk}_{_FIX_FILES[f][1]}_{f}.spice" for f in fixes}
    if lib.is_file() and all(c.is_file() for c in copies.values()):
        return lib
    root = f"$PDK_ROOT/{pdk}/libs.tech/" + model_library.rsplit("/", 1)[0]
    lib_text = container.run_script(f"cat {root}/{model_library.rsplit('/', 1)[-1]}").stdout
    head = (f"* {pdk}'s {model_library} with analog_sizing's PDK fixes {list(fixes)} (pdk.py: FIXES):\n"
            f"* made from the container's PDK by analog_sizing.pdk.fixed_library -- do not edit.\n")
    FIX_DIR.mkdir(parents=True, exist_ok=True)
    for f in fixes:                       # each fixed file once, shared by every library using it
        src, _, edit = _FIX_FILES[f]
        if not copies[src].is_file():
            text = edit(container.run_script(f"cat {root}/{src}").stdout)
            copies[src].write_text(f"* {pdk}'s {src} with analog_sizing's PDK fix {f!r} (pdk.py: FIXES):\n"
                                   f"* made from the container's PDK by analog_sizing.pdk.fixed_library -- do not edit.\n"
                                   + text, encoding="utf-8", newline="\n")
    swapped = set()

    def include(m):
        if m.group(1) in copies:
            swapped.add(m.group(1))
            return f".include {copies[m.group(1)].name}"
        return f".include {root}/{m.group(1)}"

    lib_text = re.sub(r"^\.include\s+(\S+)", include, lib_text, flags=re.M | re.I)
    if swapped != set(copies):
        raise RuntimeError(f"PDK fixes {list(fixes)}: the PDK's library includes none of "
                           f"{sorted(set(copies) - swapped)}")
    lib.write_text(head + lib_text, encoding="utf-8", newline="\n")
    return lib
