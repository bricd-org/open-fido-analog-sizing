# Testbenches

**User content only.** Standard, reusable measurement setups drawn in the Xschem
GUI. A testbench knows nothing about any particular circuit: it instantiates a
generic placeholder symbol as the device under test, wires the stimuli to it,
and carries the measurement commands.

| File | Purpose | Reports |
| --- | --- | --- |
| `dut_amp.sym` | generic amplifier placeholder — the DUT socket every `*_amp_*` testbench instantiates | — |
| `diso_amp_AC.sch` | differential-input single-ended-output amplifier, AC analysis | `gain_db`, `gbw_hz`, `pm_deg` |
| `diso_amp_OP.sch` | the same amplifier, operating point | `isup_a`, `power_w`, `vout_v` |

## Naming

`<input><output>_<kind>_<analysis>.sch`, where input is `si`/`di`
(single-ended / differential) and output is `so`/`do`. A topology's
`config.yaml` declares its interface, and the framework derives which
testbenches apply — `differential` in, `single_ended` out, kind `amp`, analysis
`AC` selects `diso_amp_AC.sch`.

So far only the two the example needs exist. Others follow the same pattern:
`siso_amp_SLEW`, `diso_amp_CMRR`, `siso_amp_PSRR`, `siso_amp_NOISE`, and whatever
non-amplifier kinds come later.

## Writing one

* Instantiate the placeholder symbol for the kind you are measuring
  (`dut_amp.sym`) and wire the stimuli to its standard ports. The framework
  fills that empty socket with the real circuit at netlist time.
* Refer to operating conditions as parameters — `'VDD_V'`, `'VCM_V'`, `'CL_F'`
  — never as literals. The framework emits a `.param` line from the topology's
  `config.yaml`, so one testbench serves every design.
* Do **not** add a `.lib` line. The framework emits it from the configured PDK
  and the corner in `config.yaml`.
* Report every measurement as a line `MEAS <key> <value>`:

  ```spice
  meas ac gain_db find vdb(OUT) at=1
  echo MEAS gain_db $&gain_db
  ```

  That is the entire contract between a testbench and the framework. Keys become
  the measurement names; `config.yaml` specs are checked against them.

Details and the sky130 netlist gotchas: [../docs/framework.md](../docs/framework.md).
