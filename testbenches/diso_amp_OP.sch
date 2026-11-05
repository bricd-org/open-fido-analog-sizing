v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 620 -290 680 -290 {lab=OUT}
N 470 -410 470 -370 {lab=VDD}
N 340 -520 340 -480 {lab=VDD}
N 340 -420 340 -380 {lab=0}
N 250 -320 250 -280 {lab=INP}
N 250 -220 250 -180 {lab=0}
N 340 -290 340 -250 {lab=INN}
N 340 -190 340 -150 {lab=0}
N 680 -290 680 -280 {lab=OUT}
N 680 -220 680 -180 {lab=0}
N 620 -320 640 -320 {lab=#net1}
N 530 -410 530 -370 {lab=0}
N 570 -410 570 -400 {lab=0}
N 530 -410 570 -410 {lab=0}
N 340 -520 470 -520 {lab=VDD}
N 470 -520 470 -410 {lab=VDD}
N 250 -320 380 -320 {lab=INP}
N 340 -290 380 -290 {lab=INN}
C {dut_amp.sym} 500 -300 0 0 {name=x1}
C {devices/vsource.sym} 250 -250 0 1 {name=Vinp value='VCM_V'}
C {devices/vsource.sym} 340 -220 0 0 {name=Vinn value='VCM_V'}
C {devices/code_shown.sym} 780 -510 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  op

  * supply current [uA], supply power [uW], output operating point [V]
  let isup    = abs(i(vsup))
  let isup_ua = isup * 1e6
  let power_uw = isup * v(VDD) * 1e6
  let vout_v  = v(OUT)

  echo MEAS isup_ua $&isup_ua
  echo MEAS power_uw $&power_uw
  echo MEAS vout_v $&vout_v

  write
  quit 0
.endc"}
C {devices/lab_pin.sym} 250 -320 0 0 {name=p1 sig_type=std_logic lab=INP}
C {devices/lab_pin.sym} 340 -290 0 0 {name=p2 sig_type=std_logic lab=INN}
C {devices/lab_pin.sym} 680 -290 0 1 {name=p4 sig_type=std_logic lab=OUT}
C {devices/gnd.sym} 570 -400 0 0 {name=l6 lab=0}
C {devices/lab_pin.sym} 340 -520 0 0 {name=p3 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} 340 -380 0 0 {name=l1 lab=0}
C {devices/gnd.sym} 250 -180 0 1 {name=l2 lab=0}
C {devices/gnd.sym} 340 -150 0 0 {name=l3 lab=0}
C {devices/capa.sym} 680 -250 0 0 {name=Cload
m=1
value='CL_F'
footprint=1206
device="ceramic capacitor"}
C {devices/gnd.sym} 680 -180 0 0 {name=l16 lab=0}
C {noconn.sym} 640 -320 0 1 {name=l4}
C {devices/vsource.sym} 340 -450 0 0 {name=Vsup value='VDD_V'}
