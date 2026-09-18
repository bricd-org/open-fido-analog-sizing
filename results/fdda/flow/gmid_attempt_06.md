## Attempt 6: predicted against simulated

### Probe 1

Design point:

```
h_T        = 0.166006
gm_ID_2    = 15.4827
gm_ID_3    = 15.5726
gm_ID_4    = 21.6723
gm_ID_5    = 12.9061
gm_ID_6    = 8.72085
L_1        = 0.17
L_2        = 0.4
L_3        = 0.18
L_4        = 0.4
L_5        = 0.9
L_6        = 0.4
L_7        = 0.7
I_T        = 2.05178e-05
k_I        = 0.79504
m_B        = 0.169246
m_C        = 0.16323
```

Sizes it produced:

```
W_1        = 30.2355
W_2        = 33.2829
W_3        = 100.982
W_4        = 30.9229
W_5        = 14.3062
W_6        = 8.06732
W_7        = 311.565
W_8        = 65.9891
L_1        = 0.17
L_2        = 0.4
L_3        = 0.18
L_4        = 0.4
L_5        = 0.9
L_6        = 0.4
L_7        = 0.7
L_8        = 0.4
V_B1       = 0.667146
V_B2       = 0.719889
V_B3       = 1.00074
V_B4       = 0.684197
V_CM       = 0.9
```

| spec | predicted | simulated | error | |
| --- | --- | --- | --- | --- |
| gain_db | 51.27 dB | 49.67 dB | +1.605 | ok |
| gbw_mhz | 7.779 MHz | 8.078 MHz | -0.2991 (-3.7 %) | ok |
| pm_deg | 88.35 deg | 89.44 deg | -1.09 | ok |
| sr_v_per_us | 11.29 V/us | 13.46 V/us | -2.173 (-16.1 %) | ok |
| power_uw | 265.7 uW | 283.1 uW | -17.4 (-6.1 %) | ok |
| vnoise_nv_rthz | 1066 nV/sqrt(Hz) | 1174 nV/sqrt(Hz) | -107.7 (-9.2 %) | ok |
| vout_cm_v | 0.9 V | 0.8895 V | +0.01053 (+1.2 %) | ok |
| vout_diff_v | 0 V | 6.528e-14 V | -6.528e-14 (-0.0 %) | ok |
| area_um2 | 1091 um^2 | not measured | - | - |

### Probe 2

Design point:

```
h_T        = 0.250517
gm_ID_2    = 13.2239
gm_ID_3    = 12.5529
gm_ID_4    = 14.7082
gm_ID_5    = 22.4182
gm_ID_6    = 15.256
L_1        = 0.19
L_2        = 0.7
L_3        = 0.2
L_4        = 0.3
L_5        = 0.9
L_6        = 0.5
L_7        = 0.2
I_T        = 2.87999e-05
k_I        = 2.25042
m_B        = 0.180087
m_C        = 0.0731967
```

Sizes it produced:

```
W_1        = 555.486
W_2        = 96.1089
W_3        = 25.3395
W_4        = 11.0682
W_5        = 711.498
W_6        = 63.4198
W_7        = 22.1109
W_8        = 132.052
L_1        = 0.19
L_2        = 0.7
L_3        = 0.2
L_4        = 0.3
L_5        = 0.9
L_6        = 0.5
L_7        = 0.2
L_8        = 0.7
V_B1       = 0.785518
V_B2       = 0.556309
V_B3       = 1.08588
V_B4       = 0.362397
V_CM       = 0.9
```

| spec | predicted | simulated | error | |
| --- | --- | --- | --- | --- |
| gain_db | 48.51 dB | 48.07 dB | +0.4411 | ok |
| gbw_mhz | 16.75 MHz | 13.74 MHz | +3.007 (+21.9 %) | ok |
| pm_deg | 83.98 deg | 83.15 deg | +0.8307 | ok |
| sr_v_per_us | 19.54 V/us | 17.7 V/us | +1.839 (+10.4 %) | ok |
| power_uw | 674.5 uW | 712.3 uW | -37.76 (-5.3 %) | ok |
| vnoise_nv_rthz | 564.9 nV/sqrt(Hz) | 730.6 nV/sqrt(Hz) | -165.8 (-22.7 %) | ok |
| vout_cm_v | 0.9 V | 0.8859 V | +0.01413 (+1.6 %) | ok |
| vout_diff_v | 0 V | 6.36e-13 V | -6.36e-13 (-0.0 %) | ok |
| area_um2 | 3401 um^2 | not measured | - | - |

### Probe 3

Design point:

```
h_T        = 0.213927
gm_ID_2    = 13.7332
gm_ID_3    = 15.7827
gm_ID_4    = 17.0078
gm_ID_5    = 22.8538
gm_ID_6    = 12.0767
L_1        = 0.2
L_2        = 0.3
L_3        = 0.7
L_4        = 3
L_5        = 0.2
L_6        = 3
L_7        = 0.8
I_T        = 2.08868e-05
k_I        = 1.71097
m_B        = 0.0280207
m_C        = 0.041035
```

Sizes it produced:

```
W_1        = 254.444
W_2        = 31.1453
W_3        = 110.612
W_4        = 88.9603
W_5        = 372.388
W_6        = 99.604
W_7        = 9.29637
W_8        = 44.0399
L_1        = 0.2
L_2        = 0.3
L_3        = 0.7
L_4        = 3
L_5        = 0.2
L_6        = 3
L_7        = 0.8
L_8        = 0.3
V_B1       = 0.654368
V_B2       = 0.588906
V_B3       = 0.787878
V_B4       = 0.270305
V_CM       = 0.9
```

| spec | predicted | simulated | error | |
| --- | --- | --- | --- | --- |
| gain_db | 51.91 dB | 49.51 dB | +2.4 | ok |
| gbw_mhz | 10.42 MHz | 8.643 MHz | +1.781 (+20.6 %) | ok |
| pm_deg | 81.93 deg | 81.75 deg | +0.1881 | ok |
| sr_v_per_us | 10.43 V/us | 11.7 V/us | -1.27 (-10.9 %) | ok |
| power_uw | 419.7 uW | 442.2 uW | -22.42 (-5.1 %) | ok |
| vnoise_nv_rthz | 1084 nV/sqrt(Hz) | 1429 nV/sqrt(Hz) | -344.8 (-24.1 %) | ok |
| vout_cm_v | 0.9 V | 0.8765 V | +0.02354 (+2.7 %) | ok |
| vout_diff_v | 0 V | -3.424e-13 V | +3.424e-13 (+0.0 %) | ok |
| area_um2 | 1863 um^2 | not measured | - | - |

Worst disagreement per spec, in units of its tolerance (1.0 is exactly at the limit):

* `vnoise_nv_rthz` ok  0.80x
* `gbw_mhz` ok  0.73x
* `gain_db` ok  0.60x
* `sr_v_per_us` ok  0.54x
* `power_uw` ok  0.20x
* `pm_deg` ok  0.09x
* `vout_cm_v` ok  0.09x
* `vout_diff_v` ok  0.00x
