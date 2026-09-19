v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 640 -320 700 -320 {lab=OUT}
N 470 -410 470 -370 {lab=VDD}
N 360 -520 360 -490 {lab=VDD}
N 360 -430 360 -400 {lab=0}
N 310 -320 350 -320 {lab=IN}
N 700 -320 700 -280 {lab=OUT}
N 700 -220 700 -180 {lab=0}
N 620 -290 640 -290 {lab=#net1}
N 530 -410 530 -370 {lab=0}
N 570 -410 570 -400 {lab=0}
N 530 -410 570 -410 {lab=0}
N 360 -520 470 -520 {lab=VDD}
N 470 -520 470 -410 {lab=VDD}
N 360 -290 380 -290 {lab=#net2}
N 290 -580 500 -580 {lab=#net3}
N 660 -580 660 -320 {lab=OUT}
N 580 -580 650 -580 {lab=OUT}
N 200 -580 290 -580 {lab=#net3}
N 240 -480 240 -440 {lab=0}
N 240 -580 240 -540 {lab=#net3}
N 350 -320 380 -320 {lab=IN}
N 220 -320 240 -320 {lab=#net4}
N 200 -320 200 -290 {lab=#net4}
N 200 -230 200 -200 {lab=0}
N 200 -320 220 -320 {lab=#net4}
N 130 -240 130 -210 {lab=#net5}
N 130 -150 130 -120 {lab=0}
N 130 -240 160 -240 {lab=#net5}
N 130 -280 160 -280 {lab=#net3}
N 130 -580 130 -280 {lab=#net3}
N 130 -580 200 -580 {lab=#net3}
N 620 -320 640 -320 {lab=OUT}
N 650 -580 660 -580 {lab=OUT}
N 500 -580 520 -580 {lab=#net3}
N 300 -320 310 -320 {lab=IN}
C {dut_amp.sym} 500 -300 0 0 {name=x1}
C {devices/lab_pin.sym} 340 -320 1 0 {name=p1 sig_type=std_logic lab=IN}
C {devices/lab_pin.sym} 700 -320 0 1 {name=p4 sig_type=std_logic lab=OUT}
C {devices/gnd.sym} 570 -400 0 0 {name=l6 lab=0}
C {devices/vsource.sym} 360 -460 0 0 {name=Vsup value='VDD_V'}
C {devices/lab_pin.sym} 360 -520 0 0 {name=p7 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} 360 -400 0 0 {name=l8 lab=0}
C {devices/vsource.sym} 270 -320 1 1 {name=Vin value="ac 1"}
C {devices/gnd.sym} 200 -200 0 1 {name=l12 lab=0}
C {devices/capa.sym} 700 -250 0 0 {name=Cload
m=1
value='CL_F'
footprint=1206
device="ceramic capacitor"}
C {devices/gnd.sym} 700 -180 0 0 {name=l16 lab=0}
C {devices/code_shown.sym} 780 -590 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  ac dec 40 1 10G

  * open-loop gain [dB], gain-bandwidth product [MHz], phase margin [deg].
  * Phase is measured RELATIVE to its low-frequency value, so an inverting
  * stage -- whose phase starts at 180 deg -- reports the same margin as a
  * non-inverting one. cph is the unwrapped phase, so a sweep that crosses
  * +/-180 deg does not jump.
  let gph_deg = 180/pi * cph(v(OUT))
  meas ac gain_db find vdb(OUT) at=1
  meas ac gbw_hz  when vdb(OUT)=0
  meas ac ph_dc   find gph_deg at=1
  meas ac ph_ugb  find gph_deg when vdb(OUT)=0
  let gbw_mhz = gbw_hz / 1e6
  let pm_deg  = 180 + (ph_ugb - ph_dc)

  echo MEAS gain_db $&gain_db
  echo MEAS gbw_mhz $&gbw_mhz
  echo MEAS pm_deg $&pm_deg

  write
  quit 0
.endc"}
C {noconn.sym} 640 -290 0 1 {name=l1}
C {noconn.sym} 360 -290 0 0 {name=l2}
C {capa.sym} 240 -510 0 1 {name=C1
m=1
value=4G
footprint=1206
device="ceramic capacitor"}
C {devices/gnd.sym} 240 -440 0 1 {name=l4 lab=0}
C {vcvs_limit.sym} 200 -260 0 0 {name=alimit1 gain=1e6 lower_limit=0 upper_limit=1.8}
C {devices/gnd.sym} 130 -120 0 1 {name=l5 lab=0}
C {devices/vsource.sym} 130 -180 0 1 {name=Vcm value='VCM_V'}
C {res.sym} 550 -580 3 0 {name=R1
value=4G
footprint=1206
device=resistor
m=1}
