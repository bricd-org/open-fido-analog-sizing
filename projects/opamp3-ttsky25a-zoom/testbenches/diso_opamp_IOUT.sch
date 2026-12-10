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
C {vsource.sym} -400 400 0 0 {name=Vmid value='VDD_V/2'}
C {devices/lab_pin.sym} -400 370 0 1 {name=l3 sig_type=std_logic lab=MID}
C {devices/gnd.sym} -400 430 0 0 {name=lg4 lab=0}
C {vsource.sym} -200 200 0 0 {name=Vina value="'VDD_V/2 + VIO_V'"}
C {devices/lab_pin.sym} -200 170 0 1 {name=l5 sig_type=std_logic lab=INa}
C {devices/gnd.sym} -200 230 0 0 {name=lg6 lab=0}
C {dut_opamp3.sym} 0 0 0 0 {name=xa}
C {devices/lab_pin.sym} -160 -10 0 0 {name=l7 sig_type=std_logic lab=INa}
C {devices/lab_pin.sym} -160 10 0 0 {name=l8 sig_type=std_logic lab=OUTa}
C {devices/lab_pin.sym} 160 -10 0 1 {name=l9 sig_type=std_logic lab=OUTa}
C {devices/lab_pin.sym} -70 -50 0 0 {name=l10 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} -70 50 0 0 {name=lg11 lab=0}
C {res.sym} 120 260 0 0 {name=RLDa value='RLD_OHM'}
C {devices/lab_pin.sym} 120 230 0 1 {name=l12 sig_type=std_logic lab=OUTa}
C {devices/lab_pin.sym} 120 290 0 1 {name=l13 sig_type=std_logic lab=MID}
C {vsource.sym} 700 200 0 0 {name=Vinb value="'VDD_V/2 - VIO_V'"}
C {devices/lab_pin.sym} 700 170 0 1 {name=l14 sig_type=std_logic lab=INb}
C {devices/gnd.sym} 700 230 0 0 {name=lg15 lab=0}
C {dut_opamp3.sym} 900 0 0 0 {name=xb}
C {devices/lab_pin.sym} 740 -10 0 0 {name=l16 sig_type=std_logic lab=INb}
C {devices/lab_pin.sym} 740 10 0 0 {name=l17 sig_type=std_logic lab=OUTb}
C {devices/lab_pin.sym} 1060 -10 0 1 {name=l18 sig_type=std_logic lab=OUTb}
C {devices/lab_pin.sym} 830 -50 0 0 {name=l19 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} 830 50 0 0 {name=lg20 lab=0}
C {res.sym} 1020 260 0 0 {name=RLDb value='RLD_OHM'}
C {devices/lab_pin.sym} 1020 230 0 1 {name=l21 sig_type=std_logic lab=OUTb}
C {devices/lab_pin.sym} 1020 290 0 1 {name=l22 sig_type=std_logic lab=MID}
C {devices/code_shown.sym} 1100 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  op
  * follower error [mV] sourcing (a) and sinking (b) VIO_V/RLD_OHM, 1 mA
  let verr_src_mv = abs(v(OUTa) - v(INa)) * 1e3
  let verr_snk_mv = abs(v(OUTb) - v(INb)) * 1e3
  echo MEAS verr_src_mv $&verr_src_mv
  echo MEAS verr_snk_mv $&verr_snk_mv
  write
  quit 0
.endc"}
