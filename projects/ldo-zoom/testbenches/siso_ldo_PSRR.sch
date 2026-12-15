v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
C {vsource.sym} -400 0 0 0 {name=Vsup value="dc 'VIN_V' ac 1"}
C {devices/lab_pin.sym} -400 -30 0 1 {name=l1 sig_type=std_logic lab=VIN}
C {devices/gnd.sym} -400 30 0 0 {name=lg2 lab=0}
C {vsource.sym} -400 200 0 0 {name=Vref value='VREF_V'}
C {devices/lab_pin.sym} -400 170 0 1 {name=l3 sig_type=std_logic lab=REF}
C {devices/gnd.sym} -400 230 0 0 {name=lg4 lab=0}
C {dut_ldo.sym} 0 0 0 0 {name=x1}
C {devices/lab_pin.sym} -160 -20 0 0 {name=l5 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} -160 0 0 0 {name=l6 sig_type=std_logic lab=DIV1}
C {devices/lab_pin.sym} -160 20 0 0 {name=l7 sig_type=std_logic lab=EA1}
C {devices/lab_pin.sym} 160 -20 0 1 {name=l8 sig_type=std_logic lab=OUT1}
C {devices/lab_pin.sym} 160 0 0 1 {name=l9 sig_type=std_logic lab=DIV1}
C {devices/lab_pin.sym} 160 20 0 1 {name=l10 sig_type=std_logic lab=EA1}
C {devices/lab_pin.sym} -70 -60 0 0 {name=l11 sig_type=std_logic lab=VIN}
C {devices/gnd.sym} -70 60 0 0 {name=lg12 lab=0}
C {isource.sym} 40 260 0 0 {name=IL1 value='IL1_A'}
C {devices/lab_pin.sym} 40 230 0 1 {name=l13 sig_type=std_logic lab=OUT1}
C {devices/gnd.sym} 40 290 0 0 {name=lg14 lab=0}
C {capa.sym} 120 260 0 0 {name=CL1 value='CL_F'}
C {devices/lab_pin.sym} 120 230 0 1 {name=l15 sig_type=std_logic lab=OUT1}
C {devices/gnd.sym} 120 290 0 0 {name=lg16 lab=0}
C {dut_ldo.sym} 700 0 0 0 {name=x2}
C {devices/lab_pin.sym} 540 -20 0 0 {name=l17 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 540 0 0 0 {name=l18 sig_type=std_logic lab=DIV2}
C {devices/lab_pin.sym} 540 20 0 0 {name=l19 sig_type=std_logic lab=EA2}
C {devices/lab_pin.sym} 860 -20 0 1 {name=l20 sig_type=std_logic lab=OUT2}
C {devices/lab_pin.sym} 860 0 0 1 {name=l21 sig_type=std_logic lab=DIV2}
C {devices/lab_pin.sym} 860 20 0 1 {name=l22 sig_type=std_logic lab=EA2}
C {devices/lab_pin.sym} 630 -60 0 0 {name=l23 sig_type=std_logic lab=VIN}
C {devices/gnd.sym} 630 60 0 0 {name=lg24 lab=0}
C {isource.sym} 740 260 0 0 {name=IL2 value='IL2_A'}
C {devices/lab_pin.sym} 740 230 0 1 {name=l25 sig_type=std_logic lab=OUT2}
C {devices/gnd.sym} 740 290 0 0 {name=lg26 lab=0}
C {capa.sym} 820 260 0 0 {name=CL2 value='CL_F'}
C {devices/lab_pin.sym} 820 230 0 1 {name=l27 sig_type=std_logic lab=OUT2}
C {devices/gnd.sym} 820 290 0 0 {name=lg28 lab=0}
C {dut_ldo.sym} 1400 0 0 0 {name=x3}
C {devices/lab_pin.sym} 1240 -20 0 0 {name=l29 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 1240 0 0 0 {name=l30 sig_type=std_logic lab=DIV3}
C {devices/lab_pin.sym} 1240 20 0 0 {name=l31 sig_type=std_logic lab=EA3}
C {devices/lab_pin.sym} 1560 -20 0 1 {name=l32 sig_type=std_logic lab=OUT3}
C {devices/lab_pin.sym} 1560 0 0 1 {name=l33 sig_type=std_logic lab=DIV3}
C {devices/lab_pin.sym} 1560 20 0 1 {name=l34 sig_type=std_logic lab=EA3}
C {devices/lab_pin.sym} 1330 -60 0 0 {name=l35 sig_type=std_logic lab=VIN}
C {devices/gnd.sym} 1330 60 0 0 {name=lg36 lab=0}
C {isource.sym} 1440 260 0 0 {name=IL3 value='IL3_A'}
C {devices/lab_pin.sym} 1440 230 0 1 {name=l37 sig_type=std_logic lab=OUT3}
C {devices/gnd.sym} 1440 290 0 0 {name=lg38 lab=0}
C {capa.sym} 1520 260 0 0 {name=CL3 value='CL_F'}
C {devices/lab_pin.sym} 1520 230 0 1 {name=l39 sig_type=std_logic lab=OUT3}
C {devices/gnd.sym} 1520 290 0 0 {name=lg40 lab=0}
C {devices/code_shown.sym} 2200 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  ac dec 20 1 100meg
  * power-supply rejection at 1 kHz [dB], at each load
  let psr1 = -db(v(OUT1))
  meas ac psrr_l1_db find psr1 at=1e3
  echo MEAS psrr_l1_db $&psrr_l1_db
  let psr2 = -db(v(OUT2))
  meas ac psrr_l2_db find psr2 at=1e3
  echo MEAS psrr_l2_db $&psrr_l2_db
  let psr3 = -db(v(OUT3))
  meas ac psrr_l3_db find psr3 at=1e3
  echo MEAS psrr_l3_db $&psrr_l3_db
  write
  quit 0
.endc"}
