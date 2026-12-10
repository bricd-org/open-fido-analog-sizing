v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
C {vsource.sym} -400 0 0 0 {name=Vsup value='VDD_V'}
C {devices/lab_pin.sym} -400 -30 0 1 {name=l1 sig_type=std_logic lab=VIN}
C {devices/gnd.sym} -400 30 0 0 {name=lg2 lab=0}
C {vsource.sym} -400 200 0 0 {name=Vref value='VREF_V'}
C {devices/lab_pin.sym} -400 170 0 1 {name=l3 sig_type=std_logic lab=REF}
C {devices/gnd.sym} -400 230 0 0 {name=lg4 lab=0}
C {dut_ldo_tt08.sym} 0 0 0 0 {name=xn}
C {devices/lab_pin.sym} -160 -20 0 0 {name=l5 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} -160 0 0 0 {name=l6 sig_type=std_logic lab=FBIn}
C {devices/lab_pin.sym} -160 20 0 0 {name=l7 sig_type=std_logic lab=IBn}
C {devices/lab_pin.sym} 160 -20 0 1 {name=l8 sig_type=std_logic lab=OUTn}
C {devices/lab_pin.sym} 160 0 0 1 {name=l9 sig_type=std_logic lab=FBn}
C {devices/lab_pin.sym} -70 -60 0 0 {name=l10 sig_type=std_logic lab=VIN}
C {devices/gnd.sym} -70 60 0 0 {name=lg11 lab=0}
C {isource.sym} -120 260 0 0 {name=Ibn value='IB_A'}
C {devices/gnd.sym} -120 230 0 0 {name=lg12 lab=0}
C {devices/lab_pin.sym} -120 290 0 1 {name=l13 sig_type=std_logic lab=IBn}
C {isource.sym} 40 260 0 0 {name=ILn value='ILOAD_A'}
C {devices/lab_pin.sym} 40 230 0 1 {name=l14 sig_type=std_logic lab=OUTn}
C {devices/gnd.sym} 40 290 0 0 {name=lg15 lab=0}
C {capa.sym} 120 260 0 0 {name=CLn value='CL_LOOP_F'}
C {devices/lab_pin.sym} 120 230 0 1 {name=l16 sig_type=std_logic lab=OUTn}
C {devices/gnd.sym} 120 290 0 0 {name=lg17 lab=0}
C {ind.sym} 220 260 0 0 {name=LFBn value=4G}
C {devices/lab_pin.sym} 220 230 0 1 {name=l18 sig_type=std_logic lab=FBn}
C {devices/lab_pin.sym} 220 290 0 1 {name=l19 sig_type=std_logic lab=FBIn}
C {capa.sym} 300 260 0 0 {name=CFBn value=4G}
C {devices/lab_pin.sym} 300 230 0 1 {name=l20 sig_type=std_logic lab=FBIn}
C {devices/lab_pin.sym} 300 290 0 1 {name=l21 sig_type=std_logic lab=ACn}
C {vsource.sym} 300 420 0 0 {name=Vacn value="dc 0 ac 1"}
C {devices/lab_pin.sym} 300 390 0 1 {name=l22 sig_type=std_logic lab=ACn}
C {devices/gnd.sym} 300 450 0 0 {name=lg23 lab=0}
C {dut_ldo_tt08.sym} 900 0 0 0 {name=xh}
C {devices/lab_pin.sym} 740 -20 0 0 {name=l24 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 740 0 0 0 {name=l25 sig_type=std_logic lab=FBIh}
C {devices/lab_pin.sym} 740 20 0 0 {name=l26 sig_type=std_logic lab=IBh}
C {devices/lab_pin.sym} 1060 -20 0 1 {name=l27 sig_type=std_logic lab=OUTh}
C {devices/lab_pin.sym} 1060 0 0 1 {name=l28 sig_type=std_logic lab=FBh}
C {devices/lab_pin.sym} 830 -60 0 0 {name=l29 sig_type=std_logic lab=VIN}
C {devices/gnd.sym} 830 60 0 0 {name=lg30 lab=0}
C {isource.sym} 780 260 0 0 {name=Ibh value='IB_A'}
C {devices/gnd.sym} 780 230 0 0 {name=lg31 lab=0}
C {devices/lab_pin.sym} 780 290 0 1 {name=l32 sig_type=std_logic lab=IBh}
C {isource.sym} 940 260 0 0 {name=ILh value='ILOAD_MAX_A'}
C {devices/lab_pin.sym} 940 230 0 1 {name=l33 sig_type=std_logic lab=OUTh}
C {devices/gnd.sym} 940 290 0 0 {name=lg34 lab=0}
C {capa.sym} 1020 260 0 0 {name=CLh value='CL_LOOP_F'}
C {devices/lab_pin.sym} 1020 230 0 1 {name=l35 sig_type=std_logic lab=OUTh}
C {devices/gnd.sym} 1020 290 0 0 {name=lg36 lab=0}
C {ind.sym} 1120 260 0 0 {name=LFBh value=4G}
C {devices/lab_pin.sym} 1120 230 0 1 {name=l37 sig_type=std_logic lab=FBh}
C {devices/lab_pin.sym} 1120 290 0 1 {name=l38 sig_type=std_logic lab=FBIh}
C {capa.sym} 1200 260 0 0 {name=CFBh value=4G}
C {devices/lab_pin.sym} 1200 230 0 1 {name=l39 sig_type=std_logic lab=FBIh}
C {devices/lab_pin.sym} 1200 290 0 1 {name=l40 sig_type=std_logic lab=ACh}
C {vsource.sym} 1200 420 0 0 {name=Vach value="dc 0 ac 1"}
C {devices/lab_pin.sym} 1200 390 0 1 {name=l41 sig_type=std_logic lab=ACh}
C {devices/gnd.sym} 1200 450 0 0 {name=lg42 lab=0}
C {devices/code_shown.sym} 2000 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  ac dec 20 1m 1g
  * loop gain T = -v(FBOUT)/v(FBIN): DC gain [dB], unity-gain frequency [kHz],
  * phase margin [deg] relative to the low-frequency phase
  let lgn = v(FBn) / v(FBIn)
  let lgn_db = db(lgn)
  let phn = 180/pi * cph(lgn)
  meas ac lg_db find lgn_db at=1m
  meas ac ugfn when lgn_db=0
  meas ac phn_dc find phn at=1m
  meas ac phn_u find phn when lgn_db=0
  let ugf_khz = ugfn / 1e3
  let pm_deg = 180 + (phn_u - phn_dc)
  echo MEAS lg_db $&lg_db
  echo MEAS ugf_khz $&ugf_khz
  echo MEAS pm_deg $&pm_deg
  let lgh = v(FBh) / v(FBIh)
  let lgh_db = db(lgh)
  let phh = 180/pi * cph(lgh)
  meas ac lg_max_db find lgh_db at=1m
  meas ac ugfh when lgh_db=0
  meas ac phh_dc find phh at=1m
  meas ac phh_u find phh when lgh_db=0
  let ugf_max_khz = ugfh / 1e3
  let pm_max_deg = 180 + (phh_u - phh_dc)
  echo MEAS lg_max_db $&lg_max_db
  echo MEAS ugf_max_khz $&ugf_max_khz
  echo MEAS pm_max_deg $&pm_max_deg
  write
  quit 0
.endc"}
