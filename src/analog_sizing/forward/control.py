"""A testbench's own measurement code, run on the model.

A testbench defines its measurements in its ``.control`` block -- ``op`` or
``ac``, then ``let`` expressions and ``meas`` statements, then ``echo MEAS``.
This module executes that code against the model's operating point and AC
solution instead of ngspice's, so any measurement a testbench writes -- a
differential gain, a CMRR across two DUT copies, a supply rejection -- is
measured on the model exactly as SPICE measures it, with nothing to register.

Supported, as the testbenches use them:

* analyses ``op`` and ``ac dec N fstart fstop``;
* ``let NAME = EXPR`` with ``v(n)``, ``v(a,b)``, ``i(src)``, ``vdb(n)``,
  ``db()``, ``mag()``/``abs()``, ``ph()``, ``cph()`` (unwrapped), ``real()``,
  ``imag()``, ``log10()``, ``sqrt()``, ``pi``, arithmetic, earlier names;
* ``meas ac NAME find EXPR at=F``, ``meas ac NAME when EXPR=VAL`` and
  ``meas ac NAME find EXPR when EXPR=VAL`` -- linear interpolation in frequency
  between sweep points and the first crossing, as ngspice does;
* ``echo MEAS key $&NAME``.

Noise analyses keep their own path (:func:`.measure.noise_metrics`).
"""

from __future__ import annotations

import re

import numpy as np

from .circuit import Circuit, spice_number
from .dc import Network, OperatingPoint
from .smallsignal import SmallSignal

CHUNK = 48
_V = re.compile(r"\bv\(\s*([^,()\s]+)\s*(?:,\s*([^,()\s]+)\s*)?\)", re.I)
_VDB = re.compile(r"\bvdb\(\s*([^,()\s]+)\s*(?:,\s*([^,()\s]+)\s*)?\)", re.I)
_I = re.compile(r"\bi\(\s*([^()\s]+)\s*\)", re.I)


def statements(control: str) -> list[str]:
    out = []
    for raw in control.splitlines():
        line = raw.strip()
        if not line or line.startswith("*"):
            continue
        out.append(line)
    return out


def handles(circuit: Circuit) -> bool:
    """True for a testbench this interpreter runs: an op or ac analysis, no noise."""
    s = [line.split()[0].lower() for line in statements(circuit.control)]
    return "noise" not in s and ("op" in s or "ac" in s)


def _python(expr: str) -> str:
    """ngspice expression -> a Python expression over the helpers below."""
    expr = _VDB.sub(lambda m: f'_db(_v("{m.group(1)}", "{m.group(2) or ""}"))', expr)
    expr = _V.sub(lambda m: f'_v("{m.group(1)}", "{m.group(2) or ""}")', expr)
    expr = _I.sub(lambda m: f'_i("{m.group(1)}")', expr)
    expr = expr.replace("^", "**")
    return re.sub(r"\b([A-Za-z_]\w*)\b", lambda m: m.group(1).lower()
                  if not m.group(1).startswith("_") else m.group(1), expr)


class _Context:
    """The vectors an expression can read, for one chunk of design points."""

    def __init__(self, net: Network, op: OperatingPoint, rows: slice):
        self.net, self.op, self.rows = net, op, rows
        self.freqs = None
        self.X = None            # (n, F, size) complex AC solution, after ``ac``
        self.names: dict[str, np.ndarray] = {}

    def node(self, name: str):
        if name == "0" or name.lower() == "gnd":
            return None
        for n in self.net.nodes:
            if n.lower() == name.lower():
                return self.net.ix[n]
        raise KeyError(f"node {name!r} is not in the deck")

    def v(self, a: str, b: str = ""):
        ia, ib = self.node(a), (self.node(b) if b else None)
        if self.X is not None:
            va = 0.0 if ia is None else self.X[..., ia]
            vb = 0.0 if ib is None else self.X[..., ib]
        else:
            V = self.op.V[self.rows]
            va = 0.0 if ia is None else V[:, ia]
            vb = 0.0 if ib is None else V[:, ib]
        return va - vb

    def i(self, name: str):
        for b, si in enumerate(self.net.vsrc):
            if self.net.c.sources[si].name.lower() == name.lower():
                return self.X[..., self.net.n + b] if self.X is not None else self.op.J[self.rows, b]
        raise KeyError(f"no V source {name!r} for i()")

    def eval(self, expr: str):
        env = {"_v": self.v, "_i": self.i,
               "_db": lambda x: 20 * np.log10(np.maximum(np.abs(x), 1e-300)),
               "db": lambda x: 20 * np.log10(np.maximum(np.abs(x), 1e-300)),
               "mag": np.abs, "abs": np.abs, "ph": np.angle, "real": np.real, "imag": np.imag,
               "cph": lambda x: np.unwrap(np.angle(x), axis=-1), "log10": np.log10, "sqrt": np.sqrt,
               "exp": np.exp, "pi": np.pi, "frequency": self.freqs, **self.names}
        return eval(_python(expr), {"__builtins__": {}}, env)   # noqa: S307


def _at(freqs, y, x0):
    """Each row of y at frequency x0, linearly between sweep points."""
    i = int(np.clip(np.searchsorted(freqs, x0) - 1, 0, freqs.size - 2))
    t = (x0 - freqs[i]) / (freqs[i + 1] - freqs[i])
    return y[..., i] + t * (y[..., i + 1] - y[..., i])


def _crossing(freqs, y, level):
    """First crossing of ``level`` along each row: (index k, fraction t); k = -1 if none."""
    s = np.sign(y - level)
    cross = (s[:, :-1] * s[:, 1:] <= 0) & (s[:, :-1] != 0)
    k = np.where(cross.any(axis=1), cross.argmax(axis=1), -1)
    kk = np.clip(k, 0, y.shape[1] - 2)
    r = np.arange(y.shape[0])
    with np.errstate(all="ignore"):
        t = np.where(y[r, kk + 1] != y[r, kk], (level - y[r, kk]) / (y[r, kk + 1] - y[r, kk]), 0.0)
    return k, kk, t


def run(net: Network, op: OperatingPoint, circuit: Circuit, keys) -> dict[str, np.ndarray]:
    """Every requested MEAS key the testbench echoes, measured on the model."""
    stmts = statements(circuit.control)
    N = op.V.shape[0]
    out: dict[str, np.ndarray] = {}
    ss = None
    for lo in range(0, N, CHUNK):
        rows = slice(lo, min(N, lo + CHUNK))
        ctx = _Context(net, op, rows)
        for line in stmts:
            low = line.lower()
            head = low.split()[0]
            if head == "op":
                ctx.X, ctx.freqs = None, None
            elif head == "ac":
                m = re.match(r"ac\s+dec\s+(\S+)\s+(\S+)\s+(\S+)", line, re.I)
                ppd, f1, f2 = int(spice_number(m.group(1))), spice_number(m.group(2)), spice_number(m.group(3))
                n = int(np.floor(ppd * np.log10(f2 / f1) + 1e-9)) + 1
                ctx.freqs = f1 * 10.0 ** (np.arange(n) / ppd)
                if ss is None:
                    ss = SmallSignal(net, op)
                ctx.X = ss.solve_all(ctx.freqs, rows)
            elif head == "let":
                name, expr = line[3:].split("=", 1)
                ctx.names[name.strip().lower()] = np.asarray(ctx.eval(expr.strip()))
            elif head == "meas":
                m = re.match(r"meas\s+ac\s+(\w+)\s+(.*)$", line, re.I)
                if not m or ctx.X is None:
                    continue
                name, rest = m.group(1).lower(), m.group(2)
                fa = re.match(r"find\s+(.+?)\s+at\s*=\s*(\S+)\s*$", rest, re.I)
                wh = re.match(r"when\s+(.+?)\s*=\s*(\S+)(?:\s+\w+=\S+)*\s*$", rest, re.I)
                fw = re.match(r"find\s+(.+?)\s+when\s+(.+?)\s*=\s*(\S+)(?:\s+\w+=\S+)*\s*$", rest, re.I)
                if fa:
                    y = np.real(ctx.eval(fa.group(1)))
                    ctx.names[name] = _at(ctx.freqs, np.broadcast_to(y, (rows.stop - rows.start, ctx.freqs.size)),
                                          spice_number(fa.group(2)))
                elif fw:
                    y = np.real(np.broadcast_to(ctx.eval(fw.group(1)), (rows.stop - rows.start, ctx.freqs.size)))
                    c = np.real(ctx.eval(fw.group(2)))
                    k, kk, t = _crossing(ctx.freqs, c, spice_number(fw.group(3)))
                    r = np.arange(y.shape[0])
                    ctx.names[name] = np.where(k < 0, np.nan, y[r, kk] + t * (y[r, kk + 1] - y[r, kk]))
                elif wh:
                    c = np.real(ctx.eval(wh.group(1)))
                    k, kk, t = _crossing(ctx.freqs, c, spice_number(wh.group(2)))
                    f = ctx.freqs
                    ctx.names[name] = np.where(k < 0, np.nan, f[kk] + t * (f[kk + 1] - f[kk]))
            elif head == "echo":
                m = re.match(r"echo\s+MEAS\s+(\w+)\s+\$&(\w+)", line, re.I)
                if m and m.group(1) in keys:
                    v = np.real(np.asarray(ctx.names.get(m.group(2).lower(), np.nan), dtype=complex))
                    out.setdefault(m.group(1), np.full(N, np.nan))[rows] = np.broadcast_to(v, (rows.stop - rows.start,))
    return out
