# Source

`analog_sizing/` — the framework that connects the host (conda env `gmid`) to
the IIC-OSIC-TOOLS container:

| Module | Purpose |
| --- | --- |
| `config.py` | loads `config.toml` / `config.local.toml` |
| `container.py` | docker lifecycle, host↔container path translation, `exec` |
| `schematic.py` | Xschem `.sch` reader/writer (surgical parameter edits) |
| `workflow.py` | `Design`: drawn schematic in, sized schematic out |
| `ngspice.py` | batch ngspice runs returning `SimResult` |
| `rawfile.py` | ngspice `.raw` reader (binary/ASCII, real/complex) |
| `xschem.py` | headless netlisting and GUI launch |
| `cli.py` | the `asz` command line tool |

Sizing algorithms and LLM-facing code go here too, alongside the package.

Docs: [../docs/framework.md](../docs/framework.md)
