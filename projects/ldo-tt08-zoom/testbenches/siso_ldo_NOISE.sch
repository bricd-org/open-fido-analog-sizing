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
C {vsource.sym} -400 200 0 0 {name=Vref value="dc 'VREF_V' ac 1"}
C {devices/lab_pin.sym} -400 170 0 1 {name=l3 sig_type=std_logic lab=REF}
C {devices/gnd.sym} -400 230 0 0 {name=lg4 lab=0}
C {dut_ldo_tt08.sym} 0 0 0 0 {name=x1}
C {devices/lab_pin.sym} -160 -20 0 0 {name=l5 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} -160 0 0 0 {name=l6 sig_type=std_logic lab=FB}
C {devices/lab_pin.sym} -160 20 0 0 {name=l7 sig_type=std_logic lab=IB}
C {devices/lab_pin.sym} 160 -20 0 1 {name=l8 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} 160 0 0 1 {name=l9 sig_type=std_logic lab=FB}
C {devices/lab_pin.sym} -70 -60 0 0 {name=l10 sig_type=std_logic lab=VIN}
C {devices/gnd.sym} -70 60 0 0 {name=lg11 lab=0}
C {isource.sym} -120 260 0 0 {name=Ib value='IB_A'}
C {devices/gnd.sym} -120 230 0 0 {name=lg12 lab=0}
C {devices/lab_pin.sym} -120 290 0 1 {name=l13 sig_type=std_logic lab=IB}
C {isource.sym} 40 260 0 0 {name=IL value='ILOAD_A'}
C {devices/lab_pin.sym} 40 230 0 1 {name=l14 sig_type=std_logic lab=OUT}
C {devices/gnd.sym} 40 290 0 0 {name=lg15 lab=0}
C {capa.sym} 120 260 0 0 {name=CL value='CL_F'}
C {devices/lab_pin.sym} 120 230 0 1 {name=l16 sig_type=std_logic lab=OUT}
C {devices/gnd.sym} 120 290 0 0 {name=lg17 lab=0}
C {devices/code_shown.sym} 900 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  let npd = 20
  let fstart = 1
  let fspot = 10e3
  noise v(OUT) Vref dec 20 1 100meg
  * noise density referred to VREF at fspot [nV/sqrt(Hz)]
  setplot noise1
  let idx = npd * log10(fspot/fstart)
  let vnoise_nv_rthz = inoise_spectrum[$&idx] * 1e9
  echo MEAS vnoise_nv_rthz $&vnoise_nv_rthz
  write
  set appendwrite
  setplot noise2
  let vnoise_rms_uv_rms = inoise_total * 1e6
  echo MEAS vnoise_rms_uv_rms $&vnoise_rms_uv_rms
  write
  quit 0
.endc"}
