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

## The space it searched

```
  h_T        continuous 0.12 .. 0.4 V  (the headroom left to the tail source MP11, and with it the input pair's operating point. The pair's gate is at VCM and its source is the tail node, so Vsg = VDD - VCM - h_T and VSB = h_T: one number fixes both, and the pair's gm/ID follows from it and L_1 rather than being chosen. The ceiling is the 0.4 V the tables sweep VSB over; the reference design runs 0.18.)
  gm_ID_2    continuous 6 .. 18 S/A  (CMFB-controlled sources MP5/MP6, and MP13, which shares their gate and source. A pfet, so the ceiling stops short of the weak inversion the PDK's pfet cards model badly.)
  gm_ID_3    continuous 6 .. 18 S/A  (PMOS cascodes MP7/MP8)
  gm_ID_4    continuous 6 .. 24 S/A  (NMOS cascodes MN3/MN4. The ceiling is high because the 5 um width floor has to be reachable at a small branch current, and that means a low current density.)
  gm_ID_5    continuous 8 .. 24 S/A  (NMOS sinks MN7..MN10. Their current is the whole supply current, and their saturation voltage places both internal low nodes.)
  gm_ID_6    continuous 6 .. 18 S/A  (tail sources MP11/MP12)
  L_1        discrete   16 values 0.15..3 um  (input pair length)
  L_2        discrete   16 values 0.15..3 um  (CMFB source length; MP13 takes the same, so the mirror is made of devices with one channel length)
  L_3        discrete   16 values 0.15..3 um  (PMOS cascode length)
  L_4        discrete   16 values 0.15..3 um  (NMOS cascode length)
  L_5        discrete   16 values 0.15..3 um  (NMOS sink length)
  L_6        discrete   16 values 0.15..3 um  (tail source length)
  L_7        discrete   16 values 0.15..3 um  (CMFB sense pair length)
  I_T        continuous 5e-06 .. 3e-05 A  (tail current of one input pair)   [narrowed from 5e-07 .. 3e-05]
  k_I        continuous 0.15 .. 0.6 1  (I_X / I_T -- the output branch current as a fraction of the tail current. Small k is how this topology buys output resistance; the reference design runs 0.24. Past k = 1 the slew rate stops improving, because the fed-side cascode keeps conducting and returns the excess to the folding node.)   [narrowed from 0.15 .. 2.5]
  m_B        continuous 0.02 .. 0.2 V  (how far the folding node sits above the sink's own saturation voltage. V_B = Vdsat_5 + m_B, so the sink always has headroom; more of it costs the cascode MN3 its own. The reference design runs 0.17.)
  m_C        continuous 0.02 .. 0.2 V  (the same margin for the CMFB tail node. It fixes the sense pair's Vgs at V_CM - V_CMTL, hence its inversion level and its width.)
```

## Where the strategy intervened

```
iteration 5    explore
iteration 10   exploit
iteration 15   explore
iteration 20   explore
iteration 25   explore
iteration 30   exploit
iteration 35   exploit
iteration 40   explore
iteration 45   exploit
iteration 50   explore
iteration 55   exploit
iteration 60   explore
```

