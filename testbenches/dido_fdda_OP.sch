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
value='VCM_V'
savecurrent=false}
C {devices/lab_pin.sym} 640 -90 0 0 {name=l11 sig_type=std_logic lab=INP}
C {devices/gnd.sym} 640 90 0 0 {name=g12 lab=0}
C {devices/vsource.sym} 860 0 0 0 {name=Vinn
value='VCM_V'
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
  op

  * supply current [uA] and power [uW]
  let isup     = abs(i(vsup))
  let isup_ua  = isup * 1e6
  let power_uw = isup * v(VDD) * 1e6

  * Where the outputs actually sit. vout_cm_v is the common-mode feedback
  * loop's whole job, and vout_diff_v is the residual offset it leaves; a
  * circuit whose loop has stopped working still reports a large small-signal
  * gain, so the bias point is bounded outright rather than assumed.
  let vout_cm_v   = (v(OUTP) + v(OUTN)) / 2
  let vout_diff_v = v(OUTP) - v(OUTN)

  echo MEAS isup_ua $&isup_ua
  echo MEAS power_uw $&power_uw
  echo MEAS vout_cm_v $&vout_cm_v
  echo MEAS vout_diff_v $&vout_diff_v

  write
  quit 0
.endc"}
T {quiescent operating point} -80 -170 0 0 0.3 0.3 {}
T {load and DC feedback} -80 170 0 0 0.3 0.3 {}
