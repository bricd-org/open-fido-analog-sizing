# Source

`analog_sizing/` — the framework that connects the host (conda env `gmid`) to
the IIC-OSIC-TOOLS container:

| Module | Purpose |
| --- | --- |
| `config.py` | loads `config.toml` / `config.local.toml`; read-only path guard |
| `container.py` | docker lifecycle, host↔container path translation, `exec` |
| `schematic.py` | Xschem `.sch` reader/writer (surgical parameter edits) |
| `connector.py` | binds a topology to a standard testbench at netlist level |
| `workflow.py` | `Design`: drawn topology in, sized topology + measurements out |
| `ngspice.py` | batch ngspice runs returning `SimResult` |
| `rawfile.py` | ngspice `.raw` reader (binary/ASCII, real/complex) |
| `xschem.py` | headless netlisting and GUI launch |
| `cli.py` | the `asz` command line tool |

Sizing algorithms and LLM-facing code go here too, alongside the package.

`example_sizing_loop.py` + `example_sizing_loop.yaml` are the single worked
example of a sizing script: the `.yaml` holds its tunables (which design, what
to search, what to optimise), the `.py` the loop itself.

Docs: [../docs/framework.md](../docs/framework.md)
