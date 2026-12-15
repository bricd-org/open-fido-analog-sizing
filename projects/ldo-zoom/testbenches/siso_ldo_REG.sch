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
C {vsource.sym} -400 400 0 0 {name=V1l value='VIN_LO_V'}
C {devices/lab_pin.sym} -400 370 0 1 {name=l3 sig_type=std_logic lab=IN1l}
C {devices/gnd.sym} -400 430 0 0 {name=lg4 lab=0}
C {dut_ldo.sym} 0 0 0 0 {name=x1l}
C {devices/lab_pin.sym} -160 -20 0 0 {name=l5 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} -160 0 0 0 {name=l6 sig_type=std_logic lab=DIV1l}
C {devices/lab_pin.sym} -160 20 0 0 {name=l7 sig_type=std_logic lab=EA1l}
C {devices/lab_pin.sym} 160 -20 0 1 {name=l8 sig_type=std_logic lab=OUT1l}
C {devices/lab_pin.sym} 160 0 0 1 {name=l9 sig_type=std_logic lab=DIV1l}
C {devices/lab_pin.sym} 160 20 0 1 {name=l10 sig_type=std_logic lab=EA1l}
C {devices/lab_pin.sym} -70 -60 0 0 {name=l11 sig_type=std_logic lab=IN1l}
C {devices/gnd.sym} -70 60 0 0 {name=lg12 lab=0}
C {isource.sym} 40 260 0 0 {name=IL1l value='IL1_A'}
C {devices/lab_pin.sym} 40 230 0 1 {name=l13 sig_type=std_logic lab=OUT1l}
C {devices/gnd.sym} 40 290 0 0 {name=lg14 lab=0}
C {vsource.sym} -400 600 0 0 {name=V1n value='VIN_V'}
C {devices/lab_pin.sym} -400 570 0 1 {name=l15 sig_type=std_logic lab=IN1n}
C {devices/gnd.sym} -400 630 0 0 {name=lg16 lab=0}
C {dut_ldo.sym} 600 0 0 0 {name=x1n}
C {devices/lab_pin.sym} 440 -20 0 0 {name=l17 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 440 0 0 0 {name=l18 sig_type=std_logic lab=DIV1n}
C {devices/lab_pin.sym} 440 20 0 0 {name=l19 sig_type=std_logic lab=EA1n}
C {devices/lab_pin.sym} 760 -20 0 1 {name=l20 sig_type=std_logic lab=OUT1n}
C {devices/lab_pin.sym} 760 0 0 1 {name=l21 sig_type=std_logic lab=DIV1n}
C {devices/lab_pin.sym} 760 20 0 1 {name=l22 sig_type=std_logic lab=EA1n}
C {devices/lab_pin.sym} 530 -60 0 0 {name=l23 sig_type=std_logic lab=IN1n}
C {devices/gnd.sym} 530 60 0 0 {name=lg24 lab=0}
C {vsource.sym} 640 260 0 0 {name=VM1n value=0}
C {devices/lab_pin.sym} 640 230 0 1 {name=l25 sig_type=std_logic lab=OUT1n}
C {devices/lab_pin.sym} 640 290 0 1 {name=l26 sig_type=std_logic lab=LD1n}
C {isource.sym} 640 420 0 0 {name=IL1n value='IL1_A'}
C {devices/lab_pin.sym} 640 390 0 1 {name=l27 sig_type=std_logic lab=LD1n}
C {devices/gnd.sym} 640 450 0 0 {name=lg28 lab=0}
C {vsource.sym} -400 800 0 0 {name=V1h value='VIN_HI_V'}
C {devices/lab_pin.sym} -400 770 0 1 {name=l29 sig_type=std_logic lab=IN1h}
C {devices/gnd.sym} -400 830 0 0 {name=lg30 lab=0}
C {dut_ldo.sym} 1200 0 0 0 {name=x1h}
C {devices/lab_pin.sym} 1040 -20 0 0 {name=l31 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 1040 0 0 0 {name=l32 sig_type=std_logic lab=DIV1h}
C {devices/lab_pin.sym} 1040 20 0 0 {name=l33 sig_type=std_logic lab=EA1h}
C {devices/lab_pin.sym} 1360 -20 0 1 {name=l34 sig_type=std_logic lab=OUT1h}
C {devices/lab_pin.sym} 1360 0 0 1 {name=l35 sig_type=std_logic lab=DIV1h}
C {devices/lab_pin.sym} 1360 20 0 1 {name=l36 sig_type=std_logic lab=EA1h}
C {devices/lab_pin.sym} 1130 -60 0 0 {name=l37 sig_type=std_logic lab=IN1h}
C {devices/gnd.sym} 1130 60 0 0 {name=lg38 lab=0}
C {isource.sym} 1240 260 0 0 {name=IL1h value='IL1_A'}
C {devices/lab_pin.sym} 1240 230 0 1 {name=l39 sig_type=std_logic lab=OUT1h}
C {devices/gnd.sym} 1240 290 0 0 {name=lg40 lab=0}
C {vsource.sym} -400 1000 0 0 {name=V2l value='VIN_LO_V'}
C {devices/lab_pin.sym} -400 970 0 1 {name=l41 sig_type=std_logic lab=IN2l}
C {devices/gnd.sym} -400 1030 0 0 {name=lg42 lab=0}
C {dut_ldo.sym} 1800 0 0 0 {name=x2l}
C {devices/lab_pin.sym} 1640 -20 0 0 {name=l43 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 1640 0 0 0 {name=l44 sig_type=std_logic lab=DIV2l}
C {devices/lab_pin.sym} 1640 20 0 0 {name=l45 sig_type=std_logic lab=EA2l}
C {devices/lab_pin.sym} 1960 -20 0 1 {name=l46 sig_type=std_logic lab=OUT2l}
C {devices/lab_pin.sym} 1960 0 0 1 {name=l47 sig_type=std_logic lab=DIV2l}
C {devices/lab_pin.sym} 1960 20 0 1 {name=l48 sig_type=std_logic lab=EA2l}
C {devices/lab_pin.sym} 1730 -60 0 0 {name=l49 sig_type=std_logic lab=IN2l}
C {devices/gnd.sym} 1730 60 0 0 {name=lg50 lab=0}
C {isource.sym} 1840 260 0 0 {name=IL2l value='IL2_A'}
C {devices/lab_pin.sym} 1840 230 0 1 {name=l51 sig_type=std_logic lab=OUT2l}
C {devices/gnd.sym} 1840 290 0 0 {name=lg52 lab=0}
C {vsource.sym} -400 1200 0 0 {name=V2n value='VIN_V'}
C {devices/lab_pin.sym} -400 1170 0 1 {name=l53 sig_type=std_logic lab=IN2n}
C {devices/gnd.sym} -400 1230 0 0 {name=lg54 lab=0}
C {dut_ldo.sym} 2400 0 0 0 {name=x2n}
C {devices/lab_pin.sym} 2240 -20 0 0 {name=l55 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 2240 0 0 0 {name=l56 sig_type=std_logic lab=DIV2n}
C {devices/lab_pin.sym} 2240 20 0 0 {name=l57 sig_type=std_logic lab=EA2n}
C {devices/lab_pin.sym} 2560 -20 0 1 {name=l58 sig_type=std_logic lab=OUT2n}
C {devices/lab_pin.sym} 2560 0 0 1 {name=l59 sig_type=std_logic lab=DIV2n}
C {devices/lab_pin.sym} 2560 20 0 1 {name=l60 sig_type=std_logic lab=EA2n}
C {devices/lab_pin.sym} 2330 -60 0 0 {name=l61 sig_type=std_logic lab=IN2n}
C {devices/gnd.sym} 2330 60 0 0 {name=lg62 lab=0}
C {isource.sym} 2440 260 0 0 {name=IL2n value='IL2_A'}
C {devices/lab_pin.sym} 2440 230 0 1 {name=l63 sig_type=std_logic lab=OUT2n}
C {devices/gnd.sym} 2440 290 0 0 {name=lg64 lab=0}
C {vsource.sym} -400 1400 0 0 {name=V2h value='VIN_HI_V'}
C {devices/lab_pin.sym} -400 1370 0 1 {name=l65 sig_type=std_logic lab=IN2h}
C {devices/gnd.sym} -400 1430 0 0 {name=lg66 lab=0}
C {dut_ldo.sym} 3000 0 0 0 {name=x2h}
C {devices/lab_pin.sym} 2840 -20 0 0 {name=l67 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 2840 0 0 0 {name=l68 sig_type=std_logic lab=DIV2h}
C {devices/lab_pin.sym} 2840 20 0 0 {name=l69 sig_type=std_logic lab=EA2h}
C {devices/lab_pin.sym} 3160 -20 0 1 {name=l70 sig_type=std_logic lab=OUT2h}
C {devices/lab_pin.sym} 3160 0 0 1 {name=l71 sig_type=std_logic lab=DIV2h}
C {devices/lab_pin.sym} 3160 20 0 1 {name=l72 sig_type=std_logic lab=EA2h}
C {devices/lab_pin.sym} 2930 -60 0 0 {name=l73 sig_type=std_logic lab=IN2h}
C {devices/gnd.sym} 2930 60 0 0 {name=lg74 lab=0}
C {isource.sym} 3040 260 0 0 {name=IL2h value='IL2_A'}
C {devices/lab_pin.sym} 3040 230 0 1 {name=l75 sig_type=std_logic lab=OUT2h}
C {devices/gnd.sym} 3040 290 0 0 {name=lg76 lab=0}
C {vsource.sym} -400 1600 0 0 {name=V3l value='VIN_LO_V'}
C {devices/lab_pin.sym} -400 1570 0 1 {name=l77 sig_type=std_logic lab=IN3l}
C {devices/gnd.sym} -400 1630 0 0 {name=lg78 lab=0}
C {dut_ldo.sym} 3600 0 0 0 {name=x3l}
C {devices/lab_pin.sym} 3440 -20 0 0 {name=l79 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 3440 0 0 0 {name=l80 sig_type=std_logic lab=DIV3l}
C {devices/lab_pin.sym} 3440 20 0 0 {name=l81 sig_type=std_logic lab=EA3l}
C {devices/lab_pin.sym} 3760 -20 0 1 {name=l82 sig_type=std_logic lab=OUT3l}
C {devices/lab_pin.sym} 3760 0 0 1 {name=l83 sig_type=std_logic lab=DIV3l}
C {devices/lab_pin.sym} 3760 20 0 1 {name=l84 sig_type=std_logic lab=EA3l}
C {devices/lab_pin.sym} 3530 -60 0 0 {name=l85 sig_type=std_logic lab=IN3l}
C {devices/gnd.sym} 3530 60 0 0 {name=lg86 lab=0}
C {isource.sym} 3640 260 0 0 {name=IL3l value='IL3_A'}
C {devices/lab_pin.sym} 3640 230 0 1 {name=l87 sig_type=std_logic lab=OUT3l}
C {devices/gnd.sym} 3640 290 0 0 {name=lg88 lab=0}
C {vsource.sym} -400 1800 0 0 {name=V3n value='VIN_V'}
C {devices/lab_pin.sym} -400 1770 0 1 {name=l89 sig_type=std_logic lab=IN3n}
C {devices/gnd.sym} -400 1830 0 0 {name=lg90 lab=0}
C {dut_ldo.sym} 4200 0 0 0 {name=x3n}
C {devices/lab_pin.sym} 4040 -20 0 0 {name=l91 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 4040 0 0 0 {name=l92 sig_type=std_logic lab=DIV3n}
C {devices/lab_pin.sym} 4040 20 0 0 {name=l93 sig_type=std_logic lab=EA3n}
C {devices/lab_pin.sym} 4360 -20 0 1 {name=l94 sig_type=std_logic lab=OUT3n}
C {devices/lab_pin.sym} 4360 0 0 1 {name=l95 sig_type=std_logic lab=DIV3n}
C {devices/lab_pin.sym} 4360 20 0 1 {name=l96 sig_type=std_logic lab=EA3n}
C {devices/lab_pin.sym} 4130 -60 0 0 {name=l97 sig_type=std_logic lab=IN3n}
C {devices/gnd.sym} 4130 60 0 0 {name=lg98 lab=0}
C {isource.sym} 4240 260 0 0 {name=IL3n value='IL3_A'}
C {devices/lab_pin.sym} 4240 230 0 1 {name=l99 sig_type=std_logic lab=OUT3n}
C {devices/gnd.sym} 4240 290 0 0 {name=lg100 lab=0}
C {vsource.sym} -400 2000 0 0 {name=V3h value='VIN_HI_V'}
C {devices/lab_pin.sym} -400 1970 0 1 {name=l101 sig_type=std_logic lab=IN3h}
C {devices/gnd.sym} -400 2030 0 0 {name=lg102 lab=0}
C {dut_ldo.sym} 4800 0 0 0 {name=x3h}
C {devices/lab_pin.sym} 4640 -20 0 0 {name=l103 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 4640 0 0 0 {name=l104 sig_type=std_logic lab=DIV3h}
C {devices/lab_pin.sym} 4640 20 0 0 {name=l105 sig_type=std_logic lab=EA3h}
C {devices/lab_pin.sym} 4960 -20 0 1 {name=l106 sig_type=std_logic lab=OUT3h}
C {devices/lab_pin.sym} 4960 0 0 1 {name=l107 sig_type=std_logic lab=DIV3h}
C {devices/lab_pin.sym} 4960 20 0 1 {name=l108 sig_type=std_logic lab=EA3h}
C {devices/lab_pin.sym} 4730 -60 0 0 {name=l109 sig_type=std_logic lab=IN3h}
C {devices/gnd.sym} 4730 60 0 0 {name=lg110 lab=0}
C {isource.sym} 4840 260 0 0 {name=IL3h value='IL3_A'}
C {devices/lab_pin.sym} 4840 230 0 1 {name=l111 sig_type=std_logic lab=OUT3h}
C {devices/gnd.sym} 4840 290 0 0 {name=lg112 lab=0}
C {devices/code_shown.sym} 6000 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  op
  * load regulation [%]: the output's spread over the three loads, nominal input
  let load_reg_pct = (((((v(OUT1n)) + (v(OUT2n)) + abs((v(OUT1n)) - (v(OUT2n)))) / 2) + (v(OUT3n)) + abs((((v(OUT1n)) + (v(OUT2n)) + abs((v(OUT1n)) - (v(OUT2n)))) / 2) - (v(OUT3n)))) / 2 - ((((v(OUT1n)) + (v(OUT2n)) - abs((v(OUT1n)) - (v(OUT2n)))) / 2) + (v(OUT3n)) - abs((((v(OUT1n)) + (v(OUT2n)) - abs((v(OUT1n)) - (v(OUT2n)))) / 2) - (v(OUT3n)))) / 2) / v(OUT2n) * 100
  * line regulation [%]: the output's change from VIN_LO_V to VIN_HI_V, worst load
  let line_reg_pct = ((((abs(v(OUT1h) - v(OUT1l)) / v(OUT1n) * 100) + (abs(v(OUT2h) - v(OUT2l)) / v(OUT2n) * 100) + abs((abs(v(OUT1h) - v(OUT1l)) / v(OUT1n) * 100) - (abs(v(OUT2h) - v(OUT2l)) / v(OUT2n) * 100))) / 2) + (abs(v(OUT3h) - v(OUT3l)) / v(OUT3n) * 100) + abs((((abs(v(OUT1h) - v(OUT1l)) / v(OUT1n) * 100) + (abs(v(OUT2h) - v(OUT2l)) / v(OUT2n) * 100) + abs((abs(v(OUT1h) - v(OUT1l)) / v(OUT1n) * 100) - (abs(v(OUT2h) - v(OUT2l)) / v(OUT2n) * 100))) / 2) - (abs(v(OUT3h) - v(OUT3l)) / v(OUT3n) * 100))) / 2
  * efficiency [%] at the lightest load (the worst), nominal input
  let eff_pct = v(OUT1n) * abs(i(vm1n)) / (v(IN1n) * abs(i(v1n))) * 100
  echo MEAS load_reg_pct $&load_reg_pct
  echo MEAS line_reg_pct $&line_reg_pct
  echo MEAS eff_pct $&eff_pct
  write
  quit 0
.endc"}
