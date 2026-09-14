v {xschem version=3.4.8 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {diso_amp_AC -- differential-input single-ended-output amplifier, AC analysis} 60 -560 0 0 0.6 0.6 {}
T {measures: gain_db [dB], gbw_mhz [MHz], pm_deg [deg]} 60 -535 0 0 0.4 0.4 {}
N 380 -330 320 -330 {}
N 380 -300 320 -300 {}
N 380 -270 320 -270 {}
N 620 -300 680 -300 {}
N 500 -420 500 -460 {}
N 500 -180 500 -140 {}
N 100 -730 100 -770 {}
N 100 -670 100 -630 {}
N 240 -730 240 -770 {}
N 240 -670 240 -630 {}
N 380 -730 380 -770 {}
N 380 -670 380 -630 {}
N 520 -730 520 -770 {}
N 520 -670 520 -630 {}
N 700 -260 700 -300 {}
N 700 -200 700 -160 {}
C {dut_amp.sym} 500 -300 0 0 {name=x1}
C {devices/lab_pin.sym} 320 -330 0 1 {name=p1 sig_type=std_logic lab=INP}
C {devices/lab_pin.sym} 320 -300 0 1 {name=p2 sig_type=std_logic lab=INN}
C {devices/lab_pin.sym} 320 -270 0 1 {name=p3 sig_type=std_logic lab=VB}
C {devices/lab_pin.sym} 680 -300 0 0 {name=p4 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} 500 -460 0 0 {name=p5 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} 500 -140 0 0 {name=l6 lab=0}
C {devices/vsource.sym} 100 -700 0 0 {name=Vsup value='VDD_V'}
C {devices/lab_pin.sym} 100 -770 0 0 {name=p7 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} 100 -630 0 0 {name=l8 lab=0}
C {devices/vsource.sym} 240 -700 0 0 {name=Vbias value='VB_V'}
C {devices/lab_pin.sym} 240 -770 0 0 {name=p9 sig_type=std_logic lab=VB}
C {devices/gnd.sym} 240 -630 0 0 {name=l10 lab=0}
C {devices/vsource.sym} 380 -700 0 0 {name=Vinp value="dc 'VCM_V' ac 0.5"}
C {devices/lab_pin.sym} 380 -770 0 0 {name=p11 sig_type=std_logic lab=INP}
C {devices/gnd.sym} 380 -630 0 0 {name=l12 lab=0}
C {devices/vsource.sym} 520 -700 0 0 {name=Vinn value="dc 'VCM_V' ac -0.5"}
C {devices/lab_pin.sym} 520 -770 0 0 {name=p13 sig_type=std_logic lab=INN}
C {devices/gnd.sym} 520 -630 0 0 {name=l14 lab=0}
C {devices/capa.sym} 700 -230 0 0 {name=Cload
m=1
value='CL_F'
footprint=1206
device="ceramic capacitor"}
C {devices/lab_pin.sym} 700 -300 0 0 {name=p15 sig_type=std_logic lab=OUT}
C {devices/gnd.sym} 700 -160 0 0 {name=l16 lab=0}
C {devices/code_shown.sym} 900 -700 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  ac dec 40 1 1G

  * open-loop gain [dB], gain-bandwidth product [MHz], phase margin [deg]
  let gph_deg = 180/pi * ph(v(OUT))
  meas ac gain_db find vdb(OUT) at=1
  meas ac gbw_hz  when vdb(OUT)=0
  meas ac ph_ugb  find gph_deg when vdb(OUT)=0
  let gbw_mhz = gbw_hz / 1e6
  let pm_deg  = 180 + ph_ugb

  echo MEAS gain_db $&gain_db
  echo MEAS gbw_mhz $&gbw_mhz
  echo MEAS pm_deg $&pm_deg

  write
  quit 0
.endc"}
