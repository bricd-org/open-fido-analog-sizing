"""Worked example of the headless automation loop.

The user draws ``topologies/example_ota_5t/`` in the Xschem GUI -- the circuit,
its symbol, and a ``config.yaml`` saying what it is and what it must achieve.
This script then runs without any GUI at all: it reads the devices out of the
drawing, tries sizing candidates against the standard testbenches, and writes
the best one back as a circuit the user can open at the end.

    conda run -n gmid --no-capture-output python src/example_sizing_loop.py
    conda run -n gmid --no-capture-output python src/example_plot_best.py
    asz open example_ota_5t          # look at the result in Xschem

Its tunables -- which design, what to search, what to optimise -- live in
``example_sizing_loop.yaml`` next to this file. The design *targets* do not:
they live with the circuit, in ``topologies/<design>/config.yaml``, and this
loop asks the framework whether a candidate meets them.

Replace :func:`candidates` with a real optimizer (or an LLM proposing sizes) and
the rest of the loop stays the same.
"""

from __future__ import annotations

import itertools
import json
from datetime import datetime
from pathlib import Path

import yaml

from analog_sizing import Design, format_value

CONFIG = Path(__file__).with_suffix(".yaml")

#: Where the loop records what it chose. Only this script writes it, so a later
#: ``asz run`` or ``asz plot`` -- which overwrite sizes.json with whatever they
#: just simulated -- cannot be mistaken for the search result.
BEST_RECORD = "best_sizes.json"


def load_settings() -> dict:
    return yaml.safe_load(CONFIG.read_text(encoding="utf-8"))


def candidates(sweep: dict):
    """Every combination of the swept variables -- swap for a real optimizer."""
    keys = list(sweep)
    for values in itertools.product(*(sweep[k] for k in keys)):
        yield dict(zip(keys, values))


def sizes_for(point: dict) -> dict[str, dict[str, object]]:
    """Turn one point of the sweep into per-instance parameters.

    Biasing lives inside the circuit, so the tail reference V1 is just another
    topology instance: its value is searched alongside the device geometry.
    """
    return {
        "M1": {"W": point["input_pair_w"], "L": point["input_pair_l"]},
        "M2": {"W": point["input_pair_w"], "L": point["input_pair_l"]},
        "M3": {"W": point["load_w"], "L": point["load_l"]},
        "M4": {"W": point["load_w"], "L": point["load_l"]},
        "M5": {"W": point["tail_w"], "L": point["tail_l"]},
        "V1": {"value": point["tail_bias_v"]},
    }


def main() -> None:
    settings = load_settings()
    design = Design(settings["design"])
    objective = settings["objective"]["maximize"]

    print(design.describe())
    print()

    best: tuple[dict, dict[str, float]] | None = None
    for i, point in enumerate(candidates(settings["sweep"]), start=1):
        design.set_sizes(sizes_for(point))
        measured = design.measure(check=False)
        if not measured:
            print(f"[{i:02d}] {point} -> simulation produced no measurements")
            continue

        met = design.meets_specs()
        score = measured.get(objective, float("-inf"))
        flag = ""
        if met and (best is None or score > best[1].get(objective, float("-inf"))):
            best, flag = (dict(point), dict(measured)), "  <- best so far"

        nan = float("nan")
        print(
            f"[{i:02d}] Win={point['input_pair_w']:>2} Lload={point['load_l']:>3} "
            f"Vb={point['tail_bias_v']:.2f} "
            f"| gain {measured.get('gain_db', nan):5.1f} dB"
            f"  GBW {measured.get('gbw_mhz', nan):6.2f} MHz"
            f"  PM {measured.get('pm_deg', nan):5.1f} deg"
            f"  P {measured.get('power_uw', nan):6.1f} uW"
            f"  Vn {measured.get('vnoise_nv_rthz', nan):6.1f} nV/rtHz"
            f"  {'specs met' if met else 'specs NOT met'}{flag}"
        )

    if best is None:
        print("\nno candidate met every spec in the topology's config.yaml")
        return

    point, measured = best
    design.reset_sizes()
    design.set_sizes(sizes_for(point))
    design.run_all()
    sized = design.save()

    record = design.workdir / BEST_RECORD
    record.write_text(
        json.dumps(
            {
                "design": design.name,
                "chosen": datetime.now().isoformat(timespec="seconds"),
                "objective": objective,
                "point": point,
                "sizes": sizes_for(point),
                "measurements": design.measurements(),
                "specs_met": design.specs_met(),
            },
            indent=2,
        ),
        encoding="utf-8",
        newline="\n",
    )

    print()
    print(f"best ({objective} = {format_value(objective, measured[objective])}): {point}")
    for key, value in design.measurements().items():
        print(f"  {key:<20} {format_value(key, value)}")
    print(f"sized circuit : {sized}")
    print(f"chosen sizes  : {record}")
    print(f"run directory : {design.workdir}")
    print("plot it with  : python src/example_plot_best.py")
    print(f"view it with  : asz open {design.name}")


if __name__ == "__main__":
    main()
