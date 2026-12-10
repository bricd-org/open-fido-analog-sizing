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
C {dut_ota_tt08.sym} 0 0 0 0 {name=x1}
C {devices/lab_pin.sym} -160 -20 0 0 {name=l5 sig_type=std_logic lab=CM}
C {devices/lab_pin.sym} -160 0 0 0 {name=l6 sig_type=std_logic lab=INN}
C {devices/lab_pin.sym} -160 20 0 0 {name=l7 sig_type=std_logic lab=IB}
C {devices/lab_pin.sym} 160 -20 0 1 {name=l8 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} -70 -60 0 0 {name=l9 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} -70 60 0 0 {name=lg10 lab=0}
C {isource.sym} -120 260 0 0 {name=Ib value='IB_A'}
C {devices/lab_pin.sym} -120 230 0 1 {name=l11 sig_type=std_logic lab=IB}
C {devices/gnd.sym} -120 290 0 0 {name=lg12 lab=0}
C {capa.sym} 120 260 0 0 {name=CL value='CL_F'}
C {devices/lab_pin.sym} 120 230 0 1 {name=l13 sig_type=std_logic lab=OUT}
C {devices/gnd.sym} 120 290 0 0 {name=lg14 lab=0}
C {ind.sym} 220 260 0 0 {name=LFB value=4G}
C {devices/lab_pin.sym} 220 230 0 1 {name=l15 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} 220 290 0 1 {name=l16 sig_type=std_logic lab=FB}
C {vsource.sym} 220 420 0 0 {name=Vsh value="'VOUT_V - VCM_V'"}
C {devices/lab_pin.sym} 220 390 0 1 {name=l17 sig_type=std_logic lab=FB}
C {devices/lab_pin.sym} 220 450 0 1 {name=l18 sig_type=std_logic lab=INN}
C {capa.sym} 300 260 0 0 {name=CIN value=4G}
C {devices/lab_pin.sym} 300 230 0 1 {name=l19 sig_type=std_logic lab=INN}
C {devices/lab_pin.sym} 300 290 0 1 {name=l20 sig_type=std_logic lab=AC}
C {vsource.sym} 300 420 0 0 {name=Vac value="dc 0 ac 1"}
C {devices/lab_pin.sym} 300 390 0 1 {name=l21 sig_type=std_logic lab=AC}
C {devices/gnd.sym} 300 450 0 0 {name=lg22 lab=0}
C {devices/code_shown.sym} 1100 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  let npd = 20
  let fstart = 1
  let fspot = 10
  noise v(OUT) Vac dec 20 1 100meg
  * input-referred noise density at fspot [nV/sqrt(Hz)]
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
