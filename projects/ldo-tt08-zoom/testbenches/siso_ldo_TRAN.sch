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
C {vsource.sym} -400 200 0 0 {name=Vref value='VREF_V'}
C {devices/lab_pin.sym} -400 170 0 1 {name=l3 sig_type=std_logic lab=REF}
C {devices/gnd.sym} -400 230 0 0 {name=lg4 lab=0}
C {dut_ldo_tt08.sym} 0 0 0 0 {name=xl}
C {devices/lab_pin.sym} -160 -20 0 0 {name=l5 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} -160 0 0 0 {name=l6 sig_type=std_logic lab=FBl}
C {devices/lab_pin.sym} -160 20 0 0 {name=l7 sig_type=std_logic lab=IBl}
C {devices/lab_pin.sym} 160 -20 0 1 {name=l8 sig_type=std_logic lab=OUTl}
C {devices/lab_pin.sym} 160 0 0 1 {name=l9 sig_type=std_logic lab=FBl}
C {devices/lab_pin.sym} -70 -60 0 0 {name=l10 sig_type=std_logic lab=VIN}
C {devices/gnd.sym} -70 60 0 0 {name=lg11 lab=0}
C {isource.sym} -120 260 0 0 {name=Ibl value='IB_A'}
C {devices/gnd.sym} -120 230 0 0 {name=lg12 lab=0}
C {devices/lab_pin.sym} -120 290 0 1 {name=l13 sig_type=std_logic lab=IBl}
C {isource.sym} 40 260 0 0 {name=ILl value='ILOAD_A'}
C {devices/lab_pin.sym} 40 230 0 1 {name=l14 sig_type=std_logic lab=OUTl}
C {devices/gnd.sym} 40 290 0 0 {name=lg15 lab=0}
C {isource.sym} 40 420 0 0 {name=ILTl value="pwl(0 0 1u 0 5u 'ILOAD_MAX_A - ILOAD_A' 10u 'ILOAD_MAX_A - ILOAD_A' 15u 0)"}
C {devices/lab_pin.sym} 40 390 0 1 {name=l16 sig_type=std_logic lab=OUTl}
C {devices/gnd.sym} 40 450 0 0 {name=lg17 lab=0}
C {capa.sym} 120 260 0 0 {name=CLl value='CL_F'}
C {devices/lab_pin.sym} 120 230 0 1 {name=l18 sig_type=std_logic lab=OUTl}
C {devices/gnd.sym} 120 290 0 0 {name=lg19 lab=0}
C {vsource.sym} -400 600 0 0 {name=Vsupv value='VDD_V'}
C {devices/lab_pin.sym} -400 570 0 1 {name=l20 sig_type=std_logic lab=INv}
C {devices/lab_pin.sym} -400 630 0 1 {name=l21 sig_type=std_logic lab=VSTEP}
C {vsource.sym} -400 800 0 0 {name=Vstep value="pwl(0 0 1u 0 5u 1 10u 1 15u 0)"}
C {devices/lab_pin.sym} -400 770 0 1 {name=l22 sig_type=std_logic lab=VSTEP}
C {devices/gnd.sym} -400 830 0 0 {name=lg23 lab=0}
C {dut_ldo_tt08.sym} 900 0 0 0 {name=xv}
C {devices/lab_pin.sym} 740 -20 0 0 {name=l24 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 740 0 0 0 {name=l25 sig_type=std_logic lab=FBv}
C {devices/lab_pin.sym} 740 20 0 0 {name=l26 sig_type=std_logic lab=IBv}
C {devices/lab_pin.sym} 1060 -20 0 1 {name=l27 sig_type=std_logic lab=OUTv}
C {devices/lab_pin.sym} 1060 0 0 1 {name=l28 sig_type=std_logic lab=FBv}
C {devices/lab_pin.sym} 830 -60 0 0 {name=l29 sig_type=std_logic lab=INv}
C {devices/gnd.sym} 830 60 0 0 {name=lg30 lab=0}
C {isource.sym} 780 260 0 0 {name=Ibv value='IB_A'}
C {devices/gnd.sym} 780 230 0 0 {name=lg31 lab=0}
C {devices/lab_pin.sym} 780 290 0 1 {name=l32 sig_type=std_logic lab=IBv}
C {isource.sym} 940 260 0 0 {name=ILv value='ILOAD_A'}
C {devices/lab_pin.sym} 940 230 0 1 {name=l33 sig_type=std_logic lab=OUTv}
C {devices/gnd.sym} 940 290 0 0 {name=lg34 lab=0}
C {capa.sym} 1020 260 0 0 {name=CLv value='CL_F'}
C {devices/lab_pin.sym} 1020 230 0 1 {name=l35 sig_type=std_logic lab=OUTv}
C {devices/gnd.sym} 1020 290 0 0 {name=lg36 lab=0}
C {devices/code_shown.sym} 2000 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  tran 50n 20u
  * peak-to-peak output over the load step and the line step [mV]
  meas tran lmax max v(OUTl) from=0.5u to=20u
  meas tran lmin min v(OUTl) from=0.5u to=20u
  meas tran vmax max v(OUTv) from=0.5u to=20u
  meas tran vmin min v(OUTv) from=0.5u to=20u
  let load_tran_mv = (lmax - lmin) * 1e3
  let line_tran_mv = (vmax - vmin) * 1e3
  echo MEAS load_tran_mv $&load_tran_mv
  echo MEAS line_tran_mv $&line_tran_mv
  write
  quit 0
.endc"}
