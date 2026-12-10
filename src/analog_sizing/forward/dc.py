"""Level 1 -- the DC operating point, from the lookup tables.

Two modes share one Newton solver:

* **analysis** -- widths and every source value given (the circuit as drawn);
  unknowns are the node voltages and the branch currents of V sources,
  inductors and limiters. This is a DC operating point, with each transistor's
  current ``W * ID/W(L, VGS, VDS, VSB)`` from the tables instead of BSIM.

* **design** -- the gm/ID way round. Each group of matched transistors gets a
  gm/ID and an L instead of a width; each current gets a value. Added unknowns:
  one width per group, and the value of every source a current is solved
  through (``solve: V1``), and of every source that holds a node at a set
  voltage. Added equations: the group's first transistor sits at its gm/ID,
  each solved current is met, each pinned node is at its voltage. The widths, the bias voltages
  and every node voltage come out together, so drain-source voltages and body
  effect are exact rather than assumed -- the iteration Jespers & Murmann
  (Ex. 3.12) do by hand, done to convergence for any topology.

Each transistor is looked up at its *finger* width -- W / (nf m), from the
finger plan (:mod:`.fingers`) -- which is what sky130's binned cards see; its
current is the whole width's.

Everything is vectorised over design points; each point may have its own
lengths. A KCL residual is in units of the point's current scale, so the
tolerance is relative.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .bjt import bjt_table
from .circuit import GROUND, Circuit
from .fingers import Fingers
from .lut import table_at

VDS_FLOOR = 1e-9


def newton_step(Jac, f):
    """The least-squares Newton step ``-pinv(J) f`` for a batch of points, and
    which points have one. LAPACK's SVD can fail to converge on a badly scaled
    Jacobian (a design at an extreme of its space); then each point is tried on
    its own, and one that still fails has no step (NaN, ``False``): the caller
    drops it, and it ends unsolved."""
    try:
        return -np.einsum("nij,nj->ni", np.linalg.pinv(Jac), f), np.ones(len(Jac), bool)
    except np.linalg.LinAlgError:
        du = np.full(f.shape[:1] + Jac.shape[2:], np.nan)
        ok = np.zeros(len(Jac), bool)
        for i in range(len(Jac)):
            try:
                du[i] = -np.linalg.pinv(Jac[i]) @ f[i]
                ok[i] = True
            except np.linalg.LinAlgError:
                pass
        return du, ok


@dataclass
class Binding:
    """How design variables enter a circuit (design mode)."""

    #: per group: (mosfet indices, width ratios to the first -- (members,) or per point (N, members))
    groups: list[tuple[list[int], np.ndarray]]
    #: per solved current: (mosfet index whose |ID| is the target, source index solved)
    solved: list[tuple[int, int]] = field(default_factory=list)
    #: per set current: source index whose value is the current
    direct: list[int] = field(default_factory=list)
    #: per pinned node voltage: (node column, source index solved to hold it there)
    pinned: list[tuple[int, int]] = field(default_factory=list)
    #: per group: placed by its first member's current density ID/W, not gm/ID
    density: list[bool] = field(default_factory=list)


@dataclass
class OperatingPoint:
    """The solved DC state of N design points."""

    V: np.ndarray          # (N, nodes)
    J: np.ndarray          # (N, branches): V sources, inductors, limiters
    W: np.ndarray          # (N, M) um, total width of each transistor (x m)
    Li: np.ndarray         # (N, M) table length index
    src: np.ndarray        # (N, sources) DC value of every source
    vgs: np.ndarray        # (N, M) magnitudes, oriented as the device conducts
    vds: np.ndarray
    vsb: np.ndarray
    ids: np.ndarray        # (N, M) |ID|
    converged: np.ndarray  # (N,) bool
    residual: np.ndarray   # (N,) max scaled residual
    #: (N,) the equation furthest from met: "KCL <node>", "branch <element>",
    #: "gm/ID <group index>" or "current <transistor index>"
    worst: list = field(default_factory=list)
    #: (N, resistors) every resistor's value, where a design varies them; else None
    rval: np.ndarray | None = None
    #: (N, capacitors) every capacitor's value, where a design varies them; else None
    #: (set on a solved point; the DC solve itself never needs it)
    cval: np.ndarray | None = None
    #: (N, M) each transistor's fingers per instance and instances (the finger plan)
    nf: np.ndarray | None = None
    m: np.ndarray | None = None

    @property
    def fingers(self) -> Fingers:
        return Fingers(self.nf, self.m) if self.nf is not None else Fingers.ones(self.W.shape)


class Network:
    """A circuit's DC equations."""

    def __init__(self, circuit: Circuit, corner: str = "tt"):
        self.c = circuit
        self.nodes = circuit.nodes
        self.ix = {n: i for i, n in enumerate(self.nodes)}
        self.mos = circuit.mosfets
        #: the process corner the transistors' tables are at (:meth:`at_corner`)
        self.corner = corner
        #: at the deck's temperature: the tables' currents over temperature, where swept
        self.tables = [table_at(m.model, circuit.temp_c, corner) for m in self.mos]
        self.pol = np.array([m.polarity for m in self.mos], dtype=float)
        #: per transistor, the model card's flicker exponent; set by the model
        self.flicker_exponent = np.ones(len(self.mos))
        #: the width characterization (:class:`.characterize.DeviceTables`): the VGS
        #: shift and gds factor that make the W = W_tab tables describe a
        #: transistor of width W. None: the tables as they are.
        self.devices = None
        self.vsrc = [i for i, s in enumerate(circuit.sources) if s.kind == "V"]
        self.isrc = [i for i, s in enumerate(circuit.sources) if s.kind == "I"]
        self.inductors = [p for p in circuit.passives if p.kind == "L"]
        self.resistors = [p for p in circuit.passives if p.kind == "R"]
        #: capacitors: no DC role; their values matter to the small-signal network only
        self.capacitors = [p for p in circuit.passives if p.kind == "C"]
        self.limiters = circuit.limiters
        #: bipolar transistors: their tables, read at the deck's temperature
        self.bjts = circuit.bjts
        self.bjt_tables = [bjt_table(q.model) for q in self.bjts]
        self.temp_c = circuit.temp_c
        # branch order: V sources, inductors, limiters
        self.nb = len(self.vsrc) + len(self.inductors) + len(self.limiters)
        self.n = len(self.nodes)
        rails = [abs(s.dc) for s in circuit.sources if s.kind == "V"]
        self.vmax = max(rails) if rails else 1.8
        self._stamps()

    # -- the network as matrices ---------------------------------------
    def _node(self, node: str) -> int:
        """Column of a node in V extended by one ground column (index n)."""
        return self.n if node == GROUND else self.ix[node]

    def _stamps(self) -> None:
        """Everything about the topology Newton needs, once: each transistor's
        terminal columns, its KCL incidence, its Jacobian stamp per terminal, the
        transistors of each device type, and the linear elements as matrices."""
        n, M, nb = self.n, len(self.mos), self.nb
        self.term = np.array([[self._node(x) for x in (m.d, m.g, m.s, m.b)] for m in self.mos],
                             dtype=int).reshape(M, 4)
        A = np.zeros((M, n + 1))                  # i_ds leaves the drain, enters the source
        A[np.arange(M), self.term[:, 0]] += 1.0
        A[np.arange(M), self.term[:, 2]] -= 1.0
        self.A = A[:, :n]
        onehot = [np.eye(n + 1)[self.term[:, t]][:, :n] for t in range(4)]
        #: d(KCL)/dV of i_ds's derivative with respect to each terminal t: (M, n, n)
        self.P = [self.A[:, :, None] * onehot[t][:, None, :] for t in range(4)]
        # the drain-to-bulk current (tables with ISUB): it leaves whichever of drain
        # and source conducts as the drain, and enters the bulk
        Adb = np.zeros((M, n + 1))
        Adb[np.arange(M), self.term[:, 0]] += 1.0
        Adb[np.arange(M), self.term[:, 3]] -= 1.0
        Asb = np.zeros((M, n + 1))
        Asb[np.arange(M), self.term[:, 2]] += 1.0
        Asb[np.arange(M), self.term[:, 3]] -= 1.0
        self.Adb, self.Asb = Adb[:, :n], Asb[:, :n]
        self.Pdb = [self.Adb[:, :, None] * onehot[t][:, None, :] for t in range(4)]
        self.Psb = [self.Asb[:, :, None] * onehot[t][:, None, :] for t in range(4)]
        types: dict[str, list[int]] = {}
        for k, m in enumerate(self.mos):
            types.setdefault(m.model, []).append(k)
        self.types = [(model, self.tables[ks[0]], np.array(ks)) for model, ks in types.items()]
        self.isub_types = [(model, t, ks) for model, t, ks in self.types if t.has_isub]

        # linear elements: KCL in amps, branch equations in volts
        self.G = np.zeros((n + 1, n + 1))         # resistors
        for p in self.resistors:
            a, b = self._node(p.a), self._node(p.b)
            for r, c, v in ((a, a, 1), (b, b, 1), (a, b, -1), (b, a, -1)):
                self.G[r, c] += v / p.value
        self.G = self.G[:n, :n]
        self.Si = np.zeros((len(self.c.sources), n + 1))   # current sources into KCL
        for si in self.isrc:
            s = self.c.sources[si]
            self.Si[si, self._node(s.pos)] += 1.0
            self.Si[si, self._node(s.neg)] -= 1.0
        self.Si = self.Si[:, :n]
        self.Mb = np.zeros((n + 1, nb))           # branch currents into KCL
        self.Bv = np.zeros((nb, n + 1))           # branch equations' linear dependence on V
        self.Bs = np.zeros((nb, len(self.c.sources)))   # ... and on source values
        pairs = ([(self.c.sources[si].pos, self.c.sources[si].neg) for si in self.vsrc]
                 + [(p.a, p.b) for p in self.inductors] + [(lim.outp, lim.outn) for lim in self.limiters])
        for b, (pos, neg) in enumerate(pairs):
            self.Mb[self._node(pos), b] += 1.0
            self.Mb[self._node(neg), b] -= 1.0
            self.Bv[b, self._node(pos)] += 1.0
            self.Bv[b, self._node(neg)] -= 1.0
        for b, si in enumerate(self.vsrc):
            self.Bs[b, si] = -1.0
        self.Mb, self.Bv = self.Mb[:n], self.Bv[:, :n]
        self.lim_rows = len(self.vsrc) + len(self.inductors)
        self.lim_in = [(self._node(lim.inp), self._node(lim.inn)) for lim in self.limiters]
        # resistors' incidence (a minus b), for values a design varies point by point
        Rinc = np.zeros((len(self.resistors), n + 1))
        for r, p in enumerate(self.resistors):
            Rinc[r, self._node(p.a)] += 1.0
            Rinc[r, self._node(p.b)] -= 1.0
        self.Rinc = Rinc[:, :n]
        self.r0 = np.array([p.value for p in self.resistors], dtype=float)
        #: each resistor's value at this network's temperature, over its value at its tnom
        self.rscale = np.ones(len(self.resistors))
        self._resistor_temperature(self.temp_c)
        # bipolars: terminal columns (c, b, e), and per terminal its incidence
        K = len(self.bjts)
        self.qterm = np.array([[self._node(x) for x in (q.c, q.b, q.e)] for q in self.bjts],
                              dtype=int).reshape(K, 3)
        self.qpol = np.array([q.polarity for q in self.bjts], dtype=float)
        self.qm = np.array([q.m for q in self.bjts], dtype=float)
        self.Q = [np.eye(n + 1)[self.qterm[:, t]][:, :n] for t in range(3)]      # (K, n) each
        qtypes: dict[str, list[int]] = {}
        for k, q in enumerate(self.bjts):
            qtypes.setdefault(q.model, []).append(k)
        self.qtypes = [(self.bjt_tables[ks[0]], np.array(ks)) for ks in qtypes.values()]
        # junction diodes: incidence (anode minus cathode), saturation currents, n
        self.diodes = self.c.diodes
        Dinc = np.zeros((len(self.diodes), n + 1))
        for k, dd in enumerate(self.diodes):
            Dinc[k, self._node(dd.a)] += 1.0
            Dinc[k, self._node(dd.c)] -= 1.0
        self.Dinc = Dinc[:, :n]
        self.d_is = np.array([dd.i_s for dd in self.diodes], dtype=float)
        self.d_n = np.array([dd.n for dd in self.diodes], dtype=float)

    # -- helpers -------------------------------------------------------
    def _v(self, V: np.ndarray, node: str) -> np.ndarray:
        return np.zeros(V.shape[0]) if node == GROUND else V[:, self.ix[node]]

    def _add(self, F: np.ndarray, node: str, value: np.ndarray) -> None:
        if node != GROUND:
            F[:, self.ix[node]] += value

    def terminal(self, V, k):
        """|VGS|, |VDS|, |VSB| of transistor k as it conducts, and +1/-1 for its
        orientation (-1: drain and source have swapped roles)."""
        m, p = self.mos[k], self.pol[k]
        vd, vg, vs, vb = (self._v(V, x) for x in (m.d, m.g, m.s, m.b))
        vgs, vds, vsb = p * (vg - vs), p * (vd - vs), p * (vs - vb)
        flip = vds < 0
        vgs = np.where(flip, vgs - vds, vgs)
        vsb = np.where(flip, vsb + vds, vsb)
        vds = np.abs(vds)
        return vgs, vds, vsb, np.where(flip, -1.0, 1.0)

    def at_temperature(self, temp_c: float) -> "Network":
        """The same network at another temperature: the bipolars' tables read
        there, and the transistors' currents (and their width shift) too, where
        their tables were swept over temperature, and every resistor at its
        temperature coefficients."""
        import copy

        n2 = copy.copy(self)
        n2.temp_c = float(temp_c)
        n2.tables = [table_at(m.model, temp_c, self.corner) for m in self.mos]
        n2.types = [(model, n2.tables[ks[0]], ks) for model, _, ks in self.types]
        n2.isub_types = [(model, t, ks) for model, t, ks in n2.types if t.has_isub]
        n2._resistor_temperature(temp_c)
        return n2

    def at_corner(self, corner: str) -> "Network":
        """The same network at another process corner: every transistor read from
        that corner's table (at this network's temperature). The width
        characterization is the model's to install (it is per corner too);
        resistors, capacitors and bipolars stay as they are -- sky130's MOS
        corners (tt/ss/ff/sf/fs) keep the nominal passives."""
        import copy

        n2 = copy.copy(self)
        n2.corner = corner
        n2.tables = [table_at(m.model, self.temp_c, corner) for m in self.mos]
        n2.types = [(model, n2.tables[ks[0]], ks) for model, _, ks in self.types]
        n2.isub_types = [(model, t, ks) for model, t, ks in n2.types if t.has_isub]
        n2.devices = None
        return n2

    def _resistor_temperature(self, temp_c: float) -> None:
        """Put every resistor at ``temp_c``: R (1 + tc1 dT + tc2 dT^2), dT from its
        tnom (a resistor's value is its value at tnom) -- the conductance matrix,
        and :attr:`rscale` for the values a design sets."""
        dT = np.array([float(temp_c) - p.tnom for p in self.resistors], dtype=float)
        s = np.array([1.0 + p.tc1 * d + p.tc2 * d * d for p, d in zip(self.resistors, dT)], dtype=float)
        if not self.resistors or np.allclose(s, self.rscale):
            return
        base = self.r0 / self.rscale                      # the 27 C values
        dg = 1.0 / (base * s) - 1.0 / self.r0
        self.G = self.G + self.Rinc.T @ (dg[:, None] * self.Rinc)
        self.r0 = base * s
        self.rscale = s

    def drawn_fingers(self) -> Fingers:
        """Every transistor's fingers and instances as drawn, (M,)."""
        return Fingers(np.array([float(m.nf) for m in self.mos]), np.array([float(m.m) for m in self.mos]))

    @staticmethod
    def _wf(W, fingers):
        return W if fingers is None else fingers.width(W)

    def shift(self, k, W, Li, vgs, vds, vsb, fingers=None):
        """Transistor k's VGS shift at total width W drawn as ``fingers`` (its
        column; None: one finger) -- 0 without a characterization."""
        if self.devices is None:
            return 0.0
        return self.devices.dvth(self.mos[k].model, self._wf(W, fingers), self.tables[k].lengths[Li],
                                 vgs, vds, vsb, self.temp_c)

    def factor(self, k, q, W, Li, vgs, vds, vsb, fingers=None, flip=None):
        """Transistor k's quantity q (GDS, CGS, ...) over the table's, at total
        width W drawn as ``fingers``: measured on one finger, and for Cdd and Css
        less the junction that shared strips save (``flip``: where the device
        conducts reversed, so its oriented drain is the drawn source)."""
        if self.devices is None:
            return 1.0
        model, L = self.mos[k].model, self.tables[k].lengths[Li]
        wf = self._wf(W, fingers)
        f = self.devices.factor(model, q, wf, L, vgs, vds, vsb)
        if fingers is not None and q in ("CDD", "CSS"):
            saved = fingers.shared(flip)[0 if q == "CDD" else 1]
            j = self.devices.junction(model, "JD" if q == "CDD" else "JS", wf, L, vgs, vds, vsb)
            f = f * (1.0 - saved * j)
        return f

    def terminals(self, V):
        """The four terminal voltages of every transistor, each (N, M)."""
        Vx = np.concatenate([V, np.zeros((V.shape[0], 1))], axis=1)
        return [Vx[:, self.term[:, t]] for t in range(4)]

    def _oriented(self, vd, vg, vs, vb, cols=slice(None)):
        p = self.pol[cols]
        vgs, vds, vsb = p * (vg - vs), p * (vd - vs), p * (vs - vb)
        flip = vds < 0
        return (np.where(flip, vgs - vds, vgs), np.abs(vds), np.where(flip, vsb + vds, vsb),
                np.where(flip, -1.0, 1.0))

    def currents(self, vd, vg, vs, vb, W, Li, fingers=None):
        """Every transistor at once, from its terminal voltages (each (N, M)):
        the signed current drain -> source, and |ID|. One table read per device type."""
        vgs, vds, vsb, orient = self._oriented(vd, vg, vs, vb)
        mag = np.empty(W.shape)
        wf = self._wf(W, fingers)
        for model, t, ks in self.types:
            w, li, g, d, b = W[:, ks], Li[:, ks], vgs[:, ks], vds[:, ks], vsb[:, ks]
            if self.devices is not None:
                g = g - self.devices.dvth(model, wf[:, ks], t.lengths[li], g, d, b, self.temp_c)
            mag[:, ks] = w * t.current_density(li, g, np.maximum(d, VDS_FLOOR), b)
        return self.pol * orient * mag, mag

    def bulk_currents(self, vd, vg, vs, vb, W, Li, fingers=None):
        """The drain-to-bulk current of every transistor whose table has one
        (impact ionization, GIDL), signed as it leaves its node for the bulk: from
        the drain (``idb``), or from the source where the two have swapped roles
        (``isb``). Each (N, M); zero for the rest."""
        idb, isb = np.zeros(W.shape), np.zeros(W.shape)
        if not self.isub_types:
            return idb, isb
        vgs, vds, vsb, orient = self._oriented(vd, vg, vs, vb)
        wf = self._wf(W, fingers)
        for model, t, ks in self.isub_types:
            w, li, g, d, b = W[:, ks], Li[:, ks], vgs[:, ks], vds[:, ks], vsb[:, ks]
            if self.devices is not None:
                g = g - self.devices.dvth(model, wf[:, ks], t.lengths[li], g, d, b, self.temp_c)
            i = self.pol[ks] * w * t.isub_density(li, g, np.maximum(d, VDS_FLOOR), b)
            fwd = orient[:, ks] > 0
            idb[:, ks] = np.where(fwd, i, 0.0)
            isb[:, ks] = np.where(fwd, 0.0, i)
        return idb, isb

    def mos_kcl(self, v, W, Li, fingers=None):
        """The transistors' KCL contribution (amps leaving each node), (N, n), and
        their (signed i_ds, |ID|, idb, isb)."""
        i_ds, mag = self.currents(*v, W, Li, fingers)
        F = i_ds @ self.A
        idb, isb = self.bulk_currents(*v, W, Li, fingers)
        if self.isub_types:
            F = F + idb @ self.Adb + isb @ self.Asb
        return F, (i_ds, mag, idb, isb)

    def gm_ids(self, vd, vg, vs, vb, W, Li, ks, fingers=None):
        """gm/ID of transistors ks (terminal voltages, W and fingers given for those only)."""
        vgs, vds, vsb, _ = self._oriented(vd, vg, vs, vb, ks)
        out = np.empty(vgs.shape)
        for j, k in enumerate(ks):
            g = vgs[:, j] - self.shift(k, W[:, j], Li[:, j], vgs[:, j], vds[:, j], vsb[:, j],
                                       None if fingers is None else fingers[:, j])
            out[:, j] = self.tables[k].gm_id(Li[:, j], g, np.maximum(vds[:, j], VDS_FLOOR), vsb[:, j])
        return out

    # -- bipolars ------------------------------------------------------
    def bjt_voltages(self, V):
        """Every bipolar's oriented (VBE, VBC), each (N, K)."""
        Vx = np.concatenate([V, np.zeros((V.shape[0], 1))], axis=1)
        vc, vb, ve = (Vx[:, self.qterm[:, t]] for t in range(3))
        return self.qpol * (vb - ve), self.qpol * (vb - vc)

    def _bjt_currents(self, vc, vb, ve):
        """Currents into each bipolar's (c, b, e) from its node -- i.e. leaving
        the node -- from its terminal voltages, (N, K, 3); and (IC, IB) oriented."""
        vbe, vbc = self.qpol * (vb - ve), self.qpol * (vb - vc)
        ic, ib = np.zeros(vbe.shape), np.zeros(vbe.shape)
        for t, ks in self.qtypes:
            a, b = t.currents(vbe[:, ks], vbc[:, ks], self.temp_c)
            ic[:, ks], ib[:, ks] = a * self.qm[ks], b * self.qm[ks]
        p = self.qpol
        return np.stack([p * ic, p * ib, -p * (ic + ib)], axis=-1), (ic, ib)

    #: a diode's exponential turns linear above this current (A), so a far Newton
    #: start cannot overflow it
    DIODE_I_LIN = 1e-2

    def diode_currents(self, V):
        """Every diode's current, anode to cathode, and its conductance, (N, D) each."""
        vt = 8.617333e-5 * (self.temp_c + 273.15)
        x = (V @ self.Dinc.T) / (self.d_n * vt)
        xl = np.log(self.DIODE_I_LIN / self.d_is)            # where the exponential turns linear
        e = np.exp(np.minimum(x, xl))
        i = self.d_is * (e * (1.0 + np.maximum(x - xl, 0.0)) - 1.0)
        return i, self.d_is * e / (self.d_n * vt)

    def nonlinear_kcl(self, V, jac=False):
        """The bipolars' and diodes' KCL contribution (amps leaving each node), and
        with ``jac`` its Jacobian (N, n, n)."""
        if not self.diodes:
            return self.bjt_kcl(V, jac)
        i, g = self.diode_currents(V)
        Fd = i @ self.Dinc
        if not jac:
            return self.bjt_kcl(V) + Fd
        Fq, Jq = self.bjt_kcl(V, jac=True)
        return Fq + Fd, Jq + np.einsum("nk,ki,kj->nij", g, self.Dinc, self.Dinc)

    def bjt_kcl(self, V, jac=False):
        """The bipolars' KCL contribution (amps leaving each node), (N, n), and
        with ``jac`` its Jacobian (N, n, n), stamped per terminal."""
        N = V.shape[0]
        if not self.bjts:
            return (np.zeros((N, self.n)), np.zeros((N, self.n, self.n))) if jac else np.zeros((N, self.n))
        Vx = np.concatenate([V, np.zeros((N, 1))], axis=1)
        v = [Vx[:, self.qterm[:, t]] for t in range(3)]
        I0, _ = self._bjt_currents(*v)
        F = sum(I0[:, :, s] @ self.Q[s] for s in range(3))
        if not jac:
            return F
        h = 1e-6
        Jq = np.zeros((N, self.n, self.n))
        for t in range(3):
            vp = list(v)
            vp[t] = v[t] + h
            dI = (self._bjt_currents(*vp)[0] - I0) / h          # (N, K, 3)
            for s in range(3):
                # row: terminal s's node; column: terminal t's node
                Jq += np.einsum("nk,ki,kj->nij", dI[:, :, s], self.Q[s], self.Q[t])
        return F, Jq

    def device_currents(self, V, W, Li, fingers=None):
        """|ID| of every transistor, and the signed current from drain to source."""
        i_ds, mag = self.currents(*self.terminals(V), W, Li, fingers)
        return mag, i_ds

    @staticmethod
    def limit_out(lim, vd):
        """XSPICE limit, with a smooth (tanh) clip so Newton keeps a slope."""
        mid, half = 0.5 * (lim.lo + lim.hi), 0.5 * (lim.hi - lim.lo)
        x = lim.gain * (vd + lim.in_offset)
        return lim.out_offset + mid + half * np.tanh((x - mid) / half)

    @staticmethod
    def limit_slope(lim, vd):
        mid, half = 0.5 * (lim.lo + lim.hi), 0.5 * (lim.hi - lim.lo)
        x = lim.gain * (vd + lim.in_offset)
        return lim.gain / np.cosh((x - mid) / half) ** 2

    # -- residuals -----------------------------------------------------
    def _linear(self, V, J, src):
        """KCL (amps) and branch equations of everything but the transistors."""
        F = V @ self.G.T + src @ self.Si + J @ self.Mb.T
        B = V @ self.Bv.T + src @ self.Bs.T
        if self.limiters:
            Vx = np.concatenate([V, np.zeros((V.shape[0], 1))], axis=1)
            for j, lim in enumerate(self.limiters):
                a, b = self.lim_in[j]
                B[:, self.lim_rows + j] -= self.limit_out(lim, Vx[:, a] - Vx[:, b])
        return F, B

    def residual(self, V, J, W, Li, src, iscale, fingers=None):
        """KCL and branch equations, KCL divided by the current scale."""
        Fm, _ = self.mos_kcl(self.terminals(V), W, Li, fingers)
        F, B = self._linear(V, J, src)
        return np.concatenate([(F + Fm + self.nonlinear_kcl(V)) / iscale[:, None], B], axis=1)

    # -- initial guess -------------------------------------------------
    def initial_voltages(self, src, vgs_guess):
        """A DC walk good enough to start Newton: rails and sources first, then
        transistors (a gate fixes its source, a diode its drain), wires, and
        mid-rail for whatever is left."""
        N = src.shape[0]
        known: dict[str, np.ndarray] = {GROUND: np.zeros(N)}
        for _ in range(4 * (self.n + 1)):
            grew = False
            for si in self.vsrc:
                s = self.c.sources[si]
                if s.pos in known and s.neg not in known:
                    known[s.neg] = known[s.pos] - src[:, si]; grew = True
                elif s.neg in known and s.pos not in known:
                    known[s.pos] = known[s.neg] + src[:, si]; grew = True
            for p in self.inductors + self.resistors:
                for a, b in ((p.a, p.b), (p.b, p.a)):
                    if a in known and b not in known:
                        known[b] = known[a]; grew = True
            for lim in self.limiters:
                if lim.inn in known and lim.inp not in known:
                    known[lim.inp] = known[lim.inn]; grew = True
                if lim.outn in known and lim.outp not in known:
                    known[lim.outp] = known[lim.outn] + 0.5 * (lim.lo + lim.hi); grew = True
            for k, m in enumerate(self.mos):
                p, v = self.pol[k], vgs_guess[:, k]
                if m.g in known and m.s not in known and m.g != m.d:
                    known[m.s] = known[m.g] - p * v; grew = True
                if m.d == m.g and m.s in known and m.d not in known:
                    known[m.d] = known[m.s] + p * v; grew = True
            for k, q in enumerate(self.bjts):           # an emitter one VBE from its base
                if q.b in known and q.e not in known:
                    known[q.e] = known[q.b] - self.qpol[k] * 0.65; grew = True
            if not grew:
                break
        V = np.full((N, self.n), 0.5 * self.vmax)
        for node, value in known.items():
            if node != GROUND:
                V[:, self.ix[node]] = value
        return V

    # -- Newton --------------------------------------------------------
    def resistor_values(self, cells: dict[str, np.ndarray], N: int) -> np.ndarray | None:
        """Every resistor's value (N, R), those of the DUT cells given set per point
        (every copy of the circuit alike); None when none is given."""
        if not cells:
            return None
        rv = np.tile(self.r0, (N, 1))
        for r, p in enumerate(self.resistors):
            if p.cell in cells:
                rv[:, r] = cells[p.cell]
        return rv

    def capacitor_values(self, cells: dict[str, np.ndarray], N: int) -> np.ndarray | None:
        """Every capacitor's value (N, C), those of the DUT cells given set per point;
        None when none is given."""
        if not cells:
            return None
        cv = np.tile(np.array([p.value for p in self.capacitors], dtype=float), (N, 1))
        for j, p in enumerate(self.capacitors):
            if p.cell in cells:
                cv[:, j] = cells[p.cell]
        return cv

    #: gmin stepping: the shunt every node starts with (S), where the ramp ends,
    #: and the largest and smallest factor one step cuts it by
    GMIN_START, GMIN_END, GMIN_FACTOR, GMIN_FACTOR_MIN = 1e-3, 1e-12, 10.0, 1.01

    def solve_gmin_stepped(self, *, Li, W, src, iscale=None, rval=None, fingers=None) -> "OperatingPoint":
        """Analysis mode by gmin stepping, as SPICE does when its Newton fails: a
        conductance from every node to ground, at first large enough that every
        node sits near ground and Newton cannot miss, then cut step by step --
        by 10x where a step converges, by its square root where one does not --
        each step started from the last; and last the circuit without it.

        Where every transistor is in deep subthreshold, the nodes between them
        all but float and the Jacobian is singular. Source stepping stalls
        there (CS3's reference, at VDD ~ 0.6 V); the shunt carries Newton
        through, until the circuit's own startup path (CS3's diode) has it
        running. Slower: the last retry for points nothing else solves. Points
        it cannot carry to the end come back unconverged."""
        N = Li.shape[0]
        src = np.asarray(src, dtype=float)
        iscale = np.full(N, 1e-5) if iscale is None else np.asarray(iscale, dtype=float)

        def solve(rows, gmin, V0=None):
            return self.solve(Li=Li[rows], W=W[rows], src=src[rows], iscale=iscale[rows],
                              rval=None if rval is None else rval[rows],
                              fingers=None if fingers is None else fingers[rows], V0=V0, gmin=gmin)

        g = np.full(N, self.GMIN_START)
        factor = np.full(N, self.GMIN_FACTOR)
        op = solve(np.arange(N), g)
        V = op.V.copy()
        live = op.converged.copy()                  # points still on the ramp
        while True:
            rows = np.flatnonzero(live & (g > self.GMIN_END))
            if rows.size == 0:
                break
            nxt = np.maximum(g[rows] / factor[rows], self.GMIN_END)
            step = solve(rows, nxt, V[rows])
            ok, bad = rows[step.converged], rows[~step.converged]
            g[ok], V[ok] = nxt[step.converged], step.V[step.converged]
            factor[ok] = np.minimum(factor[ok] ** 2, self.GMIN_FACTOR)
            factor[bad] = np.sqrt(factor[bad])
            live[bad] = factor[bad] > self.GMIN_FACTOR_MIN
        return solve(np.arange(N), None, V)

    def solve(self, *, Li, W=None, src, binding: Binding | None = None, gm_id=None,
              targets=None, pins=None, iscale=None, V0=None, vgs_guess=None, maxit=100, tol=1e-9,
              lw0=None, guess_sources=True, damped=False, rval=None, fingers=None, gmin=None):
        """Solve N points. Analysis mode when ``binding`` is None (W given);
        design mode otherwise (``gm_id`` (N, groups), ``targets`` (N, solved),
        ``pins`` (N, pinned) node voltages). ``V0``, ``lw0`` (N, groups) log widths
        and, with ``guess_sources=False``, the solved sources' values in ``src``
        give the starting point -- a known operating point, say -- instead of the
        DC walk and the tables' guesses. ``damped``: Levenberg-Marquardt steps in
        place of Newton's -- slower, but it walks a high-gain loop from a far
        start (a regulator at no load, its pass device all but off) where Newton
        stalls; the retry for points Newton leaves unsolved. ``fingers``
        (:class:`.fingers.Fingers`, (N, M)): how each transistor is drawn; default
        one finger each. ``gmin`` (S, scalar or (N,)): a conductance from every
        node to ground, as SPICE's -- the homotopy of :meth:`solve_gmin_stepped`,
        never part of an answer.

        The Jacobian is stamped as SPICE stamps it: each transistor's current is
        differentiated with respect to its own terminals (and, in design mode, its
        group's width) -- five vectorised table reads per iteration, whatever the
        circuit's size -- and the linear elements are constant matrices."""
        N, M = Li.shape
        n, nb = self.n, self.nb
        src = np.array(src, dtype=float)
        Fg = Fingers.ones((N, M)) if fingers is None else Fingers(
            np.broadcast_to(np.asarray(fingers.nf, float), (N, M)).copy(),
            np.broadcast_to(np.asarray(fingers.m, float), (N, M)).copy())
        # resistors a design varies: the change in conductance from the drawn value
        # (a design's values are at 27 C: at this network's temperature, scaled)
        dg = None if rval is None else 1.0 / (np.asarray(rval, float) * self.rscale) - 1.0 / self.r0
        iscale = np.full(N, 1e-5) if iscale is None else np.asarray(iscale, dtype=float)
        gsh = None if gmin is None else np.broadcast_to(np.asarray(gmin, dtype=float), (N,))
        if vgs_guess is None:
            vgs_guess = np.full((N, M), 0.7)
        design = binding is not None
        ng = len(binding.groups) if design else 0
        nc = len(binding.solved) if design else 0
        pinned = binding.pinned if design else []
        ns = nc + len(pinned)                    # solved source values: currents, then pins
        solved_src = ([si for _, si in binding.solved] + [si for _, si in pinned]) if design else []
        nu = n + nb + ng + ns
        firsts = np.array([members[0] for members, _ in binding.groups], int) if design else np.zeros(0, int)
        group_of = np.full(M, -1)
        for g, (members, _) in enumerate(binding.groups if design else []):
            group_of[members] = g
        # groups placed by current density: their equation is ID/W at the target
        dens = np.zeros(ng, bool)
        if design and binding.density:
            dens[:] = binding.density
        Wfixed = None if W is None else np.asarray(W, dtype=float)
        # ratios of each grouped transistor to its group's first, per point
        R = np.ones((N, M))
        for members, ratios in (binding.groups if design else []):
            r = np.asarray(ratios, float)
            R[:, members] = r if r.ndim == 2 else np.broadcast_to(r, (N, len(members)))

        def unpack(u, rows):
            V = u[:, :n]
            J = u[:, n:n + nb] * iscale[rows, None]
            if not design:
                return V, J, Wfixed[rows], src[rows]
            Wd = np.zeros((rows.size, M)) if Wfixed is None else Wfixed[rows].copy()
            grouped = group_of >= 0
            lw = u[:, n + nb:n + nb + ng]
            Wd[:, grouped] = np.exp(lw[:, group_of[grouped]]) * R[rows][:, grouped]
            s = src[rows].copy()
            for j, si in enumerate(solved_src):
                s[:, si] = u[:, n + nb + ng + j]
            return V, J, Wd, s

        def F(u, rows, jac=False):
            V, J, Wd, s = unpack(u, rows)
            L, isc = Li[rows], iscale[rows]
            fr = Fg[rows]
            ff = fr[:, firsts]
            v = self.terminals(V)
            Fm, (i_ds, mag, idb, isb) = self.mos_kcl(v, Wd, L, fr)
            Fl, B = self._linear(V, J, s)
            if dg is not None:
                Fl = Fl + ((V @ self.Rinc.T) * dg[rows]) @ self.Rinc
            if self.bjts or self.diodes:
                Fq, Jq = self.nonlinear_kcl(V, jac=True) if jac else (self.nonlinear_kcl(V), None)
                Fl = Fl + Fq
            if gsh is not None:
                Fl = Fl + gsh[rows, None] * V
            parts = [(Fl + Fm) / isc[:, None], B]
            if design:
                gk = self.gm_ids(*(x[:, firsts] for x in v), Wd[:, firsts], L[:, firsts], firsts, ff)
                if dens.any():
                    gk = np.where(dens, mag[:, firsts] / Wd[:, firsts], gk)
                parts.append(gk / gm_id[rows] - 1.0)
                parts.append(np.stack([mag[:, k] / targets[rows, j] - 1.0
                                       for j, (k, _) in enumerate(binding.solved)], axis=1)
                             if nc else np.zeros((rows.size, 0)))
                parts.append(np.stack([V[:, c] - pins[rows, j] for j, (c, _) in enumerate(pinned)], axis=1)
                             if pinned else np.zeros((rows.size, 0)))
            f = np.concatenate(parts, axis=1)
            if not jac:
                return f
            # -- the Jacobian
            Jm = np.zeros((rows.size, nu, nu))
            Jm[:, :n, :n] = self.G / isc[:, None, None]
            if self.bjts or self.diodes:
                Jm[:, :n, :n] += Jq / isc[:, None, None]
            if gsh is not None:
                Jm[:, :n, :n] += (gsh[rows] / isc)[:, None, None] * np.eye(n)[None]
            if dg is not None:
                Jm[:, :n, :n] += np.einsum("nr,ri,rj->nij", dg[rows], self.Rinc, self.Rinc) / isc[:, None, None]
            Jm[:, :n, n:n + nb] = self.Mb
            Jm[:, n:n + nb, :n] = self.Bv
            if self.limiters:
                Vx = np.concatenate([V, np.zeros((rows.size, 1))], axis=1)
                for j, lim in enumerate(self.limiters):
                    a, b = self.lim_in[j]
                    sl = self.limit_slope(lim, Vx[:, a] - Vx[:, b])
                    if a < n:
                        Jm[:, n + self.lim_rows + j, a] -= sl
                    if b < n:
                        Jm[:, n + self.lim_rows + j, b] += sl
            h = 1e-6
            dI, dM, dG, dDB, dSB = [], [], [], [], []
            for t in range(3):                      # drain, gate, source; bulk by invariance
                vp = list(v)
                vp[t] = v[t] + h
                ip, mp = self.currents(*vp, Wd, L, fr)
                dI.append((ip - i_ds) / h)
                dM.append((mp - mag) / h)
                if self.isub_types:
                    bp, sp = self.bulk_currents(*vp, Wd, L, fr)
                    dDB.append((bp - idb) / h)
                    dSB.append((sp - isb) / h)
                if design:
                    dG.append((self.gm_ids(*(x[:, firsts] for x in vp), Wd[:, firsts], L[:, firsts], firsts, ff)
                               - gk) / h)
            dI.append(-(dI[0] + dI[1] + dI[2]))
            dM.append(-(dM[0] + dM[1] + dM[2]))
            if self.isub_types:
                dDB.append(-(dDB[0] + dDB[1] + dDB[2]))
                dSB.append(-(dSB[0] + dSB[1] + dSB[2]))
            if design:
                dG.append(-(dG[0] + dG[1] + dG[2]))
                if dens.any():
                    for t in range(4):
                        dG[t] = np.where(dens, dM[t][:, firsts] / Wd[:, firsts], dG[t])
            for t in range(4):
                Jm[:, :n, :n] += np.tensordot(dI[t] / isc[:, None], self.P[t], axes=(1, 0))
                if self.isub_types:
                    Jm[:, :n, :n] += np.tensordot(dDB[t] / isc[:, None], self.Pdb[t], axes=(1, 0))
                    Jm[:, :n, :n] += np.tensordot(dSB[t] / isc[:, None], self.Psb[t], axes=(1, 0))
            if design:
                ip, mp = self.currents(*v, Wd * np.exp(h), L, fr)
                dIw, dMw = (ip - i_ds) / h, (mp - mag) / h
                gw = (self.gm_ids(*(x[:, firsts] for x in v), Wd[:, firsts] * np.exp(h), L[:, firsts], firsts, ff)
                      - gk) / h
                if dens.any():                       # d(ID/W)/d(log W) = (dID/d(log W) - ID) / W
                    gw = np.where(dens, (dMw[:, firsts] - mag[:, firsts]) / Wd[:, firsts], gw)
                for g in range(ng):
                    sel = group_of == g
                    Jm[:, :n, n + nb + g] = (dIw[:, sel] / isc[:, None]) @ self.A[sel]
                    if self.isub_types:             # proportional to W: d/d(log W) is itself
                        Jm[:, :n, n + nb + g] += ((idb[:, sel] / isc[:, None]) @ self.Adb[sel]
                                                  + (isb[:, sel] / isc[:, None]) @ self.Asb[sel])
                    row = n + nb + g
                    k = firsts[g]
                    for t in range(4):
                        c = self.term[k, t]
                        if c < n:
                            Jm[:, row, c] += dG[t][:, g] / gm_id[rows, g]
                    Jm[:, row, n + nb + g] = gw[:, g] / gm_id[rows, g]
                for j, (k, si) in enumerate(binding.solved):
                    row, col = n + nb + ng + j, n + nb + ng + j
                    for t in range(4):
                        c = self.term[k, t]
                        if c < n:
                            Jm[:, row, c] += dM[t][:, k] / targets[rows, j]
                    if group_of[k] >= 0:
                        Jm[:, row, n + nb + group_of[k]] = dMw[:, k] / targets[rows, j]
                for j, (c, _) in enumerate(pinned):
                    Jm[:, n + nb + ng + nc + j, c] = 1.0
                for j, si in enumerate(solved_src):
                    col = n + nb + ng + j
                    if self.c.sources[si].kind == "V":
                        Jm[:, n + self.vsrc.index(si), col] = -1.0
                    else:
                        Jm[:, :n, col] = self.Si[si] / isc[:, None]
            return f, Jm

        # -- starting point
        rows = np.arange(N)
        src0 = src.copy()
        V = self.initial_voltages(src0, vgs_guess) if V0 is None else np.array(V0, dtype=float)
        if design and pinned:
            # a pinned node starts at its voltage, and the source holding it where it
            # puts the gate of a transistor whose source is that node one VGS away
            for j, (c, si) in enumerate(pinned):
                V[:, c] = pins[:, j]
                if not guess_sources:
                    continue
                s = self.c.sources[si]
                for k, m in enumerate(self.mos):
                    if self.term[k, 2] == c and m.g in (s.pos, s.neg) and m.g != GROUND:
                        vg = pins[:, j] + self.pol[k] * vgs_guess[:, k]
                        src0[:, si] = vg - self._v(V, s.neg) if s.pos == m.g else self._v(V, s.pos) - vg
                        break
        if design and guess_sources and (binding.solved or pinned):
            # a solved bias source starts where it puts its transistor's gate one
            # VGS from that transistor's source -- below it for an nfet, above it
            # for a pfet (whose source sits at VDD, not ground)
            for k, si in binding.solved:
                m, s = self.mos[k], self.c.sources[si]
                vg = self._v(V, m.s) + self.pol[k] * vgs_guess[:, k]
                if s.pos == m.g:
                    src0[:, si] = vg - self._v(V, s.neg)
                elif s.neg == m.g:
                    src0[:, si] = self._v(V, s.pos) - vg
            if V0 is None:
                V = self.initial_voltages(src0, vgs_guess)
                for j, (c, _) in enumerate(pinned):
                    V[:, c] = pins[:, j]
        parts = [V, np.zeros((N, nb))]
        if design:
            lw = np.zeros((N, ng))
            for g, (members, ratios) in enumerate(binding.groups if lw0 is None else []):
                k = members[0]
                vgs, vds, vsb, _ = self.terminal(V, k)
                j = self.tables[k].current_density(Li[:, k], vgs_guess[:, k], np.maximum(vds, 0.1), np.maximum(vsb, 0))
                lw[:, g] = np.log(np.clip(iscale / np.maximum(j, 1e-12), 0.05, 5000.0))
            if lw0 is not None:
                lw = np.broadcast_to(np.asarray(lw0, float), (N, ng)).copy()
            parts += [lw, np.stack([src0[:, si] for si in solved_src], axis=1) if ns else np.zeros((N, 0))]
        u = np.concatenate(parts, axis=1)

        kinds = np.array(["v"] * n + ["j"] * nb + ["w"] * ng + ["v"] * ns)
        step_cap = np.where(kinds == "v", 0.2, np.where(kinds == "w", 0.7, np.inf))

        active = np.ones(N, dtype=bool)
        res_norm = np.full(N, np.inf)
        lam = np.full(N, 1e-3)                  # Levenberg-Marquardt damping, per point
        for _ in range(maxit * (3 if damped else 1)):
            rows = np.flatnonzero(active)
            if rows.size == 0:
                break
            ua = u[rows]
            f, Jac = F(ua, rows, jac=True)
            norm = np.abs(f).max(axis=1)
            res_norm[rows] = norm
            done = norm < tol
            active[rows[done]] = False
            if done.all():
                break
            keep = ~done
            rows, ua, f, norm, Jac = rows[keep], ua[keep], f[keep], norm[keep], Jac[keep]
            # a point whose residual or Jacobian is not finite (a table lookup gone NaN
            # at an extreme of the design space) cannot take a Newton step: it drops
            # out here, and the convergence check below reports it unsolved
            finite = np.isfinite(f).all(axis=1) & np.isfinite(Jac).all(axis=(1, 2))
            if not finite.all():
                active[rows[~finite]] = False
                rows, ua, f, norm, Jac = rows[finite], ua[finite], f[finite], norm[finite], Jac[finite]
                if rows.size == 0:
                    continue
            if damped:
                JT = np.swapaxes(Jac, 1, 2)
                A = JT @ Jac
                diag = np.einsum("nii->ni", A)
                A = A + (lam[rows, None] * diag + 1e-12)[:, :, None] * np.eye(nu)[None]
                try:
                    du = -np.linalg.solve(A, np.einsum("nij,nj->ni", JT, f)[..., None])[..., 0]
                    stepped = np.ones(rows.size, bool)
                except np.linalg.LinAlgError:
                    du, stepped = newton_step(Jac, f)
                if not stepped.all():
                    active[rows[~stepped]] = False
                    rows, ua, f, du = rows[stepped], ua[stepped], f[stepped], du[stepped]
                    if rows.size == 0:
                        continue
                scale = np.min(np.where(np.abs(du) > 0, step_cap / np.maximum(np.abs(du), 1e-300), np.inf), axis=1)
                trial = ua + du * np.minimum(1.0, scale)[:, None]
                ft = F(trial, rows)
                ok = (ft ** 2).sum(axis=1) < (f ** 2).sum(axis=1)
                u[rows[ok]] = trial[ok]
                res_norm[rows[ok]] = np.abs(ft[ok]).max(axis=1)
                lam[rows[ok]] = np.maximum(lam[rows[ok]] / 3, 1e-9)
                lam[rows[~ok]] = np.minimum(lam[rows[~ok]] * 4, 1e9)
                continue
            du, stepped = newton_step(Jac, f)
            if not stepped.all():
                active[rows[~stepped]] = False
                rows, ua, f, norm, du = rows[stepped], ua[stepped], f[stepped], norm[stepped], du[stepped]
                if rows.size == 0:
                    continue
            scale = np.min(np.where(np.abs(du) > 0, step_cap / np.maximum(np.abs(du), 1e-300), np.inf), axis=1)
            du *= np.minimum(1.0, scale)[:, None]
            alpha = np.ones(rows.size)
            best = ua + du
            fbest = np.abs(F(best, rows)).max(axis=1)
            for _ in range(6):                  # backtrack where the step made things worse
                worse = fbest > norm
                if not worse.any():
                    break
                alpha[worse] *= 0.5
                trial = ua + alpha[:, None] * du
                ft = np.abs(F(trial, rows)).max(axis=1)
                better = worse & (ft < fbest)
                best[better] = trial[better]
                fbest[better] = ft[better]
            u[rows] = best
            res_norm[rows] = fbest
        rows = np.arange(N)
        V, J, Wd, s = unpack(u, rows)
        vgs = np.zeros((N, M)); vds = np.zeros((N, M)); vsb = np.zeros((N, M))
        for k in range(M):
            vgs[:, k], vds[:, k], vsb[:, k], _ = self.terminal(V, k)
        _, ids = self.currents(*self.terminals(V), Wd, Li, Fg)
        f = np.abs(F(u, rows))
        conv = f.max(axis=1) < max(tol * 100, 1e-7)
        names = ([f"KCL {x}" for x in self.nodes]
                 + [f"branch {self.c.sources[si].name}" for si in self.vsrc]
                 + [f"branch {p.name}" for p in self.inductors] + [f"branch {lim.name}" for lim in self.limiters]
                 + [f"gm/ID {g}" for g in range(ng)] + [f"current {k}" for k, _ in (binding.solved if design else [])]
                 + [f"pin {self.nodes[c]}" for c, _ in pinned])
        worst = [names[j] for j in f.argmax(axis=1)]
        return OperatingPoint(V=V, J=J, W=Wd, Li=Li, src=s, vgs=vgs, vds=vds, vsb=vsb,
                              ids=ids, converged=conv, residual=res_norm, worst=worst,
                              rval=None if rval is None else np.array(rval, dtype=float),
                              nf=Fg.nf, m=Fg.m)
