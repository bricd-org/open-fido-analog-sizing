# Testbenches

**User content only.** Standard, reusable measurement setups drawn in the Xschem
GUI. A testbench knows nothing about any particular circuit: it instantiates a
generic placeholder symbol as the device under test, wires the stimuli to it,
and carries the measurement commands.

| File | Purpose | Reports |
| --- | --- | --- |
| `dut_amp.sym` | generic amplifier placeholder — the DUT socket every `*_amp_*` testbench instantiates | — |
| `diso_amp_AC.sch` | differential-input single-ended-output amplifier, AC analysis | `gain_db`, `gbw_mhz`, `pm_deg` |
| `diso_amp_OP.sch` | the same amplifier, operating point | `isup_ua`, `power_uw`, `vout_v` |
| `diso_amp_NOISE.sch` | the same amplifier, noise (one input driven, so the referral gain is the differential gain) | `vnoise_nv_rthz` at 1 kHz, `vnoise_rms_uv_rms` |

## Phase margin

The `*_AC` testbenches measure phase **relative to its low-frequency value**:

```spice
let gph_deg = 180/pi * cph(v(OUT))
meas ac ph_dc   find gph_deg at=1
meas ac ph_ugb  find gph_deg when vdb(OUT)=0
let pm_deg  = 180 + (ph_ugb - ph_dc)
```

Without the `ph_dc` term an inverting stage reports nonsense: its open-loop
phase starts at 180 deg, so a common-source amplifier with a perfectly healthy
92 deg of margin came out as 272 deg — and passed a `min: 60` spec for the wrong
reason. `cph` is the unwrapped phase, so a sweep crossing ±180 deg does not jump.

## Naming

`<input><output>_<kind>_<analysis>.sch`, where input is `si`/`di`
(single-ended / differential) and output is `so`/`do`. A topology's
`config.yaml` declares its interface, and the framework derives which
testbenches apply — `differential` in, `single_ended` out, kind `amp`, analysis
`AC` selects `diso_amp_AC.sch`.

So far only the three the example needs exist. Others follow the same pattern:
`siso_amp_SLEW`, `diso_amp_CMRR`, `siso_amp_PSRR`, and whatever non-amplifier
kinds come later.

## Writing one

* Instantiate the placeholder symbol for the kind you are measuring
  (`dut_amp.sym`) and wire the stimuli to its standard ports. The framework
  fills that empty socket with the real circuit at netlist time.
* Supply the **stimulus, the rails and the load** -- never the bias. A circuit
  biases itself; the socket carries signal I/O and supplies only. Tie off the
  ports a given circuit does not use with an Xschem `noconn`, and let its
  `config.yaml` map them to `NC`.
* Refer to operating conditions as parameters — `'VDD_V'`, `'VCM_V'`, `'CL_F'`
  — never as literals. The framework emits a `.param` line from the topology's
  `config.yaml`, so one testbench serves every design.
* Do **not** add a `.lib` line. The framework emits it from the configured PDK
  and the corner in `config.yaml`.
* Report every measurement as a line `MEAS <key> <value>`, **already in the
  project's default unit for that quantity**, with the unit named in the key:

  ```spice
  meas ac gbw_hz when vdb(OUT)=0
  let gbw_mhz = gbw_hz / 1e6
  echo MEAS gbw_mhz $&gbw_mhz
  ```

  That is the entire contract between a testbench and the framework. Keys become
  the measurement names; `config.yaml` specs are checked against them, and
  `units.py` supplies the symbol and the plot-axis label. See
  [../docs/framework.md](../docs/framework.md#units) for the unit table.

Constants that describe *the measurement itself* rather than the design — the
spot frequency a noise density is quoted at, for instance — belong in the
testbench's own `.control` block, not in a design's `config.yaml`.

Details and the sky130 netlist gotchas: [../docs/framework.md](../docs/framework.md).
