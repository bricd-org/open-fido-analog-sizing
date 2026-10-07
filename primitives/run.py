"""Run the primitives flow on a topology.

    python primitives/run.py 5t-ota      # a topology, by name or path

1. extract-primitives.py finds the primitives the circuit is built from, and
   writes the circuit rebuilt from them, and their connectivity, to
   results/<design>/;
2. netlist-gen.py writes the small-signal model of each primitive it uses,
   small_signal_model.spice in the primitive's folder;
3. build-hierarchy.py groups the primitives into amplifiers, and amplifiers
   into multi-stage ones, up to the root, and writes the circuit's small-signal
   model in differential mode at levels 0, 1 and 2 -- level 0 out of those
   small_signal_model.spice files.

solve.py and merge_models.py stay where they are, to run by hand, until the
steps after these are settled.

Each step is the script you would run by hand; this one only runs them in
order, and stops at the first that fails.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from netlist import REPO, RESULTS, shown, topology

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
    manifest = json.loads((RESULTS / design / "primitives.json").read_text(encoding="utf-8"))
    used = dict.fromkeys(REPO / i["library"] for i in manifest["instances"])
    step("netlist-gen.py", *used)
    step("build-hierarchy.py", design)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
