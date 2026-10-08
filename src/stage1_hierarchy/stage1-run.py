"""Stage 1: run the whole hierarchy flow on a topology, step by step.

    python src/stage1_hierarchy/stage1-run.py 5t-ota    # a topology, by name or path

extract-primitives.py, netlist-gen.py, build-hierarchy.py, mna-solve.py once per
block from the top level down, tf-solve.py, then verify.py; it stops at the first
that fails. The steps: README.md.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from netlist import RESULTS, shown, topology

HERE = Path(__file__).parent


def step(script: str, *args: Path | str) -> None:
    """Run one script of the flow, as if from the command line."""
    print(f"\n$ python {shown(HERE / script)} "
          + " ".join(shown(a) if isinstance(a, Path) else a for a in args), flush=True)
    done = subprocess.run([sys.executable, str(HERE / script), *map(str, args)])
    if done.returncode:
        raise SystemExit(done.returncode)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("topology", help="a topology, by name (5t-ota) or path")
    args = parser.parse_args(argv[1:])
    design, _ = topology(args.topology)
    step("extract-primitives.py", args.topology)
    step("netlist-gen.py", design)
    step("build-hierarchy.py", design)
    hierarchy = json.loads((RESULTS / design / "hierarchy.json").read_text(encoding="utf-8"))
    for block in hierarchy["differential"]["blocks"]:  # listed from the top level down
        step("mna-solve.py", design, block)
    step("tf-solve.py", design)
    step("verify.py", design)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
