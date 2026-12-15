"""The inverse flow: specs in, transistor sizes out.

    asz inverse 5t-ota-zoom                       # search the surrogate, check in SPICE, confirm

Searches the calibrated forward model (``analog_sizing.forward``) for the design
that meets ``project.yaml``'s specs at the least cost, and confirms it in SPICE.
The method: README.md beside this file.
"""

from .flow import InverseFlow
from .search import Objective, Problem, Spec

__all__ = ["InverseFlow", "Objective", "Problem", "Spec"]
