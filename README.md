# LLM-Analog-Sizing

LLM-assisted analog circuit sizing optimization.

Python runs on the host in a conda environment (`gmid`); ngspice, Xschem and the
PDKs run inside the IIC-OSIC-TOOLS docker container. The `analog_sizing` package
connects the two, and the sizing loop itself runs entirely headless.

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"-apple-system, Segoe UI, Helvetica, Arial, sans-serif","fontSize":"14px","primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","textColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000","edgeLabelBackground":"#ffffff"},"flowchart":{"curve":"stepAfter","nodeSpacing":22,"rankSpacing":30,"padding":8,"wrappingWidth":340}}}%%
flowchart TB
    subgraph PAGE[" "]
    direction TB
        subgraph DRAW["1 · draw in the Xschem GUI"]
            TOPO["<b>topologies/&lt;name&gt;/</b><br/>&lt;name&gt;.sch · &lt;name&gt;.sym · config.yaml"]
            TBS["<b>testbenches/&lt;tb&gt;.sch</b><br/>standard, circuit-agnostic"]
        end
        A0["<b>2 · automate</b> — headless, no GUI"]
        A1["size · connect · netlist"]
        A2["simulate · measure"]
        A3["check against specs · plot"]
        R0["<b>3 · review in the Xschem GUI</b><br/>results/&lt;name&gt;/ — &lt;name&gt;_sized.sch<br/>measurements.json · plots/*.png"]
        TOPO --> A0
        TBS --> A0
        A0 --> A1 --> A2 --> A3 --> R0
    end
    style PAGE fill:#ffffff,stroke:#ffffff
    classDef input fill:#dcfce7,stroke:#15803d,stroke-width:1.5px,color:#000000
    classDef work fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000
    classDef out fill:#ede9fe,stroke:#6d28d9,stroke-width:1.5px,color:#000000
    class TOPO,TBS input
    class A0,A1,A2,A3 work
    class R0 out
```

A **topology** is the circuit as you would hand it to a colleague: its devices,
its default sizes and its own biasing. Only signal I/O and supply rails come out
as ports. A **testbench** is a standard measurement setup that knows nothing
about any particular circuit — it supplies the stimulus, the rails and the load.
The framework binds the two at netlist time using the port map in `config.yaml`,
so one circuit can be measured by every applicable testbench and one testbench
serves every circuit.

Because biasing lives in the circuit, a bias source is tunable exactly like a
device size: a sizing config names `INSTANCE.PARAM` targets, so the loop searches
the operating point alongside the geometry and the value drawn in the `.sch` is
only a default.

Your drawings are never modified: sized copies go to their own run directory
alongside the decks, logs, measurements and a record of what changed.

The repository works from any location on any machine — where it is checked out,
how the container shares it, and where the PDKs live are all discovered at
runtime, so a fresh clone needs no configuration. Run `asz status` to see what
was found.

## Quick start

```powershell
powershell -ExecutionPolicy Bypass -File scripts\setup_env.ps1   # Windows
```
```bash
./scripts/setup_env.sh                                           # Linux/macOS
```
```powershell
conda activate gmid
asz status                      # repo, mount and PDK as discovered here
asz designs                     # topologies waiting in topologies/
asz devices example_ota_5t      # interface, ports, devices, specs
asz run example_ota_5t          # connect to its testbenches and simulate
asz plot example_ota_5t         # simulate and write annotated plots
asz open example_ota_5t         # look at the sized circuit in Xschem
```

```python
from analog_sizing import Design

d = Design("example_ota_5t")
d.set_sizes({"M1": {"W": 16, "L": 0.5}, "M2": {"W": 16, "L": 0.5}})
m = d.measure()                 # {'gain_db': 35.6, 'gbw_mhz': 49.5, ...}
if d.meets_specs():
    sized = d.save()            # results/example_ota_5t/example_ota_5t_sized.sch
    pngs = d.plot()             # results/example_ota_5t/plots/*.png
```

Two scripts are the whole flow end to end. Both take a sizing config, so the
same code sizes any topology:

```powershell
python src/example_sizing_loop.py                         # example_ota_5t
python src/example_plot_best.py

python src/example_sizing_loop.py src/cs_amp_sizing.yaml  # cs_amp
python src/example_plot_best.py src/cs_amp_sizing.yaml
```

## Units

Every measurement carries its unit in its own name, and testbenches report the
number already in that unit — so the ngspice log, `measurements.json`, a
`config.yaml` spec and a plot axis all show the same number.

| quantity | unit | example key |
| --- | --- | --- |
| gain, CMRR, PSRR | dB | `gain_db` |
| gain-bandwidth product | MHz | `gbw_mhz` |
| power | microwatt | `power_uw` |
| voltage noise density | nV/sqrt(Hz) | `vnoise_nv_rthz` |
| current noise density | pA/sqrt(Hz) | `inoise_pa_rthz` |

## Layout

| Directory | Role |
| --- | --- |
| `topologies/<name>/` | **user content** — one circuit: `.sch`, `.sym`, `config.yaml` |
| `testbenches/` | **user content** — standard measurement setups and DUT placeholder symbols |
| `results/<name>/` | generated: sized circuit, decks, logs, measurements, `plots/` |
| `src/analog_sizing/` | the framework |
| `src/example_sizing_loop.py` | the sizing loop; `*_sizing.yaml` / `example_sizing_loop.yaml` hold what to sweep |
| `src/example_plot_best.py` | re-simulates the chosen design and plots the measurements |
| `scripts/` | convenience wrappers around the CLI |
| `lookup_tables/` | **read-only** curated sweep data; the framework never writes here |
| `docs/` | documentation |

See [docs/framework.md](docs/framework.md) for the workflow in full, how to draw
a topology and a testbench the framework can drive, portability and per-machine
overrides, the CLI reference, the Python API, and the sky130 netlist gotchas.
