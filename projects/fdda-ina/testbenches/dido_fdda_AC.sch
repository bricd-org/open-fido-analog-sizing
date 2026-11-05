v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
C {vsource.sym} -400 0 0 0 {name=Vsup value='VDD_V'}
C {devices/lab_pin.sym} -400 -30 0 1 {name=l1 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} -400 30 0 0 {name=lg2 lab=0}
C {dut_fdda.sym} 0 0 0 0 {name=x1}
C {devices/lab_pin.sym} -160 -30 0 0 {name=l3 sig_type=std_logic lab=PP}
C {devices/lab_pin.sym} -160 -10 0 0 {name=l4 sig_type=std_logic lab=PN}
C {devices/lab_pin.sym} -160 10 0 0 {name=l5 sig_type=std_logic lab=NP}
C {devices/lab_pin.sym} -160 30 0 0 {name=l6 sig_type=std_logic lab=NN}
C {devices/lab_pin.sym} 160 -30 0 1 {name=l7 sig_type=std_logic lab=OP}
C {devices/lab_pin.sym} 160 -10 0 1 {name=l8 sig_type=std_logic lab=ON}
C {devices/lab_pin.sym} -70 -70 0 0 {name=l9 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} -70 70 0 0 {name=lg10 lab=0}
C {ind.sym} -120 260 0 0 {name=LFB1 value=4G}
C {devices/lab_pin.sym} -120 230 0 1 {name=l11 sig_type=std_logic lab=PN}
C {devices/lab_pin.sym} -120 290 0 1 {name=l12 sig_type=std_logic lab=OP}
C {ind.sym} -40 260 0 0 {name=LFB2 value=4G}
C {devices/lab_pin.sym} -40 230 0 1 {name=l13 sig_type=std_logic lab=NN}
C {devices/lab_pin.sym} -40 290 0 1 {name=l14 sig_type=std_logic lab=ON}
C {capa.sym} 40 260 0 0 {name=CFB1 value=4G}
C {devices/lab_pin.sym} 40 230 0 1 {name=l15 sig_type=std_logic lab=PN}
C {devices/gnd.sym} 40 290 0 0 {name=lg16 lab=0}
C {capa.sym} 120 260 0 0 {name=CFB2 value=4G}
C {devices/lab_pin.sym} 120 230 0 1 {name=l17 sig_type=std_logic lab=NN}
C {devices/gnd.sym} 120 290 0 0 {name=lg18 lab=0}
C {capa.sym} 200 260 0 0 {name=CLP value='CL_F'}
C {devices/lab_pin.sym} 200 230 0 1 {name=l19 sig_type=std_logic lab=OP}
C {devices/gnd.sym} 200 290 0 0 {name=lg20 lab=0}
C {capa.sym} 280 260 0 0 {name=CLN value='CL_F'}
C {devices/lab_pin.sym} 280 230 0 1 {name=l21 sig_type=std_logic lab=ON}
C {devices/gnd.sym} 280 290 0 0 {name=lg22 lab=0}
C {vsource.sym} -120 420 0 0 {name=VPP value="dc 'VCM_V' ac 0.5"}
C {devices/lab_pin.sym} -120 390 0 1 {name=l23 sig_type=std_logic lab=PP}
C {devices/gnd.sym} -120 450 0 0 {name=lg24 lab=0}
C {vsource.sym} 0 420 0 0 {name=VNP value="dc 'VCM_V' ac -0.5"}
C {devices/lab_pin.sym} 0 390 0 1 {name=l25 sig_type=std_logic lab=NP}
C {devices/gnd.sym} 0 450 0 0 {name=lg26 lab=0}
C {devices/code_shown.sym} 600 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  ac dec 40 1 1G
  * open-loop differential gain [dB], GBW [MHz], phase margin [deg] (relative to the low-frequency phase)
  let vod = v(OP) - v(ON)
  let vod_db = db(vod)
  let gph_deg = 180/pi * cph(vod)
  meas ac gain_db find vod_db at=1
  meas ac gbw_hz when vod_db=0
  meas ac ph_dc find gph_deg at=1
  meas ac ph_ugb find gph_deg when vod_db=0
  let gbw_mhz = gbw_hz / 1e6
  let pm_deg = 180 + (ph_ugb - ph_dc)
  echo MEAS gain_db $&gain_db
  echo MEAS gbw_mhz $&gbw_mhz
  echo MEAS pm_deg $&pm_deg
  write
  quit 0
.endc"}
