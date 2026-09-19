v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 320 -320 380 -320 {lab=INP}
N 620 -320 680 -320 {lab=OUT}
N 470 -410 470 -370 {lab=VDD}
N 360 -520 360 -480 {lab=VDD}
N 360 -420 360 -380 {lab=0}
N 260 -320 260 -280 {lab=INP}
N 260 -220 260 -180 {lab=0}
N 680 -320 680 -280 {lab=OUT}
N 680 -220 680 -180 {lab=0}
N 620 -290 640 -290 {lab=#net1}
N 530 -410 530 -370 {lab=0}
N 570 -410 570 -400 {lab=0}
N 530 -410 570 -410 {lab=0}
N 360 -520 470 -520 {lab=VDD}
N 470 -520 470 -410 {lab=VDD}
N 360 -290 380 -290 {lab=#net2}
N 260 -320 280 -320 {lab=INP}
N 280 -320 290 -320 {lab=INP}
N 290 -580 500 -580 {lab=INP}
N 290 -580 290 -320 {lab=INP}
N 650 -580 650 -320 {lab=OUT}
N 560 -580 650 -580 {lab=OUT}
N 290 -320 320 -320 {lab=INP}
N 200 -580 290 -580 {lab=INP}
N 200 -480 200 -440 {lab=0}
N 200 -580 200 -540 {lab=INP}
C {testbenches/dut_amp.sym} 500 -300 0 0 {name=x1}
C {devices/lab_pin.sym} 260 -320 0 0 {name=p1 sig_type=std_logic lab=INP}
C {devices/lab_pin.sym} 680 -320 0 1 {name=p4 sig_type=std_logic lab=OUT}
C {devices/gnd.sym} 570 -400 0 0 {name=l6 lab=0}
C {devices/vsource.sym} 360 -450 0 0 {name=Vsup value='VDD_V'}
C {devices/lab_pin.sym} 360 -520 0 0 {name=p7 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} 360 -380 0 0 {name=l8 lab=0}
C {devices/vsource.sym} 260 -250 0 1 {name=Vinp value="dc 'VCM_V' ac 1"}
C {devices/gnd.sym} 260 -180 0 1 {name=l12 lab=0}
C {devices/capa.sym} 680 -250 0 0 {name=Cload
m=1
value='CL_F'
footprint=1206
device="ceramic capacitor"}
C {devices/gnd.sym} 680 -180 0 0 {name=l16 lab=0}
C {devices/code_shown.sym} 780 -590 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  ac dec 40 1 1G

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
C {ind.sym} 530 -580 1 0 {name=L3
m=1
value=4G
footprint=1206
device=inductor}
C {capa.sym} 200 -510 0 1 {name=C1
m=1
value=4G
footprint=1206
device="ceramic capacitor"}
C {devices/gnd.sym} 200 -440 0 1 {name=l4 lab=0}
