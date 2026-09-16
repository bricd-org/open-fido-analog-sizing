v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N -120 -45 -160 -45 {lab=INP}
N -120 -15 -160 -15 {lab=FBP}
N -120 15 -160 15 {lab=INN}
N -120 45 -160 45 {lab=FBN}
N 120 -15 180 -15 {lab=OUTP}
N 120 15 180 15 {lab=OUTN}
N -30 -90 -30 -150 {lab=VDD}
N 30 90 30 150 {lab=0}
N 420 -30 420 -90 {lab=VDD}
N 420 30 420 90 {lab=0}
N 640 -30 640 -90 {lab=INP}
N 640 30 640 90 {lab=0}
N 860 -30 860 -90 {lab=INN}
N 860 30 860 90 {lab=0}
N 0 310 0 250 {lab=OUTP}
N 0 370 0 430 {lab=0}
N 220 310 220 250 {lab=OUTN}
N 220 370 220 430 {lab=0}
N 440 310 440 250 {lab=FBP}
N 440 370 440 430 {lab=OUTP}
N 660 310 660 250 {lab=FBN}
N 660 370 660 430 {lab=OUTN}
N 880 310 880 250 {lab=FBP}
N 880 370 880 430 {lab=0}
N 1100 310 1100 250 {lab=FBN}
N 1100 370 1100 430 {lab=0}
C {dut_fdda.sym} 0 0 0 0 {name=x1}
C {devices/lab_pin.sym} -160 -45 0 1 {name=l1 sig_type=std_logic lab=INP}
C {devices/lab_pin.sym} -160 -15 0 1 {name=l2 sig_type=std_logic lab=FBP}
C {devices/lab_pin.sym} -160 15 0 1 {name=l3 sig_type=std_logic lab=INN}
C {devices/lab_pin.sym} -160 45 0 1 {name=l4 sig_type=std_logic lab=FBN}
C {devices/lab_pin.sym} 180 -15 0 0 {name=l5 sig_type=std_logic lab=OUTP}
C {devices/lab_pin.sym} 180 15 0 0 {name=l6 sig_type=std_logic lab=OUTN}
C {devices/lab_pin.sym} -30 -150 0 0 {name=l7 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} 30 150 0 0 {name=g8 lab=0}
C {devices/vsource.sym} 420 0 0 0 {name=Vsup
value='VDD_V'
savecurrent=false}
C {devices/lab_pin.sym} 420 -90 0 0 {name=l9 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} 420 90 0 0 {name=g10 lab=0}
C {devices/vsource.sym} 640 0 0 0 {name=Vinp
value="dc 'VCM_V' ac 0.5"
savecurrent=false}
C {devices/lab_pin.sym} 640 -90 0 0 {name=l11 sig_type=std_logic lab=INP}
C {devices/gnd.sym} 640 90 0 0 {name=g12 lab=0}
C {devices/vsource.sym} 860 0 0 0 {name=Vinn
value="dc 'VCM_V' ac -0.5"
savecurrent=false}
C {devices/lab_pin.sym} 860 -90 0 0 {name=l13 sig_type=std_logic lab=INN}
C {devices/gnd.sym} 860 90 0 0 {name=g14 lab=0}
C {devices/capa.sym} 0 340 0 0 {name=Clp
m=1
value='CL_F'
footprint=1206
device="ceramic capacitor"}
C {devices/lab_pin.sym} 0 250 0 0 {name=l15 sig_type=std_logic lab=OUTP}
C {devices/gnd.sym} 0 430 0 0 {name=g16 lab=0}
C {devices/capa.sym} 220 340 0 0 {name=Cln
m=1
value='CL_F'
footprint=1206
device="ceramic capacitor"}
C {devices/lab_pin.sym} 220 250 0 0 {name=l17 sig_type=std_logic lab=OUTN}
C {devices/gnd.sym} 220 430 0 0 {name=g18 lab=0}
C {devices/ind.sym} 440 340 0 0 {name=Lfbp
m=1
value=4G
footprint=1206
device=inductor}
C {devices/lab_pin.sym} 440 250 0 0 {name=l19 sig_type=std_logic lab=FBP}
C {devices/lab_pin.sym} 440 430 0 0 {name=l20 sig_type=std_logic lab=OUTP}
C {devices/ind.sym} 660 340 0 0 {name=Lfbn
m=1
value=4G
footprint=1206
device=inductor}
C {devices/lab_pin.sym} 660 250 0 0 {name=l21 sig_type=std_logic lab=FBN}
C {devices/lab_pin.sym} 660 430 0 0 {name=l22 sig_type=std_logic lab=OUTN}
C {devices/capa.sym} 880 340 0 0 {name=Cfbp
m=1
value=4G
footprint=1206
device="ceramic capacitor"}
C {devices/lab_pin.sym} 880 250 0 0 {name=l23 sig_type=std_logic lab=FBP}
C {devices/gnd.sym} 880 430 0 0 {name=g24 lab=0}
C {devices/capa.sym} 1100 340 0 0 {name=Cfbn
m=1
value=4G
footprint=1206
device="ceramic capacitor"}
C {devices/lab_pin.sym} 1100 250 0 0 {name=l25 sig_type=std_logic lab=FBN}
C {devices/gnd.sym} 1100 430 0 0 {name=g26 lab=0}
C {devices/code_shown.sym} -80 760 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  ac dec 20 0.1 100meg

  * The differential input is driven +/-0.5, so its amplitude is exactly 1 and
  * db(v(OUTP)-v(OUTN)) is already the gain. The 4 GH inductors open the
  * feedback at every swept frequency while the 4 GF capacitors hold the
  * second input pair at AC ground, so this is the open-loop response of a
  * circuit whose bias point is nonetheless set by its own loop.
  let vout_dm    = v(OUTP) - v(OUTN)
  let gain_dm_db = db(vout_dm)

  * Phase margin is measured RELATIVE to the low-frequency phase, so a stage
  * that starts inverting reports the same margin as a non-inverting one.
  * cph is the unwrapped phase, so crossing +/-180 deg does not jump.
  let gph_deg = 180/pi * cph(vout_dm)

  meas ac gain_db find gain_dm_db at=0.1
  meas ac gbw_hz  when gain_dm_db=0
  meas ac ph_dc   find gph_deg at=0.1
  meas ac ph_ugb  find gph_deg when gain_dm_db=0
  let gbw_mhz = gbw_hz / 1e6
  let pm_deg  = 180 + (ph_ugb - ph_dc)

  echo MEAS gain_db $&gain_db
  echo MEAS gbw_mhz $&gbw_mhz
  echo MEAS pm_deg $&pm_deg

  write
  quit 0
.endc"}
T {open-loop differential response, with the operating point still set by the DC feedback loop} -80 -170 0 0 0.3 0.3 {}
T {load and DC feedback} -80 170 0 0 0.3 0.3 {}
