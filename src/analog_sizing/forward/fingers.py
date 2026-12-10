"""The finger plan: how each transistor is drawn -- ``nf`` fingers to an
instance, ``m`` instances (rows) -- decided from its total width and length,
so the layout is compact and the model and SPICE simulate what will be laid out.

Why the model needs it. sky130's cards (BSIM4, binned in width) see a *finger*:
ngspice bins and scales by W/nf, so 8 fingers of 20 um are 8 copies of a 20 um
transistor, not one of 160 um -- across a bin edge that is 24 % of current (a
1.8 V nfet, 8 x 1 um against 1 x 8 um). And fingers share diffusion: an inner
strip serves two gates, so the junctions shrink -- at 8 fingers the drain's to
40 %, the source's to 60 %. The plan fixes both before any simulation, and the
model looks every transistor up at its finger width and with its strips
(:class:`Fingers`); the decks the flow writes carry the same nf and m.

The rule, per transistor (``auto``):

1. **Square.** One row of nf fingers, its length nf (L + sd) + sd as close as can
   be to ``aspect`` times its height W/nf (sd: one contacted source/drain strip).
2. **Finger width in range.** W/nf inside ``finger_w``: a wide, short device
   takes more fingers than the square would give, a narrow one fewer (down to 1).
3. **Even.** Beyond one finger, an even count: the drain sits inside (shared by
   two fingers each), both outer strips are source, and a pair interdigitates.
4. **Rows.** A row that the finger width limit leaves more than ``max_aspect``
   times longer than tall folds into m rows (instances) of nf fingers each --
   at most one row per finger: a single finger stays one instance, since cutting
   it into narrower parallel ones leaves its block as tall and can take it under
   the PDK's minimum width.
5. **Matched devices alike.** A group's transistors of one width are planned
   identically; one of another width (a ratio) takes the group's first device's
   finger width as its unit, and the nearest whole number of fingers.

``drawn`` keeps each transistor's drawn nf and m (its finger width follows W);
``single`` is the plan before this one -- one finger, as few instances as the
model bins allow.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

#: one contacted source/drain strip along the channel, um: sky130's (and Xschem's,
#: and the lookup tables') 0.29 -- the length the drain and source areas use
SD_UM = 0.29
#: the widest single instance sky130's model bins cover (wmax 1.01 mm), um
MAX_INSTANCE_W = 1000.0
MODES = ("auto", "drawn", "single")


@dataclass
class Fingers:
    """nf (fingers per instance) and m (instances) of each transistor, arrays of
    one shape -- (N, M) for N points of M transistors, or a slice of them."""

    nf: np.ndarray
    m: np.ndarray

    @classmethod
    def ones(cls, shape) -> "Fingers":
        return cls(np.ones(shape), np.ones(shape))

    def __getitem__(self, idx) -> "Fingers":
        return Fingers(self.nf[idx], self.m[idx])

    def width(self, W):
        """The finger width of a transistor W wide in total."""
        return np.asarray(W, float) / (self.nf * self.m)

    def strips(self):
        """Drain and source diffusion strips of each instance (Xschem's rule: the
        drain takes the inner ones, the source both ends)."""
        return np.floor((self.nf + 1) / 2), np.floor((self.nf + 2) / 2)

    def shared(self, flip=None):
        """The fraction of the drain's and source's per-strip junction that
        sharing saves, against nf separate fingers: 1 - strips/nf, each (0 at one
        finger, 1/2 for the drain at any even count). ``flip``: where the device
        conducts with drain and source swapped, the oriented drain is the drawn
        source."""
        nd, ns = self.strips()
        sd, ss = 1.0 - nd / self.nf, 1.0 - ns / self.nf
        if flip is not None:
            flip = np.asarray(flip, bool)
            sd, ss = np.where(flip, ss, sd), np.where(flip, sd, ss)
        return sd, ss

    def copy(self) -> "Fingers":
        return Fingers(self.nf.copy(), self.m.copy())


@dataclass(frozen=True)
class FingerRules:
    """``design: fingers:`` in project.yaml (defaults: ``auto``, fingers 1-20 um)."""

    mode: str = "auto"
    finger_w: tuple[float, float] = (1.0, 20.0)   # um
    aspect: float = 1.0                           # a block's length over its height
    max_aspect: float = 3.0                       # a row longer than this folds into rows
    even: bool = True
    sd: float = SD_UM
    #: per transistor: (nf, m) the plan must use
    fixed: dict = field(default_factory=dict)

    def __post_init__(self):
        if self.mode not in MODES:
            raise ValueError(f"fingers: mode {self.mode!r} is not one of {', '.join(MODES)}")
        lo, hi = self.finger_w
        if not 0 < lo <= hi:
            raise ValueError(f"fingers: finger_w {list(self.finger_w)} must be 0 < lo <= hi (um)")

    @classmethod
    def from_yaml(cls, data, default_mode: str = "auto", sd: float = SD_UM) -> "FingerRules":
        """From project.yaml's ``design: fingers:`` -- a mode (``fingers: drawn``)
        or a mapping; absent, ``default_mode``. ``sd``: the PDK's strip, unless given."""
        if data is None:
            return cls(mode=default_mode, sd=sd)
        if isinstance(data, str):
            return cls(mode=data, sd=sd)
        fixed = {}
        for cell, v in (data.get("fixed") or {}).items():
            nf, m = (v, 1) if isinstance(v, (int, float)) else v
            fixed[str(cell)] = (int(nf), int(m))
        return cls(mode=str(data.get("mode", "auto")),
                   finger_w=tuple(float(x) for x in data.get("finger_w", (1.0, 20.0))),
                   aspect=float(data.get("aspect", 1.0)), max_aspect=float(data.get("max_aspect", 3.0)),
                   even=bool(data.get("even", True)), sd=float(data.get("sd", sd)), fixed=fixed)

    def to_yaml(self) -> dict:
        return {"mode": self.mode, "finger_w": list(self.finger_w), "aspect": self.aspect,
                "max_aspect": self.max_aspect, "even": self.even, "sd": self.sd,
                **({"fixed": {c: list(v) for c, v in self.fixed.items()}} if self.fixed else {})}

    def describe(self) -> str:
        if self.mode == "drawn":
            return "as drawn (each transistor's nf and m kept; its finger width follows W)"
        if self.mode == "single":
            return "one finger per instance, as few instances as the model bins allow"
        lo, hi = self.finger_w
        return (f"auto: square blocks (length/height {self.aspect:g}), fingers {lo:g}-{hi:g} um"
                f"{', even counts' if self.even else ''}, rows beyond {self.max_aspect:g}:1"
                + (f"; fixed: {', '.join(f'{c} {v[0]}x{v[1]}' for c, v in self.fixed.items())}"
                   if self.fixed else ""))

    # -- the rule ---------------------------------------------------------
    def _rows(self, n, W, L):
        """n fingers in one row -> (nf, m): folded into rows if too long."""
        p = L + self.sd
        X, Y = n * p + self.sd, W / n
        m = np.where(X > self.max_aspect * self.aspect * Y,
                     np.clip(np.round(np.sqrt(X / (self.aspect * Y))), 1.0, np.maximum(n, 1.0)), 1.0)
        nf = np.ceil(n / m)
        if self.even:
            nf = np.where((nf > 1) & (m > 1) & (nf % 2 == 1), nf + 1, nf)
        return nf, m

    def plan_one(self, W, L):
        """(nf, m) of transistors W um wide in total, L long (arrays of one shape)."""
        W, L = np.broadcast_arrays(np.asarray(W, float), np.asarray(L, float))
        if self.mode == "single":
            m = np.maximum(1.0, np.ceil(W / MAX_INSTANCE_W))
            return np.ones(W.shape), m
        p, sd, a = L + self.sd, self.sd, self.aspect
        n_sq = (-sd + np.sqrt(sd * sd + 4.0 * p * a * W)) / (2.0 * p)
        lo = np.maximum(1.0, np.ceil(W / self.finger_w[1] - 1e-9))
        hi = np.maximum(lo, np.floor(W / self.finger_w[0] + 1e-9))
        f = np.floor(n_sq)
        cands = np.stack([np.ones(W.shape), f - 1, f, f + 1, f + 2, lo, lo + 1, hi - 1, hi])
        ok = (cands >= lo) & (cands <= hi) & (cands >= 1)
        if self.even:
            even_ok = ok & ((cands == 1) | (cands % 2 == 0))
            ok = np.where(even_ok.any(axis=0), even_ok, ok)    # no even count fits: any
        with np.errstate(all="ignore"):
            cost = np.abs(np.log((cands * p + sd) * cands / (a * W)))
        cost = np.where(ok, cost, np.inf)
        n = np.take_along_axis(cands, cost.argmin(axis=0)[None], axis=0)[0]
        return self._rows(n, W, L)

    def plan_unit(self, W, L, unit):
        """(nf, m) of transistors that match one of finger width ``unit``: the
        nearest whole number of its fingers."""
        n = np.maximum(1.0, np.round(np.asarray(W, float) / unit))
        return self._rows(n, W, L)


class FingerPlanner:
    """The plan for one circuit: its transistors (columns), which are matched
    (the design's groups), and how each is drawn."""

    def __init__(self, rules: FingerRules, cells, groups=(), drawn=None):
        #: per column, the schematic instance (a testbench's own device: "")
        self.rules = rules
        self.cells = list(cells)
        self.col = {c: k for k, c in enumerate(self.cells) if c}
        #: (first, [others]) column indices per group of matched transistors
        self.groups = []
        for g in groups:
            ks = [self.col[d] for d in g if d in self.col]
            if len(ks) > 1:
                self.groups.append((ks[0], ks[1:]))
        M = len(self.cells)
        self.drawn = drawn if drawn is not None else Fingers.ones(M)

    def plan(self, W, L) -> Fingers:
        """The fingers of N points: ``W`` (total, um) and ``L`` (um), each (N, M)."""
        W, L = np.asarray(W, float), np.asarray(L, float)
        N, M = W.shape
        out = Fingers(np.tile(self.drawn.nf, (N, 1)).astype(float), np.tile(self.drawn.m, (N, 1)).astype(float))
        r = self.rules
        if r.mode == "drawn":
            return out
        done = np.zeros(M, bool)
        for first, others in self.groups:
            if any(self.cells[k] in r.fixed for k in [first, *others]):
                continue
            nf, m = r.plan_one(W[:, first], L[:, first])
            out.nf[:, first], out.m[:, first] = nf, m
            unit = W[:, first] / (nf * m)
            for k in others:
                same = np.isclose(W[:, k], W[:, first], rtol=1e-9) & np.isclose(L[:, k], L[:, first])
                nk, mk = r.plan_unit(W[:, k], L[:, k], unit)
                out.nf[:, k], out.m[:, k] = np.where(same, nf, nk), np.where(same, m, mk)
            done[[first, *others]] = True
        for k, cell in enumerate(self.cells):
            if not cell:
                continue                         # the testbench's: as drawn
            if cell in r.fixed:
                out.nf[:, k], out.m[:, k] = r.fixed[cell]
            elif not done[k]:
                out.nf[:, k], out.m[:, k] = r.plan_one(W[:, k], L[:, k])
        return out


def footprint(W, L, nf, m, sd: float = SD_UM):
    """A transistor's block, um: (length along the channels, height) -- m rows of nf
    fingers, no guard ring or spacing."""
    wf = np.asarray(W, float) / (nf * m)
    return nf * (L + sd) + sd, m * wf


def geometry(W, nf, m, sd: float = SD_UM) -> dict[str, float]:
    """One instance's SPICE geometry as Xschem's sky130 symbols compute it, for a
    transistor W um wide in total drawn as m instances of nf fingers."""
    Wi = W / m
    wf = Wi / nf
    nd, ns = int((nf + 1) // 2), int((nf + 2) // 2)
    return {"W": Wi, "nf": int(nf), "ad": nd * wf * sd, "as": ns * wf * sd,
            "pd": 2 * nd * (wf + sd), "ps": 2 * ns * (wf + sd), "nrd": sd / Wi, "nrs": sd / Wi, "m": int(m)}
