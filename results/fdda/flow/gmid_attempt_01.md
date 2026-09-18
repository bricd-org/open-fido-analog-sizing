## Attempt 1: predicted against simulated

### Probe 1

Design point:

```
gm_ID_1    = 17.9951
gm_ID_2    = 10.6491
gm_ID_3    = 16.796
gm_ID_4    = 13.9166
gm_ID_5    = 17.6681
gm_ID_6    = 14.2624
L_1        = 0.3
L_2        = 0.5
L_3        = 0.2
L_4        = 0.5
L_5        = 0.9
L_6        = 0.15
L_7        = 0.2
I_T        = 1.77665e-05
```

Sizes it produced:

```
W_1        = 586.739
W_2        = 2.51475
W_3        = 686.045
W_4        = 1.12425
W_5        = 25.1854
W_6        = 733.774
W_7        = 172.245
W_8        = 11.5406
L_1        = 0.3
L_2        = 0.5
L_3        = 0.2
L_4        = 0.5
L_5        = 0.9
L_6        = 0.15
L_7        = 0.2
L_8        = 0.5
V_B1       = 1.25277
V_B2       = 0.649647
V_B3       = 1.09072
V_B4       = 0.874853
V_CM       = 0.9
```

| spec | predicted | simulated | error | |
| --- | --- | --- | --- | --- |
| gain_db | 61.69 dB | 54.62 dB | +7.076 | OFF |
| gbw_mhz | 10 MHz | 6.867 MHz | +3.132 (+45.6 %) | OFF |
| pm_deg | 65.55 deg | 75.5 deg | -9.948 | ok |
| sr_v_per_us | 3.491 V/us | 4.78 V/us | -1.288 (-27.0 %) | ok |
| power_uw | 159.9 uW | 170.3 uW | -10.4 (-6.1 %) | ok |
| vnoise_nv_rthz | 386.4 nV/sqrt(Hz) | 877.4 nV/sqrt(Hz) | -491 (-56.0 %) | OFF |
| vout_cm_v | 0.9 V | 0.8582 V | +0.04179 (+4.9 %) | ok |
| vout_diff_v | 0 V | 1.35e-12 V | -1.35e-12 (-0.0 %) | ok |
| area_um2 | 1442 um^2 | not measured | - | - |

### Probe 2

Design point:

```
gm_ID_1    = 14.4968
gm_ID_2    = 14.2165
gm_ID_3    = 15.5167
gm_ID_4    = 18.8712
gm_ID_5    = 15.2849
gm_ID_6    = 11.1993
L_1        = 0.4
L_2        = 0.18
L_3        = 0.2
L_4        = 0.8
L_5        = 0.17
L_6        = 0.5
L_7        = 0.19
I_T        = 7.63945e-06
```

Sizes it produced:

```
W_1        = 4.36272
W_2        = 1.55369
W_3        = 2.43648
W_4        = 2.3962
W_5        = 1.19741
W_6        = 4.89631
W_7        = 58.3668
W_8        = 7.29918
L_1        = 0.4
L_2        = 0.18
L_3        = 0.2
L_4        = 0.8
L_5        = 0.17
L_6        = 0.5
L_7        = 0.19
L_8        = 0.18
V_B1       = 0.693399
V_B2       = 0.783083
V_B3       = 1.0008
V_B4       = 0.573721
V_CM       = 0.9
```

| spec | predicted | simulated | error | |
| --- | --- | --- | --- | --- |
| gain_db | 54.27 dB | 29.89 dB | +24.38 | OFF |
| gbw_mhz | 4.251 MHz | 0.3179 MHz | +3.933 (+1237.3 %) | OFF |
| pm_deg | 89.57 deg | 91.67 deg | -2.095 | ok |
| sr_v_per_us | 1.842 V/us | 3.561 V/us | -1.719 (-48.3 %) | OFF |
| power_uw | 68.76 uW | 54.17 uW | +14.59 (+26.9 %) | ok |
| vnoise_nv_rthz | 2897 nV/sqrt(Hz) | 5.11e+04 nV/sqrt(Hz) | -4.821e+04 (-94.3 %) | OFF |
| vout_cm_v | 0.9 V | 0.7089 V | +0.1911 (+27.0 %) | ok |
| vout_diff_v | 0 V | -8.649e-14 V | +8.649e-14 (+0.0 %) | ok |
| area_um2 | 65.05 um^2 | not measured | - | - |

### Probe 3

Design point:

```
gm_ID_1    = 18.2158
gm_ID_2    = 13.067
gm_ID_3    = 16.6234
gm_ID_4    = 15.3283
gm_ID_5    = 9.96017
gm_ID_6    = 15.5226
L_1        = 0.3
L_2        = 0.15
L_3        = 0.2
L_4        = 2
L_5        = 0.5
L_6        = 0.3
L_7        = 0.16
I_T        = 1.57628e-05
```

Sizes it produced:

```
W_1        = 595.81
W_2        = 2.1566
W_3        = 550.767
W_4        = 4.38723
W_5        = 2.4159
W_6        = 32.1014
W_7        = 81.7909
W_8        = 9.8589
L_1        = 0.3
L_2        = 0.15
L_3        = 0.2
L_4        = 2
L_5        = 0.5
L_6        = 0.3
L_7        = 0.16
L_8        = 0.15
V_B1       = 0.851375
V_B2       = 0.800274
V_B3       = 1.03301
V_B4       = 0.868781
V_CM       = 0.9
```

| spec | predicted | simulated | error | |
| --- | --- | --- | --- | --- |
| gain_db | 52.69 dB | 52.4 dB | +0.2893 | ok |
| gbw_mhz | 9.706 MHz | 5.558 MHz | +4.148 (+74.6 %) | OFF |
| pm_deg | 65.58 deg | 73.23 deg | -7.651 | ok |
| sr_v_per_us | 3.348 V/us | 3.274 V/us | +0.07351 (+2.2 %) | ok |
| power_uw | 141.9 uW | 127.5 uW | +14.38 (+11.3 %) | ok |
| vnoise_nv_rthz | 853.6 nV/sqrt(Hz) | 2043 nV/sqrt(Hz) | -1189 (-58.2 %) | OFF |
| vout_cm_v | 0.9 V | 0.8343 V | +0.06572 (+7.9 %) | ok |
| vout_diff_v | 0 V | -5.218e-12 V | +5.218e-12 (+0.0 %) | ok |
| area_um2 | 1033 um^2 | not measured | - | - |

Worst disagreement per spec, in units of its tolerance (1.0 is exactly at the limit):

* `gbw_mhz` OFF 41.24x
* `gain_db` OFF 6.09x
* `vnoise_nv_rthz` OFF 3.14x
* `sr_v_per_us` OFF 1.61x
* `vout_cm_v` ok  0.90x
* `power_uw` ok  0.90x
* `pm_deg` ok  0.83x
* `vout_diff_v` ok  0.00x
