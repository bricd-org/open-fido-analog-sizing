"""Check the gm/ID estimates against ngspice, across the feasible region.

    python src/run.py [config.yaml]

Samples the screen's feasible region, sizes each point with the forward pass,
simulates it, and plots estimate against measurement. See src/README.md.
"""

from __future__ import annotations

import json
import sys
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path

import numpy as np
import yaml
from pygmid import Lookup

from analog_sizing import Design, DesignError
from analog_sizing.config import get_config
from analog_sizing.fsutil import write_text
from analog_sizing.plotting import use_style

sys.path.insert(0, str(Path(__file__).resolve().parent.parent
                       / "gmid_scripts" / "cs_amp"))
from cs_amp_inverse import (  # noqa: E402
    DEFAULT_LENGTHS, GMID_MAX, GMID_MIN, SizingError, Specs,
    check_lengths, feasible_range, read_specs,
)
import cs_amp_forward  # noqa: E402

DEFAULT_CONFIG = Path(__file__).with_name("config.yaml")

#: Estimate and measurement share these keys, so they are what can be compared.
COMPARED = ("gain_db", "gbw_mhz")

EST_COLOUR, SIM_COLOUR = "#1d4ed8", "#b91c1c"
LENGTH_CMAP = "viridis"


@dataclass
class Point:
    """One sampled design: what was asked for, estimated, and measured."""

    length_um: float
    gmid: float
    current_a: float
    w_um: float
    vgs_v: float
    est: dict[str, float] = field(default_factory=dict)
    sim: dict[str, float] = field(default_factory=dict)

    @property
    def simulated(self) -> bool:
        return all(k in self.sim for k in COMPARED)

    def error(self, key: str) -> float:
        """Measured against estimated, as a percentage of the estimate."""
        return (self.sim[key] / self.est[key] - 1.0) * 100.0


def load_settings(path: Path) -> dict:
    """The runner's own parameters. Design targets stay with the circuit."""
    if not path.is_file():
        raise DesignError(f"no config for run.py: {path}")
    settings = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    for key in ("design", "points", "seed"):
        if key not in settings:
            raise DesignError(f"{path}: missing required key {key!r}")
    return settings


def sample(specs: Specs, lengths, count: int, grid_points: int,
           rng: np.random.Generator) -> list[tuple[float, float, float]]:
    """``(L, gm/ID, ID)`` drawn from the feasible region. See src/README.md."""
    device = specs.devices[0]
    lut = Lookup(str(device.table))
    grid = np.linspace(GMID_MIN, GMID_MAX, grid_points)

    pools: list[tuple[np.ndarray, np.ndarray, np.ndarray]] = []
    for length in lengths:
        kept = feasible_range(lut, device, length, grid, specs)
        if kept is None:
            continue
        gmid, _av0, _ft, _vgs, current = kept
        if current is None:
            raise SizingError("the screen returned no currents to sample from")
        pools.append((np.full(gmid.shape, length), gmid, current))
    if not pools:
        raise SizingError("no length is feasible, so there is nothing to sample")

    length_of = np.concatenate([p[0] for p in pools])
    gmid_of = np.concatenate([p[1] for p in pools])
    floor_of = np.concatenate([p[2] for p in pools])

    pick = rng.integers(0, length_of.size, count)
    ceiling = specs.current_max_a
    current = rng.uniform(floor_of[pick],
                          floor_of[pick] if ceiling is None else ceiling)
    return list(zip(length_of[pick], gmid_of[pick], current))


def estimate(draws) -> list[Point]:
    """Run the forward pass over the sampled points."""
    points = []
    for length, gmid, current in draws:
        op = cs_amp_forward.main(float(gmid), float(length), current=float(current))
        points.append(Point(
            length_um=op.length_um, gmid=op.gmid, current_a=op.id_a,
            w_um=op.w_um, vgs_v=op.vgs_v,
            est={"gain_db": op.gain_db, "gbw_mhz": op.gbw_mhz,
                 "power_uw": op.power_uw},
        ))
    return points


def simulate(design: Design, points: list[Point], settings: dict) -> None:
    """Fill in each point's measurements, in place."""
    targets = settings["apply"]
    testbench = settings.get("testbench") or design.testbenches[0]
    for i, point in enumerate(points, start=1):
        design.set_sizes({
            instance: {parameter: getattr(point, source)
                       for parameter, source in wants.items()}
            for instance, wants in targets.items()
        })
        run = design.run(testbench, check=False)
        point.sim = dict(run.measurements)
        status = ("  ".join(f"{k} {point.sim[k]:8.2f} ({point.error(k):+6.1f}%)"
                            for k in COMPARED)
                  if point.simulated else "no measurements")
        print(f"[{i:3d}/{len(points)}] L={point.length_um:<5g} "
              f"gmid={point.gmid:5.2f} ID={point.current_a * 1e6:6.1f}uA "
              f"W={point.w_um:8.2f}um | {status}", flush=True)


def summarise(points: list[Point], specs: Specs) -> dict:
    """Median and spread of the error, plus how many actually met spec."""
    done = [p for p in points if p.simulated]
    out: dict[str, object] = {"sampled": len(points), "simulated": len(done)}
    for key in COMPARED:
        if not done:
            continue
        errors = np.array([p.error(key) for p in done])
        out[key] = {
            "median_error_pct": float(np.median(errors)),
            "mean_abs_error_pct": float(np.mean(np.abs(errors))),
            "worst_error_pct": float(errors[np.argmax(np.abs(errors))]),
        }
    floors = {"gain_db": specs.gain_db, "gbw_mhz": specs.gbw_mhz}
    out["met_in_simulation"] = {
        key: sum(1 for p in done if p.sim[key] >= floor)
        for key, floor in floors.items() if floor is not None
    }
    return out


def plot(points: list[Point], specs: Specs, path: Path) -> Path:
    """Estimate against measurement, one parity panel per compared spec."""
    import matplotlib as mpl
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    done = [p for p in points if p.simulated]
    if not done:
        raise DesignError("nothing simulated, so there is nothing to plot")

    use_style()
    lengths = sorted({p.length_um for p in done})
    cmap = mpl.colormaps[LENGTH_CMAP]
    shade = {L: cmap(i / max(len(lengths) - 1, 1)) for i, L in enumerate(lengths)}
    colours = [shade[p.length_um] for p in done]

    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.8))
    floors = {"gain_db": specs.gain_db, "gbw_mhz": specs.gbw_mhz}
    units = {"gain_db": "dB", "gbw_mhz": "MHz"}

    for ax, key in zip(axes, COMPARED):
        est = np.array([p.est[key] for p in done])
        sim = np.array([p.sim[key] for p in done])
        lo = min(est.min(), sim.min()) * 0.85
        hi = max(est.max(), sim.max()) * 1.15
        ax.plot([lo, hi], [lo, hi], color="0.35", linewidth=1.2,
                linestyle=(0, (6, 3)), zorder=2, label="estimate = measurement")
        if floors[key] is not None:
            ax.axhspan(lo, floors[key], color="#fca5a5", alpha=0.25, zorder=1)
            ax.axhline(floors[key], color="#b91c1c", linewidth=1.0,
                       linestyle=":", zorder=2)
        ax.scatter(est, sim, c=colours, s=26, edgecolor="white",
                   linewidth=0.4, zorder=3)
        if key == "gbw_mhz":
            ax.set_xscale("log")
            ax.set_yscale("log")
        ax.set_xlim(lo, hi)
        ax.set_ylim(lo, hi)
        ax.set_aspect("equal", adjustable="box")
        ax.set_xlabel(f"gm/ID estimate   ({units[key]})")
        ax.set_ylabel(f"ngspice   ({units[key]})")
        median = np.median((sim / est - 1) * 100)
        ax.set_title(f"{key}   median {median:+.1f}%", fontsize=10)
        ax.legend(fontsize=7, loc="upper left", frameon=True)

    ax = axes[2]
    for key, colour, marker in zip(COMPARED, (EST_COLOUR, SIM_COLOUR), ("o", "^")):
        ax.scatter([p.gmid for p in done], [p.error(key) for p in done],
                   s=24, marker=marker, facecolor="none", edgecolor=colour,
                   linewidth=0.9, label=key)
    ax.axhline(0.0, color="0.35", linewidth=1.2, linestyle=(0, (6, 3)))
    ax.set_xlabel(r"$g_m/I_D$   (S/A)")
    ax.set_ylabel("measurement - estimate   (% of estimate)")
    ax.set_title("error against bias point", fontsize=10)
    ax.legend(fontsize=8, loc="best", frameon=True)

    rows = [Line2D([], [], marker="o", linestyle="none", markersize=6,
                   markerfacecolor=shade[L], markeredgecolor="white",
                   label=f"{L:g}") for L in lengths]
    fig.legend(handles=rows, title=r"$L$  ($\mu$m)", title_fontsize=8,
               fontsize=8, loc="center left", bbox_to_anchor=(1.0, 0.5),
               bbox_transform=axes[1].transAxes, frameon=True)

    fig.suptitle(
        f"{len(done)} designs sampled from the gm/ID feasible region, "
        f"estimate vs ngspice", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))

    path = get_config().check_writable(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return path


def main(argv: list[str]) -> int:
    config_path = Path(argv[1]) if len(argv) > 1 else DEFAULT_CONFIG
    settings = load_settings(config_path)
    rng = np.random.default_rng(settings["seed"])

    specs = read_specs(settings.get("vds"), settings.get("vsb"))
    print(specs.summary())

    # sample() drops any length the screen rejects, so the default is the
    # whole PDK grid rather than a second pass over the screener.
    lengths = check_lengths(settings.get("lengths") or DEFAULT_LENGTHS)
    draws = sample(specs, lengths, int(settings["points"]),
                   int(settings.get("grid", 400)), rng)
    print(f"\nsampled {len(draws)} designs from {len({d[0] for d in draws})} "
          f"lengths (seed {settings['seed']})\n")

    points = estimate(draws)
    design = Design(settings["design"])
    simulate(design, points, settings)

    stats = summarise(points, specs)
    record = get_config().resolve(settings["record"])
    write_text(record, json.dumps({
        "ran": datetime.now().isoformat(timespec="seconds"),
        "config": str(config_path),
        "settings": settings,
        "summary": stats,
        "points": [asdict(p) for p in points],
    }, indent=2))

    print(f"\n{stats['simulated']} of {stats['sampled']} simulated")
    for key in COMPARED:
        if key in stats:
            s = stats[key]
            print(f"  {key:<10} median {s['median_error_pct']:+7.2f}%   "
                  f"mean |error| {s['mean_abs_error_pct']:6.2f}%   "
                  f"worst {s['worst_error_pct']:+8.2f}%")
    for key, met in stats["met_in_simulation"].items():
        print(f"  {key:<10} met by {met} of {stats['simulated']} in simulation")

    print(f"\nrecord : {record}")
    print(f"plot   : {plot(points, specs, get_config().resolve(settings['plot']))}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
