"""Stage 3: the search itself.

Draw a feasible population, run the swarm, and let the strategy steer it. Every
candidate is judged by the generated gm/ID script against the lookup tables --
**no simulation happens here at all**. That is what stage 2 bought: a verdict
that costs a millisecond instead of a minute, so sixty generations of twenty
particles is a coffee break rather than a weekend.

What comes out is ``best_sizes.json``: the winning design point, the sizes it
implies, and what the script predicted for it. Stage 4 takes that file, applies
the sizes to the real schematic, and runs every testbench to find out whether
the prediction held.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

from agent import AgentReplyPending
from analog_sizing.fsutil import write_text
from analog_sizing.units import format_value
from settings import RunSettings
from sizing_script import SizingScript

from .evaluator import Candidate, Evaluator
from .population import initial_population
from .reporting import SearchLog, plot_convergence, write_results
from .space import DesignSpace
from .strategy import Strategy
from .swarm import Coefficients, Swarm

__all__ = ["SearchResult", "optimize"]


@dataclass
class SearchResult:
    """What the search found."""

    best: Candidate | None
    space: DesignSpace
    seconds: float = 0.0
    evaluations: str = ""
    history: list[float] = field(default_factory=list)
    mean_history: list[float] = field(default_factory=list)
    interventions: list[tuple[int, str]] = field(default_factory=list)
    best_sizes_path: Path | None = None

    @property
    def found(self) -> bool:
        """Whether a design point meeting every predicted spec was reached."""
        return self.best is not None and self.best.feasible

    @property
    def usable(self) -> bool:
        """Whether anything at all came back to hand to sign-off."""
        return self.best is not None and bool(self.best.sizes)


def optimize(settings: RunSettings, *, verbose: bool = True) -> SearchResult:
    """Run the swarm over the generated sizing script."""
    cfg = settings.section("pso")
    script = SizingScript.load(settings.script_path)
    objective = str(cfg.get("objective") or "area_um2")

    space = DesignSpace.build(
        script,
        specs=settings.specs(),
        conditions=settings.design.topology.conditions,
        overrides=cfg.get("bounds") or {},
    )
    evaluator = Evaluator(script, settings, objective=objective)
    seed = cfg.get("seed")
    rng = np.random.default_rng(None if seed is None else int(seed))

    log = SearchLog(settings.flow_dir / "optimization_log.txt", echo=verbose)
    log.write(f"searching {settings.design_name}, minimising {objective}")
    log.write(f"script: {script.path.name}")
    stale = space.unmatched(cfg.get("bounds"))
    if stale:
        log.write(
            f"  ! pso.bounds names {', '.join(stale)}, which {script.path.name}\n"
            f"    does not declare. Those entries do nothing. They are usually\n"
            f"    left over from a different circuit -- bounds are keyed by the\n"
            f"    sizing script's own variable names, and the script is rewritten\n"
            f"    whenever 'design:' changes."
        )
    log.write("space:\n" + space.describe())
    space_before = space.describe()
    journal = settings.journal()
    decisions: list[tuple[int, Any]] = []

    n_particles = int(cfg.get("particles") or 20)
    iterations = int(cfg.get("iterations") or 60)
    start = time.perf_counter()

    # -- the starting population ---------------------------------------
    log.write(f"\ndrawing {n_particles} feasible particles ...")
    population = initial_population(
        space, evaluator, n_particles=n_particles, rng=rng, verbose=verbose
    )
    log.write(f"  {population.describe()}")
    if population.why_not():
        log.write(population.why_not())
    if not population.candidates:
        log.write(
            "\nNo feasible design point exists anywhere in these bounds.\n"
            "The breakdown above says which constraint to argue with: a spec\n"
            "that rejects nearly every sized draw is either out of reach for\n"
            "this topology or being mispredicted by the sizing script, and\n"
            "stage 2's reports say which."
        )
        seconds = time.perf_counter() - start
        # a search that found nothing is exactly when the reasoning is worth
        # keeping -- the breakdown of what rejected each draw is the finding
        journal.search(
            objective=objective, space_before=space_before,
            population=population, decisions=[], best=None,
            seconds=seconds, evaluations=evaluator.stats,
        )
        log.close()
        return SearchResult(best=None, space=space, seconds=seconds,
                            evaluations=evaluator.stats)
    if population.size < n_particles:
        log.write(f"  ! only {population.size} of {n_particles} could be drawn; "
                  f"continuing with a smaller swarm")

    # -- the swarm ------------------------------------------------------
    swarm = Swarm(
        space, evaluator,
        n_particles=population.size,
        coefficients=Coefficients(
            inertia=float(cfg.get("inertia", 0.7)),
            cognitive=float(cfg.get("cognitive", 1.7)),
            social=float(cfg.get("social", 1.7)),
        ),
        max_velocity_updates=int(cfg.get("max_velocity_updates") or 5),
        rng=rng,
    )
    swarm.seed(population.positions, population.candidates,
               on_best=lambda c: log.write(f"  new best: {c.summary()}"))

    strategy = Strategy(settings, verbose=verbose)
    log.write(f"strategy: every {strategy.every} iterations, "
              f"agent {strategy.agent.describe()}" if strategy.every
              else "strategy: disabled, coefficients stay where they started")

    mean_history = [swarm.state.mean_fitness]
    log.write("\nstarting best: " + (swarm.gbest_candidate.summary()
                                     if swarm.gbest_candidate else "none"))

    for iteration in range(1, iterations + 1):
        swarm.step(on_best=lambda c: log.write(
            f"  new best at iteration {swarm.state.iteration}: {c.summary()}"))
        mean_history.append(swarm.state.mean_fitness)

        if verbose and iteration % 5 == 0:
            incumbent = (swarm.gbest_candidate.summary()
                         if swarm.gbest_candidate else "none")
            log.write(
                f"iteration {iteration:>3}  {incumbent:<58}"
                f"feasible {swarm.state.feasible_count}/{swarm.n}  "
                f"diversity {swarm.state.diversity:.2f}  "
                f"stagnation {swarm.state.stagnation}",
                echo=False,
            )

        if not strategy.due(iteration):
            continue
        try:
            advice = strategy.advise(swarm, evaluator, iteration)
        except AgentReplyPending:
            # the operator is answering the brief by hand; the run does not
            # stop for it -- steering is advisory, the rules can carry on
            log.write("  [strategy] a brief is waiting to be answered; "
                      "using the built-in rules for now")
            from .strategy import heuristic
            advice = heuristic(swarm, limits=strategy.limits)
        log.advice(iteration, advice)
        decisions.append((iteration, advice))
        _apply(swarm, advice, log)

    seconds = time.perf_counter() - start
    result = SearchResult(
        best=swarm.gbest_candidate, space=swarm.space, seconds=seconds,
        evaluations=evaluator.stats, history=list(swarm.state.history),
        mean_history=mean_history, interventions=list(log.interventions),
    )

    log.write(f"\nfinished in {seconds:.1f} s, {evaluator.stats}")
    if result.found:
        log.write(f"best {objective}: "
                  f"{format_value(objective, result.best.fitness)}")
    elif result.usable:
        log.write(
            f"Nothing met every specification. The closest approach "
            f"{result.best.summary()}.\n"
            f"It is written out anyway, because a specification the sizing "
            f"script cannot reach is worth\nconfirming against SPICE before it "
            f"is believed -- the script's own predictions are what stage 2 is\n"
            f"still refining."
        )
    if result.usable:
        result.best_sizes_path = _write_best(settings, result, objective)
        log.write(f"written to {result.best_sizes_path}")
    else:
        log.write("the search produced no sizable design point at all")

    write_results(
        settings.flow_dir / "optimization_results.md",
        design=settings.design_name, objective=objective, best=result.best,
        specs=settings.specs(), space_description=swarm.space.describe(),
        seconds=seconds, evaluations=evaluator.stats,
        interventions=result.interventions,
    )
    plot_convergence(
        settings.flow_dir / "convergence.png",
        result.history, result.mean_history,
        objective=objective, interventions=result.interventions,
    )
    journal.search(
        objective=objective, space_before=space_before, population=population,
        decisions=decisions, best=result.best, seconds=seconds,
        evaluations=result.evaluations,
    )
    log.close()
    return result


# ----------------------------------------------------------------------
def _apply(swarm: Swarm, advice, log: SearchLog) -> None:
    """Put an advice into effect, within the guard rails sanitise() applied."""
    if advice.coefficients is not None:
        swarm.coefficients = advice.coefficients
    if advice.narrow:
        swarm.resize_space(swarm.space.narrowed(advice.narrow))
    if advice.perturb > 0:
        moved = swarm.perturb(advice.perturb)
        log.write(f"    scattered {moved} particles")


def _write_best(settings: RunSettings, result: SearchResult, objective: str) -> Path:
    """The handover to sign-off.

    A separate file on purpose: ``sizes.json`` describes whatever ran last, and
    any ``asz run`` overwrites it. A search result has to survive that.
    """
    best = result.best
    payload: dict[str, Any] = {
        "design": settings.design_name,
        "objective": objective,
        "feasible": best.feasible,
        "violations": best.violations,
        "fitness": best.fitness,
        "params": best.params,
        "sizes": best.sizes,
        "predicted_specs": best.specs,
        "specs_met_predicted": best.verdict,
        "instances": settings.sizing.to_instances(best.sizes),
        "evaluations": result.evaluations,
        "seconds": round(result.seconds, 1),
    }
    return write_text(
        settings.rundir / "best_sizes.json", json.dumps(payload, indent=2)
    )
