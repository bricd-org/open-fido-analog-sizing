## Attempt 1: predicted against simulated

### Probe 1

Design point:

```
gm_ID_1    = 19.458
gm_ID_2    = 14.2447
gm_ID_3    = 12.2407
gm_ID_4    = 10.0232
gm_ID_5    = 11.8765
gm_ID_6    = 14.4425
L_1        = 0.2
L_2        = 3
L_3        = 0.6
L_4        = 3
L_5        = 0.3
L_6        = 0.15
L_7        = 0.17
I_T        = 4.42082e-06
```

Simulation failed here: *ConnectorError: fdda on dido_fdda_AC: no measurements came back (exit 1).
--- ngspice log ---
Note: Compatibility modes selected: hs a


Circuit: * fdda on dido_fdda_ac

option SCALE: Scale is set to 1e-06 for instance and model parameters
option SCALE: Scale is set to 1e-06 for instance and model parameters
option SCALE: Scale is set to 1e-06 for instance and model parameters
option SCALE: Scale is set to 1e-06 for instance and model parameters
Error on line 1204 or its substitute:
  m.x1.xdut.xmp11.msky130_fd_pr__pfet_01v8 x1.xdut.tail_p x1.xdut.v_b1 vdd vdd pshort_model l=    1.500000000000000e-01     w=    1.017550000000000e+03     ad=    2.950895000000000e+02     as=    2.950895000000000e+02     pd=    2.035680000000000e+03     ps=    2.035680000000000e+03     nrd=    2.849982801827920e-04     nrs=    2.849982801827920e-04     sa=    0.000000000000000e+00     sb=    0.000000000000000e+00     sd=    0.000000000000000e+00     nf=    1.000000000000000e+00     delvto=    0.000000000000000e+00   
could not find a valid modelname
    Simulation interrupted due to error!

******
** ngspice-47 : Circuit level simulation program
** Compiled with KLU Direct Linear Solver
** The U. C. Berkeley CAD Group
** Copyright 1985-1994, Regents of the University of California.
** Copyright 2001-2026, The ngspice team.
** Please get your ngspice manual from https://ngspice.sourceforge.io/docs.html
** Please file your bug-reports at http://ngspice.sourceforge.net/bugrep.html
** Creation Date: Tue Aug 25 10:03:38 UTC 2026
******

Batch mode

Simulation output goes to rawfile: /foss/designs/PROJECTS/llm-analog-sizing/results/fdda/dido_fdda_AC.raw
Comments and warnings go to log-file: /foss/designs/PROJECTS/llm-analog-sizing/results/fdda/dido_fdda_AC.log*

### Probe 2

Design point:

```
gm_ID_1    = 20.2282
gm_ID_2    = 13.1969
gm_ID_3    = 13.1758
gm_ID_4    = 14.2593
gm_ID_5    = 11.8265
gm_ID_6    = 12.644
L_1        = 0.4
L_2        = 0.5
L_3        = 0.7
L_4        = 3
L_5        = 0.9
L_6        = 0.18
L_7        = 0.16
I_T        = 4.15126e-06
```

Sizes it produced:

```
W_1        = 418.376
W_2        = 1.14842
W_3        = 1.36262
W_4        = 1.46038
W_5        = 1.62272
W_6        = 2.33675
W_7        = 28.3746
W_8        = 5.35418
L_1        = 0.4
L_2        = 0.5
L_3        = 0.7
L_4        = 3
L_5        = 0.9
L_6        = 0.18
L_7        = 0.16
L_8        = 0.5
V_B1       = 0.890062
V_B2       = 0.737919
V_B3       = 1.03587
V_B4       = 0.336578
V_CM       = 0.9
```

| spec | predicted | simulated | error | |
| --- | --- | --- | --- | --- |
| gain_db | 73.78 dB | 73.36 dB | +0.4227 | ok |
| gbw_mhz | 3.288 MHz | 1.711 MHz | +1.577 (+92.2 %) | OFF |
| pm_deg | 65.16 deg | 64.93 deg | +0.2337 | ok |
| sr_v_per_us | 1.021 V/us | 1.271 V/us | -0.2501 (-19.7 %) | ok |
| power_uw | 37.36 uW | 35.16 uW | +2.203 (+6.3 %) | ok |
| vnoise_nv_rthz | 883.3 nV/sqrt(Hz) | 2270 nV/sqrt(Hz) | -1387 (-61.1 %) | OFF |
| vout_cm_v | 0.9 V | 0.9996 V | -0.09955 (-10.0 %) | ok |
| vout_diff_v | 0 V | -1.669e-08 V | +1.669e-08 (+100.0 %) | OFF |
| area_um2 | 711.4 um^2 | not measured | - | - |

### Probe 3

Design point:

```
gm_ID_1    = 17.3482
gm_ID_2    = 15.1555
gm_ID_3    = 15.5218
gm_ID_4    = 13.8923
gm_ID_5    = 15.4269
gm_ID_6    = 12.0511
L_1        = 0.2
L_2        = 0.3
L_3        = 0.7
L_4        = 3
L_5        = 0.2
L_6        = 3
L_7        = 0.8
I_T        = 4.30478e-06
```

Sizes it produced:

```
W_1        = 418.452
W_2        = 1.66729
W_3        = 3.0072
W_4        = 1.41079
W_5        = 0.788061
W_6        = 19.7601
W_7        = 28.5295
W_8        = 8.23616
L_1        = 0.2
L_2        = 0.3
L_3        = 0.7
L_4        = 3
L_5        = 0.2
L_6        = 3
L_7        = 0.8
L_8        = 0.3
V_B1       = 0.652036
V_B2       = 0.76957
V_B3       = 1.04103
V_B4       = 0.390571
V_CM       = 0.9
```

| spec | predicted | simulated | error | |
| --- | --- | --- | --- | --- |
| gain_db | 63.99 dB | 63.25 dB | +0.7401 | ok |
| gbw_mhz | 2.812 MHz | 1.85 MHz | +0.9629 (+52.1 %) | OFF |
| pm_deg | 73.71 deg | 76.73 deg | -3.019 | ok |
| sr_v_per_us | 1.019 V/us | 1.68 V/us | -0.6611 (-39.4 %) | OFF |
| power_uw | 38.74 uW | 33.69 uW | +5.053 (+15.0 %) | ok |
| vnoise_nv_rthz | 2868 nV/sqrt(Hz) | 5326 nV/sqrt(Hz) | -2458 (-46.2 %) | OFF |
| vout_cm_v | 0.9 V | 0.9253 V | -0.02532 (-2.7 %) | ok |
| vout_diff_v | 0 V | 4.214e-12 V | -4.214e-12 (-100.0 %) | OFF |
| area_um2 | 563.9 um^2 | not measured | - | - |

Worst disagreement per spec, in units of its tolerance (1.0 is exactly at the limit):

* `vout_diff_v` OFF 3.33x
* `gbw_mhz` OFF 3.07x
* `vnoise_nv_rthz` OFF 2.04x
* `sr_v_per_us` OFF 1.31x
* `power_uw` ok  0.50x
* `vout_cm_v` ok  0.33x
* `pm_deg` ok  0.25x
* `gain_db` ok  0.19x
