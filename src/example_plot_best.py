"""Re-simulate the design the search chose, and plot the measurements.

This is the step after `example_sizing_loop.py`: the loop searches, this script
takes the values it settled on, runs every testbench one final time, and turns
the swept data into annotated plots.

    python src/example_sizing_loop.py                        # the OTA
    python src/example_plot_best.py

    python src/example_sizing_loop.py src/cs_amp_sizing.yaml # the CS stage
    python src/example_plot_best.py src/cs_amp_sizing.yaml

It takes the same config the loop was given, so it plots the same design. The
values come from ``results/<design>/best_sizes.json``, which only the sizing
loop writes. Reading ``sizes.json`` instead would be wrong: every ``asz run``
and ``asz plot`` overwrites that with whatever it just simulated, so it stops
describing the search result as soon as anything else touches the design.

PNGs land in ``results/<design>/plots/``.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

from analog_sizing import Design, DesignError, format_value

DEFAULT_CONFIG = Path(__file__).parent / "example_sizing_loop.yaml"
BEST_RECORD = "best_sizes.json"


def best_values(design: Design) -> tuple[dict, dict]:
    """The values the loop settled on, plus the rest of its record."""
    record = design.workdir / BEST_RECORD
    if not record.is_file():
        raise DesignError(
            f"{record} does not exist yet.\n"
            "Run src/example_sizing_loop.py first -- this script plots the "
            "design that search settled on."
        )
    data = json.loads(record.read_text(encoding="utf-8"))
    sizes = data.get("sizes")
    if not sizes:
        raise DesignError(f"{record} records no values; re-run the sizing loop.")
    return sizes, data


def main(argv: list[str]) -> int:
    config = Path(argv[1]) if len(argv) > 1 else DEFAULT_CONFIG
    settings = yaml.safe_load(config.read_text(encoding="utf-8"))
    design = Design(settings["design"])

    sizes, record = best_values(design)
    print(f"{design.name}: re-simulating the design the search chose "
          f"({record.get('chosen', 'time unknown')})")
    print(f"  objective: {record.get('objective')}  at  {record.get('point')}")
    for instance, params in sizes.items():
        print(f"  {instance:<4} " + " ".join(f"{k}={v}" for k, v in params.items()))
    design.set_sizes(sizes)

    print()
    runs = design.run_all(check=False)
    for testbench, run in runs.items():
        status = "ok" if run.ok else f"FAILED (exit {run.result.returncode})"
        print(f"  {testbench:<20} {status}")

    verdict = design.specs_met()
    print()
    for key, value in design.measurements().items():
        mark = ""
        if key in verdict:
            mark = "  PASS" if verdict[key] else "  FAIL"
        print(f"  {key:<20} {format_value(key, value):>22}{mark}")

    design.save()
    plots = design.plot()
    print()
    if not plots:
        print("no plots produced -- no analysis with a plotter reported data",
              file=sys.stderr)
        return 1
    print(f"plots written to {design.plot_dir}")
    for path in plots:
        print(f"  {path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
