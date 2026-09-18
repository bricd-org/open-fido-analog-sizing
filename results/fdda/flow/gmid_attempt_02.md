## Attempt 2: predicted against simulated

### Probe 1

Design point:

```
gm_ID_1    = 15.5092
gm_ID_2    = 9.53703
gm_ID_3    = 9.89433
gm_ID_4    = 10.5699
gm_ID_5    = 8.29407
gm_ID_6    = 11.7994
L_1        = 0.17
L_2        = 0.5
L_3        = 0.17
L_4        = 3
L_5        = 0.3
L_6        = 0.16
L_7        = 0.18
I_T        = 1.3419e-05
k_I        = 1.28869
```

Sizes it produced:

```
W_1        = 13.7301
W_2        = 7.22599
W_3        = 3.01559
W_4        = 12.0096
W_5        = 1.63896
W_6        = 5.04244
W_7        = 471.943
W_8        = 11.821
L_1        = 0.17
L_2        = 0.5
L_3        = 0.17
L_4        = 3
L_5        = 0.3
L_6        = 0.16
L_7        = 0.18
L_8        = 0.5
V_B1       = 0.906629
V_B2       = 0.864141
V_B3       = 1.11913
V_B4       = 0.382601
V_CM       = 0.9
```

| spec | predicted | simulated | error | |
| --- | --- | --- | --- | --- |
| gain_db | 51.08 dB | 50.36 dB | +0.721 | ok |
| gbw_mhz | 6.51 MHz | 5.213 MHz | +1.297 (+24.9 %) | ok |
| pm_deg | 88.52 deg | 88.35 deg | +0.1736 | ok |
| sr_v_per_us | 12.01 V/us | 9.763 V/us | +2.246 (+23.0 %) | ok |
| power_uw | 221.1 uW | 193 uW | +28.15 (+14.6 %) | ok |
| vnoise_nv_rthz | 2072 nV/sqrt(Hz) | 3765 nV/sqrt(Hz) | -1692 (-45.0 %) | OFF |
| vout_cm_v | 0.9 V | 0.9029 V | -0.002931 (-0.3 %) | ok |
| vout_diff_v | 0 V | -5.285e-14 V | +5.285e-14 (+0.0 %) | ok |
| area_um2 | 444.8 um^2 | not measured | - | - |

### Probe 2

Design point:

```
gm_ID_1    = 16.2565
gm_ID_2    = 7.12663
gm_ID_3    = 13.5315
gm_ID_4    = 16.4955
gm_ID_5    = 9.03155
gm_ID_6    = 9.17272
L_1        = 0.19
L_2        = 0.19
L_3        = 0.17
L_4        = 0.9
L_5        = 0.8
L_6        = 0.19
L_7        = 0.7
I_T        = 1.12293e-05
k_I        = 1.17608
```

Sizes it produced:

```
W_1        = 724.926
W_2        = 1.32831
W_3        = 6.367
W_4        = 10.0754
W_5        = 3.77731
W_6        = 2.04063
W_7        = 222.618
W_8        = 1.86523
L_1        = 0.19
L_2        = 0.19
L_3        = 0.17
L_4        = 0.9
L_5        = 0.8
L_6        = 0.19
L_7        = 0.7
L_8        = 0.19
V_B1       = 0.779539
V_B2       = 0.799978
V_B3       = 1.0567
V_B4       = 0.472244
V_CM       = 0.9
```

| spec | predicted | simulated | error | |
| --- | --- | --- | --- | --- |
| gain_db | 45.27 dB | 47.25 dB | -1.974 | ok |
| gbw_mhz | 5.303 MHz | 5.989 MHz | -0.686 (-11.5 %) | ok |
| pm_deg | 85.45 deg | 83.46 deg | +1.991 | ok |
| sr_v_per_us | 7.473 V/us | 7.33 V/us | +0.1428 (+1.9 %) | ok |
| power_uw | 175.9 uW | 174.5 uW | +1.404 (+0.8 %) | ok |
| vnoise_nv_rthz | 1167 nV/sqrt(Hz) | 1618 nV/sqrt(Hz) | -451.5 (-27.9 %) | ok |
| vout_cm_v | 0.9 V | 0.9162 V | -0.01616 (-1.8 %) | ok |
| vout_diff_v | 0 V | 3.309e-12 V | -3.309e-12 (-0.0 %) | ok |
| area_um2 | 1209 um^2 | not measured | - | - |

### Probe 3

Design point:

```
gm_ID_1    = 16.188
gm_ID_2    = 10.6787
gm_ID_3    = 17.7622
gm_ID_4    = 10.0897
gm_ID_5    = 8.18794
gm_ID_6    = 11.3421
L_1        = 0.2
L_2        = 0.15
L_3        = 0.3
L_4        = 0.18
L_5        = 0.4
L_6        = 0.15
L_7        = 0.4
I_T        = 5.73456e-06
k_I        = 2.10747
```

Sizes it produced:

```
W_1        = 235.315
W_2        = 3.02706
W_3        = 803.349
W_4        = 0.489856
W_5        = 1.20662
W_6        = 1.83183
W_7        = 145.819
W_8        = 2.50761
L_1        = 0.2
L_2        = 0.15
L_3        = 0.3
L_4        = 0.18
L_5        = 0.4
L_6        = 0.15
L_7        = 0.4
L_8        = 0.15
V_B1       = 0.928141
V_B2       = 0.849373
V_B3       = 1.24556
V_B4       = 0.59749
V_CM       = 0.9
```

| spec | predicted | simulated | error | |
| --- | --- | --- | --- | --- |
| gain_db | 37.41 dB | 39.95 dB | -2.538 | ok |
| gbw_mhz | 2.763 MHz | 3.09 MHz | -0.3268 (-10.6 %) | ok |
| pm_deg | 86.19 deg | 87.94 deg | -1.758 | ok |
| sr_v_per_us | 6.238 V/us | 4.793 V/us | +1.446 (+30.2 %) | OFF |
| power_uw | 128.3 uW | 108.5 uW | +19.76 (+18.2 %) | ok |
| vnoise_nv_rthz | 3107 nV/sqrt(Hz) | 3983 nV/sqrt(Hz) | -876 (-22.0 %) | ok |
| vout_cm_v | 0.9 V | 0.9101 V | -0.01012 (-1.1 %) | ok |
| vout_diff_v | 0 V | 2.106e-13 V | -2.106e-13 (-0.0 %) | ok |
| area_um2 | 907.9 um^2 | not measured | - | - |

Worst disagreement per spec, in units of its tolerance (1.0 is exactly at the limit):

* `vnoise_nv_rthz` OFF 1.50x
* `sr_v_per_us` OFF 1.01x
* `gbw_mhz` ok  0.83x
* `gain_db` ok  0.63x
* `power_uw` ok  0.61x
* `pm_deg` ok  0.17x
* `vout_cm_v` ok  0.06x
* `vout_diff_v` ok  0.00x
