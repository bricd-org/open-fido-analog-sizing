"""Level 1 -- the DC operating point, from the lookup tables.

Two modes share one Newton solver:

* **analysis** -- widths and every source value given (the circuit as drawn);
  unknowns are the node voltages and the branch currents of V sources,
  inductors and limiters. This is a DC operating point, with each transistor's
  current ``W * ID/W(L, VGS, VDS, VSB)`` from the tables instead of BSIM.

* **design** -- the gm/ID way round. Each group of matched transistors gets a
  gm/ID and an L instead of a width; each current gets a value. Added unknowns:
  one width per group, and the value of every source a current is solved
  through (``solve: V1``). Added equations: the group's first transistor sits
  at its gm/ID, and each solved current is met. The widths, the bias voltages
  and every node voltage come out together, so drain-source voltages and body
  effect are exact rather than assumed -- the iteration Jespers & Murmann
  (Ex. 3.12) do by hand, done to convergence for any topology.

Everything is vectorised over design points; each point may have its own
lengths. A KCL residual is in units of the point's current scale, so the
tolerance is relative.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .circuit import GROUND, Circuit
from .lut import table

VDS_FLOOR = 1e-9


@dataclass
class Binding:
    """How design variables enter a circuit (design mode)."""

    #: per group: (mosfet indices, width ratios to the first, reference index)
    groups: list[tuple[list[int], np.ndarray]]
    #: per solved current: (mosfet index whose |ID| is the target, source index solved)
    solved: list[tuple[int, int]] = field(default_factory=list)
    #: per set current: source index whose value is the current
    direct: list[int] = field(default_factory=list)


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


class Network:
    """A circuit's DC equations."""

    def __init__(self, circuit: Circuit):
        self.c = circuit
        self.nodes = circuit.nodes
        self.ix = {n: i for i, n in enumerate(self.nodes)}
        self.mos = circuit.mosfets
        self.tables = [table(m.model) for m in self.mos]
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
        self.limiters = circuit.limiters
        # branch order: V sources, inductors, limiters
        self.nb = len(self.vsrc) + len(self.inductors) + len(self.limiters)
        self.n = len(self.nodes)
        rails = [abs(s.dc) for s in circuit.sources if s.kind == "V"]
        self.vmax = max(rails) if rails else 1.8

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

    def shift(self, k, W, Li, vgs, vds, vsb):
        """Transistor k's VGS shift at width W (0 without a characterization)."""
        if self.devices is None:
            return 0.0
        return self.devices.dvth(self.mos[k].model, W, self.tables[k].lengths[Li], vgs, vds, vsb)

    def factor(self, k, q, W, Li, vgs, vds, vsb):
        """Transistor k's quantity q (GDS, CGS, ...) over the table's, at width W."""
        if self.devices is None:
            return 1.0
        return self.devices.factor(self.mos[k].model, q, W, self.tables[k].lengths[Li], vgs, vds, vsb)

    def device_currents(self, V, W, Li):
        """|ID| of every transistor, and the signed current from drain to source."""
        N, M = W.shape
        ids = np.zeros((N, M))
        i_ds = np.zeros((N, M))
        for k in range(M):
            vgs, vds, vsb, orient = self.terminal(V, k)
            vgs = vgs - self.shift(k, W[:, k], Li[:, k], vgs, vds, vsb)
            mag = W[:, k] * self.tables[k].current_density(Li[:, k], vgs, np.maximum(vds, VDS_FLOOR), vsb)
            ids[:, k] = mag
            i_ds[:, k] = self.pol[k] * orient * mag
        return ids, i_ds

    @staticmethod
    def limit_out(lim, vd):
        """XSPICE limit, with a smooth (tanh) clip so Newton keeps a slope."""
        mid, half = 0.5 * (lim.lo + lim.hi), 0.5 * (lim.hi - lim.lo)
        x = lim.gain * (vd + lim.in_offset)
        return lim.out_offset + mid + half * np.tanh((x - mid) / half)

    # -- residuals -----------------------------------------------------
    def residual(self, V, J, W, Li, src, iscale):
        """KCL and branch equations, KCL divided by the current scale."""
        N = V.shape[0]
        F = np.zeros((N, self.n))
        _, i_ds = self.device_currents(V, W, Li)
        for k, m in enumerate(self.mos):
            self._add(F, m.d, i_ds[:, k])
            self._add(F, m.s, -i_ds[:, k])
        for p in self.resistors:
            i = (self._v(V, p.a) - self._v(V, p.b)) / p.value
            self._add(F, p.a, i)
            self._add(F, p.b, -i)
        for si in self.isrc:
            s = self.c.sources[si]
            self._add(F, s.pos, src[:, si])
            self._add(F, s.neg, -src[:, si])
        B = np.zeros((N, self.nb))
        b = 0
        for si in self.vsrc:
            s = self.c.sources[si]
            self._add(F, s.pos, J[:, b]); self._add(F, s.neg, -J[:, b])
            B[:, b] = self._v(V, s.pos) - self._v(V, s.neg) - src[:, si]
            b += 1
        for p in self.inductors:
            self._add(F, p.a, J[:, b]); self._add(F, p.b, -J[:, b])
            B[:, b] = self._v(V, p.a) - self._v(V, p.b)
            b += 1
        for lim in self.limiters:
            self._add(F, lim.outp, J[:, b]); self._add(F, lim.outn, -J[:, b])
            vd = self._v(V, lim.inp) - self._v(V, lim.inn)
            B[:, b] = self._v(V, lim.outp) - self._v(V, lim.outn) - self.limit_out(lim, vd)
            b += 1
        return np.concatenate([F / iscale[:, None], B], axis=1)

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
            if not grew:
                break
        V = np.full((N, self.n), 0.5 * self.vmax)
        for node, value in known.items():
            if node != GROUND:
                V[:, self.ix[node]] = value
        return V

    # -- Newton --------------------------------------------------------
    def solve(self, *, Li, W=None, src, binding: Binding | None = None, gm_id=None,
              targets=None, iscale=None, V0=None, vgs_guess=None, maxit=100, tol=1e-9):
        """Solve N points. Analysis mode when ``binding`` is None (W given);
        design mode otherwise (``gm_id`` (N, groups), ``targets`` (N, solved))."""
        N, M = Li.shape
        src = np.array(src, dtype=float)
        iscale = np.full(N, 1e-5) if iscale is None else np.asarray(iscale, dtype=float)
        if vgs_guess is None:
            vgs_guess = np.full((N, M), 0.7)
        design = binding is not None
        ng = len(binding.groups) if design else 0
        ns = len(binding.solved) if design else 0

        def unpack(u):
            V = u[:, :self.n]
            J = u[:, self.n:self.n + self.nb] * iscale[rows, None]
            if not design:
                return V, J, W[rows], src[rows]
            lw = u[:, self.n + self.nb:self.n + self.nb + ng]
            # a transistor in no group keeps the width it was given
            Wd = np.zeros((u.shape[0], M)) if W is None else np.array(W[rows], dtype=float)
            for g, (members, ratios) in enumerate(binding.groups):
                for mi, r in zip(members, ratios):
                    Wd[:, mi] = np.exp(lw[:, g]) * r
            s = src[rows].copy()
            for n, (_, si) in enumerate(binding.solved):
                s[:, si] = u[:, self.n + self.nb + ng + n]
            return V, J, Wd, s

        def F(u):
            V, J, Wd, s = unpack(u)
            r = self.residual(V, J, Wd, Li[rows], s, iscale[rows])
            if not design:
                return r
            extra = []
            for g, (members, _) in enumerate(binding.groups):
                k = members[0]
                vgs, vds, vsb, _ = self.terminal(V, k)
                vgs = vgs - self.shift(k, Wd[:, k], Li[rows, k], vgs, vds, vsb)
                gmid = self.tables[k].gm_id(Li[rows, k], vgs, np.maximum(vds, VDS_FLOOR), vsb)
                extra.append(gmid / gm_id[rows, g] - 1.0)
            if ns:
                ids, _ = self.device_currents(V, Wd, Li[rows])
                for n, (k, _) in enumerate(binding.solved):
                    extra.append(ids[:, k] / targets[rows, n] - 1.0)
            return np.concatenate([r, np.stack(extra, axis=1)], axis=1)

        # -- starting point
        rows = np.arange(N)
        src0 = src.copy()
        if design:
            for n, (k, si) in enumerate(binding.solved):
                m = self.mos[k]
                gate_src = self.c.sources[si]
                if gate_src.pos == m.g or gate_src.neg == m.g:
                    src0[:, si] = self.pol[k] * vgs_guess[:, k] * (1 if gate_src.pos == m.g else -1)
        V = self.initial_voltages(src0, vgs_guess) if V0 is None else np.array(V0, dtype=float)
        parts = [V, np.zeros((N, self.nb))]
        if design:
            lw = np.zeros((N, ng))
            for g, (members, ratios) in enumerate(binding.groups):
                k = members[0]
                vgs, vds, vsb, _ = self.terminal(V, k)
                j = self.tables[k].current_density(Li[:, k], vgs_guess[:, k], np.maximum(vds, 0.1), np.maximum(vsb, 0))
                lw[:, g] = np.log(np.clip(iscale / np.maximum(j, 1e-12), 0.05, 5000.0))
            parts += [lw, np.stack([src0[:, si] for _, si in binding.solved], axis=1) if ns else np.zeros((N, 0))]
        u = np.concatenate(parts, axis=1)

        nu = u.shape[1]
        kinds = np.array(["v"] * self.n + ["j"] * self.nb + ["w"] * ng + ["v"] * ns)
        step_cap = np.where(kinds == "v", 0.2, np.where(kinds == "w", 0.7, np.inf))
        h = np.where(kinds == "j", 1e-4, 1e-6)

        active = np.ones(N, dtype=bool)
        res_norm = np.full(N, np.inf)
        for _ in range(maxit):
            rows = np.flatnonzero(active)
            if rows.size == 0:
                break
            ua = u[rows]
            f = F(ua)
            norm = np.abs(f).max(axis=1)
            res_norm[rows] = norm
            done = norm < tol
            active[rows[done]] = False
            if done.all():
                break
            rows = rows[~done]
            ua, f, norm = ua[~done], f[~done], norm[~done]
            Jac = np.empty((rows.size, f.shape[1], nu))
            for j in range(nu):
                up = ua.copy()
                up[:, j] += h[j]
                Jac[:, :, j] = (F(up) - f) / h[j]
            du = -np.einsum("nij,nj->ni", np.linalg.pinv(Jac), f)
            scale = np.min(np.where(np.abs(du) > 0, step_cap / np.maximum(np.abs(du), 1e-300), np.inf), axis=1)
            du *= np.minimum(1.0, scale)[:, None]
            alpha = np.ones(rows.size)
            best = ua + du
            fbest = np.abs(F(best)).max(axis=1)
            for _ in range(6):                  # backtrack where the step made things worse
                worse = fbest > norm
                if not worse.any():
                    break
                alpha[worse] *= 0.5
                trial = ua + alpha[:, None] * du
                ft = np.abs(F(trial)).max(axis=1)
                better = worse & (ft < fbest)
                best[better] = trial[better]
                fbest[better] = ft[better]
            u[rows] = best
            res_norm[rows] = fbest
        rows = np.arange(N)
        V, J, Wd, s = unpack(u)
        vgs = np.zeros((N, M)); vds = np.zeros((N, M)); vsb = np.zeros((N, M))
        for k in range(M):
            vgs[:, k], vds[:, k], vsb[:, k], _ = self.terminal(V, k)
        ids, _ = self.device_currents(V, Wd, Li)
        conv = np.abs(F(u)).max(axis=1) < max(tol * 100, 1e-7)
        return OperatingPoint(V=V, J=J, W=Wd, Li=Li, src=s, vgs=vgs, vds=vds, vsb=vsb,
                              ids=ids, converged=conv, residual=res_norm)
