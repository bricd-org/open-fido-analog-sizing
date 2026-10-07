"""Run the primitives flow on a topology.

    python primitives/run.py 5t-ota      # a topology, by name or path

1. extract-primitives.py finds the primitives the circuit is built from, and
   writes the circuit rebuilt from them, and their connectivity, to
   results/<design>/;
2. netlist-gen.py writes the small-signal model of each primitive it uses, in
   differential mode, to results/<design>/primitive-models/<primitive>_DM.spice;
3. build-hierarchy.py groups the primitives into amplifiers, and amplifiers
   into multi-stage ones, up to the root, and writes the circuit's small-signal
   model in differential mode: level 0, out of those primitive models, to
   <design>_differential_primitives.spice, and the levels above it, as
   subcircuits, to <design>_differential.spice;
4. mna-solve.py derives every block's element values from the level below it,
   one block at a time from the top level down, into
   <design>_differential_equations.json;
5. verify.py checks those equations in ngspice, level against level, and
   prints how closely each model matches the level below it. ngspice runs in
   the container, as for asz run.

Each step is the script you would run by hand; this one only runs them in
order, and stops at the first that fails.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from netlist import RESULTS, shown, topology

PRIMITIVES = Path(__file__).parent


def step(script: str, *args: Path | str) -> None:
    """Run one script of the flow, as if from the command line."""
    print(f"\n$ python primitives/{script} "
          + " ".join(shown(a) if isinstance(a, Path) else a for a in args), flush=True)
    done = subprocess.run([sys.executable, str(PRIMITIVES / script), *map(str, args)])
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
    step("verify.py", design)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
