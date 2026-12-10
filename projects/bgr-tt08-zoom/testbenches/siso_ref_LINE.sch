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
C {dut_bgr_tt08.sym} 0 0 0 0 {name=xl}
C {devices/lab_pin.sym} -160 0 0 0 {name=l5 sig_type=std_logic lab=IBl}
C {devices/lab_pin.sym} 160 0 0 1 {name=l6 sig_type=std_logic lab=OUTl}
C {devices/lab_pin.sym} -70 -40 0 0 {name=l7 sig_type=std_logic lab=VLO}
C {devices/gnd.sym} -70 40 0 0 {name=lg8 lab=0}
C {isource.sym} -120 260 0 0 {name=Ibl value='IB_A'}
C {devices/lab_pin.sym} -120 230 0 1 {name=l9 sig_type=std_logic lab=IBl}
C {devices/gnd.sym} -120 290 0 0 {name=lg10 lab=0}
C {capa.sym} 120 260 0 0 {name=CLl value='CL_F'}
C {devices/lab_pin.sym} 120 230 0 1 {name=l11 sig_type=std_logic lab=OUTl}
C {devices/gnd.sym} 120 290 0 0 {name=lg12 lab=0}
C {dut_bgr_tt08.sym} 600 0 0 0 {name=xh}
C {devices/lab_pin.sym} 440 0 0 0 {name=l13 sig_type=std_logic lab=IBh}
C {devices/lab_pin.sym} 760 0 0 1 {name=l14 sig_type=std_logic lab=OUTh}
C {devices/lab_pin.sym} 530 -40 0 0 {name=l15 sig_type=std_logic lab=VHI}
C {devices/gnd.sym} 530 40 0 0 {name=lg16 lab=0}
C {isource.sym} 480 260 0 0 {name=Ibh value='IB_A'}
C {devices/lab_pin.sym} 480 230 0 1 {name=l17 sig_type=std_logic lab=IBh}
C {devices/gnd.sym} 480 290 0 0 {name=lg18 lab=0}
C {capa.sym} 720 260 0 0 {name=CLh value='CL_F'}
C {devices/lab_pin.sym} 720 230 0 1 {name=l19 sig_type=std_logic lab=OUTh}
C {devices/gnd.sym} 720 290 0 0 {name=lg20 lab=0}
C {devices/code_shown.sym} 900 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  op
  * line sensitivity [mV/V] between the two supplies
  let line_mv_per_v = (v(OUTh) - v(OUTl)) * 1e3 / (v(VHI) - v(VLO))
  echo MEAS line_mv_per_v $&line_mv_per_v
  write
  quit 0
.endc"}
