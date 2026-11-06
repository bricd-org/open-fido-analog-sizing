# Bandgap reference — design proposal

**Status: proposal.** The topology is drawn
([`topology/bgr_banba.sch`](topology/bgr_banba.sch), by
[`source/make_drawings.py`](source/make_drawings.py)); nothing has been
simulated, and the flows cannot run on it yet — see [What the flows
need](#what-the-flows-need-first). The case study asks for a **low-voltage,
low-noise** reference: minimum supply, temperature coefficient, line
sensitivity, PSRR, output noise, power.

## Why a current-mode (Banba) bandgap

A classic bandgap stacks a VBE and a scaled ΔVBE as *voltages*: its output is
pinned near 1.2 V and its supply cannot fall much below ~1.4 V. Banba's
current-mode bandgap (Banba et al., *JSSC* 34(5), 1999) sums a PTAT and a CTAT
*current* into a resistor instead, so the output can be any fraction of 1.2 V —
here ~0.6 V — and the supply only has to hold one VBE plus a PMOS saturation
voltage (and the amplifier's headroom).

The connections, as drawn:

- **M1** (VDD → VA) feeds **Q1** (emitter VA) and **R1A** (VA → ground);
- **M2** (VDD → VX) feeds **R0** (VX → VB) into **Q2** (emitter VB, ×8) and **R1B** (VX → ground);
- **M3** (VDD → VREF) feeds **R2** (VREF → ground);
- M1, M2, M3 and the amplifier's tail **MAT** share their gate, **VG**;
- the **error amplifier** drives VG = A·(VX − VA), so it holds VA = VX;
- the PNPs' bases and collectors are at ground.

With VA = VX = VBE1 and equal currents in M1 and M2:

- PTAT current through R0: `I_PTAT = VT ln 8 / R0`;
- CTAT current through R1A (and R1B): `I_CTAT = VBE1 / R1`;
- each leg carries `I = I_PTAT + I_CTAT`, and M3 copies it into R2:

```
VREF = R2 · I = (R2 / R1) · (VBE1 + (R1 / R0) · VT ln 8)
```

The bracket is the familiar ~1.2 V bandgap voltage, zero-TC when
`R1 / R0 = |dVBE/dT| / ((k/q) ln 8) ≈ 1.8 mV/K / 0.179 mV/K ≈ 10`; `R2/R1`
scales it down. Resistor TCs cancel to first order, since only ratios appear.

## Starting point (hand-derived)

| part | value | why |
| --- | --- | --- |
| Q1, Q2 | `pnp_05v5_W3p40L3p40`, ×1 and ×8 | sky130's vertical substrate PNP (collector at ground by construction); 1:8 for a common-centroid 3×3 layout |
| R0 | 20 kΩ | ΔVBE = VT ln 8 ≈ 54 mV → 2.7 µA PTAT |
| R1A, R1B | 200 kΩ | R1/R0 = 10 for zero TC; VBE ≈ 0.68 V → 3.4 µA CTAT |
| R2 | 100 kΩ | ~6.1 µA × 100 kΩ ≈ 0.6 V |
| M1–M3, MAT | `pfet_01v8` 8/2 µm | long for matching and flicker noise (the mirror's noise is the output's); VSG ≈ 0.75 V |
| MA1, MA2 | `pfet_01v8_lvt` 10/1 µm | PMOS input for a 0.68 V common mode; low-Vt so the tail keeps headroom at a low supply |
| MA3, MA4 | `nfet_01v8` 4/2 µm | the amplifier's mirror load |
| MS1 / MS2 / MS3 | 0.42/20, 2/1, 0.42/1 µm | start-up: ~1–2 µA while off, nothing once the core runs |

Expected: ~26 µA from 1.8 V (3 legs, the amplifier's tail, start-up) ≈ 47 µW;
minimum supply ≈ VBE + |VSG(MA)| + |VDS,sat(MAT)| ≈ 0.68 + 0.5 + 0.15 ≈ 1.35 V.

Loop polarity: VG up → less current → VX falls more than VA (R0 is in its
path) → VX − VA falls → the amplifier, non-inverting from VX (MA1, its
diode side), pulls VG back down. The circuit also has a zero-current
state, hence the start-up.

**Low noise.** The output noise is the mirror's and the amplifier's input
noise, scaled by roughly `(1 + R1/R0)·R2/R1`; flicker dominates at low
frequency. The levers: long, wide M1–M3 and MA1/MA2 (area), a larger
emitter ratio (ln N), and an RC filter on VREF for wide-band noise.

**Resistors.** Drawn as ideal resistors for now. In silicon, sky130's
`res_xhigh_po` (~2 kΩ/□): R1 ≈ 140 µm of the 1.41 µm-wide resistor, laid out
as matched segments.

## Testbenches

All circuit-agnostic, on a `dut_ref.sym` socket (OUT, VDD, VSS):

| bench | analysis | measures |
| --- | --- | --- |
| `siso_ref_OP` | `op` | `vref_v`, `isup_ua`, `power_uw` — the bias testbench |
| `siso_ref_TEMP` | `dc temp -40 125 5` | `tc_ppm_per_c` (box method: (max − min) / (mean · 165 °C)) |
| `siso_ref_LINE` | `dc VDD 1.0 2.0 0.01` | `line_reg_pct_per_v` around 1.8 V; `vdd_min_v`, the lowest VDD within 1 % of nominal |
| `siso_ref_PSRR` | `ac` on VDD | `psrr_db` at 1 kHz |
| `siso_ref_NOISE` | `noise v(OUT) Vsup` | `vnoise_uv_rms` 0.1–10 Hz, the density at 1 kHz |
| `siso_ref_START` | `tran`, VDD ramped from 0 | that VREF settles — the start-up works |

## What the flows need first

The forward model cannot describe this circuit yet. In order of need:

1. **A bipolar device.** sky130's PNP is a subcircuit around a Gummel–Poon
   model; the model needs it as a device — the collector current from VBE
   (an exponential with IS and the model card's temperature exponents, or a
   lookup table swept like the MOS tables), its small-signal gm and rπ, and
   its shot noise.
2. **Temperature.** The MOS tables are at 27 °C; the TC needs tables at
   several temperatures (or a characterized temperature shift), and the
   model a temperature sweep.
3. **DC sweeps in the control interpreter** (`dc temp`, `dc VDD`) — the TEMP
   and LINE benches measure across a sweep, which today only `op` and `ac` do.
4. **Two operating points.** Design mode must find the running state, not the
   zero-current one — a start from the drawn operating point (which the LDO
   already uses) and a check that VA is not near zero.
5. **The start-up** is a transient check — SPICE only, as the LDO's load step.

With (1)–(3) the TEMP, LINE, PSRR, NOISE and OP benches are all modellable;
(4) keeps design mode on the right branch.
