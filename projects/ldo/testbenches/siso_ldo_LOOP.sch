v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
C {vsource.sym} -400 0 0 0 {name=Vsup value='VIN_V'}
C {devices/lab_pin.sym} -400 -30 0 1 {name=l1 sig_type=std_logic lab=VIN}
C {devices/gnd.sym} -400 30 0 0 {name=lg2 lab=0}
C {vsource.sym} -400 200 0 0 {name=Vref value='VREF_V'}
C {devices/lab_pin.sym} -400 170 0 1 {name=l3 sig_type=std_logic lab=REF}
C {devices/gnd.sym} -400 230 0 0 {name=lg4 lab=0}
C {dut_ldo.sym} 0 0 0 0 {name=xh}
C {devices/lab_pin.sym} -160 -10 0 0 {name=l5 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} -160 10 0 0 {name=l6 sig_type=std_logic lab=FBh}
C {devices/lab_pin.sym} 160 -10 0 1 {name=l7 sig_type=std_logic lab=OUTh}
C {devices/lab_pin.sym} -70 -50 0 0 {name=l8 sig_type=std_logic lab=VIN}
C {devices/gnd.sym} -70 50 0 0 {name=lg9 lab=0}
C {res.sym} -120 260 0 0 {name=RTh value='RT_OHM'}
C {devices/lab_pin.sym} -120 230 0 1 {name=l10 sig_type=std_logic lab=OUTh}
C {devices/lab_pin.sym} -120 290 0 1 {name=l11 sig_type=std_logic lab=DIVh}
C {res.sym} -40 260 0 0 {name=RBh value='RB_OHM'}
C {devices/lab_pin.sym} -40 230 0 1 {name=l12 sig_type=std_logic lab=DIVh}
C {devices/gnd.sym} -40 290 0 0 {name=lg13 lab=0}
C {isource.sym} 40 260 0 0 {name=ILh value='ILOAD_MAX_A'}
C {devices/lab_pin.sym} 40 230 0 1 {name=l14 sig_type=std_logic lab=OUTh}
C {devices/gnd.sym} 40 290 0 0 {name=lg15 lab=0}
C {capa.sym} 120 260 0 0 {name=CLh value='CL_F'}
C {devices/lab_pin.sym} 120 230 0 1 {name=l16 sig_type=std_logic lab=OUTh}
C {devices/lab_pin.sym} 120 290 0 1 {name=l17 sig_type=std_logic lab=ESRh}
C {res.sym} 120 420 0 0 {name=RESRh value='ESR_OHM'}
C {devices/lab_pin.sym} 120 390 0 1 {name=l18 sig_type=std_logic lab=ESRh}
C {devices/gnd.sym} 120 450 0 0 {name=lg19 lab=0}
C {ind.sym} 200 260 0 0 {name=LFBh value=4G}
C {devices/lab_pin.sym} 200 230 0 1 {name=l20 sig_type=std_logic lab=DIVh}
C {devices/lab_pin.sym} 200 290 0 1 {name=l21 sig_type=std_logic lab=FBh}
C {capa.sym} 280 260 0 0 {name=CFBh value=4G}
C {devices/lab_pin.sym} 280 230 0 1 {name=l22 sig_type=std_logic lab=FBh}
C {devices/lab_pin.sym} 280 290 0 1 {name=l23 sig_type=std_logic lab=ACh}
C {vsource.sym} 280 420 0 0 {name=Vach value="dc 0 ac 1"}
C {devices/lab_pin.sym} 280 390 0 1 {name=l24 sig_type=std_logic lab=ACh}
C {devices/gnd.sym} 280 450 0 0 {name=lg25 lab=0}
C {dut_ldo.sym} 900 0 0 0 {name=xl}
C {devices/lab_pin.sym} 740 -10 0 0 {name=l26 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 740 10 0 0 {name=l27 sig_type=std_logic lab=FBl}
C {devices/lab_pin.sym} 1060 -10 0 1 {name=l28 sig_type=std_logic lab=OUTl}
C {devices/lab_pin.sym} 830 -50 0 0 {name=l29 sig_type=std_logic lab=VIN}
C {devices/gnd.sym} 830 50 0 0 {name=lg30 lab=0}
C {res.sym} 780 260 0 0 {name=RTl value='RT_OHM'}
C {devices/lab_pin.sym} 780 230 0 1 {name=l31 sig_type=std_logic lab=OUTl}
C {devices/lab_pin.sym} 780 290 0 1 {name=l32 sig_type=std_logic lab=DIVl}
C {res.sym} 860 260 0 0 {name=RBl value='RB_OHM'}
C {devices/lab_pin.sym} 860 230 0 1 {name=l33 sig_type=std_logic lab=DIVl}
C {devices/gnd.sym} 860 290 0 0 {name=lg34 lab=0}
C {isource.sym} 940 260 0 0 {name=ILl value='ILOAD_MIN_A'}
C {devices/lab_pin.sym} 940 230 0 1 {name=l35 sig_type=std_logic lab=OUTl}
C {devices/gnd.sym} 940 290 0 0 {name=lg36 lab=0}
C {capa.sym} 1020 260 0 0 {name=CLl value='CL_F'}
C {devices/lab_pin.sym} 1020 230 0 1 {name=l37 sig_type=std_logic lab=OUTl}
C {devices/lab_pin.sym} 1020 290 0 1 {name=l38 sig_type=std_logic lab=ESRl}
C {res.sym} 1020 420 0 0 {name=RESRl value='ESR_OHM'}
C {devices/lab_pin.sym} 1020 390 0 1 {name=l39 sig_type=std_logic lab=ESRl}
C {devices/gnd.sym} 1020 450 0 0 {name=lg40 lab=0}
C {ind.sym} 1100 260 0 0 {name=LFBl value=4G}
C {devices/lab_pin.sym} 1100 230 0 1 {name=l41 sig_type=std_logic lab=DIVl}
C {devices/lab_pin.sym} 1100 290 0 1 {name=l42 sig_type=std_logic lab=FBl}
C {capa.sym} 1180 260 0 0 {name=CFBl value=4G}
C {devices/lab_pin.sym} 1180 230 0 1 {name=l43 sig_type=std_logic lab=FBl}
C {devices/lab_pin.sym} 1180 290 0 1 {name=l44 sig_type=std_logic lab=ACl}
C {vsource.sym} 1180 420 0 0 {name=Vacl value="dc 0 ac 1"}
C {devices/lab_pin.sym} 1180 390 0 1 {name=l45 sig_type=std_logic lab=ACl}
C {devices/gnd.sym} 1180 450 0 0 {name=lg46 lab=0}
C {devices/code_shown.sym} 2000 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  ac dec 20 1m 100meg
  * loop gain T = -v(DIV)/v(FB): DC gain [dB], unity-gain frequency [kHz],
  * phase margin [deg] relative to the low-frequency phase
  let lgh = v(DIVh) / v(FBh)
  let lgh_db = db(lgh)
  let phh = 180/pi * cph(lgh)
  meas ac lg_heavy_db find lgh_db at=1m
  meas ac ugfh when lgh_db=0
  meas ac phh_dc find phh at=1m
  meas ac phh_u find phh when lgh_db=0
  let ugf_heavy_khz = ugfh / 1e3
  let pm_heavy_deg = 180 + (phh_u - phh_dc)
  echo MEAS lg_heavy_db $&lg_heavy_db
  echo MEAS ugf_heavy_khz $&ugf_heavy_khz
  echo MEAS pm_heavy_deg $&pm_heavy_deg
  let lgl = v(DIVl) / v(FBl)
  let lgl_db = db(lgl)
  let phl = 180/pi * cph(lgl)
  meas ac lg_light_db find lgl_db at=1m
  meas ac ugfl when lgl_db=0
  meas ac phl_dc find phl at=1m
  meas ac phl_u find phl when lgl_db=0
  let ugf_light_khz = ugfl / 1e3
  let pm_light_deg = 180 + (phl_u - phl_dc)
  echo MEAS lg_light_db $&lg_light_db
  echo MEAS ugf_light_khz $&ugf_light_khz
  echo MEAS pm_light_deg $&pm_light_deg
  write
  quit 0
.endc"}
