v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
C {vsource.sym} -400 0 0 0 {name=Vsup value='VIN_V'}
C {devices/lab_pin.sym} -400 -30 0 1 {name=l1 sig_type=std_logic lab=VIN}
C {devices/gnd.sym} -400 30 0 0 {name=lg2 lab=0}
C {vsource.sym} -400 200 0 0 {name=Vref value='VREF_V'}
C {devices/lab_pin.sym} -400 170 0 1 {name=l3 sig_type=std_logic lab=REF}
C {devices/gnd.sym} -400 230 0 0 {name=lg4 lab=0}
C {dut_ldo.sym} 0 0 0 0 {name=xv1}
C {devices/lab_pin.sym} -160 -20 0 0 {name=l5 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} -160 0 0 0 {name=l6 sig_type=std_logic lab=DIVv1}
C {devices/lab_pin.sym} -160 20 0 0 {name=l7 sig_type=std_logic lab=GPv1}
C {devices/lab_pin.sym} 160 -20 0 1 {name=l8 sig_type=std_logic lab=OUTv1}
C {devices/lab_pin.sym} 160 0 0 1 {name=l9 sig_type=std_logic lab=DIVv1}
C {devices/lab_pin.sym} 160 20 0 1 {name=l10 sig_type=std_logic lab=EAv1}
C {devices/lab_pin.sym} -70 -60 0 0 {name=l11 sig_type=std_logic lab=VIN}
C {devices/gnd.sym} -70 60 0 0 {name=lg12 lab=0}
C {isource.sym} 40 260 0 0 {name=ILv1 value='IL1_A'}
C {devices/lab_pin.sym} 40 230 0 1 {name=l13 sig_type=std_logic lab=OUTv1}
C {devices/gnd.sym} 40 290 0 0 {name=lg14 lab=0}
C {capa.sym} 120 260 0 0 {name=CLv1 value='CL_F'}
C {devices/lab_pin.sym} 120 230 0 1 {name=l15 sig_type=std_logic lab=OUTv1}
C {devices/gnd.sym} 120 290 0 0 {name=lg16 lab=0}
C {vsource.sym} 200 260 0 0 {name=VPv1 value="dc 0 ac 1"}
C {devices/lab_pin.sym} 200 230 0 1 {name=l17 sig_type=std_logic lab=GPv1}
C {devices/lab_pin.sym} 200 290 0 1 {name=l18 sig_type=std_logic lab=EAv1}
C {dut_ldo.sym} 900 0 0 0 {name=xi1}
C {devices/lab_pin.sym} 740 -20 0 0 {name=l19 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 740 0 0 0 {name=l20 sig_type=std_logic lab=DIVi1}
C {devices/lab_pin.sym} 740 20 0 0 {name=l21 sig_type=std_logic lab=GPi1}
C {devices/lab_pin.sym} 1060 -20 0 1 {name=l22 sig_type=std_logic lab=OUTi1}
C {devices/lab_pin.sym} 1060 0 0 1 {name=l23 sig_type=std_logic lab=DIVi1}
C {devices/lab_pin.sym} 1060 20 0 1 {name=l24 sig_type=std_logic lab=EAi1}
C {devices/lab_pin.sym} 830 -60 0 0 {name=l25 sig_type=std_logic lab=VIN}
C {devices/gnd.sym} 830 60 0 0 {name=lg26 lab=0}
C {isource.sym} 940 260 0 0 {name=ILi1 value='IL1_A'}
C {devices/lab_pin.sym} 940 230 0 1 {name=l27 sig_type=std_logic lab=OUTi1}
C {devices/gnd.sym} 940 290 0 0 {name=lg28 lab=0}
C {capa.sym} 1020 260 0 0 {name=CLi1 value='CL_F'}
C {devices/lab_pin.sym} 1020 230 0 1 {name=l29 sig_type=std_logic lab=OUTi1}
C {devices/gnd.sym} 1020 290 0 0 {name=lg30 lab=0}
C {vsource.sym} 1100 260 0 0 {name=VPi1 value=0}
C {devices/lab_pin.sym} 1100 230 0 1 {name=l31 sig_type=std_logic lab=GPi1}
C {devices/lab_pin.sym} 1100 290 0 1 {name=l32 sig_type=std_logic lab=EAi1}
C {isource.sym} 1100 420 0 0 {name=IPi1 value="dc 0 ac 1"}
C {devices/gnd.sym} 1100 390 0 0 {name=lg33 lab=0}
C {devices/lab_pin.sym} 1100 450 0 1 {name=l34 sig_type=std_logic lab=GPi1}
C {dut_ldo.sym} 1800 0 0 0 {name=xv2}
C {devices/lab_pin.sym} 1640 -20 0 0 {name=l35 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 1640 0 0 0 {name=l36 sig_type=std_logic lab=DIVv2}
C {devices/lab_pin.sym} 1640 20 0 0 {name=l37 sig_type=std_logic lab=GPv2}
C {devices/lab_pin.sym} 1960 -20 0 1 {name=l38 sig_type=std_logic lab=OUTv2}
C {devices/lab_pin.sym} 1960 0 0 1 {name=l39 sig_type=std_logic lab=DIVv2}
C {devices/lab_pin.sym} 1960 20 0 1 {name=l40 sig_type=std_logic lab=EAv2}
C {devices/lab_pin.sym} 1730 -60 0 0 {name=l41 sig_type=std_logic lab=VIN}
C {devices/gnd.sym} 1730 60 0 0 {name=lg42 lab=0}
C {isource.sym} 1840 260 0 0 {name=ILv2 value='IL2_A'}
C {devices/lab_pin.sym} 1840 230 0 1 {name=l43 sig_type=std_logic lab=OUTv2}
C {devices/gnd.sym} 1840 290 0 0 {name=lg44 lab=0}
C {capa.sym} 1920 260 0 0 {name=CLv2 value='CL_F'}
C {devices/lab_pin.sym} 1920 230 0 1 {name=l45 sig_type=std_logic lab=OUTv2}
C {devices/gnd.sym} 1920 290 0 0 {name=lg46 lab=0}
C {vsource.sym} 2000 260 0 0 {name=VPv2 value="dc 0 ac 1"}
C {devices/lab_pin.sym} 2000 230 0 1 {name=l47 sig_type=std_logic lab=GPv2}
C {devices/lab_pin.sym} 2000 290 0 1 {name=l48 sig_type=std_logic lab=EAv2}
C {dut_ldo.sym} 2700 0 0 0 {name=xi2}
C {devices/lab_pin.sym} 2540 -20 0 0 {name=l49 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 2540 0 0 0 {name=l50 sig_type=std_logic lab=DIVi2}
C {devices/lab_pin.sym} 2540 20 0 0 {name=l51 sig_type=std_logic lab=GPi2}
C {devices/lab_pin.sym} 2860 -20 0 1 {name=l52 sig_type=std_logic lab=OUTi2}
C {devices/lab_pin.sym} 2860 0 0 1 {name=l53 sig_type=std_logic lab=DIVi2}
C {devices/lab_pin.sym} 2860 20 0 1 {name=l54 sig_type=std_logic lab=EAi2}
C {devices/lab_pin.sym} 2630 -60 0 0 {name=l55 sig_type=std_logic lab=VIN}
C {devices/gnd.sym} 2630 60 0 0 {name=lg56 lab=0}
C {isource.sym} 2740 260 0 0 {name=ILi2 value='IL2_A'}
C {devices/lab_pin.sym} 2740 230 0 1 {name=l57 sig_type=std_logic lab=OUTi2}
C {devices/gnd.sym} 2740 290 0 0 {name=lg58 lab=0}
C {capa.sym} 2820 260 0 0 {name=CLi2 value='CL_F'}
C {devices/lab_pin.sym} 2820 230 0 1 {name=l59 sig_type=std_logic lab=OUTi2}
C {devices/gnd.sym} 2820 290 0 0 {name=lg60 lab=0}
C {vsource.sym} 2900 260 0 0 {name=VPi2 value=0}
C {devices/lab_pin.sym} 2900 230 0 1 {name=l61 sig_type=std_logic lab=GPi2}
C {devices/lab_pin.sym} 2900 290 0 1 {name=l62 sig_type=std_logic lab=EAi2}
C {isource.sym} 2900 420 0 0 {name=IPi2 value="dc 0 ac 1"}
C {devices/gnd.sym} 2900 390 0 0 {name=lg63 lab=0}
C {devices/lab_pin.sym} 2900 450 0 1 {name=l64 sig_type=std_logic lab=GPi2}
C {dut_ldo.sym} 3600 0 0 0 {name=xv3}
C {devices/lab_pin.sym} 3440 -20 0 0 {name=l65 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 3440 0 0 0 {name=l66 sig_type=std_logic lab=DIVv3}
C {devices/lab_pin.sym} 3440 20 0 0 {name=l67 sig_type=std_logic lab=GPv3}
C {devices/lab_pin.sym} 3760 -20 0 1 {name=l68 sig_type=std_logic lab=OUTv3}
C {devices/lab_pin.sym} 3760 0 0 1 {name=l69 sig_type=std_logic lab=DIVv3}
C {devices/lab_pin.sym} 3760 20 0 1 {name=l70 sig_type=std_logic lab=EAv3}
C {devices/lab_pin.sym} 3530 -60 0 0 {name=l71 sig_type=std_logic lab=VIN}
C {devices/gnd.sym} 3530 60 0 0 {name=lg72 lab=0}
C {isource.sym} 3640 260 0 0 {name=ILv3 value='IL3_A'}
C {devices/lab_pin.sym} 3640 230 0 1 {name=l73 sig_type=std_logic lab=OUTv3}
C {devices/gnd.sym} 3640 290 0 0 {name=lg74 lab=0}
C {capa.sym} 3720 260 0 0 {name=CLv3 value='CL_F'}
C {devices/lab_pin.sym} 3720 230 0 1 {name=l75 sig_type=std_logic lab=OUTv3}
C {devices/gnd.sym} 3720 290 0 0 {name=lg76 lab=0}
C {vsource.sym} 3800 260 0 0 {name=VPv3 value="dc 0 ac 1"}
C {devices/lab_pin.sym} 3800 230 0 1 {name=l77 sig_type=std_logic lab=GPv3}
C {devices/lab_pin.sym} 3800 290 0 1 {name=l78 sig_type=std_logic lab=EAv3}
C {dut_ldo.sym} 4500 0 0 0 {name=xi3}
C {devices/lab_pin.sym} 4340 -20 0 0 {name=l79 sig_type=std_logic lab=REF}
C {devices/lab_pin.sym} 4340 0 0 0 {name=l80 sig_type=std_logic lab=DIVi3}
C {devices/lab_pin.sym} 4340 20 0 0 {name=l81 sig_type=std_logic lab=GPi3}
C {devices/lab_pin.sym} 4660 -20 0 1 {name=l82 sig_type=std_logic lab=OUTi3}
C {devices/lab_pin.sym} 4660 0 0 1 {name=l83 sig_type=std_logic lab=DIVi3}
C {devices/lab_pin.sym} 4660 20 0 1 {name=l84 sig_type=std_logic lab=EAi3}
C {devices/lab_pin.sym} 4430 -60 0 0 {name=l85 sig_type=std_logic lab=VIN}
C {devices/gnd.sym} 4430 60 0 0 {name=lg86 lab=0}
C {isource.sym} 4540 260 0 0 {name=ILi3 value='IL3_A'}
C {devices/lab_pin.sym} 4540 230 0 1 {name=l87 sig_type=std_logic lab=OUTi3}
C {devices/gnd.sym} 4540 290 0 0 {name=lg88 lab=0}
C {capa.sym} 4620 260 0 0 {name=CLi3 value='CL_F'}
C {devices/lab_pin.sym} 4620 230 0 1 {name=l89 sig_type=std_logic lab=OUTi3}
C {devices/gnd.sym} 4620 290 0 0 {name=lg90 lab=0}
C {vsource.sym} 4700 260 0 0 {name=VPi3 value=0}
C {devices/lab_pin.sym} 4700 230 0 1 {name=l91 sig_type=std_logic lab=GPi3}
C {devices/lab_pin.sym} 4700 290 0 1 {name=l92 sig_type=std_logic lab=EAi3}
C {isource.sym} 4700 420 0 0 {name=IPi3 value="dc 0 ac 1"}
C {devices/gnd.sym} 4700 390 0 0 {name=lg93 lab=0}
C {devices/lab_pin.sym} 4700 450 0 1 {name=l94 sig_type=std_logic lab=GPi3}
C {devices/code_shown.sym} 5600 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  ac dec 20 1 1g
  * loop gain T from the voltage (tv) and current (ti) injections: its phase margin
  * [deg] at the unity-gain frequency, relative to the low-frequency phase, at each
  * load (a phase that rises instead counts against it)
  let tv1 = -v(EAv1) / v(GPv1)
  let ti1 = i(vpi1) / (1 - i(vpi1))
  let lg1 = (tv1 * ti1 - 1) / (tv1 + ti1 + 2)
  let lg1_db = db(lg1)
  let ph1 = 180/pi * cph(lg1)
  meas ac ph1_dc find ph1 at=1
  meas ac ph1_u find ph1 when lg1_db=0
  let d1 = ph1_u - ph1_dc
  let pm_l1_deg = 180 - abs(d1) - (d1 + abs(d1))
  echo MEAS pm_l1_deg $&pm_l1_deg
  let tv2 = -v(EAv2) / v(GPv2)
  let ti2 = i(vpi2) / (1 - i(vpi2))
  let lg2 = (tv2 * ti2 - 1) / (tv2 + ti2 + 2)
  let lg2_db = db(lg2)
  let ph2 = 180/pi * cph(lg2)
  meas ac ph2_dc find ph2 at=1
  meas ac ph2_u find ph2 when lg2_db=0
  let d2 = ph2_u - ph2_dc
  let pm_l2_deg = 180 - abs(d2) - (d2 + abs(d2))
  echo MEAS pm_l2_deg $&pm_l2_deg
  let tv3 = -v(EAv3) / v(GPv3)
  let ti3 = i(vpi3) / (1 - i(vpi3))
  let lg3 = (tv3 * ti3 - 1) / (tv3 + ti3 + 2)
  let lg3_db = db(lg3)
  let ph3 = 180/pi * cph(lg3)
  meas ac ph3_dc find ph3 at=1
  meas ac ph3_u find ph3 when lg3_db=0
  let d3 = ph3_u - ph3_dc
  let pm_l3_deg = 180 - abs(d3) - (d3 + abs(d3))
  echo MEAS pm_l3_deg $&pm_l3_deg
  write
  quit 0
.endc"}
