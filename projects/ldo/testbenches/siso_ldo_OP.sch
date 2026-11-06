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
C {vsource.sym} -400 400 0 0 {name=Vgnd value=0}
C {devices/lab_pin.sym} -400 370 0 1 {name=l5 sig_type=std_logic lab=GQ}
C {devices/gnd.sym} -400 430 0 0 {name=lg6 lab=0}
C {dut_ldo.sym} 0 0 0 0 {name=x1}
C {devices/lab_pin.sym} -160 -10 0 0 {name=l7 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} -160 10 0 0 {name=l8 sig_type=std_logic lab=DIV}
C {devices/lab_pin.sym} 160 -10 0 1 {name=l9 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} -70 -50 0 0 {name=l10 sig_type=std_logic lab=VIN}
C {devices/lab_pin.sym} -70 50 0 0 {name=l11 sig_type=std_logic lab=GQ}
C {res.sym} -120 260 0 0 {name=RT value='RT_OHM'}
C {devices/lab_pin.sym} -120 230 0 1 {name=l12 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} -120 290 0 1 {name=l13 sig_type=std_logic lab=DIV}
C {res.sym} -40 260 0 0 {name=RB value='RB_OHM'}
C {devices/lab_pin.sym} -40 230 0 1 {name=l14 sig_type=std_logic lab=DIV}
C {devices/gnd.sym} -40 290 0 0 {name=lg15 lab=0}
C {isource.sym} 40 260 0 0 {name=IL value='ILOAD_MAX_A'}
C {devices/lab_pin.sym} 40 230 0 1 {name=l16 sig_type=std_logic lab=OUT}
C {devices/gnd.sym} 40 290 0 0 {name=lg17 lab=0}
C {capa.sym} 120 260 0 0 {name=CL value='CL_F'}
C {devices/lab_pin.sym} 120 230 0 1 {name=l18 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} 120 290 0 1 {name=l19 sig_type=std_logic lab=ESR}
C {res.sym} 120 420 0 0 {name=RESR value='ESR_OHM'}
C {devices/lab_pin.sym} 120 390 0 1 {name=l20 sig_type=std_logic lab=ESR}
C {devices/gnd.sym} 120 450 0 0 {name=lg21 lab=0}
C {devices/code_shown.sym} 900 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  op
  * output voltage [V] and ground current [uA] at full load
  let vout_v = v(OUT)
  let ignd_ua = abs(i(vgnd)) * 1e6
  echo MEAS vout_v $&vout_v
  echo MEAS ignd_ua $&ignd_ua
  write
  quit 0
.endc"}
