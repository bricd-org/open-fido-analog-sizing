v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
C {vsource.sym} -400 200 0 0 {name=Vref value='VREF_V'}
C {devices/lab_pin.sym} -400 170 0 1 {name=l1 sig_type=std_logic lab=REF}
C {devices/gnd.sym} -400 230 0 0 {name=lg2 lab=0}
C {vsource.sym} -400 400 0 0 {name=Vgndb value=0}
C {devices/lab_pin.sym} -400 370 0 1 {name=l3 sig_type=std_logic lab=GQb}
C {devices/gnd.sym} -400 430 0 0 {name=lg4 lab=0}
C {vsource.sym} -400 600 0 0 {name=Vina value='VIN_V'}
C {devices/lab_pin.sym} -400 570 0 1 {name=l5 sig_type=std_logic lab=INa}
C {devices/gnd.sym} -400 630 0 0 {name=lg6 lab=0}
C {dut_ldo.sym} 0 0 0 0 {name=xa}
C {devices/lab_pin.sym} -160 -10 0 0 {name=l7 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} -160 10 0 0 {name=l8 sig_type=std_logic lab=DIVa}
C {devices/lab_pin.sym} 160 -10 0 1 {name=l9 sig_type=std_logic lab=OUTa}
C {devices/lab_pin.sym} -70 -50 0 0 {name=l10 sig_type=std_logic lab=INa}
C {devices/gnd.sym} -70 50 0 0 {name=lg11 lab=0}
C {res.sym} -120 260 0 0 {name=RTa value='RT_OHM'}
C {devices/lab_pin.sym} -120 230 0 1 {name=l12 sig_type=std_logic lab=OUTa}
C {devices/lab_pin.sym} -120 290 0 1 {name=l13 sig_type=std_logic lab=DIVa}
C {res.sym} -40 260 0 0 {name=RBa value='RB_OHM'}
C {devices/lab_pin.sym} -40 230 0 1 {name=l14 sig_type=std_logic lab=DIVa}
C {devices/gnd.sym} -40 290 0 0 {name=lg15 lab=0}
C {vsource.sym} 40 260 0 0 {name=VMa value=0}
C {devices/lab_pin.sym} 40 230 0 1 {name=l16 sig_type=std_logic lab=OUTa}
C {devices/lab_pin.sym} 40 290 0 1 {name=l17 sig_type=std_logic lab=LDa}
C {isource.sym} 40 420 0 0 {name=ILa value='ILOAD_MAX_A'}
C {devices/lab_pin.sym} 40 390 0 1 {name=l18 sig_type=std_logic lab=LDa}
C {devices/gnd.sym} 40 450 0 0 {name=lg19 lab=0}
C {vsource.sym} -400 800 0 0 {name=Vinb value='VIN_V'}
C {devices/lab_pin.sym} -400 770 0 1 {name=l20 sig_type=std_logic lab=INb}
C {devices/gnd.sym} -400 830 0 0 {name=lg21 lab=0}
C {dut_ldo.sym} 600 0 0 0 {name=xb}
C {devices/lab_pin.sym} 440 -10 0 0 {name=l22 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 440 10 0 0 {name=l23 sig_type=std_logic lab=DIVb}
C {devices/lab_pin.sym} 760 -10 0 1 {name=l24 sig_type=std_logic lab=OUTb}
C {devices/lab_pin.sym} 530 -50 0 0 {name=l25 sig_type=std_logic lab=INb}
C {devices/lab_pin.sym} 530 50 0 0 {name=l26 sig_type=std_logic lab=GQb}
C {res.sym} 480 260 0 0 {name=RTb value='RT_OHM'}
C {devices/lab_pin.sym} 480 230 0 1 {name=l27 sig_type=std_logic lab=OUTb}
C {devices/lab_pin.sym} 480 290 0 1 {name=l28 sig_type=std_logic lab=DIVb}
C {res.sym} 560 260 0 0 {name=RBb value='RB_OHM'}
C {devices/lab_pin.sym} 560 230 0 1 {name=l29 sig_type=std_logic lab=DIVb}
C {devices/gnd.sym} 560 290 0 0 {name=lg30 lab=0}
C {vsource.sym} 640 260 0 0 {name=VMb value=0}
C {devices/lab_pin.sym} 640 230 0 1 {name=l31 sig_type=std_logic lab=OUTb}
C {devices/lab_pin.sym} 640 290 0 1 {name=l32 sig_type=std_logic lab=LDb}
C {isource.sym} 640 420 0 0 {name=ILb value='ILOAD_MIN_A'}
C {devices/lab_pin.sym} 640 390 0 1 {name=l33 sig_type=std_logic lab=LDb}
C {devices/gnd.sym} 640 450 0 0 {name=lg34 lab=0}
C {vsource.sym} -400 1000 0 0 {name=Vinc value='VIN_LO_V'}
C {devices/lab_pin.sym} -400 970 0 1 {name=l35 sig_type=std_logic lab=INc}
C {devices/gnd.sym} -400 1030 0 0 {name=lg36 lab=0}
C {dut_ldo.sym} 1200 0 0 0 {name=xc}
C {devices/lab_pin.sym} 1040 -10 0 0 {name=l37 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 1040 10 0 0 {name=l38 sig_type=std_logic lab=DIVc}
C {devices/lab_pin.sym} 1360 -10 0 1 {name=l39 sig_type=std_logic lab=OUTc}
C {devices/lab_pin.sym} 1130 -50 0 0 {name=l40 sig_type=std_logic lab=INc}
C {devices/gnd.sym} 1130 50 0 0 {name=lg41 lab=0}
C {res.sym} 1080 260 0 0 {name=RTc value='RT_OHM'}
C {devices/lab_pin.sym} 1080 230 0 1 {name=l42 sig_type=std_logic lab=OUTc}
C {devices/lab_pin.sym} 1080 290 0 1 {name=l43 sig_type=std_logic lab=DIVc}
C {res.sym} 1160 260 0 0 {name=RBc value='RB_OHM'}
C {devices/lab_pin.sym} 1160 230 0 1 {name=l44 sig_type=std_logic lab=DIVc}
C {devices/gnd.sym} 1160 290 0 0 {name=lg45 lab=0}
C {isource.sym} 1240 260 0 0 {name=ILc value='ILOAD_MAX_A'}
C {devices/lab_pin.sym} 1240 230 0 1 {name=l46 sig_type=std_logic lab=OUTc}
C {devices/gnd.sym} 1240 290 0 0 {name=lg47 lab=0}
C {vsource.sym} -400 1200 0 0 {name=Vind value='VIN_DO_V'}
C {devices/lab_pin.sym} -400 1170 0 1 {name=l48 sig_type=std_logic lab=INd}
C {devices/gnd.sym} -400 1230 0 0 {name=lg49 lab=0}
C {dut_ldo.sym} 1800 0 0 0 {name=xd}
C {devices/lab_pin.sym} 1640 -10 0 0 {name=l50 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 1640 10 0 0 {name=l51 sig_type=std_logic lab=DIVd}
C {devices/lab_pin.sym} 1960 -10 0 1 {name=l52 sig_type=std_logic lab=OUTd}
C {devices/lab_pin.sym} 1730 -50 0 0 {name=l53 sig_type=std_logic lab=INd}
C {devices/gnd.sym} 1730 50 0 0 {name=lg54 lab=0}
C {res.sym} 1680 260 0 0 {name=RTd value='RT_OHM'}
C {devices/lab_pin.sym} 1680 230 0 1 {name=l55 sig_type=std_logic lab=OUTd}
C {devices/lab_pin.sym} 1680 290 0 1 {name=l56 sig_type=std_logic lab=DIVd}
C {res.sym} 1760 260 0 0 {name=RBd value='RB_OHM'}
C {devices/lab_pin.sym} 1760 230 0 1 {name=l57 sig_type=std_logic lab=DIVd}
C {devices/gnd.sym} 1760 290 0 0 {name=lg58 lab=0}
C {isource.sym} 1840 260 0 0 {name=ILd value='ILOAD_MAX_A'}
C {devices/lab_pin.sym} 1840 230 0 1 {name=l59 sig_type=std_logic lab=OUTd}
C {devices/gnd.sym} 1840 290 0 0 {name=lg60 lab=0}
C {devices/code_shown.sym} 2600 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  op
  * each a magnitude: the output moving either way is a regulation error
  * load regulation [mV/mA]: no load (b) to full load (a), over the load current change
  let load_reg_mv_per_ma = abs(v(OUTb) - v(OUTa)) / abs(i(vma) - i(vmb))
  * line regulation [mV/V]: low supply (c) to nominal (a), at full load
  let line_reg_mv_per_v = abs(v(OUTa) - v(OUTc)) * 1e3 / (v(INa) - v(INc))
  * dropout [mV]: how far the output moves at VIN_DO_V (d), full load
  let dropout_err_mv = abs(v(OUTa) - v(OUTd)) * 1e3
  * quiescent (ground) current at no load [uA]
  let iq_ua = abs(i(vgndb)) * 1e6
  echo MEAS load_reg_mv_per_ma $&load_reg_mv_per_ma
  echo MEAS line_reg_mv_per_v $&line_reg_mv_per_v
  echo MEAS dropout_err_mv $&dropout_err_mv
  echo MEAS iq_ua $&iq_ua
  write
  quit 0
.endc"}
