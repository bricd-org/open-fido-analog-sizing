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
C {dut_fdota.sym} 0 0 0 0 {name=x1}
C {devices/lab_pin.sym} -160 -10 0 0 {name=l3 sig_type=std_logic lab=INP}
C {devices/lab_pin.sym} -160 10 0 0 {name=l4 sig_type=std_logic lab=INN}
C {devices/lab_pin.sym} 160 -10 0 1 {name=l5 sig_type=std_logic lab=OUTP}
C {devices/lab_pin.sym} 160 10 0 1 {name=l6 sig_type=std_logic lab=OUTN}
C {devices/lab_pin.sym} -70 -50 0 0 {name=l7 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} -70 50 0 0 {name=lg8 lab=0}
C {vsource.sym} -120 260 0 0 {name=Vfp value="dc 0 ac 0.5"}
C {devices/lab_pin.sym} -120 230 0 1 {name=l9 sig_type=std_logic lab=INP}
C {devices/lab_pin.sym} -120 290 0 1 {name=l10 sig_type=std_logic lab=OUTN}
C {vsource.sym} 0 260 0 0 {name=Vfn value="dc 0 ac -0.5"}
C {devices/lab_pin.sym} 0 230 0 1 {name=l11 sig_type=std_logic lab=INN}
C {devices/lab_pin.sym} 0 290 0 1 {name=l12 sig_type=std_logic lab=OUTP}
C {capa.sym} 120 260 0 0 {name=CLP value='CL_F'}
C {devices/lab_pin.sym} 120 230 0 1 {name=l13 sig_type=std_logic lab=OUTP}
C {devices/gnd.sym} 120 290 0 0 {name=lg14 lab=0}
C {capa.sym} 240 260 0 0 {name=CLN value='CL_F'}
C {devices/lab_pin.sym} 240 230 0 1 {name=l15 sig_type=std_logic lab=OUTN}
C {devices/gnd.sym} 240 290 0 0 {name=lg16 lab=0}
C {devices/code_shown.sym} 900 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  ac dec 50 0.1 1g
  * open-loop differential gain A = v(OUTP,OUTN)/v(INP,INN); the margin from its
  * low-frequency phase, folded into (-180, 180]
  let ad = (v(OUTP) - v(OUTN)) / (v(INP) - v(INN))
  let ad_db = db(ad)
  let gph = 180/pi * cph(ad)
  meas ac gain_db find ad_db at=1
  meas ac gbw_hz when ad_db=0
  meas ac ph_dc find gph at=1
  meas ac ph_u find gph when ad_db=0
  let gbw_mhz = gbw_hz / 1e6
  let pm = 180 + (ph_u - ph_dc)
  let pm_deg = pm - 360 * floor((pm + 180) / 360)
  echo MEAS gain_db $&gain_db
  echo MEAS gbw_mhz $&gbw_mhz
  echo MEAS pm_deg $&pm_deg
  write
  quit 0
.endc"}
