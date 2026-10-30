"""Stage 2: run the whole feasible-region flow on a design, step by step.

    python src/stage2_feasible-region/stage2-run.py 5t-ota [--gain-db 40] [--samples 400000]

design-space.py with any overrides given, level-ranges.py once per level from the top
down, gmid-ranges.py, then verify.py; it stops at the first that fails. Stage 1 must
have run on the design. The steps: README.md.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from region import RESULTS, Ladder, shown

HERE = Path(__file__).parent
OVERRIDES = ("gain_db", "gbw_mhz", "pm_deg", "power_uw", "samples", "seed")


def step(script: str, *args: str) -> None:
    """Run one script of the flow, as if from the command line."""
    print(f"\n$ python {shown(HERE / script)} {' '.join(args)}", flush=True)
    done = subprocess.run([sys.executable, str(HERE / script), *args])
    if done.returncode:
        raise SystemExit(done.returncode)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("design", help="a design stage 1 has run on: 5t-ota")
    for key in OVERRIDES:
        parser.add_argument(f"--{key.replace('_', '-')}", help="passed to design-space.py")
    parser.add_argument("--points", help="passed to verify.py")
    args = parser.parse_args(argv[1:])
    if not (RESULTS / args.design / "hierarchy.json").is_file():
        raise SystemExit(f"{args.design}: run stage 1 first "
                         f"(src/stage1_hierarchy/stage1-run.py {args.design})")
    overrides = [x for key in OVERRIDES if getattr(args, key) is not None
                 for x in (f"--{key.replace('_', '-')}", getattr(args, key))]
    step("design-space.py", args.design, *overrides)
    for level in range(Ladder(args.design).top, -1, -1):
        step("level-ranges.py", args.design, str(level))
    step("gmid-ranges.py", args.design)
    step("verify.py", args.design, *(["--points", args.points] if args.points else []))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
