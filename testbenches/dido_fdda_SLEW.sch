v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N -120 -45 -160 -45 {lab=INP}
N -120 -15 -160 -15 {lab=OUTP}
N -120 15 -160 15 {lab=INN}
N -120 45 -160 45 {lab=OUTN}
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
C {dut_fdda.sym} 0 0 0 0 {name=x1}
C {devices/lab_pin.sym} -160 -45 0 1 {name=l1 sig_type=std_logic lab=INP}
C {devices/lab_pin.sym} -160 -15 0 1 {name=l2 sig_type=std_logic lab=OUTP}
C {devices/lab_pin.sym} -160 15 0 1 {name=l3 sig_type=std_logic lab=INN}
C {devices/lab_pin.sym} -160 45 0 1 {name=l4 sig_type=std_logic lab=OUTN}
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
value="pulse(0 'VDD_V' 10u 10p 10p 20u 40u)"
savecurrent=false}
C {devices/lab_pin.sym} 640 -90 0 0 {name=l11 sig_type=std_logic lab=INP}
C {devices/gnd.sym} 640 90 0 0 {name=g12 lab=0}
C {devices/vsource.sym} 860 0 0 0 {name=Vinn
value="pulse('VDD_V' 0 10u 10p 10p 20u 40u)"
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
C {devices/code_shown.sym} -80 760 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  tran 10n 20u

  * The differential input steps at t = 10 us. Slew rate is taken over the
  * middle 80% of the differential output swing, measured between two points
  * where the output has settled (1 us and 19 us).
  let vout_d = v(OUTP) - v(OUTN)

  meas tran vlo find vout_d at=1u
  meas tran vhi find vout_d at=19u
  let vswing = vhi - vlo
  let v10 = vlo + 0.1 * vswing
  let v90 = vlo + 0.9 * vswing

  meas tran t10 when vout_d=$&v10 rise=1
  meas tran t90 when vout_d=$&v90 rise=1

  * settle to V/us directly -- nothing rescales a measurement afterwards
  let sr_v_per_us = (v90 - v10) / ((t90 - t10) * 1e6)

  echo MEAS sr_v_per_us $&sr_v_per_us
  echo MEAS vswing_v $&vswing

  write
  quit 0
.endc"}
T {unity gain: the second input pair is tied straight to the outputs, so v(OUTP)-v(OUTN) follows v(INP)-v(INN)} -80 -170 0 0 0.3 0.3 {}
T {load} -80 170 0 0 0.3 0.3 {}
