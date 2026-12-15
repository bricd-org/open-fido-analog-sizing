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
C {isource.sym} 40 260 0 0 {name=IL value="pulse('IL1_A' 'IL3_A' 20u 1u 1u 200u 420u)"}
C {devices/lab_pin.sym} 40 230 0 1 {name=l13 sig_type=std_logic lab=OUT}
C {devices/gnd.sym} 40 290 0 0 {name=lg14 lab=0}
C {capa.sym} 120 260 0 0 {name=CL value='CL_F'}
C {devices/lab_pin.sym} 120 230 0 1 {name=l15 sig_type=std_logic lab=OUT}
C {devices/gnd.sym} 120 290 0 0 {name=lg16 lab=0}
C {devices/code_shown.sym} 1200 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  tran 20n 440u
  meas tran v1 find v(OUT) at=19u
  meas tran vmin min v(OUT) from=20u to=220u
  meas tran v2 find v(OUT) at=220u
  meas tran vmax max v(OUT) from=222u to=440u
  meas tran v3 find v(OUT) at=440u
  let dvout_mv = 1e3 * ((v2 - vmin) + (vmax - v3) + abs((v2 - vmin) - (vmax - v3))) / 2
  meas tran a1 max v(OUT) from=180u to=220u
  meas tran b1 min v(OUT) from=180u to=220u
  meas tran a2 max v(OUT) from=400u to=440u
  meas tran b2 min v(OUT) from=400u to=440u
  let ring_mv = 1e3 * ((a1 - b1) + (a2 - b2) + abs((a1 - b1) - (a2 - b2))) / 2
  echo MEAS dvout_mv $&dvout_mv
  echo MEAS ring_mv $&ring_mv
  write
  quit 0
.endc"}
