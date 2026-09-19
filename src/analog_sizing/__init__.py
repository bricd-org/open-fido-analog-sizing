"""Framework for driving IIC-OSIC-TOOLS (ngspice, Xschem) from the host.

Headless automation around a schematic the user drew in the Xschem GUI::

    from analog_sizing import Design

    d = Design("example_ota_5t")                  # topologies/example_ota_5t.sch
    d.set_sizes({"M1": {"W": 12, "L": 0.5}})
    result = d.simulate()                 # netlist + ngspice, no GUI
    sized = d.save()                      # results/example_ota_5t/example_ota_5t_sized.sch

Or drive the tools directly::

    from analog_sizing import Ngspice

    result = Ngspice().run("simulations/testbenches/nfet_op.spice")
    print(result["v(d)"])
"""

from .config import Config, ReadOnlyPathError, get_config
from .container import Container, ContainerError, ExecResult
from .ngspice import Ngspice, NgspiceError, SimResult
from .rawfile import RawPlot, read_raw
from .schematic import Instance, Schematic, SchematicError
from .connector import (
    ConnectorError,
    Interface,
    Target,
    TopologyConfig,
    parse_measurements,
    symbol_pins,
)
from .workflow import Design, DesignError, TestbenchRun, list_designs
from .plotting import PLOTTERS, plot_design
from .units import UNITS, Unit, axis_label, format_value, unit_for
from .xschem import Xschem, XschemError
from .paths import REPO_ROOT

__all__ = [
    "Config",
    "get_config",
    "ReadOnlyPathError",
    "Container",
    "ContainerError",
    "ExecResult",
    "Ngspice",
    "NgspiceError",
    "SimResult",
    "RawPlot",
    "read_raw",
    "Schematic",
    "Instance",
    "SchematicError",
    "Design",
    "DesignError",
    "TestbenchRun",
    "list_designs",
    "ConnectorError",
    "Interface",
    "Target",
    "TopologyConfig",
    "parse_measurements",
    "symbol_pins",
    "Xschem",
    "XschemError",
    "Unit",
    "UNITS",
    "unit_for",
    "format_value",
    "axis_label",
    "plot_design",
    "PLOTTERS",
    "REPO_ROOT",
]

__version__ = "0.1.0"
