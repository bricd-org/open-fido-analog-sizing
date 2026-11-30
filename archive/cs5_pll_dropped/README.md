# CS5 — a 2.4 GHz ring-oscillator PLL (TTSKY25a)

Case study CS5 of [`docs/case-studies.md`](../../docs/case-studies.md): Nahwan Faza
Assaify's integer-N PLL on Tiny Tapeout's SKY130 shuttle TTSKY25a
([tt_um_assaify_mssf_pll](https://tinytapeout.com/chips/ttsky25a/tt_um_assaify_mssf_pll)),
described in N. F. Assaify, A. N. Irfansyah, T. Mujiono, *A Ring-Oscillator-Based
2.4 GHz Integer-N PLL Design in SkyWater 130nm Open-Source Technology*, ISPACS
2025, doi:10.1109/ISPACS68724.2025.11383160.

This folder is not a framework project (no `project.yaml`): the PLL's figures of
merit — lock, phase noise, spurs — are transient-only, and the forward model has
no transient analysis, so it cannot size this circuit. What is here is the
taped-out circuit, recovered, and its VCO measured in SPICE against the paper and
the chip's specification.

## The circuit

From the paper: a type-I PLL. A three-stage ring VCO (inverters M1–M6, NMOS
varactors M7–M9 on VCON, a two-inverter buffer M10–M13, and per stage 16
switched MIM capacitors for coarse tuning); a master-slave sampling filter (two
NMOS switches, C1 and C2, driven by non-overlapping clocks) as the loop filter;
an XOR phase detector at 20 MHz; a pulse-swallow divider (÷2, a ÷2/3 prescaler, a
÷24 program counter and a 4-bit swallow counter: N' = 96 + 2(S + 1)); and ÷100 at
the output. The paper reports post-layout simulation only: 11.63 mW, −53.75 dBc
reference spur, and −167.88 dBc/Hz at 1 MHz offset (very low for a ring
oscillator; quoted as the paper's figure).

The paper gives no device sizes. The repository
([assaify/ttsky25a-mssf-pll](https://github.com/assaify/ttsky25a-mssf-pll),
Apache-2.0) holds only the GDS, a LEF and a Verilog stub. The netlist here is
**extracted from the GDS** with Magic (`source/extract.tcl`; fetch
`gds/tt_um_assaify_mssf_pll.gds` from the repository next to it first), and the
hierarchy came through with the author's cell names:

| cell | what it is |
| --- | --- |
| `tl_synth_v4` | the PLL: `tl_xor_pd`, `tl_mssf_v3`, `tl_integer_div_v3`, `tl_nooverlap`, `tl_vco_v3`, `bin2thermo`, `tl_output_div` |
| `osc_ring_vco_v3` | the ring: inverters 10 × 4 µm / 0.17 µm (n and p), varactors 8.5 µm × 1 µm, buffers 10 × 2 µm / 0.15 µm |
| `osc_ftuner_cell_v2` | 16 MIM capacitors (2 × 2 µm) behind 1 µm / 0.15 µm switches, one cell per stage |
| `tl_mssf_v3` | the sampling filter: switches 1 µm / 0.15 µm, C1 = 20 MIM units = 16.2 pF, C2 = 2 units = 1.62 pF (the paper: 33 and 3.3 pF — the same 10:1, at half the size) |

- `source/tt_um_assaify_mssf_pll.spice` — the whole chip, hierarchical, devices only (LVS-style).
- `source/tl_vco_v3_c.spice` — the VCO cell with its wiring capacitance (`source/extract_vco.tcl`).

## The VCO in SPICE

`source/make_vco_decks.py` writes one transient per (tuning code, VCON) on the
VCO with its wiring capacitance (12 ns, the frequency over ten periods, the mean
supply power); `results/vco_tuning.csv` holds the result:

![VCO frequency against VCON per tuning code](results/vco_tuning.png)

| tuning code | f at VCON 0 V | f at VCON ≥ 1.2 V | K_VCO, 0–0.6 V | power |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 3.23 GHz | 3.64 GHz | 485 MHz/V | 10.6–10.9 mW |
| 6 | 2.80 GHz | 3.11 GHz | 369 MHz/V | 10.4–10.7 mW |
| 8 | 2.67 GHz | 2.96 GHz | 338 MHz/V | 10.4–10.6 mW |
| 15 | 2.31 GHz | 2.53 GHz | 254 MHz/V | 10.3–10.4 mW |

- The VCO alone draws 10.3–10.9 mW — consistent with the paper's 11.63 mW for the
  whole PLL.
- 2.4 GHz is within reach only near the top code (15, at VCON ≈ 0.33 V); at the
  paper's TT setting (code 6) the extracted VCO bottoms out at 2.80 GHz. Wire
  resistance was not extracted and would lower every curve somewhat; without the
  wiring capacitance the curves sit ~17 % higher still (2.68–4.52 GHz).
- The chip's specified output, 19.2–25.2 MHz after ÷100, is 1.92–2.52 GHz at the
  VCO: the extracted VCO overlaps its top end only.

## What it would take to size it

A transient analysis in the model (or a SPICE-in-the-loop search on the VCO and
filter alone), and a phase-noise method — the paper's is an FFT of a 200 µs
transient, days in ngspice at 2.4 GHz for the whole extracted loop.
