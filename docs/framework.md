# Host ↔ Container framework

This project runs Python on the host (a conda environment, `gmid` by default),
while every EDA tool (ngspice, Xschem, the PDKs) lives inside the
**IIC-OSIC-TOOLS** container. The `analog_sizing` package is the bridge.

```
  host (conda env)                              IIC-OSIC-TOOLS container
  ----------------                              ------------------------
  analog_sizing.Design   --+                    $PDK_ROOT/sky130A
  analog_sizing.Ngspice  --+-- docker exec -->  ngspice
  analog_sizing.Xschem   --+                    xschem
                           |
  <wherever the repo is> --+-- bind mount --->  <wherever it is mounted>
```

Because the repository lives under a directory the container shares, no files
are ever copied: the host writes the netlist, ngspice writes the `.raw` next to
it, and the host reads it straight back.

**Nothing about one machine is baked in.** Where the repository sits, how the
container shares it, and where the PDKs live are all discovered at runtime --
see [Portability](#portability). A fresh clone on a new machine needs no edits.

## The design workflow

Everything the automation does is headless. The GUI is used only by the human,
at the two ends of the flow:

```
  1. draw             2. automate (no GUI)                    3. review
  ──────────          ───────────────────────────────         ─────────────
  Xschem GUI          asz / Python:                           Xschem GUI
       │              read devices out of the .sch                 │
       │              apply candidate sizes                        │
  topologies/    ──>  netlist headlessly  ──>  ngspice   ──>  results/<design>/
   example_*.sch        (repeat)                              <design>_sized.sch
```

1. **Draw.** Build a testbench in the Xschem GUI — devices, stimuli, and a
   `code_shown` block holding the simulator directives — and save it in
   `topologies/`. `topologies/example_ota_5t.sch` is a working example to copy.
2. **Automate.** A script reads the instances, applies sizes, netlists and
   simulates, as many times as it likes. No window is ever opened.
3. **Review.** The sized schematic lands in `results/<design>/` and the user
   opens it in the GUI to see their own drawing with the chosen dimensions.

**The input schematic is never modified.** Sizes are applied to a copy in the
run directory, so the user's drawing stays exactly as they left it.

### Run directory

Every artifact of a design ends up in one place:

```
results/example_ota_5t/
    example_ota_5t_sized.sch      the schematic with the applied sizes  <- open this
    example_ota_5t_sized.spice    netlist generated from it
    example_ota_5t_sized.log      ngspice log
    example_ota_5t_sized.raw      waveforms (the only git-ignored output)
    sizes.json                    sizes applied, and the ones they replaced
```

`sizes.json` records `original_sizes` (as drawn), `applied_sizes` (what the
script changed) and `final_sizes` (what the sized schematic now says), so a run
is reproducible and reviewable without opening anything.

### From Python

```python
from analog_sizing import Design

d = Design("example_ota_5t")     # resolves topologies/example_ota_5t.sch
print(d.describe())              # the sizable devices and current sizes

for sizes in candidates:         # an optimizer, a sweep, an LLM...
    d.set_sizes(sizes)           # {"M1": {"W": 16, "L": 0.5}, ...}
    result = d.simulate()        # re-netlist + ngspice, headless
    score(result["v(out)"])

sized = d.save()                 # results/example_ota_5t/example_ota_5t_sized.sch
```

`set_sizes` always starts from the user's original drawing and re-applies the
accumulated changes, so a long loop never drifts. `reset_sizes()` goes back to
the drawing; `original_sizes()` and `sizes()` report before and after.

`simulate()` requires the schematic to carry its own simulator directives, which
is how a testbench drawn in the GUI normally works. For finer control,
`d.netlist()` gives you the `.spice` file and you can drive `Ngspice` yourself.

`simulations/example_sizing_loop.py` is this whole flow end to end. It is the
one worked example in the repository; files tagged `example_*` are
demonstrations, everything else is yours.

### From the command line

```powershell
asz designs                                  # what is waiting in topologies/
asz devices example_ota_5t                   # devices and their current sizes
asz run example_ota_5t -s M1.W=16 -s M1.L=1  # size + netlist + simulate
asz size example_ota_5t -s M5.W=12           # just write the sized schematic
asz open example_ota_5t                      # open the sized result in the GUI
asz open example_ota_5t --source             # open the original drawing instead
```

`asz open` is the only command that opens a window.

## Drawing a schematic the framework can drive

Copy `topologies/example_ota_5t.sch` and edit it in the GUI, or follow these
rules:

* Devices must be sky130 symbols with `W` and `L` attributes
  (`sky130_fd_pr/nfet_01v8.sym` and friends). Anything carrying both `W` and `L`
  is picked up as sizable; everything else is left alone.
* Give every device a stable instance name (`M1`, `M2`, ...). That name is the
  key a sizing script uses, so renaming a device in the GUI renames it in the
  script.
* Put the simulator directives in a `code_shown` symbol
  (*Insert* → `devices/code_shown.sym`) — the `.lib` line, `.control` block and
  analyses. See the `COMMANDS` block in the example.
* Save into `topologies/`. Sub-schematics and custom symbols next to it are
  found automatically (the input directory is added to
  `XSCHEM_USER_LIBRARY_PATH`); add further directories via
  `workflow.library_paths` in `config.toml`.

## Setup

Windows:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\setup_env.ps1
```

Linux / macOS:

```bash
./scripts/setup_env.sh
```

Either one installs the package editable into the `gmid` conda environment and
runs `asz doctor`. After that, activate the env (`conda activate gmid`) and use
`asz` directly, or use the wrappers `scripts\asz.ps1` / `scripts/asz.sh`, which
do the `conda run` for you.

## CLI reference

| Command | What it does |
| --- | --- |
| `asz status` | container state, mount mapping, tool locations |
| `asz doctor` | end-to-end checks: docker, mount, ngspice, Xschem, PDK files |
| `asz up` / `asz down` | start / stop the container (creating it if needed) |
| `asz shell` | interactive shell inside the container, at the repo root |
| `asz exec -- <cmd>` | run any command in the container |
| `asz designs` | list the schematics in the input directory |
| `asz devices <design>` | show a design's sizable devices |
| `asz size <design> -s M1.W=12` | apply sizes, write the sized schematic |
| `asz run <design> [-s ...]` | size + netlist + simulate, headless |
| `asz open <design>` | open the sized schematic in the GUI |
| `asz ngspice <netlist>` | batch simulation of a raw `.spice` file |
| `asz netlist <sch>` | headless Xschem netlisting of any schematic |
| `asz xschem [sch]` | open the Xschem GUI on any path |
| `asz raw <file.raw>` | list the plots and variables in a raw file |

## Lower-level Python API

```python
from analog_sizing import Ngspice, Xschem, Schematic, Container

sim = Ngspice()
res = sim.run("path/to/a/testbench.spice")            # any netlist file
vg  = res["v(v-sweep)"]                               # numpy array
gm  = res["@m.xm1.msky130_fd_pr__nfet_01v8[gm]"]
res = sim.run_source(netlist_text, name="iter_017")   # generated netlist

sch = Schematic("topologies/example_ota_5t.sch")              # read/write a .sch
sch.set_sizes({"M1": {"W": 12, "L": 0.5}})
sch.save("somewhere/example_ota_5t_sized.sch")

xs = Xschem()
xs.netlist("topologies/example_ota_5t.sch")                   # headless
xs.open("topologies/example_ota_5t.sch")                      # GUI

Container().run(["magic", "-dnull", "-noconsole", "-T", "sky130A"])
```

`SimResult` holds every plot in the raw file. `res.plot` is the last one,
`res.by_name("AC")` picks one by name, `res.to_dict()` gives
`{variable: ndarray}`. Complex analyses (`ac`, `sp`) come back as `complex128`.

`Schematic` edits are surgical: only the values you change are replaced, and an
untouched file round-trips byte for byte, so the result is a schematic Xschem
opens without complaint.

Paths passed to any of these may be relative to the repo root or absolute host
paths; translation into the container's view of them is automatic, whatever the
mount happens to be on this machine. A path *outside* the shared directory
raises `ContainerError` naming the mounts it found, rather than failing inside
the container.

## Portability

The repository is meant to be cloned onto any machine that runs Docker and
IIC-OSIC-TOOLS. Three things differ per machine, and all three are resolved
automatically:

| What | How it is found |
| --- | --- |
| Where the repository is | `$ANALOG_SIZING_ROOT` if set; otherwise the installed package's own location, or an upward search for `config.toml` |
| How the container shares it | `docker inspect` lists the container's bind mounts; the one **containing the repository** is used, whatever its destination is called (`/foss/designs`, `/work`, anything) |
| Where the PDKs are | the container's own `$PDK_ROOT` |

`asz status` prints all three, so it is the first thing to run on a new machine:

```
container      : iic-osic-tools_xserver [running]
host mount     : D:\ic\work  ->  /work/designs
repo (host)    : D:\ic\work\llm-analog-sizing
repo (in cont.): /work/designs/llm-analog-sizing
pdk            : sky130A at /foss/pdks
```

If the named container does not exist yet, the framework creates one that mounts
**the repository root** at `/foss/designs`, plus whatever display plumbing the
host supports (WSLg on Windows, the X socket on Linux, XQuartz on macOS). If
that plumbing is unavailable it retries headless -- the automation does not need
a display, only `asz open` does.

Netlists refer to the models as `$PDK_ROOT/sky130A/...`, which ngspice expands
and Xschem passes through untouched, so the example schematic and the
testbenches are not tied to one image layout either.

### Overriding per machine

`config.toml` is committed and must stay machine-neutral. For anything specific
to one computer use either of:

* **`config.local.toml`** next to it -- same schema, git-ignored, merged on top;
* **environment variables** -- `ANALOG_SIZING_ROOT`, `ANALOG_SIZING_CONTAINER`,
  `ANALOG_SIZING_IMAGE`, `ANALOG_SIZING_HOST_MOUNT`,
  `ANALOG_SIZING_CONTAINER_MOUNT`, `ANALOG_SIZING_PDK_ROOT`,
  `ANALOG_SIZING_PDK`, `ANALOG_SIZING_INPUT_DIR`, `ANALOG_SIZING_OUTPUT_DIR`
  (highest priority -- handy for CI, or for driving two containers side by side).

A `config.local.toml` on a machine whose container is named differently:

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

[tools]
path = "/foss/tools/bin:/foss/tools/sak"

[sim]
workdir = "simulations/results"

[workflow]
input_dir  = "topologies"   # where the user's drawings live
output_dir = "results"      # where run directories are created
sized_suffix = "_sized"
library_paths = []          # extra symbol/sub-schematic directories
```

## Writing sky130 netlists

* Include the models with the **combined** library, not the ngspice-only one:

  ```spice
  .lib $PDK_ROOT/sky130A/libs.tech/combined/sky130.lib.spice tt
  ```

  ngspice expands `$PDK_ROOT`, so a netlist is not tied to one image layout;
  Xschem passes the line through verbatim when netlisting.

  `libs.tech/ngspice/sky130.lib.spice` fails to parse in ngspice 47 ("Undefined
  parameter [l]").

* **Do not name a top-level `.param` `LN`.** It collides with names inside the
  sky130 model cards and the whole deck fails with `Undefined parameter
  [swx_nrds]`. `LEN`, `LP`, `L_N` are all fine.

* A bare `write` saves only the *current* plot. To keep the operating point
  as well as an AC sweep, write after each analysis:

  ```spice
  .control
    save all
    op
    write
    set appendwrite
    ac dec 20 1 1G
    write
    quit 0
  .endc
  ```

* `.option savecurrents` makes `save all` request device-current vectors that do
  not exist in an AC analysis, and `write` then aborts with *"no writable vector
  found"*. Leave it out unless you need it in a DC-only deck.

* Operating-point quantities are saved per instance, e.g.
  `save @m.xm1.msky130_fd_pr__nfet_01v8[gm]`. The inner name is
  `m<model name>` for a device instantiated as `XM1`.

The container's `~/.spiceinit` already sets `ngbehavior=hsa` and
`ng_nomodcheck`, which sky130 requires — nothing to do on your side.

## Layout

```
config.toml                       framework configuration
pyproject.toml                    installable package (editable into "gmid")
scripts/setup_env.{ps1,sh}        one-time install + health check
scripts/asz.{ps1,sh}              run the CLI without activating the env
src/analog_sizing/
    config.py                     config.toml loading
    container.py                  docker lifecycle, path translation, exec
    schematic.py                  Xschem .sch reader/writer
    workflow.py                   Design: schematic in, sized schematic out
    ngspice.py                    batch runs -> SimResult
    rawfile.py                    ngspice .raw reader
    xschem.py                     headless netlisting + GUI launch
    cli.py                        the `asz` command
topologies/                       input schematics drawn in the GUI
    example_ota_5t.sch            the one worked example (tagged `example_*`)
results/<design>/                 per-design outputs incl. the sized .sch
simulations/example_sizing_loop.py   the worked example, end to end
simulations/results/              outputs of raw-netlist runs
lookup_tables/                    READ-ONLY curated sweep data
docs/                             documentation
```

### What is tracked, and what is not

Outputs **are** committed: sized schematics, netlists, logs, `sizes.json` and
plots under `results/` and `simulations/results/`, so a sizing result can be
reviewed, diffed and shared. The only generated files git ignores are `.raw`
waveforms — large, and regenerable by re-running.

### Read-only directories

`lookup_tables/` holds curated sweep data and is treated as **input only**. Every
write the framework performs goes through `Config.check_writable()`, which
refuses any path inside a read-only directory, so a mis-set output directory
cannot clobber it:

```python
>>> Ngspice().run("tb.spice", rawfile="lookup_tables/x.raw")
ReadOnlyPathError: refusing to write inside the read-only directory .../lookup_tables
```

The list is `workflow.read_only_dirs` in `config.toml`.

### Examples

Exactly one example flow ships with the repository, tagged with an `example_`
prefix so it is obvious what is a demonstration and what is real work:

* `topologies/example_ota_5t.sch` — the input schematic (a 5T OTA testbench);
* `simulations/example_sizing_loop.py` — the script that sizes it.
