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
C {vsource.sym} -400 200 0 0 {name=Vin value="dc 'VCM_V' ac 1"}
C {devices/lab_pin.sym} -400 170 0 1 {name=l3 sig_type=std_logic lab=CM}
C {devices/gnd.sym} -400 230 0 0 {name=lg4 lab=0}
C {vsource.sym} -400 400 0 0 {name=Vmid value='VDD_V/2'}
C {devices/lab_pin.sym} -400 370 0 1 {name=l5 sig_type=std_logic lab=MID}
C {devices/gnd.sym} -400 430 0 0 {name=lg6 lab=0}
C {dut_opamp3.sym} 0 0 0 0 {name=x1}
C {devices/lab_pin.sym} -160 -10 0 0 {name=l7 sig_type=std_logic lab=CM}
C {devices/lab_pin.sym} -160 10 0 0 {name=l8 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} 160 -10 0 1 {name=l9 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} -70 -50 0 0 {name=l10 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} -70 50 0 0 {name=lg11 lab=0}
C {res.sym} 120 260 0 0 {name=RL value='RL_OHM'}
C {devices/lab_pin.sym} 120 230 0 1 {name=l12 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} 120 290 0 1 {name=l13 sig_type=std_logic lab=MID}
C {devices/code_shown.sym} 1100 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  let npd = 20
  let fstart = 0.1
  noise v(OUT) Vin dec 20 0.1 100meg
  * input-referred noise density [nV/sqrt(Hz)] at 1 MHz and at 1 Hz
  setplot noise1
  let fspot = 1e6
  let idx = npd * log10(fspot/fstart)
  let vnoise_nv_rthz = inoise_spectrum[$&idx] * 1e9
  let fspot1 = 1
  let idx1 = npd * log10(fspot1/fstart)
  let vnoise_1hz_nv_rthz = inoise_spectrum[$&idx1] * 1e9
  echo MEAS vnoise_nv_rthz $&vnoise_nv_rthz
  echo MEAS vnoise_1hz_nv_rthz $&vnoise_1hz_nv_rthz
  write
  quit 0
.endc"}
