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
| `dut_fdda.sym` | fully differential difference amplifier socket — four input pins, two outputs, two rails | — |
| `dido_fdda_AC.sch` | open-loop differential response | `gain_db`, `gbw_mhz`, `pm_deg` |
| `dido_fdda_OP.sch` | operating point | `isup_ua`, `power_uw`, `vout_cm_v`, `vout_diff_v` |
| `dido_fdda_SLEW.sch` | large-signal step in unity-gain feedback | `sr_v_per_us`, `vswing_v` |
| `dido_fdda_CMRR.sch` | common-mode rejection at 1 kHz | `cmrr_db`, `cmrr_cm_db` |
| `dido_fdda_PSRR.sch` | supply rejection at 1 kHz | `psrr_db`, `psrr_cm_db` |
| `dido_fdda_NOISE.sch` | input-referred noise of the differential path | `vnoise_nv_rthz` at 1 kHz, `vnoise_rms_uv_rms` |

## Two sockets, because a socket carries the widest interface of its kind

`dut_amp` has two input pins. An FDDA has four — two differential input pairs —
so it plugs into `dut_fdda` and its kind is `fdda`, which is what keeps the rule
*one socket per kind* intact. The prefix is still `dido`: differential in,
differential out.

## Measuring against the circuit's own DC feedback

The `dido_fdda_*` benches close a DC-only loop from each output back onto the
second input pair — a 4 GH inductor, which is a short at DC and an open at every
swept frequency, with a 4 GF capacitor holding that input at AC ground. The
operating point is therefore set by the circuit's own loop while the measurement
still sees the open-loop response. Without it the differential offset is
amplified by the full gain and the output simply rails.

## Two DUTs in one deck

CMRR and PSRR each need a differential gain to divide by, and one AC analysis
can only carry one excitation. Rather than altering sources between runs, these
benches **instantiate the socket twice**: one copy takes the differential
excitation, the other the common-mode or supply excitation. Both share the one
`.subckt dut_fdda` the connector fills, so a single sweep yields both gains at
the same operating point.

## A rejection figure that means something

Both report two numbers, and the difference matters. The classical figure
divides by the common-mode-to-**differential** conversion gain — but in a matched
netlist the two halves are identical, that conversion is zero by symmetry, and
what comes back is the solver's noise floor: around 200 dB whatever the sizes
are. `cmrr_db` and `psrr_db` are reported because specifications are
conventionally written against them, **not** because a large value means the
circuit is good.

`cmrr_cm_db` and `psrr_cm_db` divide by the common-mode response instead, which
is what the CMFB loop actually suppresses and does depend on the devices. Size
against those. The plots draw the honest curve solidly and the classical one
faintly, so the picture cannot be misread either.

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

Others follow the same pattern: `siso_amp_SLEW`, `diso_amp_CMRR` and whatever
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
