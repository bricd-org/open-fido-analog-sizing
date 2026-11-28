v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
C {vsource.sym} -400 0 0 0 {name=Vlo value='VDD_LO_V'}
C {devices/lab_pin.sym} -400 -30 0 1 {name=l1 sig_type=std_logic lab=VLO}
C {devices/gnd.sym} -400 30 0 0 {name=lg2 lab=0}
C {vsource.sym} -400 200 0 0 {name=Vhi value='VDD_HI_V'}
C {devices/lab_pin.sym} -400 170 0 1 {name=l3 sig_type=std_logic lab=VHI}
C {devices/gnd.sym} -400 230 0 0 {name=lg4 lab=0}
C {dut_vthref_tt08.sym} 0 0 0 0 {name=xl}
C {devices/lab_pin.sym} 160 -40 0 1 {name=l5 sig_type=std_logic lab=ISINKl}
C {devices/lab_pin.sym} 160 -20 0 1 {name=l6 sig_type=std_logic lab=ISOURCEl}
C {devices/lab_pin.sym} 160 0 0 1 {name=l7 sig_type=std_logic lab=VSINKTl}
C {devices/lab_pin.sym} 160 20 0 1 {name=l8 sig_type=std_logic lab=VSINKBl}
C {devices/lab_pin.sym} 160 40 0 1 {name=l9 sig_type=std_logic lab=VSOURCEl}
C {devices/lab_pin.sym} -70 -80 0 0 {name=l10 sig_type=std_logic lab=VLO}
C {devices/gnd.sym} -70 80 0 0 {name=lg11 lab=0}
C {vsource.sym} -120 260 0 0 {name=Vkl value='VOUT_V'}
C {devices/lab_pin.sym} -120 230 0 1 {name=l12 sig_type=std_logic lab=ISINKl}
C {devices/gnd.sym} -120 290 0 0 {name=lg13 lab=0}
C {vsource.sym} 120 260 0 0 {name=Vrl value='VOUT_V'}
C {devices/lab_pin.sym} 120 230 0 1 {name=l14 sig_type=std_logic lab=ISOURCEl}
C {devices/gnd.sym} 120 290 0 0 {name=lg15 lab=0}
C {dut_vthref_tt08.sym} 600 0 0 0 {name=xh}
C {devices/lab_pin.sym} 760 -40 0 1 {name=l16 sig_type=std_logic lab=ISINKh}
C {devices/lab_pin.sym} 760 -20 0 1 {name=l17 sig_type=std_logic lab=ISOURCEh}
C {devices/lab_pin.sym} 760 0 0 1 {name=l18 sig_type=std_logic lab=VSINKTh}
C {devices/lab_pin.sym} 760 20 0 1 {name=l19 sig_type=std_logic lab=VSINKBh}
C {devices/lab_pin.sym} 760 40 0 1 {name=l20 sig_type=std_logic lab=VSOURCEh}
C {devices/lab_pin.sym} 530 -80 0 0 {name=l21 sig_type=std_logic lab=VHI}
C {devices/gnd.sym} 530 80 0 0 {name=lg22 lab=0}
C {vsource.sym} 480 260 0 0 {name=Vkh value='VOUT_V'}
C {devices/lab_pin.sym} 480 230 0 1 {name=l23 sig_type=std_logic lab=ISINKh}
C {devices/gnd.sym} 480 290 0 0 {name=lg24 lab=0}
C {vsource.sym} 720 260 0 0 {name=Vrh value='VOUT_V'}
C {devices/lab_pin.sym} 720 230 0 1 {name=l25 sig_type=std_logic lab=ISOURCEh}
C {devices/gnd.sym} 720 290 0 0 {name=lg26 lab=0}
C {devices/code_shown.sym} 900 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  op
  * the sink current's sensitivity to the supply [%/V]
  let ikl = abs(i(vkl))
  let ikh = abs(i(vkh))
  let isink_line_pct_per_v = (ikh - ikl) / (0.5 * (ikh + ikl)) * 100 / (v(VHI) - v(VLO))
  echo MEAS isink_line_pct_per_v $&isink_line_pct_per_v
  write
  quit 0
.endc"}
