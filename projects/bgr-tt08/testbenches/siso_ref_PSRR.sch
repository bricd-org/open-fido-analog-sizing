v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
C {vsource.sym} -400 0 0 0 {name=Vsup value="dc 'VDD_V' ac 1"}
C {devices/lab_pin.sym} -400 -30 0 1 {name=l1 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} -400 30 0 0 {name=lg2 lab=0}
C {dut_bgr_tt08.sym} 0 0 0 0 {name=x1}
C {devices/lab_pin.sym} -160 0 0 0 {name=l3 sig_type=std_logic lab=IB}
C {devices/lab_pin.sym} 160 0 0 1 {name=l4 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} -70 -40 0 0 {name=l5 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} -70 40 0 0 {name=lg6 lab=0}
C {isource.sym} -120 260 0 0 {name=Ib value='IB_A'}
C {devices/lab_pin.sym} -120 230 0 1 {name=l7 sig_type=std_logic lab=IB}
C {devices/gnd.sym} -120 290 0 0 {name=lg8 lab=0}
C {capa.sym} 120 260 0 0 {name=CL value='CL_F'}
C {devices/lab_pin.sym} 120 230 0 1 {name=l9 sig_type=std_logic lab=OUT}
C {devices/gnd.sym} 120 290 0 0 {name=lg10 lab=0}
C {devices/code_shown.sym} 900 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  ac dec 20 1 100meg
  * supply rejection at 10 Hz [dB]
  let psr = -db(v(OUT))
  meas ac psrr_db find psr at=10
  echo MEAS psrr_db $&psrr_db
  write
  quit 0
.endc"}
