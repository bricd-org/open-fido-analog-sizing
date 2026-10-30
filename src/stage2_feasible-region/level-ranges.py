"""Stage 2, steps 1 to 3: the feasible range of every element of one level.

    python src/stage2_feasible-region/level-ranges.py 5t-ota 2   # 2 amplifiers, 1 primitives, 0 transistors

The specs, through stage 1's equations, pick the feasible designs out of the realizable
ones design-space.py kept; this gives the span of each element of the level over them,
beside its span over every realizable design. From the top level down, it also says
how many realizable designs fall inside the ranges the level above handed down, and how
many of those meet the specs. Writes results/<design>/feasible-region/level-<n>_ranges.json.
The method: README.md.
"""

from __future__ import annotations

import argparse
import sys

import sympy

from devices import realizable
from region import (inputs, load_json, meets, out_dir, save_json, shown, si, span, unit_of,
                    within)

DESCRIBES = {0: "the transistors' small-signal models", 1: "the primitives' abstract models"}


def ranges_file(design: str, level: int):
    return out_dir(design) / f"level-{level}_ranges.json"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("design", help="a design design-space.py has run on: 5t-ota")
    parser.add_argument("level", type=int, help="the level: its top (2) down to 0")
    args = parser.parse_args(argv[1:])

    run = inputs(args.design)
    space, designs = realizable(args.design, run)
    ladder = space.ladder
    if not 0 <= args.level <= ladder.top:
        raise SystemExit(f"{args.design}: levels run from 0 to {ladder.top}")
    feasible = meets(run.guarded, designs.values)
    if not feasible.any():
        raise SystemExit(f"{args.design}: no realizable design meets the specs")

    pushed = ladder.pushed_down(args.level)
    drives = {str(s) for t in pushed.values() for s in sympy.sympify(t).free_symbols}
    count = {"realizable": designs.count, "meeting_specs": int(feasible.sum())}
    if args.level < ladder.top:
        above = load_json(ranges_file(args.design, args.level + 1), f"level-ranges.py {args.design} "
                                                                    f"{args.level + 1}")
        inside = within(designs.values, above["blocks"])
        count["inside_ranges_above"] = int(inside.sum())
        count["of_which_meet_specs"] = int((inside & feasible).sum())
        if (feasible & ~inside).any():
            raise SystemExit(f"{int((feasible & ~inside).sum())} designs meeting the specs fall "
                             f"outside level {args.level + 1}'s ranges: rerun it")

    blocks = {}
    for b in ladder.at(args.level):
        kind = b.kind if args.level else space.dc.transistors[b.name].model
        entry = {"kind": kind}
        if args.level == 0:
            entry["stands_for"] = sorted([b.name, *(t for t, twin in ladder.twins.items()
                                                   if twin == b.name)])
        entry["elements"] = {
            k: {"unit": unit_of(k), "feasible": span(designs.values[k][feasible]),
                "realizable": span(designs.values[k]), "drives_specs": k in drives}
            for k in b.values}
        blocks[b.name] = entry

    describes = DESCRIBES.get(args.level, "the amplifiers' abstract models")
    path = save_json(ranges_file(args.design, args.level), {
        "design": args.design,
        "level": args.level,
        "describes": describes,
        "specs": run.specs,
        "held_to": run.guarded,
        "note": "feasible: the span of each element over the realizable designs that meet the "
                "specs; realizable: over every realizable design. drives_specs: the element is "
                "in the performance terms pushed down to this level (pushed_down, each term in "
                "this level's symbols). inside_ranges_above: how many realizable designs lie "
                "inside every feasible range of the level above, as if only those ranges were "
                "handed down.",
        "designs": count,
        "pushed_down": pushed,
        "blocks": blocks,
    })

    print(f"level {args.level}: {describes} -- {count['meeting_specs']} of {count['realizable']} "
          f"realizable designs meet the specs")
    if "inside_ranges_above" in count:
        print(f"  inside level {args.level + 1}'s ranges alone: {count['inside_ranges_above']}, "
              f"of which {count['of_which_meet_specs']} meet the specs")
    for name, entry in blocks.items():
        twins = f" = {', '.join(entry['stands_for'])}" if len(entry.get("stands_for", [])) > 1 else ""
        print(f"{name} ({entry['kind']}){twins}")
        for k, r in entry["elements"].items():
            u = r["unit"]
            print(f"  {k:<12} {si(r['feasible'][0], u):>10} .. {si(r['feasible'][1], u):<10}"
                  f"  realizable {si(r['realizable'][0], u)} .. {si(r['realizable'][1], u)}"
                  f"{'   drives the specs' if r['drives_specs'] else ''}")
    print(f"wrote {shown(path)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
