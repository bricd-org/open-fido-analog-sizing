# fdda: sizing search

Minimised `area_um2`, reaching **1349 um^2** in 377.0 s (11820 evaluations (2290 of 14110 served from cache)).

## The design point

```
gm_ID_1    = 20.2572
gm_ID_2    = 18
gm_ID_3    = 17
gm_ID_4    = 17
gm_ID_5    = 16
gm_ID_6    = 16
L_1        = 0.4
L_2        = 0.4
L_3        = 0.8
L_4        = 2
L_5        = 3
L_6        = 0.5
L_7        = 0.18
I_T        = 4.44444e-06
```

## The sizes it implies

```
W_1        = 453.798
W_2        = 91.1434
W_3        = 8.16555
W_4        = 1.74512
W_5        = 12.0308
W_6        = 14.7314
W_7        = 34.8498
W_8        = 431.762
L_1        = 0.4
L_2        = 0.4
L_3        = 0.8
L_4        = 2
L_5        = 3
L_6        = 0.5
L_7        = 0.18
L_8        = 0.4
V_B1       = 0.809702
V_B2       = 0.644134
V_B3       = 1.01094
V_B4       = 0.436661
V_CM       = 0.9
```

## Predicted against target

| spec | predicted | target | |
| --- | --- | --- | --- |
| gain_db | 73.5 dB | min 72 | meets |
| gbw_mhz | 3.502 MHz | min 1 | meets |
| pm_deg | 66.03 deg | min 60 | meets |
| sr_v_per_us | 1.086 V/us | min 1 | meets |
| power_uw | 40 uW | max 40 | meets |
| vnoise_nv_rthz | 250 nV/sqrt(Hz) | max 250 | meets |
| vout_cm_v | 0.9 V | min 0.75  max 1.05 | meets |
| vout_diff_v | 0 V | min -0.1  max 0.1 | meets |
| area_um2 | 1349 um^2 | max 5000 | meets |

## Simulated at sign-off

Every testbench, re-run on the optimised sizes. This is the number that counts; the column beside it is what the sizing script predicted.

| spec | simulated | predicted | target | |
| --- | --- | --- | --- | --- |
| area_um2 | - | 1349 um^2 | max 5000 | - |
| cmrr_cm_db | 85.59 dB | - | - | - |
| cmrr_db | 170.2 dB | - | min 120 | meets |
| gain_db | 65.23 dB | 73.5 dB | min 72 | **MISSES** |
| gbw_mhz | 1.176 MHz | 3.502 MHz | min 1 | meets |
| isup_ua | 23.3 uA | - | - | - |
| pm_deg | 80.5 deg | 66.03 deg | min 60 | meets |
| power_uw | 41.94 uW | 40 uW | max 40 | **MISSES** |
| psrr_cm_db | 35.46 dB | - | - | - |
| psrr_db | 173.3 dB | - | min 60 | meets |
| sr_v_per_us | 2.042 V/us | 1.086 V/us | min 1 | meets |
| vnoise_nv_rthz | 1331 nV/sqrt(Hz) | 250 nV/sqrt(Hz) | max 250 | **MISSES** |
| vnoise_rms_uv_rms | 2374 uVrms | - | - | - |
| vout_cm_v | 0.7963 V | 0.9 V | min 0.75  max 1.05 | meets |
| vout_diff_v | -3.342e-10 V | 0 V | min -0.1  max 0.1 | meets |
| vswing_v | 2.021 V | - | - | - |

## The space it searched

```
(see optimization_results.md)
```

