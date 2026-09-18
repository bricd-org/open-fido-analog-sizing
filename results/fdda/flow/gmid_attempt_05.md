## Attempt 5: predicted against simulated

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
I_T        = 2.5667e-05
k_I        = 2.09518
m_B        = 0.0411097
m_C        = 0.110708
```

Sizes it produced:

```
W_1        = 290.602
W_2        = 29.7203
W_3        = 5.45691
W_4        = 10.993
W_5        = 18.3795
W_6        = 27.08
W_7        = 130.684
W_8        = 28.2638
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
| gain_db | 32.75 dB | 29.45 dB | +3.291 | ok |
| gbw_mhz | 12.83 MHz | 10.67 MHz | +2.159 (+20.2 %) | ok |
| pm_deg | 87.87 deg | 89.02 deg | -1.154 | ok |
| sr_v_per_us | 18.15 V/us | 15.78 V/us | +2.364 (+15.0 %) | ok |
| power_uw | 585.5 uW | 614 uW | -28.49 (-4.6 %) | ok |
| vnoise_nv_rthz | 1953 nV/sqrt(Hz) | 2508 nV/sqrt(Hz) | -555.6 (-22.2 %) | ok |
| vout_cm_v | 0.9 V | 0.8877 V | +0.0123 (+1.4 %) | ok |
| vout_diff_v | 0 V | -3.604e-13 V | +3.604e-13 (+0.0 %) | ok |
| area_um2 | 691.4 um^2 | not measured | - | - |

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
I_T        = 2.78082e-05
k_I        = 1.9425
m_B        = 0.0501656
m_C        = 0.0868411
```

Sizes it produced:

```
W_1        = 972.837
W_2        = 60.6665
W_3        = 21.7232
W_4        = 9.99937
W_5        = 173.028
W_6        = 4.69182
W_7        = 41.0695
W_8        = 92.5574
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
| gain_db | 55.94 dB | 52.97 dB | +2.973 | ok |
| gbw_mhz | 15.68 MHz | 14.56 MHz | +1.117 (+7.7 %) | ok |
| pm_deg | 79.19 deg | 78.13 deg | +1.063 | ok |
| sr_v_per_us | 15.32 V/us | 17.31 V/us | -1.989 (-11.5 %) | ok |
| power_uw | 598.3 uW | 650.6 uW | -52.27 (-8.0 %) | ok |
| vnoise_nv_rthz | 412.8 nV/sqrt(Hz) | 477.5 nV/sqrt(Hz) | -64.7 (-13.5 %) | ok |
| vout_cm_v | 0.9 V | 0.8939 V | +0.006097 (+0.7 %) | ok |
| vout_diff_v | 0 V | -6.616e-13 V | +6.616e-13 (+0.0 %) | ok |
| area_um2 | 2888 um^2 | not measured | - | - |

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
I_T        = 8.36634e-06
k_I        = 1.96287
m_B        = 0.140252
m_C        = 0.196897
```

Sizes it produced:

```
W_1        = 26.4714
W_2        = 13.4251
W_3        = 34.2343
W_4        = 1.38834
W_5        = 34.6654
W_6        = 3.44772
W_7        = 433.667
W_8        = 19.7016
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
| gain_db | 51.21 dB | 45.69 dB | +5.526 | OFF |
| gbw_mhz | 3.093 MHz | 3.106 MHz | -0.01379 (-0.4 %) | ok |
| pm_deg | 89.16 deg | 89.6 deg | -0.4409 | ok |
| sr_v_per_us | 4.923 V/us | 4.715 V/us | +0.2071 (+4.4 %) | ok |
| power_uw | 179.2 uW | 189.2 uW | -10 (-5.3 %) | ok |
| vnoise_nv_rthz | 766 nV/sqrt(Hz) | 859.9 nV/sqrt(Hz) | -93.97 (-10.9 %) | ok |
| vout_cm_v | 0.9 V | 0.9019 V | -0.001891 (-0.2 %) | ok |
| vout_diff_v | 0 V | -1.412e-13 V | +1.412e-13 (+0.0 %) | ok |
| area_um2 | 1746 um^2 | not measured | - | - |

Worst disagreement per spec, in units of its tolerance (1.0 is exactly at the limit):

* `gain_db` OFF 1.38x
* `vnoise_nv_rthz` ok  0.74x
* `gbw_mhz` ok  0.67x
* `sr_v_per_us` ok  0.50x
* `power_uw` ok  0.27x
* `pm_deg` ok  0.10x
* `vout_cm_v` ok  0.05x
* `vout_diff_v` ok  0.00x
