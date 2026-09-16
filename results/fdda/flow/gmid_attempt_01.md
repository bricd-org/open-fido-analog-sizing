## Attempt 1: predicted against simulated

### Probe 1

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
| vout_diff_v | 0 V | -1.669e-08 V | +1.669e-08 (+0.0 %) | ok |
| area_um2 | 711.4 um^2 | not measured | - | - |

### Probe 2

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
| vout_diff_v | 0 V | 4.214e-12 V | -4.214e-12 (-0.0 %) | ok |
| area_um2 | 563.9 um^2 | not measured | - | - |

### Probe 3

Design point:

```
gm_ID_1    = 17.951
gm_ID_2    = 13.378
gm_ID_3    = 14.9221
gm_ID_4    = 14.1251
gm_ID_5    = 10.6401
gm_ID_6    = 14.3484
L_1        = 0.3
L_2        = 0.15
L_3        = 0.2
L_4        = 2
L_5        = 0.5
L_6        = 0.3
L_7        = 0.16
I_T        = 4.21987e-06
```

Sizes it produced:

```
W_1        = 135.567
W_2        = 0.629198
W_3        = 0.962097
W_4        = 0.930179
W_5        = 0.745863
W_6        = 5.28086
W_7        = 21.7579
W_8        = 2.9447
L_1        = 0.3
L_2        = 0.15
L_3        = 0.2
L_4        = 2
L_5        = 0.5
L_6        = 0.3
L_7        = 0.16
L_8        = 0.15
V_B1       = 0.818315
V_B2       = 0.786242
V_B3       = 1.04935
V_B4       = 0.551165
V_CM       = 0.9
```

| spec | predicted | simulated | error | |
| --- | --- | --- | --- | --- |
| gain_db | 53.06 dB | 59.55 dB | -6.491 | OFF |
| gbw_mhz | 2.978 MHz | 1.702 MHz | +1.276 (+75.0 %) | OFF |
| pm_deg | 82.76 deg | 81.29 deg | +1.463 | ok |
| sr_v_per_us | 1.042 V/us | 1.079 V/us | -0.03702 (-3.4 %) | ok |
| power_uw | 37.98 uW | 31.54 uW | +6.442 (+20.4 %) | ok |
| vnoise_nv_rthz | 1664 nV/sqrt(Hz) | 3478 nV/sqrt(Hz) | -1814 (-52.2 %) | OFF |
| vout_cm_v | 0.9 V | 0.9729 V | -0.07289 (-7.5 %) | ok |
| vout_diff_v | 0 V | -5.078e-12 V | +5.078e-12 (+0.0 %) | ok |
| area_um2 | 186.4 um^2 | not measured | - | - |

Worst disagreement per spec, in units of its tolerance (1.0 is exactly at the limit):

* `gbw_mhz` OFF 3.07x
* `vnoise_nv_rthz` OFF 2.04x
* `gain_db` OFF 1.62x
* `sr_v_per_us` OFF 1.31x
* `power_uw` ok  0.68x
* `vout_cm_v` ok  0.33x
* `pm_deg` ok  0.25x
* `vout_diff_v` ok  0.00x
