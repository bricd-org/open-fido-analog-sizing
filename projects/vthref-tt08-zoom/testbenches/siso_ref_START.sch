v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
C {vsource.sym} -400 0 0 0 {name=Vsup value="pwl(0 0 10u 'VDD_V')"}
C {devices/lab_pin.sym} -400 -30 0 1 {name=l1 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} -400 30 0 0 {name=lg2 lab=0}
C {dut_vthref_tt08.sym} 0 0 0 0 {name=x1}
C {devices/lab_pin.sym} 160 -40 0 1 {name=l3 sig_type=std_logic lab=ISINK}
C {devices/lab_pin.sym} 160 -20 0 1 {name=l4 sig_type=std_logic lab=ISOURCE}
C {devices/lab_pin.sym} 160 0 0 1 {name=l5 sig_type=std_logic lab=VSINKT}
C {devices/lab_pin.sym} 160 20 0 1 {name=l6 sig_type=std_logic lab=VSINKB}
C {devices/lab_pin.sym} 160 40 0 1 {name=l7 sig_type=std_logic lab=VSOURCE}
C {devices/lab_pin.sym} -70 -80 0 0 {name=l8 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} -70 80 0 0 {name=lg9 lab=0}
C {vsource.sym} -120 260 0 0 {name=Vk value="pwl(0 0 10u 'VOUT_V')"}
C {devices/lab_pin.sym} -120 230 0 1 {name=l10 sig_type=std_logic lab=ISINK}
C {devices/gnd.sym} -120 290 0 0 {name=lg11 lab=0}
C {vsource.sym} 120 260 0 0 {name=Vr value="pwl(0 0 10u 'VOUT_V')"}
C {devices/lab_pin.sym} 120 230 0 1 {name=l12 sig_type=std_logic lab=ISOURCE}
C {devices/gnd.sym} 120 290 0 0 {name=lg13 lab=0}
C {devices/code_shown.sym} 900 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".option abstol=1e-9 vntol=1e-4
.control
  save all
  tran 20n 100u
  let ik = abs(i(vk))
  meas tran ik_end find ik at=100u
  let lo = 0.99 * ik_end
  meas tran t_up when ik=lo cross=1
  let startup_us = t_up * 1e6
  echo MEAS startup_us $&startup_us
  write
  quit 0
.endc"}
