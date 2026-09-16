"""What a search leaves behind.

Three artifacts, all under ``results/<design>/flow/``:

``optimization_log.txt``
    the running record -- every advice the strategy gave and why, every new
    incumbent, every bound change.
``optimization_results.md``
    the readable summary: the winning design point, its sizes, its predicted
    specs against the targets, and how the search got there.
``convergence.png``
    the best and the mean over the iterations, with the strategy's
    interventions marked, so a run that stalled and recovered looks different
    from one that simply converged.

``best_sizes.json`` is written by the loop rather than here, because it is not a
report: it is the handover to sign-off, and the only file in the run directory
that an ``asz run`` cannot overwrite.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

from analog_sizing.fsutil import write_text
from analog_sizing.units import format_value

__all__ = ["SearchLog", "write_results", "plot_convergence"]


@dataclass
class SearchLog:
    """A log file and the marks that end up on the convergence plot."""

    path: Path
    echo: bool = True
    interventions: list[tuple[int, str]] = field(default_factory=list)
    _logger: Any = field(default=None, repr=False)

    def __post_init__(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        logger = logging.getLogger(f"optimizer.{self.path.stem}.{id(self)}")
        logger.setLevel(logging.INFO)
        logger.propagate = False
        for handler in list(logger.handlers):
            logger.removeHandler(handler)
        handler = logging.FileHandler(self.path, mode="w", encoding="utf-8")
        handler.setFormatter(logging.Formatter(
            "%(asctime)s  %(message)s", datefmt="%H:%M:%S"))
        logger.addHandler(handler)
        self._logger = logger

    def write(self, text: str, *, echo: bool | None = None) -> None:
        self._logger.info(text)
        if self.echo if echo is None else echo:
            print(text, flush=True)

    def advice(self, iteration: int, advice) -> None:
        self.write(f"  [strategy] {advice.describe()}")
        if advice.mode != "hold" or advice.perturb or advice.narrow:
            self.interventions.append((iteration, advice.mode))

    def close(self) -> None:
        for handler in list(self._logger.handlers):
            handler.close()
            self._logger.removeHandler(handler)


# ----------------------------------------------------------------------
def write_results(
    path: Path,
    *,
    design: str,
    objective: str,
    best,
    specs: Mapping[str, Mapping[str, float]],
    space_description: str,
    seconds: float,
    evaluations: str,
    interventions: Sequence[tuple[int, str]],
    signoff: Mapping[str, float] | None = None,
    signoff_verdict: Mapping[str, bool] | None = None,
) -> Path:
    """The readable summary of one search."""
    lines = [f"# {design}: sizing search", ""]
    if best is None:
        lines += ["The search found no feasible design point.", "",
                  "## The space it searched", "", "```", space_description, "```"]
        return write_text(path, "\n".join(lines) + "\n")

    lines += [
        f"Minimised `{objective}`, reaching "
        f"**{format_value(objective, best.fitness)}** in {seconds:.1f} s "
        f"({evaluations}).",
        "",
        "## The design point", "", "```",
    ]
    lines += [f"{k:<10} = {v:.6g}" for k, v in best.params.items()]
    lines += ["```", "", "## The sizes it implies", "", "```"]
    lines += [f"{k:<10} = {v:.6g}" for k, v in best.sizes.items()]
    lines += ["```", ""]

    lines += ["## Predicted against target", "",
              "| spec | predicted | target | |", "| --- | --- | --- | --- |"]
    for key, value in best.specs.items():
        bound = specs.get(key) or {}
        target = "  ".join(f"{k} {v:g}" for k, v in bound.items()) or "-"
        ok = best.verdict.get(key)
        mark = "-" if ok is None else ("meets" if ok else "**MISSES**")
        lines.append(f"| {key} | {format_value(key, value)} | {target} | {mark} |")
    lines.append("")

    if signoff:
        lines += ["## Simulated at sign-off", "",
                  "Every testbench, re-run on the optimised sizes. This is the "
                  "number that counts; the column beside it is what the sizing "
                  "script predicted.", "",
                  "| spec | simulated | predicted | target | |",
                  "| --- | --- | --- | --- | --- |"]
        verdict = dict(signoff_verdict or {})
        for key in sorted(set(signoff) | set(best.specs)):
            bound = specs.get(key) or {}
            target = "  ".join(f"{k} {v:g}" for k, v in bound.items()) or "-"
            measured = signoff.get(key)
            predicted = best.specs.get(key)
            ok = verdict.get(key)
            mark = "-" if ok is None else ("meets" if ok else "**MISSES**")
            lines.append(
                f"| {key} | {format_value(key, measured) if measured is not None else '-'} "
                f"| {format_value(key, predicted) if predicted is not None else '-'} "
                f"| {target} | {mark} |"
            )
        lines.append("")

    lines += ["## The space it searched", "", "```", space_description, "```", ""]
    if interventions:
        lines += ["## Where the strategy intervened", "", "```"]
        lines += [f"iteration {i:<4} {mode}" for i, mode in interventions]
        lines += ["```", ""]
    return write_text(path, "\n".join(lines) + "\n")


# ----------------------------------------------------------------------
def plot_convergence(
    path: Path,
    history: Sequence[float],
    mean_history: Sequence[float],
    *,
    objective: str,
    interventions: Sequence[tuple[int, str]] = (),
    dpi: int = 200,
) -> Path | None:
    """Best and mean over the iterations, with the interventions marked."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from analog_sizing.plotting import use_style
    from analog_sizing.units import axis_label

    finite = [h for h in history if np.isfinite(h)]
    if len(finite) < 2:
        return None

    use_style()
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    iterations = np.arange(len(history))
    ax.plot(iterations, history, linewidth=1.5, label="best")
    means = np.array([m if np.isfinite(m) else np.nan for m in mean_history])
    if means.size == iterations.size and np.isfinite(means).any():
        ax.plot(iterations, means, linewidth=1.0, linestyle="--", color="C1",
                label="mean of the feasible swarm")

    colours = {"explore": "C2", "exploit": "C3", "hold": "0.7"}
    marked: set[str] = set()
    for iteration, mode in interventions:
        ax.axvline(iteration, color=colours.get(mode, "0.7"), linewidth=0.8,
                   linestyle=":", zorder=1,
                   label=mode if mode not in marked else None)
        marked.add(mode)

    ax.set_xlabel("iteration")
    ax.set_ylabel(axis_label(objective))
    ax.set_title(f"search convergence ({objective})", fontsize=9)
    ax.legend(fontsize=7, loc="best")
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    return path
