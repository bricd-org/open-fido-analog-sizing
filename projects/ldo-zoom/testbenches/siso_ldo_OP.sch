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
C {dut_ldo.sym} 0 0 0 0 {name=x1}
C {devices/lab_pin.sym} -160 -20 0 0 {name=l5 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} -160 0 0 0 {name=l6 sig_type=std_logic lab=DIV}
C {devices/lab_pin.sym} -160 20 0 0 {name=l7 sig_type=std_logic lab=EA}
C {devices/lab_pin.sym} 160 -20 0 1 {name=l8 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} 160 0 0 1 {name=l9 sig_type=std_logic lab=DIV}
C {devices/lab_pin.sym} 160 20 0 1 {name=l10 sig_type=std_logic lab=EA}
C {devices/lab_pin.sym} -70 -60 0 0 {name=l11 sig_type=std_logic lab=VIN}
C {devices/gnd.sym} -70 60 0 0 {name=lg12 lab=0}
C {vsource.sym} 40 260 0 0 {name=VM value=0}
C {devices/lab_pin.sym} 40 230 0 1 {name=l13 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} 40 290 0 1 {name=l14 sig_type=std_logic lab=LD}
C {isource.sym} 40 420 0 0 {name=IL value='IL3_A'}
C {devices/lab_pin.sym} 40 390 0 1 {name=l15 sig_type=std_logic lab=LD}
C {devices/gnd.sym} 40 450 0 0 {name=lg16 lab=0}
C {capa.sym} 120 260 0 0 {name=CL value='CL_F'}
C {devices/lab_pin.sym} 120 230 0 1 {name=l17 sig_type=std_logic lab=OUT}
C {devices/gnd.sym} 120 290 0 0 {name=lg18 lab=0}
C {devices/code_shown.sym} 1200 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  op
  * output voltage [V]; quiescent current [uA]: input current minus load current
  let vout_v = v(OUT)
  let iq_ua = (abs(i(vsup)) - abs(i(vm))) * 1e6
  echo MEAS vout_v $&vout_v
  echo MEAS iq_ua $&iq_ua
  write
  quit 0
.endc"}
