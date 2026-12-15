"""Level 2 -- the small-signal network, from the lookup tables.

At the operating point :mod:`.dc` solved, every transistor becomes its
small-signal model, with each element read from the tables as a ratio to its
drain current:

    i(d->s) = gm*vgs + gmb*vbs + gds*vds
    Cgs, Cgd, Cgb, Cdb = Cdd - Cgd, Csb = Css - Cgs
    noise current d-s:  S(f) = Sth + Sfl/f^ef    (A^2/Hz)

With a width characterization (:mod:`.characterize`) every lookup is made at
the transistor's shifted VGS, and gds and every capacitance are scaled by
their measured factors.
The tables give Sfl at 1 Hz only; ``ef``, the model card's flicker exponent
(0.84 for sky130's nfet_01v8, not 1), comes from the PDK -- see
:func:`.lut.flicker_exponents`.

and the rest of the deck -- sources, R, C, L, a limiter's slope at its DC
input -- is stamped as SPICE would. AC and noise are then exact for that
linear network: one complex MNA solve per frequency for AC, one transposed
(adjoint) solve per frequency for noise, which gives the transfer of every
noise source to the output and the input-referral gain at once.
"""

from __future__ import annotations

import numpy as np

from .circuit import GROUND
from .dc import Network, OperatingPoint
from .lut import TRANSCAPS

K_BOLTZMANN = 1.380649e-23
Q_ELECTRON = 1.602176634e-19
CHUNK = 64          # design points per batched solve
#: a current step's time grid: (time step as a fraction of the edge, how many of them)
STEP_GRID = ((0.02, 50), (0.1, 60), (0.5, 60), (2.0, 60))


def _solve(A: np.ndarray, b: np.ndarray) -> np.ndarray:
    """``np.linalg.solve`` over a batch whose first axis is the design points. A
    point whose matrix is singular -- a node a degenerate design leaves floating --
    gets NaN (its metrics undefined) instead of failing the whole batch."""
    try:
        return np.linalg.solve(A, b)
    except np.linalg.LinAlgError:
        shape = np.broadcast_shapes(A.shape[:-1], b.shape[:-1]) + b.shape[-1:]
        out = np.full(shape, np.nan, dtype=np.result_type(A, b))
        for i in range(A.shape[0]):
            try:
                out[i] = np.linalg.solve(A[i], b[i])
            except np.linalg.LinAlgError:
                pass
        return out


class SmallSignal:
    def __init__(self, net: Network, op: OperatingPoint):
        self.net = net
        self.op = op
        self.size = net.n + net.nb
        N, M = op.W.shape
        self.N = N
        q = {name: np.zeros((N, M)) for name in
             ("gm", "gmb", "gds", "cgs", "cgd", "cgb", "cdb", "csb", "sth", "sfl",
              "cdg", "csg", "cds", "csd", "cdd", "css")}
        #: devices whose table holds the whole capacitance matrix (lut.TRANSCAPS)
        self.full = np.array([net.tables[k].transcap for k in range(M)], dtype=bool)
        fingers = op.fingers
        for k in range(M):
            at = (op.W[:, k], op.Li[:, k], op.vgs[:, k], op.vds[:, k], op.vsb[:, k])
            fk = fingers[:, k]
            vgs = op.vgs[:, k] - net.shift(k, *at, fingers=fk)
            r = net.tables[k].ratios(op.Li[:, k], vgs, np.maximum(op.vds[:, k], 1e-9), op.vsb[:, k])
            names = ("GDS", "GM", "GMB", "CGS", "CGD", "CGB", "CDD", "CSS") + (TRANSCAPS if self.full[k] else ())
            flip = net.terminal(op.V, k)[3] < 0
            for name in names:                                         # measured on its finger
                r[name] = r[name] * net.factor(k, name, *at, fingers=fk, flip=flip)
            i = op.ids[:, k]
            q["gm"][:, k] = r["GM"] * i
            q["gmb"][:, k] = r["GMB"] * i
            q["gds"][:, k] = r["GDS"] * i
            q["cgs"][:, k] = r["CGS"] * i
            q["cgd"][:, k] = r["CGD"] * i
            q["cgb"][:, k] = r["CGB"] * i
            q["cdb"][:, k] = np.maximum(r["CDD"] - r["CGD"], 0.0) * i
            q["csb"][:, k] = np.maximum(r["CSS"] - r["CGS"], 0.0) * i
            q["sth"][:, k] = r["STH"] * i
            q["sfl"][:, k] = r["SFL"] * i
            if self.full[k]:
                q["cdd"][:, k] = r["CDD"] * i
                q["css"][:, k] = r["CSS"] * i
                for name in TRANSCAPS:
                    q[name.lower()][:, k] = r[name] * i
        self.q = q
        # bipolars: the table's small-signal quantities at their bias (x m)
        self.qb = {}
        if net.bjts:
            vbe, vbc = net.bjt_voltages(op.V)
            K = len(net.bjts)
            names = ("GM", "GPI", "GMU", "GO", "CPI", "CMU", "CBX", "IC", "IB")
            self.qb = {k: np.zeros((N, K)) for k in names}
            for t, ks in net.qtypes:
                ss = t.small_signal(vbe[:, ks], vbc[:, ks], net.temp_c)
                ic, ib = t.currents(vbe[:, ks], vbc[:, ks], net.temp_c)
                ss["IC"], ss["IB"] = ic, ib
                for k in names:
                    self.qb[k][:, ks] = ss[k] * net.qm[ks]
        self.G, self.C = self._stamp()

    # ------------------------------------------------------------------
    def _i(self, node: str) -> int | None:
        return None if node == GROUND else self.net.ix[node]

    def _stamp(self):
        net, N, n = self.net, self.N, self.size
        G = np.zeros((N, n, n))
        C = np.zeros((N, n, n))

        def add(A, r, c, v):
            if r is not None and c is not None:
                A[:, r, c] += v

        def conductance(A, a, b, v):
            ia, ib = self._i(a), self._i(b)
            add(A, ia, ia, v); add(A, ib, ib, v); add(A, ia, ib, -v); add(A, ib, ia, -v)

        q = self.q
        for k, m in enumerate(net.mos):
            _, _, _, orient = net.terminal(self.op.V, k)
            flip = orient < 0          # drain and source swap roles where VDS < 0
            for sel, (dn, sn) in ((~flip, (m.d, m.s)), (flip, (m.s, m.d))):
                if not sel.any():
                    continue
                w = sel.astype(float)
                idd, ig, iss, ib = self._i(dn), self._i(m.g), self._i(sn), self._i(m.b)
                gm, gmb, gds = q["gm"][:, k] * w, q["gmb"][:, k] * w, q["gds"][:, k] * w
                # current leaving the drain node into the device, and entering the source
                for row, sign in ((idd, 1.0), (iss, -1.0)):
                    add(G, row, ig, sign * gm)
                    add(G, row, ib, sign * gmb)
                    add(G, row, idd, sign * gds)
                    add(G, row, iss, -sign * (gm + gmb + gds))
                if self.full[k]:
                    # BSIM's charge derivatives C_xy = dQx/dVy, rows g, d, s (the
                    # table's entries are minus the off-diagonal ones); every row
                    # sums to zero over its columns (g, d, s, b), and the bulk row
                    # makes every column sum to zero -- charge is conserved
                    qq = {n: q[n][:, k] * w for n in ("cgs", "cgd", "cgb", "cdg", "cdd", "cds",
                                                      "csg", "csd", "css")}
                    rows = {
                        "g": {"d": -qq["cgd"], "s": -qq["cgs"], "b": -qq["cgb"]},
                        "d": {"g": -qq["cdg"], "d": qq["cdd"], "s": -qq["cds"]},
                        "s": {"g": -qq["csg"], "d": -qq["csd"], "s": qq["css"]},
                    }
                    rows["g"]["g"] = -(rows["g"]["d"] + rows["g"]["s"] + rows["g"]["b"])
                    rows["d"]["b"] = -(rows["d"]["g"] + rows["d"]["d"] + rows["d"]["s"])
                    rows["s"]["b"] = -(rows["s"]["g"] + rows["s"]["d"] + rows["s"]["s"])
                    rows["b"] = {c: -(rows["g"][c] + rows["d"][c] + rows["s"][c]) for c in "gdsb"}
                    node = {"g": ig, "d": idd, "s": iss, "b": ib}
                    for rn, row in rows.items():
                        for cn, v in row.items():
                            add(C, node[rn], node[cn], v)
                    continue
                for a, b, cname in ((m.g, sn, "cgs"), (m.g, dn, "cgd"), (m.g, m.b, "cgb"),
                                    (dn, m.b, "cdb"), (sn, m.b, "csb")):
                    conductance(C, a, b, q[cname][:, k] * w)
        if net.isub_types:
            # the drain-to-bulk current: its derivatives at the operating point, by
            # the same finite differences the DC Newton stamps
            n_ = net.n
            v = net.terminals(self.op.V)
            idb, isb = net.bulk_currents(*v, self.op.W, self.op.Li, self.op.fingers)
            h = 1e-6
            dDB, dSB = [], []
            for t in range(3):
                vp = list(v)
                vp[t] = v[t] + h
                bp, sp = net.bulk_currents(*vp, self.op.W, self.op.Li, self.op.fingers)
                dDB.append((bp - idb) / h)
                dSB.append((sp - isb) / h)
            dDB.append(-(dDB[0] + dDB[1] + dDB[2]))
            dSB.append(-(dSB[0] + dSB[1] + dSB[2]))
            for t in range(4):
                G[:, :n_, :n_] += np.tensordot(dDB[t], net.Pdb[t], axes=(1, 0))
                G[:, :n_, :n_] += np.tensordot(dSB[t], net.Psb[t], axes=(1, 0))
        rv = self.op.rval
        for r, p in enumerate(net.resistors):
            conductance(G, p.a, p.b, np.full(N, 1.0 / net.r0[r]) if rv is None else 1.0 / (rv[:, r] * net.rscale[r]))
        for r, p in enumerate(net.resistors):      # a PDK resistor's capacitance to the substrate
            if p.sub and (p.sub == GROUND or p.sub in net.ix):
                c = np.full(N, p.csub)
                if rv is not None:
                    c = np.where(np.isclose(rv[:, r], net.r0[r], rtol=1e-12, atol=0), c,
                                 p.csub_of_r[0] + p.csub_of_r[1] * rv[:, r])
                for end in (p.a, p.b):
                    conductance(C, end, p.sub, c)
        cv = self.op.cval
        for j, p in enumerate(net.capacitors):
            conductance(C, p.a, p.b, np.full(N, p.value) if cv is None else cv[:, j])
        if net.diodes:                       # a diode's conductance at the operating point
            _, gd = net.diode_currents(self.op.V)
            for k, dd in enumerate(net.diodes):
                conductance(G, dd.a, dd.c, gd[:, k])
        qb = self.qb
        for k, bj in enumerate(net.bjts):
            # hybrid pi, in actual node voltages (the same stamps for either polarity)
            ic_, ib_, ie_ = self._i(bj.c), self._i(bj.b), self._i(bj.e)
            gm = qb["GM"][:, k]
            add(G, ic_, ib_, gm); add(G, ic_, ie_, -gm); add(G, ie_, ib_, -gm); add(G, ie_, ie_, gm)
            conductance(G, bj.b, bj.e, qb["GPI"][:, k])
            conductance(G, bj.b, bj.c, qb["GMU"][:, k])
            conductance(G, bj.c, bj.e, qb["GO"][:, k])
            conductance(C, bj.b, bj.e, qb["CPI"][:, k])
            conductance(C, bj.b, bj.c, qb["CMU"][:, k] + qb["CBX"][:, k])
        b = net.n
        for si in net.vsrc:
            s = net.c.sources[si]
            for node, sign in ((s.pos, 1.0), (s.neg, -1.0)):
                i = self._i(node)
                add(G, i, b, sign); add(G, b, i, sign)
            b += 1
        for p in net.inductors:
            for node, sign in ((p.a, 1.0), (p.b, -1.0)):
                i = self._i(node)
                add(G, i, b, sign); add(G, b, i, sign)
            C[:, b, b] -= p.value
            b += 1
        for lim in net.limiters:
            vd = net._v(self.op.V, lim.inp) - net._v(self.op.V, lim.inn)
            eps = 1e-9
            slope = (net.limit_out(lim, vd + eps) - net.limit_out(lim, vd - eps)) / (2 * eps)
            for node, sign in ((lim.outp, 1.0), (lim.outn, -1.0)):
                i = self._i(node)
                add(G, i, b, sign); add(G, b, i, sign)
            for node, sign in ((lim.inp, -1.0), (lim.inn, 1.0)):
                add(G, b, self._i(node), sign * slope)
            b += 1
        return G, C

    # ------------------------------------------------------------------
    def _excitation(self, only: str | None = None) -> np.ndarray:
        """Right-hand side of every source's AC value (or one source's unit drive)."""
        rhs = np.zeros(self.size, dtype=complex)
        b = self.net.n
        for si in self.net.vsrc:
            s = self.net.c.sources[si]
            if only is None:
                rhs[b] = s.ac
            elif s.name.lower() == only.lower():
                rhs[b] = 1.0
            b += 1
        if only is None:
            for si in self.net.isrc:
                s = self.net.c.sources[si]
                for node, sign in ((s.pos, -1.0), (s.neg, 1.0)):
                    i = self._i(node)
                    if i is not None:
                        rhs[i] += sign * s.ac
        return rhs

    def solve_all(self, freqs: np.ndarray, rows=slice(None)) -> np.ndarray:
        """The full AC solution -- every node voltage and branch current -- for
        every source's AC value, (n, F, size) for the given rows of points."""
        rhs = self._excitation()
        w = 2j * np.pi * freqs
        A = self.G[rows][:, None] + w[None, :, None, None] * self.C[rows][:, None]
        return _solve(A, np.broadcast_to(rhs, A.shape[:-1])[..., None])[..., 0]

    def ac(self, freqs: np.ndarray, node) -> np.ndarray:
        """V(node) -- or V(node) - V(reference) for ``(node, reference)`` -- for
        every source's AC value, (N, F)."""
        node, ref = (node, None) if isinstance(node, str) else node
        out, ref = self._i(node), (self._i(ref) if ref else None)
        rhs = self._excitation()
        H = np.empty((self.N, freqs.size), dtype=complex)
        w = 2j * np.pi * freqs
        for lo in range(0, self.N, CHUNK):
            sl = slice(lo, lo + CHUNK)
            A = self.G[sl, None] + w[None, :, None, None] * self.C[sl, None]
            x = _solve(A, np.broadcast_to(rhs, A.shape[:-1])[..., None])[..., 0]
            H[sl] = x[..., out] - (x[..., ref] if ref is not None else 0.0)
        return H

    def step_deviation(self, sources, step: float, edge: float) -> np.ndarray:
        """How far the node each current source draws from goes past its final value, V,
        when that source alone rises by ``step`` A over ``edge`` s: (N, len(sources)). The
        linear network's, by the trapezoidal rule; an unstable one grows without bound."""
        known = {self.net.c.sources[i].name.lower(): self.net.c.sources[i] for i in self.net.isrc}
        rhs, out = np.zeros((self.size, len(sources))), []
        for j, name in enumerate(sources):
            if name.lower() not in known:
                raise ValueError(f"{name!r} is not a current source of the testbench")
            s = known[name.lower()]
            out.append(self._i(s.pos))
            for node, sign in ((s.pos, -1.0), (s.neg, 1.0)):
                i = self._i(node)
                if i is not None:
                    rhs[i, j] += sign * step
        cols = np.arange(len(sources))
        dev = np.full((self.N, len(sources)), np.nan)
        for lo in range(0, self.N, CHUNK):
            G, C = self.G[lo:lo + CHUNK], self.C[lo:lo + CHUNK]
            eye = np.broadcast_to(np.eye(self.size), G.shape)
            b = np.broadcast_to(rhs, (len(G),) + rhs.shape)
            final = _solve(G, b)[:, out, cols]
            x, worst, t = np.zeros(b.shape), np.zeros(final.shape), 0.0
            with np.errstate(over="ignore", invalid="ignore"):
                for frac, count in STEP_GRID:
                    h = frac * edge
                    first, then = _solve(G + C / h, eye), _solve(G + 2 * C / h, eye)
                    for k in range(count):
                        u0, u1 = min(t / edge, 1.0), min((t + h) / edge, 1.0)
                        if k < 2:            # backward Euler: damps what the new time step excites
                            x = first @ (C @ x / h + b * u1)
                        else:
                            x = then @ (2 * C @ x / h - G @ x + b * (u0 + u1))
                        t += h
                        worst = np.fmax(worst, np.where(np.isnan(x[:, out, cols]), np.inf,
                                                        final - x[:, out, cols]))
            dev[lo:lo + CHUNK] = np.where(np.isfinite(final), worst, np.nan)
        return dev

    def noise(self, freqs: np.ndarray, node, source: str, temp_c: float):
        """Output noise PSD (V^2/Hz) at ``node`` -- a node, or (node, reference) for
        a differential output -- and the gain from ``source``, (N, F)."""
        out, ref = (node, None) if isinstance(node, str) else node
        out, ref = self._i(out), (self._i(ref) if ref else None)
        src_branch = None
        b = self.net.n
        for si in self.net.vsrc:
            if self.net.c.sources[si].name.lower() == source.lower():
                src_branch = b
            b += 1
        if src_branch is None:
            raise ValueError(f"noise input source {source!r} is not a V source of the deck")
        kT4 = 4 * K_BOLTZMANN * (temp_c + 273.15)
        q = self.q
        S = np.zeros((self.N, freqs.size))
        gain = np.empty((self.N, freqs.size), dtype=complex)
        w = 2j * np.pi * freqs
        e = np.zeros(self.size); e[out] = 1.0
        if ref is not None:
            e[ref] = -1.0
        for lo in range(0, self.N, CHUNK):
            sl = slice(lo, lo + CHUNK)
            A = self.G[sl, None] + w[None, :, None, None] * self.C[sl, None]
            z = _solve(np.swapaxes(A, -1, -2), np.broadcast_to(e, A.shape[:-1])[..., None])[..., 0]
            gain[sl] = z[..., src_branch]

            def zt(node):
                i = self._i(node)
                return 0.0 if i is None else z[..., i]

            for k, m in enumerate(self.net.mos):
                ef = self.net.flicker_exponent[k]
                psd = q["sth"][sl, k, None] + q["sfl"][sl, k, None] / freqs[None, :] ** ef
                S[sl] += np.abs(zt(m.d) - zt(m.s)) ** 2 * psd
            rv = self.op.rval
            for r, p in enumerate(self.net.resistors):
                # at the network's temperature, like its conductance
                g = 1.0 / self.net.r0[r] if rv is None else 1.0 / (rv[sl, r, None] * self.net.rscale[r])
                S[sl] += np.abs(zt(p.a) - zt(p.b)) ** 2 * kT4 * g
            for k, bj in enumerate(self.net.bjts):           # shot noise of IC and IB
                S[sl] += np.abs(zt(bj.c) - zt(bj.e)) ** 2 * (2 * Q_ELECTRON * self.qb["IC"][sl, k, None])
                S[sl] += np.abs(zt(bj.b) - zt(bj.e)) ** 2 * (2 * Q_ELECTRON * self.qb["IB"][sl, k, None])
        return S, gain
