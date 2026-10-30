"""Stage 2, step 0: the design space, sampled.

    python src/stage2_feasible-region/design-space.py 5t-ota [--gain-db 45] [--samples 400000]

Reads src/stage2_feasible-region/<design>.yaml and stage 1's results, walks the
circuit's DC operating point, draws designs from the space and keeps the realizable
ones. Writes results/<design>/feasible-region/design-space.json, the run's inputs and
the DC model, which every later step reads, and designs.npz, the designs. The
method: README.md.
"""

from __future__ import annotations

import argparse
import sys

import numpy as np

from devices import DESIGNS, Space, bias, save_designs
from region import (SPACE, Ladder, meets, out_dir, rounded, save_json, setup, shown, si, span)

SPEC_FLAGS = {"gain_db": "min", "gbw_mhz": "min", "pm_deg": "min", "power_uw": "max"}


def transistor_spans(designs, mask: np.ndarray) -> dict:
    """Per transistor, the span of each quantity of its operating point over `mask`."""
    out = {}
    for t, o in designs.op.items():
        out[t] = {"L_um": sorted({rounded(x) for x in o["L_um"][mask]}),
                  **{k: span(v[mask]) for k, v in o.items() if k != "L_um"}}
    return out


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("design", help="a design stage 1 has run on: 5t-ota")
    for key, bound in SPEC_FLAGS.items():
        parser.add_argument(f"--{key.replace('_', '-')}", type=float, metavar=key.upper(),
                            help=f"the {key} spec's {bound}, overriding the yaml's")
    parser.add_argument("--samples", type=int, help="designs to draw, overriding the yaml's")
    parser.add_argument("--seed", type=int, help="the draw's seed, overriding the yaml's")
    args = parser.parse_args(argv[1:])

    overrides = {f"space.{k}": getattr(args, k) for k in ("samples", "seed")
                 if getattr(args, k) is not None}
    run = setup(args.design)
    for key, bound in SPEC_FLAGS.items():
        value = getattr(args, key)
        if value is not None:
            overrides[f"specs.{key}"] = {**run.specs.get(key, {}), bound: value}
    run = setup(args.design, overrides)

    ladder = Ladder(args.design)
    dc = bias(args.design, run, ladder)
    space = Space(run, ladder, dc)
    designs, dropped = space.sample()
    feasible = meets(run.guarded, designs.values)
    folder = out_dir(args.design)
    save_designs(folder / DESIGNS, designs)
    everything = np.ones(designs.count, dtype=bool)
    save_json(folder / SPACE, {
        "design": args.design,
        "inputs": run.as_json(),
        "dc_model": {
            "assumes": "the inputs at VCM_V and balanced: twins carry equal currents, and a "
                       "drain nothing else sets sits at its twin's drain voltage. |VGS|, "
                       "|VDS| and |VSB|: a pfet's read as VSG, VSD and VBS. Transistors "
                       "sharing a VGS share L. Saturated means VDS >= 2/(gm/ID).",
            **dc.as_json()},
        "free_current_span_a": {c: [rounded(a), rounded(b)] for c, (a, b) in space.current_span.items()},
        "designs": {"drawn": run.samples, "realizable": designs.count,
                    "meeting_specs": int(feasible.sum()),
                    "not_realizable": dict(sorted(dropped.items(), key=lambda kv: -kv[1])),
                    "kept_in": DESIGNS},
        "realizable": transistor_spans(designs, everything),
    })

    print(f"{args.design}: {shown(run.path)}")
    def listed(specs: dict) -> str:
        return ", ".join(f"{k} {' '.join(f'{b} {v:g}' for b, v in bound.items())}"
                         for k, bound in specs.items())
    print(f"specs: {listed(run.specs)}; the equations held to {listed(run.guarded)}")
    print("DC model:")
    for n, v in dc.nodes.items():
        print(f"  {n:<8} = {v}")
    for g, members in dc.groups.items():
        print(f"  {g}: {', '.join(members)} share it, and L")
    for t in dc.transistors:
        print(f"  ID({t}) = {dc.current[t]}")
    print(f"  free: {', '.join(f'{c} in [{si(a, 'A')}, {si(b, 'A')}]' for c, (a, b) in space.current_span.items())}")
    print(f"designs: {run.samples} drawn, {designs.count} realizable, "
          f"{int(feasible.sum())} meet the specs")
    for reason, count in sorted(dropped.items(), key=lambda kv: -kv[1])[:6]:
        print(f"  {count:>8} dropped: {reason}")
    print(f"wrote {shown(folder / SPACE)}, {shown(folder / DESIGNS)}")
    if not feasible.any():
        print("no realizable design meets the specs", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
