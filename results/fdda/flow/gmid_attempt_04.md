## Attempt 4: predicted against simulated

### Probe 1

Design point:

```
h_T        = 0.277028
gm_ID_2    = 13.2603
gm_ID_3    = 7.78848
gm_ID_4    = 9.64431
gm_ID_5    = 13.6262
gm_ID_6    = 7.78091
L_1        = 0.17
L_2        = 0.16
L_3        = 0.17
L_4        = 1
L_5        = 0.4
L_6        = 2
L_7        = 0.6
I_T        = 2.5603e-05
k_I        = 2.09518
m_B        = 0.0411097
m_C        = 0.110708
```

Sizes it produced:

```
W_1        = 289.877
W_2        = 29.6462
W_3        = 5.4433
W_4        = 10.9656
W_5        = 18.3336
W_6        = 27.0125
W_7        = 130.358
W_8        = 28.1933
L_1        = 0.17
L_2        = 0.16
L_3        = 0.17
L_4        = 1
L_5        = 0.4
L_6        = 2
L_7        = 0.6
L_8        = 0.16
V_B1       = 0.54653
V_B2       = 0.738688
V_B3       = 1.00829
V_B4       = 0.293384
V_CM       = 0.9
```

| spec | predicted | simulated | error | |
| --- | --- | --- | --- | --- |
| gain_db | 32.75 dB | 29.46 dB | +3.288 | ok |
| gbw_mhz | 12.8 MHz | 10.65 MHz | +2.155 (+20.2 %) | ok |
| pm_deg | 87.87 deg | 89.03 deg | -1.155 | ok |
| sr_v_per_us | 28.03 V/us | 15.75 V/us | +12.28 (+78.0 %) | OFF |
| power_uw | 584.1 uW | 612.5 uW | -28.4 (-4.6 %) | ok |
| vnoise_nv_rthz | 1955 nV/sqrt(Hz) | 2511 nV/sqrt(Hz) | -556.2 (-22.1 %) | ok |
| vout_cm_v | 0.9 V | 0.8877 V | +0.0123 (+1.4 %) | ok |
| vout_diff_v | 0 V | 4.854e-13 V | -4.854e-13 (-0.0 %) | ok |
| area_um2 | 689.6 um^2 | not measured | - | - |

### Probe 2

Design point:

```
h_T        = 0.307089
gm_ID_2    = 8.19694
gm_ID_3    = 7.50402
gm_ID_4    = 10.2194
gm_ID_5    = 17.6142
gm_ID_6    = 6.65759
L_1        = 0.18
L_2        = 2
L_3        = 0.9
L_4        = 0.8
L_5        = 2
L_6        = 0.4
L_7        = 0.8
I_T        = 2.77758e-05
k_I        = 1.9425
m_B        = 0.0501656
m_C        = 0.0868411
```

Sizes it produced:

```
W_1        = 971.703
W_2        = 60.5959
W_3        = 21.6979
W_4        = 9.98772
W_5        = 172.826
W_6        = 4.68635
W_7        = 41.0217
W_8        = 92.4496
L_1        = 0.18
L_2        = 2
L_3        = 0.9
L_4        = 0.8
L_5        = 2
L_6        = 0.4
L_7        = 0.8
L_8        = 2
V_B1       = 0.572364
V_B2       = 0.634097
V_B3       = 0.974248
V_B4       = 0.0568205
V_CM       = 0.9
```

| spec | predicted | simulated | error | |
| --- | --- | --- | --- | --- |
| gain_db | 55.94 dB | 52.97 dB | +2.972 | ok |
| gbw_mhz | 15.66 MHz | 14.55 MHz | +1.115 (+7.7 %) | ok |
| pm_deg | 79.2 deg | 78.14 deg | +1.062 | ok |
| sr_v_per_us | 22.52 V/us | 17.29 V/us | +5.228 (+30.2 %) | OFF |
| power_uw | 597.6 uW | 649.8 uW | -52.21 (-8.0 %) | ok |
| vnoise_nv_rthz | 413.1 nV/sqrt(Hz) | 477.7 nV/sqrt(Hz) | -64.69 (-13.5 %) | ok |
| vout_cm_v | 0.9 V | 0.8939 V | +0.00609 (+0.7 %) | ok |
| vout_diff_v | 0 V | 9.37e-14 V | -9.37e-14 (-0.0 %) | ok |
| area_um2 | 2884 um^2 | not measured | - | - |

### Probe 3

Design point:

```
h_T        = 0.295836
gm_ID_2    = 10.0946
gm_ID_3    = 15.5832
gm_ID_4    = 6.09005
gm_ID_5    = 13.8493
gm_ID_6    = 10.1495
L_1        = 0.15
L_2        = 0.9
L_3        = 0.5
L_4        = 1
L_5        = 3
L_6        = 0.4
L_7        = 0.7
I_T        = 8.04663e-06
k_I        = 1.96287
m_B        = 0.140252
m_C        = 0.196897
```

Sizes it produced:

```
W_1        = 25.4598
W_2        = 12.912
W_3        = 32.9261
W_4        = 1.33528
W_5        = 33.3407
W_6        = 3.31597
W_7        = 417.095
W_8        = 18.9487
L_1        = 0.15
L_2        = 0.9
L_3        = 0.5
L_4        = 1
L_5        = 3
L_6        = 0.4
L_7        = 0.7
L_8        = 0.9
V_B1       = 0.68204
V_B2       = 0.673658
V_B3       = 1.24213
V_B4       = 0.290369
V_CM       = 0.9
```

| spec | predicted | simulated | error | |
| --- | --- | --- | --- | --- |
| gain_db | 51.21 dB | 45.74 dB | +5.475 | OFF |
| gbw_mhz | 3.021 MHz | 3.055 MHz | -0.03406 (-1.1 %) | ok |
| pm_deg | 89.18 deg | 89.6 deg | -0.4215 | ok |
| sr_v_per_us | 7.126 V/us | 4.614 V/us | +2.512 (+54.4 %) | OFF |
| power_uw | 172.3 uW | 181.9 uW | -9.591 (-5.3 %) | ok |
| vnoise_nv_rthz | 781 nV/sqrt(Hz) | 870.3 nV/sqrt(Hz) | -89.25 (-10.3 %) | ok |
| vout_cm_v | 0.9 V | 0.9023 V | -0.002339 (-0.3 %) | ok |
| vout_diff_v | 0 V | -3.331e-15 V | +3.331e-15 (+0.0 %) | ok |
| area_um2 | 1679 um^2 | not measured | - | - |

Worst disagreement per spec, in units of its tolerance (1.0 is exactly at the limit):

* `sr_v_per_us` OFF 2.60x
* `gain_db` OFF 1.37x
* `vnoise_nv_rthz` ok  0.74x
* `gbw_mhz` ok  0.67x
* `power_uw` ok  0.27x
* `pm_deg` ok  0.10x
* `vout_cm_v` ok  0.05x
* `vout_diff_v` ok  0.00x
