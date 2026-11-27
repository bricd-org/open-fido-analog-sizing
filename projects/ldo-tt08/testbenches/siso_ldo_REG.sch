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
C {vsource.sym} -400 400 0 0 {name=Vina value='VDD_V'}
C {devices/lab_pin.sym} -400 370 0 1 {name=l3 sig_type=std_logic lab=INa}
C {devices/gnd.sym} -400 430 0 0 {name=lg4 lab=0}
C {dut_ldo_tt08.sym} 0 0 0 0 {name=xa}
C {devices/lab_pin.sym} -160 -20 0 0 {name=l5 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} -160 0 0 0 {name=l6 sig_type=std_logic lab=FBa}
C {devices/lab_pin.sym} -160 20 0 0 {name=l7 sig_type=std_logic lab=IBa}
C {devices/lab_pin.sym} 160 -20 0 1 {name=l8 sig_type=std_logic lab=OUTa}
C {devices/lab_pin.sym} 160 0 0 1 {name=l9 sig_type=std_logic lab=FBa}
C {devices/lab_pin.sym} -70 -60 0 0 {name=l10 sig_type=std_logic lab=INa}
C {devices/gnd.sym} -70 60 0 0 {name=lg11 lab=0}
C {isource.sym} -120 260 0 0 {name=Iba value='IB_A'}
C {devices/gnd.sym} -120 230 0 0 {name=lg12 lab=0}
C {devices/lab_pin.sym} -120 290 0 1 {name=l13 sig_type=std_logic lab=IBa}
C {isource.sym} 40 260 0 0 {name=ILa value='ILOAD_A'}
C {devices/lab_pin.sym} 40 230 0 1 {name=l14 sig_type=std_logic lab=OUTa}
C {devices/gnd.sym} 40 290 0 0 {name=lg15 lab=0}
C {capa.sym} 120 260 0 0 {name=CLa value='CL_F'}
C {devices/lab_pin.sym} 120 230 0 1 {name=l16 sig_type=std_logic lab=OUTa}
C {devices/gnd.sym} 120 290 0 0 {name=lg17 lab=0}
C {vsource.sym} -400 600 0 0 {name=Vinb value='VDD_V'}
C {devices/lab_pin.sym} -400 570 0 1 {name=l18 sig_type=std_logic lab=INb}
C {devices/gnd.sym} -400 630 0 0 {name=lg19 lab=0}
C {dut_ldo_tt08.sym} 600 0 0 0 {name=xb}
C {devices/lab_pin.sym} 440 -20 0 0 {name=l20 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 440 0 0 0 {name=l21 sig_type=std_logic lab=FBb}
C {devices/lab_pin.sym} 440 20 0 0 {name=l22 sig_type=std_logic lab=IBb}
C {devices/lab_pin.sym} 760 -20 0 1 {name=l23 sig_type=std_logic lab=OUTb}
C {devices/lab_pin.sym} 760 0 0 1 {name=l24 sig_type=std_logic lab=FBb}
C {devices/lab_pin.sym} 530 -60 0 0 {name=l25 sig_type=std_logic lab=INb}
C {devices/gnd.sym} 530 60 0 0 {name=lg26 lab=0}
C {isource.sym} 480 260 0 0 {name=Ibb value='IB_A'}
C {devices/gnd.sym} 480 230 0 0 {name=lg27 lab=0}
C {devices/lab_pin.sym} 480 290 0 1 {name=l28 sig_type=std_logic lab=IBb}
C {vsource.sym} 640 260 0 0 {name=VMb value=0}
C {devices/lab_pin.sym} 640 230 0 1 {name=l29 sig_type=std_logic lab=OUTb}
C {devices/lab_pin.sym} 640 290 0 1 {name=l30 sig_type=std_logic lab=LDb}
C {isource.sym} 640 420 0 0 {name=ILb value='ILOAD_MIN_A'}
C {devices/lab_pin.sym} 640 390 0 1 {name=l31 sig_type=std_logic lab=LDb}
C {devices/gnd.sym} 640 450 0 0 {name=lg32 lab=0}
C {capa.sym} 720 260 0 0 {name=CLb value='CL_F'}
C {devices/lab_pin.sym} 720 230 0 1 {name=l33 sig_type=std_logic lab=OUTb}
C {devices/gnd.sym} 720 290 0 0 {name=lg34 lab=0}
C {vsource.sym} -400 800 0 0 {name=Vinc value='VDD_V'}
C {devices/lab_pin.sym} -400 770 0 1 {name=l35 sig_type=std_logic lab=INc}
C {devices/gnd.sym} -400 830 0 0 {name=lg36 lab=0}
C {dut_ldo_tt08.sym} 1200 0 0 0 {name=xc}
C {devices/lab_pin.sym} 1040 -20 0 0 {name=l37 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 1040 0 0 0 {name=l38 sig_type=std_logic lab=FBc}
C {devices/lab_pin.sym} 1040 20 0 0 {name=l39 sig_type=std_logic lab=IBc}
C {devices/lab_pin.sym} 1360 -20 0 1 {name=l40 sig_type=std_logic lab=OUTc}
C {devices/lab_pin.sym} 1360 0 0 1 {name=l41 sig_type=std_logic lab=FBc}
C {devices/lab_pin.sym} 1130 -60 0 0 {name=l42 sig_type=std_logic lab=INc}
C {devices/gnd.sym} 1130 60 0 0 {name=lg43 lab=0}
C {isource.sym} 1080 260 0 0 {name=Ibc value='IB_A'}
C {devices/gnd.sym} 1080 230 0 0 {name=lg44 lab=0}
C {devices/lab_pin.sym} 1080 290 0 1 {name=l45 sig_type=std_logic lab=IBc}
C {vsource.sym} 1240 260 0 0 {name=VMc value=0}
C {devices/lab_pin.sym} 1240 230 0 1 {name=l46 sig_type=std_logic lab=OUTc}
C {devices/lab_pin.sym} 1240 290 0 1 {name=l47 sig_type=std_logic lab=LDc}
C {isource.sym} 1240 420 0 0 {name=ILc value='ILOAD_MAX_A'}
C {devices/lab_pin.sym} 1240 390 0 1 {name=l48 sig_type=std_logic lab=LDc}
C {devices/gnd.sym} 1240 450 0 0 {name=lg49 lab=0}
C {capa.sym} 1320 260 0 0 {name=CLc value='CL_F'}
C {devices/lab_pin.sym} 1320 230 0 1 {name=l50 sig_type=std_logic lab=OUTc}
C {devices/gnd.sym} 1320 290 0 0 {name=lg51 lab=0}
C {vsource.sym} -400 1000 0 0 {name=Vind value='VDD_LO_V'}
C {devices/lab_pin.sym} -400 970 0 1 {name=l52 sig_type=std_logic lab=INd}
C {devices/gnd.sym} -400 1030 0 0 {name=lg53 lab=0}
C {dut_ldo_tt08.sym} 1800 0 0 0 {name=xd}
C {devices/lab_pin.sym} 1640 -20 0 0 {name=l54 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 1640 0 0 0 {name=l55 sig_type=std_logic lab=FBd}
C {devices/lab_pin.sym} 1640 20 0 0 {name=l56 sig_type=std_logic lab=IBd}
C {devices/lab_pin.sym} 1960 -20 0 1 {name=l57 sig_type=std_logic lab=OUTd}
C {devices/lab_pin.sym} 1960 0 0 1 {name=l58 sig_type=std_logic lab=FBd}
C {devices/lab_pin.sym} 1730 -60 0 0 {name=l59 sig_type=std_logic lab=INd}
C {devices/gnd.sym} 1730 60 0 0 {name=lg60 lab=0}
C {isource.sym} 1680 260 0 0 {name=Ibd value='IB_A'}
C {devices/gnd.sym} 1680 230 0 0 {name=lg61 lab=0}
C {devices/lab_pin.sym} 1680 290 0 1 {name=l62 sig_type=std_logic lab=IBd}
C {isource.sym} 1840 260 0 0 {name=ILd value='ILOAD_A'}
C {devices/lab_pin.sym} 1840 230 0 1 {name=l63 sig_type=std_logic lab=OUTd}
C {devices/gnd.sym} 1840 290 0 0 {name=lg64 lab=0}
C {capa.sym} 1920 260 0 0 {name=CLd value='CL_F'}
C {devices/lab_pin.sym} 1920 230 0 1 {name=l65 sig_type=std_logic lab=OUTd}
C {devices/gnd.sym} 1920 290 0 0 {name=lg66 lab=0}
C {devices/code_shown.sym} 2600 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  op
  * each a magnitude: the output moving either way is a regulation error
  * load regulation [mV/mA = ohm]: no load (b) to the step's top (c)
  let load_reg_mv_per_ma = abs(v(OUTb) - v(OUTc)) / abs(i(vmc) - i(vmb))
  * line regulation [mV/V]: low supply (d) to nominal (a), nominal load
  let line_reg_mv_per_v = abs(v(OUTa) - v(OUTd)) * 1e3 / (v(INa) - v(INd))
  * quiescent current from the supply at no load [uA] (IB comes from the bench)
  let iq_ua = abs(i(vinb)) * 1e6
  echo MEAS load_reg_mv_per_ma $&load_reg_mv_per_ma
  echo MEAS line_reg_mv_per_v $&line_reg_mv_per_v
  echo MEAS iq_ua $&iq_ua
  write
  quit 0
.endc"}
