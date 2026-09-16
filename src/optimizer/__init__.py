"""LUT-based sizing search: a mixed discrete/continuous particle swarm.

Stage 3 of the flow in ``src/run.py``. Every candidate is judged by calling the
generated gm/ID sizing script against the lookup tables, so no simulation runs
here; stage 2 is what made that judgement trustworthy and stage 4 is what
confirms the winner.

| module | what it holds |
| --- | --- |
| `space.py` | the design variables and the packing of a particle |
| `evaluator.py` | sizing a point and checking it against the specs |
| `population.py` | drawing a feasible starting swarm |
| `swarm.py` | the mixed-variable PSO update |
| `strategy.py` | explore/exploit and search-space decisions, agent-advised |
| `reporting.py` | the log, the summary and the convergence plot |
| `loop.py` | `optimize()`, which ties the rest together |
"""

from .evaluator import Candidate, Evaluator
from .loop import SearchResult, optimize
from .population import Population, initial_population
from .reporting import SearchLog
from .space import DesignSpace
from .strategy import Advice, Strategy, heuristic, sanitise
from .swarm import Coefficients, Swarm, SwarmState

__all__ = [
    "Advice",
    "Candidate",
    "Coefficients",
    "DesignSpace",
    "Evaluator",
    "Population",
    "SearchLog",
    "SearchResult",
    "Strategy",
    "Swarm",
    "SwarmState",
    "heuristic",
    "initial_population",
    "optimize",
    "sanitise",
]
