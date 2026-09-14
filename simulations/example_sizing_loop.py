"""Worked example of the headless automation loop.

The user draws ``topologies/example_ota_5t.sch`` in the Xschem GUI. This script then
runs without any GUI at all: it reads the devices out of the drawing, tries a
few sizing candidates, and writes the best one back as a schematic the user can
open at the end.

    conda run -n gmid --no-capture-output python simulations/example_sizing_loop.py
    asz open example_ota_5t    # look at the result in Xschem

Replace :func:`candidates` with an optimizer (or an LLM proposing sizes) and the
rest of the loop stays the same.
"""

from __future__ import annotations

import numpy as np

from analog_sizing import Design

DESIGN = "example_ota_5t"
MIN_GAIN_DB = 30.0


def measure(result) -> dict[str, float]:
    """Pull DC gain, bandwidth and unity-gain frequency out of the AC plot."""
    ac = result.by_name("AC")
    freq = np.abs(ac["frequency"])
    gain = np.abs(ac["v(out)"])
    dc_gain = gain[0]
    below = gain < dc_gain / np.sqrt(2)
    unity = gain < 1.0
    return {
        "gain_db": 20 * np.log10(dc_gain),
        "bw_hz": float(freq[int(np.argmax(below))]) if below.any() else float("nan"),
        "ugb_hz": float(freq[int(np.argmax(unity))]) if unity.any() else float("nan"),
    }


def candidates():
    """The sizing candidates to try -- swap this for a real optimizer."""
    for w_in in (4, 8, 16):
        for l_load in (1.0, 2.0):
            yield {
                "M1": {"W": w_in, "L": 0.5},
                "M2": {"W": w_in, "L": 0.5},
                "M3": {"W": 8, "L": l_load},
                "M4": {"W": 8, "L": l_load},
                "M5": {"W": 12, "L": 1.0},
            }


def main() -> None:
    design = Design(DESIGN)
    print(design.describe())
    print()

    best = None
    for i, sizes in enumerate(candidates(), start=1):
        design.set_sizes(sizes)
        result = design.simulate(check=False)
        if not result.ok:
            print(f"[{i:02d}] simulation failed: {result.log_tail(3)}")
            continue
        m = measure(result)
        flag = ""
        if m["gain_db"] >= MIN_GAIN_DB and (best is None or m["ugb_hz"] > best[1]["ugb_hz"]):
            best, flag = (dict(sizes), m), "  <- best so far"
        print(
            f"[{i:02d}] Win={sizes['M1']['W']:>2} Lload={sizes['M3']['L']:>3} "
            f"| gain {m['gain_db']:5.1f} dB  BW {m['bw_hz']/1e3:7.1f} kHz  "
            f"UGB {m['ugb_hz']/1e6:6.2f} MHz{flag}"
        )

    if best is None:
        print(f"\nno candidate met the {MIN_GAIN_DB} dB gain target")
        return

    sizes, metrics = best
    design.reset_sizes()
    design.set_sizes(sizes)
    result = design.simulate()
    sized = design.save()

    print()
    print(f"best: gain {metrics['gain_db']:.1f} dB, UGB {metrics['ugb_hz']/1e6:.2f} MHz")
    print(f"sized schematic : {sized}")
    print(f"run directory   : {design.workdir}")
    print(f"view it with    : asz open {design.name}")


if __name__ == "__main__":
    main()
