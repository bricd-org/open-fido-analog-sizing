"""Worked example of the headless automation loop.

The user draws a topology in the Xschem GUI -- the circuit, its symbol, and a
``config.yaml`` saying what it is and what it must achieve. This script then
runs without any GUI at all: it reads the instances out of the drawing, tries
candidates against the standard testbenches, and writes the best one back as a
circuit the user can open at the end.

    python src/example_sizing_loop.py                        # the OTA
    python src/example_sizing_loop.py src/cs_amp_sizing.yaml # the CS stage
    python src/example_plot_best.py [config]                 # then plot it

What to search lives in the loop's own YAML, which names instance parameters
directly::

    sweep:
      tail_bias_v: [0.70, 0.75, 0.80]
    apply:
      tail_bias_v: [V1.value]

so anything the drawing carries -- device geometry *and* the circuit's own bias
sources -- is tunable without touching this file. Whatever the ``.sch`` has as
its default is simply the starting point; the loop overrides it.

The design *targets* are not here: they live with the circuit, in
``topologies/<design>/config.yaml``, and this loop asks the framework whether a
candidate meets them.

Replace :func:`candidates` with a real optimizer (or an LLM proposing values)
and the rest of the loop stays the same.
"""

from __future__ import annotations

import itertools
import json
import sys
from datetime import datetime
from pathlib import Path

import yaml

from analog_sizing import Design, DesignError, format_value
from analog_sizing.fsutil import write_text

DEFAULT_CONFIG = Path(__file__).with_suffix(".yaml")

#: Where the loop records what it chose. Only this script writes it, so a later
#: ``asz run`` or ``asz plot`` -- which overwrite sizes.json with whatever they
#: just simulated -- cannot be mistaken for the search result.
BEST_RECORD = "best_sizes.json"


def load_settings(path: Path) -> dict:
    settings = yaml.safe_load(path.read_text(encoding="utf-8"))
    sweep, apply_map = settings.get("sweep") or {}, settings.get("apply") or {}
    unmapped = sorted(set(sweep) - set(apply_map))
    if unmapped:
        raise DesignError(
            f"{path}: sweep variables {unmapped} have no 'apply' entry saying "
            "which instance parameters they drive, e.g. 'M1.W' or 'V1.value'."
        )
    stray = sorted(set(apply_map) - set(sweep))
    if stray:
        raise DesignError(f"{path}: 'apply' names {stray}, which are not swept.")
    return settings


def candidates(sweep: dict):
    """Every combination of the swept variables -- swap for a real optimizer."""
    keys = list(sweep)
    for values in itertools.product(*(sweep[k] for k in keys)):
        yield dict(zip(keys, values))


def sizes_for(point: dict, apply_map: dict) -> dict[str, dict[str, object]]:
    """Turn one point of the sweep into ``{instance: {parameter: value}}``.

    ``apply`` names targets as ``INSTANCE.PARAM``, so one swept variable can
    drive several instances at once -- a matched pair, say -- and a bias source
    is reached exactly like a device dimension.
    """
    sizes: dict[str, dict[str, object]] = {}
    for variable, targets in apply_map.items():
        value = point[variable]
        for target in targets:
            instance, dot, parameter = str(target).partition(".")
            if not (dot and instance and parameter):
                raise DesignError(
                    f"apply target {target!r} for {variable!r} must be "
                    "INSTANCE.PARAM, e.g. M1.W or I0.value"
                )
            sizes.setdefault(instance, {})[parameter] = value
    return sizes


def _label(point: dict, varying: list[str]) -> str:
    """Compact description of a candidate: only the variables that move."""
    return " ".join(f"{k}={point[k]}" for k in varying)


def main(argv: list[str]) -> int:
    config = Path(argv[1]) if len(argv) > 1 else DEFAULT_CONFIG
    settings = load_settings(config)
    design = Design(settings["design"])
    objective = settings["objective"]["maximize"]
    sweep, apply_map = settings["sweep"], settings["apply"]
    varying = [k for k, v in sweep.items() if len(v) > 1] or list(sweep)

    print(design.describe())
    print(f"\nsearching {config.name}: "
          f"{len(list(candidates(sweep)))} candidates, maximising {objective}\n")

    best: tuple[dict, dict[str, float]] | None = None
    for i, point in enumerate(candidates(sweep), start=1):
        design.set_sizes(sizes_for(point, apply_map))
        measured = design.measure(check=False)
        if not measured:
            print(f"[{i:02d}] {_label(point, varying)} -> no measurements")
            continue

        met = design.meets_specs()
        score = measured.get(objective, float("-inf"))
        flag = ""
        if met and (best is None or score > best[1].get(objective, float("-inf"))):
            best, flag = (dict(point), dict(measured)), "  <- best so far"

        nan = float("nan")
        print(
            f"[{i:02d}] {_label(point, varying):<34}"
            f"| gain {measured.get('gain_db', nan):5.1f} dB"
            f"  GBW {measured.get('gbw_mhz', nan):7.2f} MHz"
            f"  PM {measured.get('pm_deg', nan):5.1f} deg"
            f"  Vout {measured.get('vout_v', nan):5.2f} V"
            f"  P {measured.get('power_uw', nan):6.1f} uW"
            f"  {'specs met' if met else '.'}{flag}"
        )

    if best is None:
        print("\nno candidate met every spec in the topology's config.yaml")
        return 1

    point, measured = best
    design.reset_sizes()
    sizes = sizes_for(point, apply_map)
    design.set_sizes(sizes)
    design.run_all()
    sized = design.save()

    record = design.workdir / BEST_RECORD
    write_text(
        record,
        json.dumps(
            {
                "design": design.name,
                "chosen": datetime.now().isoformat(timespec="seconds"),
                "config": str(config),
                "objective": objective,
                "point": point,
                "sizes": sizes,
                "measurements": design.measurements(),
                "specs_met": design.specs_met(),
            },
            indent=2,
        ),
    )

    print()
    print(f"best ({objective} = {format_value(objective, measured[objective])}): {point}")
    for key, value in design.measurements().items():
        print(f"  {key:<20} {format_value(key, value)}")
    print(f"sized circuit : {sized}")
    print(f"chosen values : {record}")
    print(f"plot it with  : python src/example_plot_best.py {config}")
    print(f"view it with  : asz open {design.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
