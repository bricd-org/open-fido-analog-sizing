# Topologies

**Input directory.** Draw a testbench in the Xschem GUI and save it here; the
automation picks it up from this folder by name.

```powershell
asz designs                    # list what is here
asz devices example_ota_5t     # sizable devices of one design
asz run example_ota_5t         # netlist + simulate it, headless
```

Files here are **never modified** by the framework. Sized copies are written to
`results/<design>/<design>_sized.sch`.

`example_ota_5t.sch` is the single worked example shipped with the repo — a
5-transistor OTA testbench. Files named `example_*` are demonstrations; copy one
as the starting point for a real design.

A schematic the framework can drive needs:

* sky130 device symbols with `W`/`L` attributes and stable instance names
  (`M1`, `M2`, ...) — those names are the keys a sizing script uses;
* a `devices/code_shown.sym` block with the `.lib` line and the `.control`
  analyses, so the netlist is self-contained.

Details and gotchas: [../docs/framework.md](../docs/framework.md).
