"""Stage 1, step 5: the transfer functions, and the gain, GBW and phase margin from them.

    python src/stage1_hierarchy/tf-solve.py 5t-ota

Solves H(s) from each amplifier's model, its outputs loaded by CL_<path>, and from
the amplifiers connected as the top level connects them, loaded by CL; estimates
gain_db, gbw_mhz and pm_deg from each, and adds them to
results/<design>/<design>_differential_equations.json. The method: README.md.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import sympy

from analog_sizing.fsutil import write_text

from netlist import RESULTS, Element as Line, read_subckts, shown
from mna import GND, GROUND, MODE, Network, hierarchy_of, model, path, port_equations, s, tidy

ABSENT = {"0", "oo"}  # a value that leaves its element out
NOTE = ("performance: each amplifier's, and the circuit's. transfer_function: H(s) from "
        "the drive to each output's voltage, every output loaded by a capacitor to GND "
        "(CL_<path> for an amplifier, CL for the circuit) and otherwise open, in the "
        "symbols of the amplifiers' own elements, which their values map to the level "
        "below; the circuit's connects its amplifiers' models as its top level does, so "
        "they load one another. numerator and denominator are the coefficients n0, n1, ... "
        "and d0, d1, ... of s^0, s^1, ..., exact, d0 = 1. poles_rad_s and zeros_rad_s are "
        "the roots of each factor in s, each -c[k-1]/c[k] of its coefficients c: exact "
        "for a factor of degree 1, else the estimate for real roots far apart; a positive "
        "one is in the right half-plane. With two outputs, the output is their "
        "difference. terms, each in those before it: A0 = n0, the DC gain; wgbw = "
        "|n0/d1|, the gain-bandwidth product in rad/s; kft = n1/d1, the feedthrough; wu, "
        "the unity-gain frequency in rad/s of n0 + n1 s over 1 + d1 s: exact for one pole "
        "and one zero, an estimate past that, imaginary where the gain stays below 1. With "
        "two outputs, n0, n0/d1 and n1/d1 are the differences of the outputs'. gain_db is "
        "exact; gbw_mhz is the unity-gain frequency, as the AC testbenches measure it; "
        "pm_deg is 180 less how far the phase at wu lags the phase at DC, from the poles "
        "and zeros, and with two outputs the outputs' lags averaged, weighted by |n0/d1|.")


def positive(name: str) -> sympy.Symbol:
    """An element's symbol, its value positive, so that signs and |x| simplify."""
    return sympy.Symbol(name, positive=True)


def short(x: sympy.Expr) -> sympy.Expr:
    """`x` tidied, factored where that is as short; simplified if it holds an |x|."""
    if x.has(sympy.Abs):
        return sympy.simplify(x)
    return min([sympy.factor(x), tidy(x)], key=sympy.count_ops)


def first(c: list[sympy.Expr]) -> sympy.Expr:
    """The coefficient of s^1, 0 if there is none."""
    return c[1] if len(c) > 1 else sympy.S.Zero


def roots(c: list[sympy.Expr]) -> list[sympy.Expr]:
    """A polynomial's roots from its coefficients of s^0, s^1, ...: per factor in s, each
    -a[k-1]/a[k] of its coefficients a, exact for a factor of degree 1, else the estimate
    for real roots far apart."""
    found = []
    for f, times in sympy.factor_list(sympy.Add(*(x * s**k for k, x in enumerate(c))))[1]:
        a = list(reversed(sympy.Poly(f, s).all_coeffs()))
        if times > 0:
            found += [short(-a[k - 1] / a[k]) for k in range(1, len(a))] * times
    return found


@dataclass
class Setup:
    """A network to solve H(s) on: the drive into it, and its outputs."""
    name: str
    net: Network
    drive: dict[str, sympy.Expr]  # each driven node's voltage per volt of the drive
    per: str                      # the drive: vd, or v(<input>)
    outputs: list[str]            # Ioutp's first
    load: str                     # the symbol each output's load stands for

    @property
    def source(self) -> str:
        if self.per != "vd":
            return self.per
        p, n = self.drive
        return f"vd, purely differential: {p} = vd/2, {n} = -vd/2"


@dataclass
class Response:
    """One output's voltage per volt of the drive: numerator / denominator, in s."""
    key: str                       # v(Ioutp) per vd
    numerator: list[sympy.Expr]    # the coefficients of s^0, s^1, ...
    denominator: list[sympy.Expr]  # the same; the first is 1

    @cached_property
    def poles(self) -> list[sympy.Expr]:
        return roots(self.denominator)

    @cached_property
    def zeros(self) -> list[sympy.Expr]:
        return roots(self.numerator)


def load(net: Network, outputs: list[str], within: str) -> str:
    """A capacitor from each output to GND, every one standing for CL_<within>."""
    for name, out in zip(["CL"] if len(outputs) == 1 else ["CLp", "CLn"], outputs):
        net.add(Line(name, [out, GND], ["{CL}"]), [out, GND], within)
    return "CL" + (f"_{within}" if within else "")


def amplifier(design: str, name: str, record: dict, values: dict) -> Setup:
    """Block `name`'s model, without the elements its values leave out."""
    net = model(design, name, record)
    net.elements = [e for e in net.elements if values.get(e.symbol) not in ABSENT]
    port = {p.lower(): p for p, n in record["ports"].items() if n.lower() not in GROUND}
    pair = record.get("differential_inputs") or []
    if len(pair) == 2:
        drive, per = {pair[0]: sympy.S.Half, pair[1]: -sympy.S.Half}, "vd"
    else:  # one input, on Vinn
        single = next(port[p] for p in ("vinp", "vinn") if p in port)
        drive, per = {single: sympy.S.One}, f"v({single})"
    outputs = [port[p] for p in ("ioutp", "ioutn") if p in port]
    return Setup(f"{name} ({path(record)})", net, drive, per, outputs,
                 load(net, outputs, path(record)))


def circuit(design: str, hierarchy: dict, values: dict) -> Setup | None:
    """The top level, its amplifiers' models connected as it connects them; None if the
    circuit has no amplifier's input and output."""
    d, root = hierarchy[MODE], hierarchy["root"]
    unit = next((u for u in hierarchy["levels"][root["level"] - 1]["top"]
                 if u["instance"] == root["instance"]), {})
    inputs, outputs = unit.get("inputs", []), unit.get("outputs", [])
    if d["top_level"] < 2 or not inputs or not outputs:
        return None
    records = d["blocks"]
    defs = {x.name: x for x in read_subckts(RESULTS / design / d["netlist"])}
    net = Network(d["subckt"])
    for e in defs[d["subckt"]].elements:
        if not e.call:  # a passive no block took: its own symbol
            net.add(e, e.nodes)
            continue
        sub, record = defs[e.rest[0]], records[e.rest[0]]
        on = {p.lower(): n for p, n in zip(sub.ports, e.nodes)}
        for x in sub.elements:
            net.add(x, [on.get(n.lower(), f"{e.name}.{n}") for n in x.nodes], path(record))
    net.elements = [x for x in net.elements if values.get(x.symbol) not in ABSENT]

    def side(ports: tuple[str, str], nodes: list[str]) -> list[str]:
        """Two nodes in the order an amplifier on both has them: Vinp, Vinn or Ioutp, Ioutn."""
        for r in records.values():
            on = {p.lower(): n for p, n in r["ports"].items()}
            if r["level"] == 2 and all(p in on for p in ports) \
                    and {on[p] for p in ports} == set(nodes):
                return [on[p] for p in ports]
        return nodes

    if len(inputs) == 2:
        p, n = side(("vinp", "vinn"), inputs)
        drive, per = {p: sympy.S.Half, n: -sympy.S.Half}, "vd"
    else:
        drive, per = {inputs[0]: sympy.S.One}, f"v({inputs[0]})"
    outputs = side(("ioutp", "ioutn"), outputs) if len(outputs) == 2 else outputs
    return Setup(d["subckt"], net, drive, per, outputs, load(net, outputs, ""))


def transfer(setup: Setup) -> list[Response]:
    """Each output's voltage per volt of the drive, the outputs open but for their loads:
    i = Y v at the inputs and outputs, i = 0 at the outputs, so v_o = -Y_oo^-1 Y_oi v_i."""
    drive = {n.lower(): v for n, v in setup.drive.items()}
    y = port_equations(setup.net, [*drive, *(o.lower() for o in setup.outputs)], positive)
    k = len(drive)
    y_oo = y[k:, k:]
    v = -y_oo.adjugate() * y[k:, :k] * sympy.Matrix(list(drive.values())) / y_oo.det()
    responses = []
    for o, h in zip(setup.outputs, v):
        key = f"v({o}) per {setup.per}"
        num, den = (sympy.Poly(x, s) for x in sympy.fraction(sympy.cancel(h)))
        d0 = den.coeff_monomial(1)
        if d0 == 0 or den.degree() < 1:
            raise SystemExit(f"{setup.name}: {key} has "
                             f"{'a pole at s = 0' if d0 == 0 else 'no pole'}")
        n, d = ([short(c / d0) for c in reversed(p.all_coeffs())] for p in (num, den))
        if any(c == 0 for c in [*n, *d]):
            raise SystemExit(f"{setup.name}: {key} = ({num.as_expr()}) / ({den.as_expr()}) "
                             f"has a coefficient of 0, so its roots cannot be estimated")
        responses.append(Response(key, n, d))
    return responses


def estimates(responses: list[Response]) -> tuple[dict[str, str], dict[str, str]]:
    """The terms, then gain_db, gbw_mhz and pm_deg in them, of the output: one, or the
    difference of two."""
    sign = [1, -1][:len(responses)]

    def total(term) -> sympy.Expr:
        return short(sympy.Add(*(w * term(r) for w, r in zip(sign, responses))))

    terms = {"A0": total(lambda r: r.numerator[0]),                          # H(0)
             "wgbw": short(sympy.Abs(total(lambda r: r.numerator[0] / r.denominator[1]))),
             "kft": total(lambda r: first(r.numerator) / r.denominator[1]),
             "wu": "wgbw*sqrt((1 - 1/A0**2)/(1 - kft**2))"}
    wu = sympy.Symbol("wu", positive=True)

    def lag(r: Response) -> sympy.Expr:
        """How far its phase at wu lags its phase at DC, in radians."""
        return (sympy.Add(*(sympy.atan(short(-wu / p)) for p in r.poles))
                + sympy.Add(*(sympy.atan(short(wu / z)) for z in r.zeros)))

    if len(responses) == 1:
        delay = lag(responses[0])
    else:  # the outputs' lags, weighted by their shares of wgbw
        weight = [short(sympy.Abs(r.numerator[0] / r.denominator[1])) for r in responses]
        delay = sympy.Add(*(w * lag(r) for w, r in zip(weight, responses))) / sympy.Add(*weight)
    return ({k: str(v) for k, v in terms.items()},
            {"gain_db": "20*log(Abs(A0))/log(10)", "gbw_mhz": "wu/(2000000*pi)",
             "pm_deg": f"180 - 180*({delay})/pi"})


def performance(setup: Setup, head: dict | None = None) -> dict:
    """Solve, print and return `setup`'s performance, as the equations tree keeps it."""
    responses = transfer(setup)
    terms, found = estimates(responses)
    print(f"{setup.name}: {' - '.join(f'v({o})' for o in setup.outputs)} per {setup.source}; "
          f"{setup.load} from each output to GND")
    for r in responses:
        num, den = (sympy.Add(*(c * s**k for k, c in enumerate(x)))
                    for x in (r.numerator, r.denominator))
        print(f"  {r.key} = ({num}) / ({den})")
        print(f"    poles  {', '.join(map(str, r.poles))}")
        if r.zeros:
            print(f"    zeros  {', '.join(map(str, r.zeros))}")
    for k, v in (terms | found).items():
        print(f"  {k} = {v}")
    print()
    outputs = " and from ".join(setup.outputs)
    return {**(head or {}), "input": setup.source,
            "output": " - ".join(f"v({o})" for o in setup.outputs),
            "load": {setup.load: f"from {outputs} to GND"},
            "transfer_function": {r.key: {"numerator": [str(c) for c in r.numerator],
                                          "denominator": [str(c) for c in r.denominator],
                                          "poles_rad_s": [str(p) for p in r.poles],
                                          "zeros_rad_s": [str(z) for z in r.zeros]}
                                  for r in responses},
            "terms": terms, **found}


def blocks(nodes: dict) -> dict[str, dict]:
    """Every block of the equations tree under `nodes`, by name."""
    found = {}
    for node in nodes.values():
        if isinstance(node, dict) and "block" in node:
            found[node["block"]] = node
            found |= blocks(node.get("made_of") or {})
    return found


def store(target: Path, tree: dict, circuit: str, amplifiers: dict[str, dict],
          top: dict | None) -> Path:
    """The equations tree, each amplifier's performance before what it is made of, and
    the circuit's before its blocks."""
    def place(nodes: dict) -> None:
        for key, node in list(nodes.items()):
            if isinstance(node, dict) and "block" in node:
                if node["block"] in amplifiers:
                    nodes[key] = {**{k: v for k, v in node.items()
                                     if k not in ("performance", "made_of")},
                                  "performance": amplifiers[node["block"]],
                                  **({"made_of": node["made_of"]} if "made_of" in node else {})}
                place(node.get("made_of") or {})

    place(tree[circuit])
    out = {k: v for k, v in tree.items() if k not in ("performance_note", "performance", circuit)}
    out |= {"performance_note": NOTE, "performance": top, circuit: tree[circuit]}
    return write_text(target, json.dumps(out, indent=2) + "\n")


def solve(design: str) -> Path:
    hierarchy = hierarchy_of(design)
    d = hierarchy[MODE]
    target = RESULTS / design / f"{design}_{MODE}_equations.json"
    if not target.is_file():
        raise SystemExit(f"{shown(target)}: not found; run mna-solve.py for every block first")
    tree = json.loads(target.read_text(encoding="utf-8"))
    nodes = blocks(tree.get(d["subckt"], {}))
    values: dict[str, str | None] = {}
    for b in d["blocks"]:
        if nodes.get(b, {}).get("values") is None:
            raise SystemExit(f"{b}: no values in {shown(target)}; run mna-solve.py "
                             f"{design} {b} first")
        values |= nodes[b]["values"]
    amplifiers = {b: performance(amplifier(design, b, r, values))
                  for b, r in d["blocks"].items() if r["level"] == 2}
    top = circuit(design, hierarchy, values)
    whole = performance(top, {"circuit": d["subckt"], "from_level": d["top_level"]}) \
        if top else None
    if not amplifiers:
        print(f"{design}: no amplifier at level 2, so no transfer function")
    elif not whole:
        print(f"{d['subckt']}: no amplifier's input and output on its ports, so none of its own")
    return store(target, tree, d["subckt"], amplifiers, whole)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("design", help="the design under results/ (5t-ota)")
    print(f"  wrote {shown(solve(parser.parse_args(argv[1:]).design))}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
