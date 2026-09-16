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

## The space it searched

```
  gm_ID_1    continuous 15 .. 22 S/A  (input pairs MP1..MP4)   [narrowed from 14 .. 24]
  gm_ID_2    continuous 10 .. 18 S/A  (CMFB-controlled sources MP5/MP6, and MP13)   [narrowed from 8 .. 20]
  gm_ID_3    continuous 9 .. 17 S/A  (PMOS cascodes MP7/MP8)   [narrowed from 7 .. 20]
  gm_ID_4    continuous 9 .. 17 S/A  (NMOS cascodes MN3/MN4)   [narrowed from 7 .. 20]
  gm_ID_5    continuous 8 .. 16 S/A  (NMOS sinks MN7..MN10)   [narrowed from 6 .. 18]
  gm_ID_6    continuous 8 .. 16 S/A  (tail sources MP11/MP12)   [narrowed from 6 .. 18]
  L_1        discrete   16 values 0.15..3 um  (input pair length)
  L_2        discrete   16 values 0.15..3 um  (CMFB source length; MP13 takes the same)
  L_3        discrete   16 values 0.15..3 um  (PMOS cascode length)
  L_4        discrete   16 values 0.15..3 um  (NMOS cascode length)
  L_5        discrete   16 values 0.15..3 um  (NMOS sink length)
  L_6        discrete   16 values 0.15..3 um  (tail source length)
  L_7        discrete   16 values 0.15..3 um  (CMFB sense pair length)
  I_T        continuous 4e-06 .. 4.44444e-06 A  (input stage tail current)   [narrowed from 1e-06 .. 1.2e-05]
```

## Where the strategy intervened

```
iteration 5    explore
iteration 10   explore
iteration 20   explore
iteration 25   explore
iteration 30   explore
iteration 35   explore
iteration 40   explore
iteration 45   explore
iteration 50   exploit
iteration 55   exploit
iteration 60   explore
```

