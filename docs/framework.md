# The host ↔ container framework

This project runs Python on the host (a conda environment, `gmid` by default),
while every EDA tool — ngspice, Xschem, the PDKs — lives inside the
**IIC-OSIC-TOOLS** container. The `analog_sizing` package is the bridge.

This document is about that bridge and the Python package that implements it.
For the design flow it supports — draw a circuit, configure it, run it, size it
— see the [README](../README.md).

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Arial, Helvetica, sans-serif","fontSize":"14px","primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","textColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000","edgeLabelBackground":"#ffffff"},"htmlLabels":false,"flowchart":{"htmlLabels":false,"curve":"stepAfter","nodeSpacing":20,"rankSpacing":30,"padding":12,"wrappingWidth":300}}}%%
flowchart LR
    subgraph PAGE[" "]
    direction LR
        subgraph HOST["host — conda env (gmid)"]
        direction TB
            PY["`**analog_sizing**
Design · Ngspice · Xschem`"]
            REPO["`**the repository**
wherever it is checked out`"]
        end
        subgraph CONT["IIC-OSIC-TOOLS container"]
        direction TB
            TOOLS["`**ngspice · xschem**
$PDK_ROOT/sky130A`"]
            MNT["`**the same files**
wherever they are mounted`"]
        end
        PY -->|"docker exec"| TOOLS
        REPO -->|"bind mount"| MNT
    end
    style PAGE fill:#ffffff,stroke:#ffffff
    classDef host fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000
    classDef cont fill:#fef3c7,stroke:#b45309,stroke-width:1.5px,color:#000000
    class PY,REPO host
    class TOOLS,MNT cont
```

Two channels, and that is all there is:

* **`docker exec`** carries commands to the tools and their stdout back.
* **A bind mount** makes the repository the same files on both sides.

Because the repository lives under a directory the container already shares,
**no file is ever copied**: the host writes the netlist, ngspice writes the
`.raw` next to it, and the host reads it straight back.

**Nothing about one machine is baked in.** Where the repository sits, how the
container shares it, and where the PDKs live are all discovered at runtime — see
[Portability](#portability). A fresh clone on a new machine needs no edits.

---

## Talking to the container

`Container` owns the docker lifecycle, path translation and command execution.

```python
from analog_sizing import Container

c = Container()
c.ensure_running()                       # create and start it if necessary
c.run(["ngspice", "--version"])          # -> ExecResult(returncode, stdout, stderr)
c.run_script("echo $PDK_ROOT")           # a shell line instead of an argv
c.to_container("projects/5t-ota-zoom/results/sim/deck.spice")   # host path -> the container's view of it
```

### Commands use `bash -c`, never `bash -l`

The image's login profile prints `[INFO]` banners that corrupt captured stdout.
Every command therefore goes through a non-login shell, with the tool `PATH`
from `config.toml` prepended explicitly.

### Path translation

Every path the framework accepts may be **repo-relative or an absolute host
path**; `Container.to_container()` maps it across the mount. It is
case-insensitive on Windows and normalises Docker Desktop's
`/run/desktop/mnt/host/c/...` form.

A path *outside* the shared directory raises `ContainerError` naming the mounts
it found, rather than failing obscurely inside the container.

### Starting a container

If the configured container does not exist, the framework creates one that
mounts **the repository root** at `/foss/designs`, plus whatever display
plumbing the host supports — WSLg on Windows, the X socket on Linux, XQuartz on
macOS. If that plumbing is unavailable it retries headless: the automation never
needs a display, only `asz open` does.

The container starts with the image's UI skipped (`--skip sleep infinity`), so
it stays up whether or not a display is reachable. Left to its default, the
image runs a terminal on the host's display and exits when that does — seconds
after every start on a Mac without XQuartz running. The display settings are
still passed, for `asz open`.

---

## The round trip: netlist → simulate → measure → back

One call to `Design.run(tb)` crosses the boundary three times. Blue steps run on
the host, amber steps inside the container.

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Arial, Helvetica, sans-serif","fontSize":"14px","primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","textColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000","edgeLabelBackground":"#ffffff"},"htmlLabels":false,"flowchart":{"htmlLabels":false,"curve":"stepAfter","nodeSpacing":20,"rankSpacing":30,"padding":12,"wrappingWidth":300}}}%%
flowchart TB
    subgraph PAGE[" "]
    direction TB
        S1["`**Design.run(tb)**
apply sizes to a copy of the drawing`"]
        S2["`**xschem -n** — netlist the topology
and the testbench, headless`"]
        S3["`**connector.build_deck()** — fill the empty DUT
socket, prepend .lib · .param · .temp`"]
        S4["`**fsutil.write_text()** — the deck into
projects/&lt;name&gt;/results/sim/, on the shared mount`"]
        S5["`**ngspice -b** — the same file, the container's path
writes &lt;tb&gt;.raw and &lt;tb&gt;.log beside it`"]
        S6["`**read_raw()**
→ SimResult`"]
        S7["`**parse_measurements()**
MEAS lines → dict`"]
        S8["`**check_specs()** — verdict against project.yaml`"]
        S1 --> S2 --> S3 --> S4 --> S5
        S5 --> S6
        S5 --> S7
        S6 --> S8
        S7 --> S8
    end
    style PAGE fill:#ffffff,stroke:#ffffff
    classDef host fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000
    classDef cont fill:#fef3c7,stroke:#b45309,stroke-width:1.5px,color:#000000
    class S1,S3,S4,S6,S7,S8 host
    class S2,S5 cont
```

### Netlisting

`Xschem.netlist()` runs `xschem -n -q` headless and returns the `.spice` it
produced.

> It **deletes its output first** and requires it afterwards. Do not reintroduce
> a timestamp comparison to decide whether it ran: two netlist calls in a tight
> loop can land inside a single filesystem timestamp tick, and the second would
> read the first one's file.

### Assembling the deck

Netlisting a testbench on its own leaves the DUT socket **empty** — Xschem emits
a call to a subcircuit that has no body:

```spice
x1 INP INN net1 VDD 0 OUT dut_amp
.subckt dut_amp INP INN OUTN VDD VSS OUTP
.ends
```

`connector.build_deck()` fills it in, using the `interface.ports` map from the
project's `project.yaml` to line the standard port names up with the circuit's
own, then appends the topology subcircuit:

```spice
.subckt dut_amp INP INN OUTN VDD VSS OUTP
XDUT VDD OUTP INP INN VSS ota_5t_sized
.ends
.subckt ota_5t_sized VDD OUTP INP INN VSS
...
.ends
```

The port **order** comes from the topology's `.sym` file, because that is what
Xschem's `@pinlist` expands to. Since the binding happens on the netlist, neither
drawing has to match the other's pin geometry or naming — only `project.yaml` has
to say which port is which.

A port a circuit does not have is mapped to `NC`. `NC` ports stay ports of the
wrapper, so the testbench's drawing still decides what happens to them, but they
are not passed through:

```spice
.subckt dut_amp INP INN OUTN VDD VSS OUTP
XDUT VDD OUTP INP VSS cs_amp_sized
.ends
```

Every port the circuit's symbol *does* have must be mapped; leaving one out
raises `ConnectorError`, because a silently floating port is a bug rather than a
decision.

The connector also prepends what neither drawing should hard-code:

| Line | Built from |
| --- | --- |
| `.lib` | the configured PDK and `conditions.corner` — **never** a testbench |
| `.param` | every entry in `conditions:`, so testbenches use `'VDD_V'`, not `1.8` |
| `.temp` | `conditions.temp` |

### Writing the deck

All host-side writes go through `fsutil.write_text`, **which retries**. A file
the container has just written can be briefly locked, and Windows then reports
`OSError: [Errno 22]` on a perfectly valid path — enough to kill a long search
hours in.

### Simulating

`Ngspice.run()` executes `ngspice -b` on the container's view of the same path
and returns a `SimResult`. `run_source()` does the same for netlist text
generated in memory.

### Getting the data back

Two independent channels come out of one run:

* **Waveforms** — `rawfile.read_raw()` parses the `.raw` (binary or ASCII, real
  or complex) into a `SimResult`. `res["v(out)"]` gives a numpy array,
  `res.plot` is the last plot, `res.by_name("AC")` picks one,
  `res.to_dict()` gives `{variable: ndarray}`. Complex analyses (`ac`, `sp`)
  come back as `complex128`.
* **Measurements** — `parse_measurements()` harvests every `MEAS <key> <value>`
  line out of the ngspice log into a dict.

That second channel is the **entire contract** between a testbench and the
framework:

```spice
meas ac gbw_hz when vdb(OUT)=0
let gbw_mhz = gbw_hz / 1e6
echo MEAS gbw_mhz $&gbw_mhz
```

Adding a measurement to a testbench needs no framework change. The value must
already be in the project's default unit, and the key must name that unit — see
[Units](#units).

`TopologyConfig.check_specs()` then compares the harvested dict to `specs:`.
It only judges the keys that actually came back: **a spec nothing measured is
skipped, not failed.**

---

## The Python package

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Arial, Helvetica, sans-serif","fontSize":"14px","primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","textColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000","edgeLabelBackground":"#ffffff"},"htmlLabels":false,"flowchart":{"htmlLabels":false,"curve":"stepAfter","nodeSpacing":20,"rankSpacing":30,"padding":12,"wrappingWidth":200}}}%%
flowchart TB
    subgraph PAGE[" "]
    direction TB
        D["`**Design** — workflow.py
topology folder in → sized circuit + measurements out`"]
        subgraph MODS["the modules it drives"]
        direction TB
            G1["`**circuit**
schematic.py — reads/writes .sch
connector.py — binds a testbench`"]
            G2["`**simulate**
xschem.py — netlists headless
ngspice.py · rawfile.py — runs it`"]
            G3["`**report**
units.py — the unit registry
plotting.py — annotated plots`"]
        end
        FS["`**fsutil.py** — host-side writes that retry`"]
        CT["`**container.py** — docker exec + host ↔ container paths`"]
        CF["`**config.py / paths.py** — settings and runtime discovery`"]
        D --> MODS --> FS --> CT --> CF
    end
    style PAGE fill:#ffffff,stroke:#ffffff
    classDef top fill:#dcfce7,stroke:#15803d,stroke-width:1.5px,color:#000000
    classDef circ fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000
    classDef sim fill:#fef3c7,stroke:#b45309,stroke-width:1.5px,color:#000000
    classDef rep fill:#ede9fe,stroke:#6d28d9,stroke-width:1.5px,color:#000000
    classDef base fill:#f1f5f9,stroke:#475569,stroke-width:1.5px,color:#000000
    class D top
    class G1 circ
    class G2 sim
    class G3 rep
    class FS,CT,CF base
```

| Module | Purpose |
| --- | --- |
| `config.py` | loads `config.toml` / `config.local.toml`; the read-only path guard |
| `paths.py` | finds the repository root |
| `container.py` | docker lifecycle, host ↔ container path translation, `exec` |
| `schematic.py` | Xschem `.sch` reader/writer — surgical parameter edits |
| `connector.py` | binds a topology to a standard testbench at netlist level |
| `workflow.py` | `Design`: drawn topology in, sized topology + measurements out |
| `units.py` | the project's default units, and the registry behind them |
| `plotting.py` | annotated measurement plots, one plotter per analysis |
| `ngspice.py` | batch ngspice runs returning `SimResult` |
| `rawfile.py` | ngspice `.raw` reader (binary/ASCII, real/complex) |
| `xschem.py` | headless netlisting and GUI launch |
| `fsutil.py` | host-side writes that retry through the bind mount |
| `cli.py` | the `asz` command-line tool |

### `Design` — the high-level API

```python
from analog_sizing import Design

d = Design("5t-ota-zoom")        # projects/5t-ota-zoom/
print(d.describe())              # interface, ports, devices, bias, specs
print(d.testbenches)             # ['diso_amp_AC', 'diso_amp_OP', 'diso_amp_NOISE']

for sizes in candidates:         # an optimizer, a sweep, an LLM...
    d.set_sizes(sizes)           # {"M1": {"W": 16, "L": 0.5}, "V1": {"value": 0.8}}
    m = d.measure()              # {'gain_db': 35.6, 'gbw_mhz': 49.5, ...}
    if d.meets_specs():
        keep(sizes, m)

sized = d.save()                 # projects/5t-ota-zoom/results/sim/ota_5t_sized.sch
pngs  = d.plot()                 # projects/5t-ota-zoom/results/sim/plots/*.png
```

| Member | What it gives |
| --- | --- |
| `devices` / `bias` | sizable instances, and the internal sources a sweep may also tune |
| `sizes()` / `original_sizes()` / `applied_sizes` | after, before, and the delta |
| `set_sizes()` / `reset_sizes()` | apply a change set; go back to the drawing |
| `build_deck(tb)` | stop after writing the combined deck — read this when a run misbehaves |
| `run(tb)` / `run_all()` | a `TestbenchRun` with `.measurements` and the raw `SimResult` |
| `measure()` / `measurements` | the merged measurement dict |
| `specs_met()` / `meets_specs()` | per-spec verdict, and the conjunction |
| `save()` / `plot()` / `open()` | write the sized circuit, the PNGs, or show it in the GUI |

`set_sizes` always starts from the original drawing and re-applies the
accumulated changes, so a long loop never drifts.

**The input files are never modified.** Sizes are applied to a copy in the run
directory, so your drawings stay exactly as you left them.

### Lower-level API

```python
from analog_sizing import Ngspice, Xschem, Schematic, Container, symbol_pins

sim = Ngspice()
res = sim.run("path/to/a/testbench.spice")            # any netlist file
vg  = res["v(v-sweep)"]                               # numpy array
gm  = res["@m.xm1.msky130_fd_pr__nfet_01v8[gm]"]
res = sim.run_source(netlist_text, name="iter_017")   # generated netlist

sch = Schematic("projects/5t-ota-zoom/topology/ota_5t.sch")   # read/write
sch.set_sizes({"M1": {"W": 12, "L": 0.5}})
sch.save("scratch/ota_5t_sized.sch")

xs = Xschem()
xs.netlist("projects/5t-ota-zoom/testbenches/diso_amp_AC.sch", outdir="scratch")   # headless
xs.open("projects/5t-ota-zoom/topology/ota_5t.sch")                       # GUI

symbol_pins("projects/5t-ota-zoom/topology/ota_5t.sym")   # port order
Container().run(["magic", "-dnull", "-noconsole", "-T", "sky130A"])
```

`Schematic` edits are **surgical**: only the values you change are replaced, and
an untouched file round-trips byte for byte, so the result is a schematic Xschem
opens without complaint.

> Those edits are folded in lazily. Any read must go through the properties that
> trigger the sync — `text`, `instances`, `__getitem__` — or a write reads back
> as its old value, and an `Instance` object is invalidated by an edit. A device
> counts as *sizable* when it carries both `W` and `L`.

### CLI reference

| Command | What it does |
| --- | --- |
| `asz status` | container state, mount mapping, tool locations |
| `asz doctor` | nine end-to-end checks: docker, container, mount, PDK root, repo visibility, ngspice, xschem, PDK models, xschemrc |
| `asz up` / `asz down` | start / stop the container, creating it if needed |
| `asz shell` | interactive shell inside the container, at the repo root |
| `asz exec -- <cmd>` | run any command in the container |
| `asz projects` | list the projects, flagging incomplete ones and whether a forward model exists |
| `asz devices <project>` | show a project: interface, ports, devices, bias, specs |
| `asz size <project> -s M1.W=12` | apply sizes, write the sized circuit |
| `asz run <project> [-s ...] [-t tb]` | connect to its testbenches and simulate |
| `asz plot <project>` | simulate and write annotated measurement plots |
| `asz forward <project>` | build the forward model and calibrate it against SPICE — see [src/analog_sizing/forward/README.md](../src/analog_sizing/forward/README.md) |
| `asz inverse <project>` | size for `specs:` on the surrogate, confirm in SPICE — see [src/analog_sizing/inverse/README.md](../src/analog_sizing/inverse/README.md) |
| `asz campaign <project> [--only case ...]` | size for every spec set of `campaign:` on the one surrogate, each checked in SPICE (`results/campaign/`) |
| `asz readme <project> [--no-render]` | write the project's `README.md`: drawings rendered headless, the baseline circuit, its testbenches, its surrogate |
| `asz open <project> [--source]` | open the sized circuit — or the original — in the GUI |
| `asz ngspice <netlist>` | batch simulation of a raw `.spice` file |
| `asz netlist <sch>` | headless Xschem netlisting of any schematic |
| `asz xschem [sch]` | open the Xschem GUI on any path |
| `asz raw <file.raw>` | list the plots and variables in a raw file |

`asz open` and `asz xschem` are the only commands that open a window.

---

## Units

Every measurement carries its unit **in its own name**, and a testbench echoes
the number already in that unit. The value in the ngspice log, in
`measurements.json`, in a `project.yaml` spec and on a plot axis is therefore the
same number — nothing is silently rescaled anywhere.

| quantity | unit | key suffix | example key |
| --- | --- | --- | --- |
| gain, CMRR, PSRR | dB | `_db` | `gain_db`, `cmrr_db`, `psrr_db` |
| gain-bandwidth product | MHz | `_mhz` | `gbw_mhz` |
| power | microwatt | `_uw` | `power_uw` |
| voltage noise density | nV/sqrt(Hz) | `_nv_rthz` | `vnoise_nv_rthz` |
| current noise density | pA/sqrt(Hz) | `_pa_rthz` | `inoise_pa_rthz` |

`units.py` is the registry: the symbol to print, the factor to SI for when a
calculation needs it, and the quantity name for a plot axis. Keys it does not
know fall back to a suffix table (`_deg`, `_v`, `_ua`, `_v_per_us`, …), so a
measurement named by the convention gets its unit for free.

```python
from analog_sizing import format_value, axis_label

format_value("gbw_mhz", 104.45)      # '104.5 MHz'
axis_label("vnoise_nv_rthz")         # 'input-referred voltage noise density (nV/sqrt(Hz))'
```

## Plots

`plotting.py` holds one plotter per analysis in the `PLOTTERS` registry, keyed by
the analysis suffix of the testbench name (`diso_amp_AC` → `AC`). Adding a plot
for a new analysis is one function and one registry entry; an analysis with no
plotter is simply skipped.

| analysis | plot | cursors and annotations |
| --- | --- | --- |
| `AC` | magnitude and phase vs frequency — `v(out)`, or the output the testbench's control code reads (`v(OP) - v(ON)` for a differential one) | unity-gain, DC-gain and zero-margin lines, a cursor at GBW; DC gain, GBW and phase margin labelled |
| `NOISE` | input-referred density, log-log | cursor at the quoted spot frequency, the density there labelled, integrated rms in a corner box |
| `LOOP` | a regulator's loop gain (the testbench's `lgh`, `lgl` vectors), one curve per load | unity gain and phase margin per load |
| `PSRR` | supply rejection (`psr`, dB) vs frequency | the value at 1 kHz |
| `TRAN` | `v(out)` through a load step | undershoot and overshoot in a corner box |

Each figure carries measurement cursors and annotates the values the specs are
written against, so a plot and `measurements.json` cannot disagree. Styling is
[scienceplots](https://github.com/garrettj403/SciencePlots) with `no-latex`, so
no LaTeX installation is needed.

---

## Portability

The repository is meant to be cloned onto any machine that runs Docker and
IIC-OSIC-TOOLS. Three things differ per machine, and all three are resolved
automatically:

| What | How it is found |
| --- | --- |
| Where the repository is | `$ANALOG_SIZING_ROOT` if set; otherwise the installed package's own location, or an upward search for `config.toml` |
| How the container shares it | `docker inspect` lists the container's bind mounts; the one **containing the repository** wins, whatever its destination is called (`/foss/designs`, `/work`, anything) |
| Where the PDKs are | the container's own `$PDK_ROOT` |

`asz status` prints all three, so it is the first thing to run on a new machine:

```
container      : iic-osic-tools_xserver [running]
image          : hpretl/iic-osic-tools:2026.10
host mount     : ~/work/open-fido-analog-sizing
  -> container : /foss/designs
repo (host)    : ~/work/open-fido-analog-sizing
repo (in cont.): /foss/designs
pdk            : sky130A at /foss/pdks
```

Netlists refer to the models as `$PDK_ROOT/sky130A/...`, which ngspice expands
and Xschem passes through untouched, so neither the example schematic nor the
testbenches are tied to one image layout.

**A new machine-dependent setting gets an empty default and is discovered** —
`config.toml` is committed and must stay machine-neutral.

### Overriding per machine

* **`config.local.toml`** next to `config.toml` — same schema, git-ignored,
  merged on top;
* **environment variables**, highest priority — handy for CI, or for driving two
  containers side by side: `ANALOG_SIZING_ROOT`, `ANALOG_SIZING_CONTAINER`,
  `ANALOG_SIZING_IMAGE`, `ANALOG_SIZING_HOST_MOUNT`,
  `ANALOG_SIZING_CONTAINER_MOUNT`, `ANALOG_SIZING_PDK_ROOT`,
  `ANALOG_SIZING_PDK`, `ANALOG_SIZING_INPUT_DIR`,
  `ANALOG_SIZING_TESTBENCH_DIR`, `ANALOG_SIZING_OUTPUT_DIR`.

A machine whose container is named differently:

```toml
[docker]
container = "my-osic-tools"
```

If the repository is checked out *outside* every directory the container shares,
`asz status` says so and lists the mounts it found. Either restart the container
with a mount covering the checkout, or pin it:

```toml
[docker]
host_mount = "/home/me/ic"
container_mount = "/foss/designs"
```

## Configuration reference

`config.toml` at the repo root, overlaid by `config.local.toml`, overlaid by the
environment:

```toml
[docker]
container = "iic-osic-tools_xserver"
image = "hpretl/iic-osic-tools:latest"
host_mount = ""                             # empty = discover from the container
container_mount = ""                        # empty = discover from the container
autostart = true
default_container_mount = "/foss/designs"   # only when creating a container

[pdk]
name = "sky130A"
root = ""                                   # empty = the container's $PDK_ROOT
fallback_root = "/foss/pdks"
model_library = "combined/sky130.lib.spice" # the connector's .lib line

[tools]
path = "/foss/tools/bin:/foss/tools/sak"

[sim]
workdir = "scratch"         # fallback for raw-netlist runs (asz ngspice <file>)

[workflow]
projects_dir  = "projects"     # one folder per circuit: project.yaml, topology/, testbenches/, results/
sized_suffix  = "_sized"
library_paths = []             # extra symbol/sub-schematic directories
read_only_dirs = ["lookup_tables"]
```

### Read-only directories

`lookup_tables/` holds curated sweep data and is treated as **input only**. Every
write the framework performs goes through `Config.check_writable()`, which
refuses any path inside a read-only directory, so a mis-set output directory
cannot clobber it:

```python
>>> Ngspice().run("tb.spice", rawfile="lookup_tables/x.raw")
ReadOnlyPathError: refusing to write inside the read-only directory .../lookup_tables
```

The list is `workflow.read_only_dirs`. Any new write site must be routed through
the same guard.

---

## Writing sky130 netlists

* Include the models with the **combined** library, not the ngspice-only one:

  ```spice
  .lib $PDK_ROOT/sky130A/libs.tech/combined/sky130.lib.spice tt
  ```

  `libs.tech/ngspice/sky130.lib.spice` fails to parse in ngspice 47 with
  *"Undefined parameter [l]"*.

* **Do not name a top-level `.param` `LN`.** It collides with names inside the
  sky130 model cards and the whole deck fails with `Undefined parameter
  [swx_nrds]`. `LEN`, `LP`, `L_N` are all fine.

* A bare `write` saves only the *current* plot; `set appendwrite` between
  analyses keeps both.

* `.option savecurrents` makes `save all` request device-current vectors that do
  not exist in an AC analysis, and `write` then aborts with *"no writable vector
  found"*. Leave it out unless the deck is DC-only.

* Operating-point quantities are saved per instance, e.g.
  `save @m.xm1.msky130_fd_pr__nfet_01v8[gm]`. The inner name is
  `m<model name>` for a device instantiated as `XM1`.

* `meas` does not work on noise plots — index the vector instead. ngspice noise
  vectors are **amplitude** densities (V/√Hz), not V²/Hz.

The container's `~/.spiceinit` already sets `ngbehavior=hsa` and
`ng_nomodcheck`, which sky130 requires — nothing to do on your side.

More testbench-side detail, including phase margin:
[../projects/README.md](../projects/README.md).

---

## See also

* [../README.md](../README.md) — the problem, the two flows, and the layout.
* [../projects/README.md](../projects/README.md) — a project's files, drawing a
  circuit and its testbenches, and every `project.yaml` key.
* [../src/analog_sizing/forward/README.md](../src/analog_sizing/forward/README.md)
  — the forward model and its calibration.
* [../src/README.md](../src/README.md) — the package source.
