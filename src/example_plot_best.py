"""Re-simulate the sized design once more and plot the measurements.

This is the step after `example_sizing_loop.py`: the loop searches, this script
takes the sizes it settled on, runs every testbench one final time, and turns
the swept data into annotated plots.

    conda run -n gmid --no-capture-output python src/example_sizing_loop.py
    conda run -n gmid --no-capture-output python src/example_plot_best.py

The sizes come from ``results/<design>/sizes.json``, which the loop wrote, so
what gets plotted is exactly what was chosen -- no re-running of the search and
no chance of plotting a different circuit than the one that was picked.

PNGs land in ``results/<design>/plots/``.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

from analog_sizing import Design, DesignError, format_value

CONFIG = Path(__file__).parent / "example_sizing_loop.yaml"


def sized_sizes(design: Design) -> dict[str, dict[str, str]]:
    """The sizes the loop settled on, read back from its record."""
    record = design.workdir / "sizes.json"
    if not record.is_file():
        raise DesignError(
            f"{record} does not exist yet.\n"
            "Run src/example_sizing_loop.py first -- this script plots the "
            "design that search settled on."
        )
    data = json.loads(record.read_text(encoding="utf-8"))
    return data.get("final_sizes") or {}


def main() -> int:
    settings = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    design = Design(settings["design"])

    sizes = sized_sizes(design)
    print(f"{design.name}: re-simulating the sized design")
    for instance, params in sizes.items():
        print(f"  {instance:<4} " + " ".join(f"{k}={v}" for k, v in params.items()))
    design.set_sizes(sizes)

    print()
    runs = design.run_all(check=False)
    for testbench, run in runs.items():
        status = "ok" if run.ok else f"FAILED (exit {run.result.returncode})"
        print(f"  {testbench:<20} {status}")

    measured = design.measurements()
    verdict = design.specs_met()
    print()
    for key, value in measured.items():
        mark = ""
        if key in verdict:
            mark = "  PASS" if verdict[key] else "  FAIL"
        print(f"  {key:<20} {format_value(key, value):>22}{mark}")

    design.save()
    plots = design.plot()
    print()
    if not plots:
        print("no plots produced -- no analysis with a plotter reported data")
        return 1
    print(f"plots written to {design.plot_dir}")
    for path in plots:
        print(f"  {path.name}")
    return 0 if design.meets_specs() else 0


if __name__ == "__main__":
    sys.exit(main())
