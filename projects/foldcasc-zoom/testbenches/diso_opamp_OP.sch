v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
C {vsource.sym} -400 0 0 0 {name=Vsup value='VDD_V'}
C {devices/lab_pin.sym} -400 -30 0 1 {name=l1 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} -400 30 0 0 {name=lg2 lab=0}
C {vsource.sym} -400 200 0 0 {name=Vcm value='VCM_V'}
C {devices/lab_pin.sym} -400 170 0 1 {name=l3 sig_type=std_logic lab=CM}
C {devices/gnd.sym} -400 230 0 0 {name=lg4 lab=0}
C {dut_opamp.sym} 0 0 0 0 {name=x1}
C {devices/lab_pin.sym} -160 -10 0 0 {name=l5 sig_type=std_logic lab=CM}
C {devices/lab_pin.sym} -160 10 0 0 {name=l6 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} 160 -10 0 1 {name=l7 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} -70 -50 0 0 {name=l8 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} -70 50 0 0 {name=lg9 lab=0}
C {capa.sym} 160 260 0 0 {name=CL value='CL_F'}
C {devices/lab_pin.sym} 160 230 0 1 {name=l10 sig_type=std_logic lab=OUT}
C {devices/gnd.sym} 160 290 0 0 {name=lg11 lab=0}
C {devices/code_shown.sym} 1400 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  op
  * supply current [uA] and power [uW] of the whole amplifier, its bias branch included
  let isup_ua = abs(i(vsup)) * 1e6
  let power_uw = abs(i(vsup)) * v(VDD) * 1e6
  * systematic offset of the unity-gain buffer [mV]: output minus input
  let vos_mv = (v(OUT) - v(CM)) * 1e3
  echo MEAS isup_ua $&isup_ua
  echo MEAS power_uw $&power_uw
  echo MEAS vos_mv $&vos_mv
  write
  quit 0
.endc"}
