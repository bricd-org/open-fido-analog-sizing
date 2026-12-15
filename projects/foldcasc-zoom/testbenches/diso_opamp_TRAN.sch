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
C {vsource.sym} -400 200 0 0 {name=Vina value="pulse('VCM_V - SR_STEP_V/2' 'VCM_V + SR_STEP_V/2' 5n 10p 10p 50n 100n)"}
C {devices/lab_pin.sym} -400 170 0 1 {name=l3 sig_type=std_logic lab=INa}
C {devices/gnd.sym} -400 230 0 0 {name=lg4 lab=0}
C {vsource.sym} -400 400 0 0 {name=Vinb value="pulse('VCM_V - 0.005' 'VCM_V + 0.005' 5n 10p 10p 50n 100n)"}
C {devices/lab_pin.sym} -400 370 0 1 {name=l5 sig_type=std_logic lab=INb}
C {devices/gnd.sym} -400 430 0 0 {name=lg6 lab=0}
C {dut_opamp.sym} 0 0 0 0 {name=xa}
C {devices/lab_pin.sym} -160 -10 0 0 {name=l7 sig_type=std_logic lab=INa}
C {devices/lab_pin.sym} -160 10 0 0 {name=l8 sig_type=std_logic lab=OUTa}
C {devices/lab_pin.sym} 160 -10 0 1 {name=l9 sig_type=std_logic lab=OUTa}
C {devices/lab_pin.sym} -70 -50 0 0 {name=l10 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} -70 50 0 0 {name=lg11 lab=0}
C {capa.sym} 160 260 0 0 {name=CLa value='CL_F'}
C {devices/lab_pin.sym} 160 230 0 1 {name=l12 sig_type=std_logic lab=OUTa}
C {devices/gnd.sym} 160 290 0 0 {name=lg13 lab=0}
C {dut_opamp.sym} 700 0 0 0 {name=xb}
C {devices/lab_pin.sym} 540 -10 0 0 {name=l14 sig_type=std_logic lab=INb}
C {devices/lab_pin.sym} 540 10 0 0 {name=l15 sig_type=std_logic lab=OUTb}
C {devices/lab_pin.sym} 860 -10 0 1 {name=l16 sig_type=std_logic lab=OUTb}
C {devices/lab_pin.sym} 630 -50 0 0 {name=l17 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} 630 50 0 0 {name=lg18 lab=0}
C {capa.sym} 860 260 0 0 {name=CLb value='CL_F'}
C {devices/lab_pin.sym} 860 230 0 1 {name=l19 sig_type=std_logic lab=OUTb}
C {devices/gnd.sym} 860 290 0 0 {name=lg20 lab=0}
C {devices/code_shown.sym} 1600 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  tran 2p 105n
  * (a) slew rates [V/us]: 20 to 80 % of the output's own step, up then down
  meas tran va0 find v(OUTa) at=4.5n
  meas tran va1 find v(OUTa) at=54.5n
  let lo = va0 + 0.2 * (va1 - va0)
  let hi = va0 + 0.8 * (va1 - va0)
  meas tran tu1 when v(OUTa)=lo rise=1
  meas tran tu2 when v(OUTa)=hi rise=1
  meas tran td1 when v(OUTa)=hi fall=1
  meas tran td2 when v(OUTa)=lo fall=1
  let slew_up_vus = (hi - lo) / (tu2 - tu1) / 1e6
  let slew_dn_vus = (hi - lo) / (td2 - td1) / 1e6
  * (b) settling of a 10 mV step: the largest error over the last fifth of the high
  * and the low level, in % of the step (an unstable loop never settles)
  meas tran vb0 find v(OUTb) at=4.5n
  meas tran vb1 find v(OUTb) at=54.5n
  let eu = abs(v(OUTb) - vb1) / abs(vb1 - vb0) * 100
  let ed = abs(v(OUTb) - vb0) / abs(vb1 - vb0) * 100
  meas tran ru max eu from=45n to=55n
  meas tran rd max ed from=95n to=105n
  let ring_pct = (ru + rd + abs(ru - rd)) / 2
  * settling time [ns]: from the step until the error stays within 1 % of the step
  meas tran tsx when eu=1 cross=last from=5n to=54n
  let ts_ns = (tsx - 5e-9) * 1e9
  * rise time [ns]: 10 to 90 % of the step
  let l10 = vb0 + 0.1 * (vb1 - vb0)
  let l90 = vb0 + 0.9 * (vb1 - vb0)
  meas tran tr10 when v(OUTb)=l10 rise=1
  meas tran tr90 when v(OUTb)=l90 rise=1
  let tr_ns = (tr90 - tr10) * 1e9
  echo MEAS slew_up_vus $&slew_up_vus
  echo MEAS slew_dn_vus $&slew_dn_vus
  echo MEAS ring_pct $&ring_pct
  echo MEAS ts_ns $&ts_ns
  echo MEAS tr_ns $&tr_ns
  write
  quit 0
.endc"}
