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
C {vsource.sym} -400 400 0 0 {name=Vmid value='VDD_V/2'}
C {devices/lab_pin.sym} -400 370 0 1 {name=l5 sig_type=std_logic lab=MID}
C {devices/gnd.sym} -400 430 0 0 {name=lg6 lab=0}
C {vsource.sym} -400 600 0 0 {name=Vin value="pulse(0.1 1.2 0.2u 10n 10n 1u 2u)"}
C {devices/lab_pin.sym} -400 570 0 1 {name=l7 sig_type=std_logic lab=CMT}
C {devices/gnd.sym} -400 630 0 0 {name=lg8 lab=0}
C {dut_opamp3.sym} 0 0 0 0 {name=x1}
C {devices/lab_pin.sym} -160 -10 0 0 {name=l9 sig_type=std_logic lab=CMT}
C {devices/lab_pin.sym} -160 10 0 0 {name=l10 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} 160 -10 0 1 {name=l11 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} -70 -50 0 0 {name=l12 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} -70 50 0 0 {name=lg13 lab=0}
C {res.sym} 120 260 0 0 {name=RL value='RL_OHM'}
C {devices/lab_pin.sym} 120 230 0 1 {name=l14 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} 120 290 0 1 {name=l15 sig_type=std_logic lab=MID}
C {capa.sym} 200 260 0 0 {name=CL value='CL_F'}
C {devices/lab_pin.sym} 200 230 0 1 {name=l16 sig_type=std_logic lab=OUT}
C {devices/gnd.sym} 200 290 0 0 {name=lg17 lab=0}
C {devices/code_shown.sym} 1100 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  tran 2n 2.2u
  * slew rates [V/us]: the steepest edge of the output, up and down
  let dv = deriv(v(OUT))
  meas tran sr_up max dv from=0.2u to=1.2u
  meas tran sr_dn min dv from=1.2u to=2.2u
  let slew_up_vus = sr_up / 1e6
  let slew_dn_vus = -sr_dn / 1e6
  echo MEAS slew_up_vus $&slew_up_vus
  echo MEAS slew_dn_vus $&slew_dn_vus
  write
  quit 0
.endc"}
