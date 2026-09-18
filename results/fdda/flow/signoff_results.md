# fdda: sizing search

Minimised `area_um2`, reaching **2788 um^2** in 1328.8 s (16623 evaluations (412 of 17035 served from cache)).

## The design point

```
h_T        = 0.303419
gm_ID_2    = 12.123
gm_ID_3    = 11.2864
gm_ID_4    = 24
gm_ID_5    = 13.8827
gm_ID_6    = 6
L_1        = 0.18
L_2        = 2
L_3        = 0.7
L_4        = 0.7
L_5        = 3
L_6        = 1
L_7        = 0.8
I_T        = 3e-05
k_I        = 0.536599
m_B        = 0.02
m_C        = 0.02
```

## The sizes it implies

```
W_1        = 983.623
W_2        = 49.3162
W_3        = 13.3738
W_4        = 283.334
W_5        = 71.5398
W_6        = 9.84147
W_7        = 10.6218
W_8        = 138.68
L_1        = 0.18
L_2        = 2
L_3        = 0.7
L_4        = 0.7
L_5        = 3
L_6        = 1
L_7        = 0.8
L_8        = 2
V_B1       = 0.49791
V_B2       = 0.668552
V_B3       = 0.712322
V_B4       = 0.172945
V_CM       = 0.9
```

## Predicted against target

| spec | predicted | target | |
| --- | --- | --- | --- |
| gain_db | 57.8 dB | min 72 | **MISSES** |
| gbw_mhz | 14.78 MHz | min 1 | meets |
| pm_deg | 71.13 deg | min 60 | meets |
| sr_v_per_us | 10.09 V/us | min 1 | meets |
| power_uw | 333 uW | max 250 | **MISSES** |
| vnoise_nv_rthz | 229.2 nV/sqrt(Hz) | max 100 | **MISSES** |
| vout_cm_v | 0.8314 V | min 0.75  max 1.05 | meets |
| vout_diff_v | 0 V | min -0.1  max 0.1 | meets |
| area_um2 | 2788 um^2 | max 5000 | meets |

## Simulated at sign-off

Every testbench, re-run on the optimised sizes. This is the number that counts; the column beside it is what the sizing script predicted.

| spec | simulated | predicted | target | |
| --- | --- | --- | --- | --- |
| area_um2 | - | 2788 um^2 | max 5000 | - |
| cmrr_cm_db | 80.06 dB | - | - | - |
| cmrr_db | 216.1 dB | - | min 120 | meets |
| gain_db | 54.63 dB | 57.8 dB | min 72 | **MISSES** |
| gbw_mhz | 13.26 MHz | 14.78 MHz | min 1 | meets |
| isup_ua | 193.8 uA | - | - | - |
| pm_deg | 70.73 deg | 71.13 deg | min 60 | meets |
| power_uw | 348.8 uW | 333 uW | max 250 | **MISSES** |
| psrr_cm_db | 51.03 dB | - | - | - |
| psrr_db | 216.5 dB | - | min 60 | meets |
| sr_v_per_us | 16.74 V/us | 10.09 V/us | min 1 | meets |
| vnoise_nv_rthz | 258.4 nV/sqrt(Hz) | 229.2 nV/sqrt(Hz) | max 100 | **MISSES** |
| vnoise_rms_uv_rms | 506.5 uVrms | - | - | - |
| vout_cm_v | 0.874 V | 0.8314 V | min 0.75  max 1.05 | meets |
| vout_diff_v | -4.041e-14 V | 0 V | min -0.1  max 0.1 | meets |
| vswing_v | 2.275 V | - | - | - |

## The space it searched

```
(see optimization_results.md)
```

