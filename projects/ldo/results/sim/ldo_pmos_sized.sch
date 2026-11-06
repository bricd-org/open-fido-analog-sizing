v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
C {sky130_fd_pr/pfet_01v8.sym} 0 0 0 0 {name=M3
L=0.9
W=1.75349
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 20 30 0 1 {name=l1 sig_type=std_logic lab=N1}
C {devices/lab_pin.sym} -20 0 0 0 {name=l2 sig_type=std_logic lab=N1}
C {devices/lab_pin.sym} 20 -30 0 1 {name=l3 sig_type=std_logic lab=VIN}
C {devices/lab_pin.sym} 20 0 0 1 {name=l4 sig_type=std_logic lab=VIN}
C {sky130_fd_pr/nfet_01v8_lvt.sym} 0 140 0 0 {name=M1
L=0.5
W=0.852073
nf=1
mult=1
model=nfet_01v8_lvt
spiceprefix=X}
C {devices/lab_pin.sym} 20 110 0 1 {name=l5 sig_type=std_logic lab=N1}
C {devices/lab_pin.sym} -20 140 0 0 {name=l6 sig_type=std_logic lab=FB}
C {devices/lab_pin.sym} 20 170 0 1 {name=l7 sig_type=std_logic lab=TAIL}
C {devices/lab_pin.sym} 20 140 0 1 {name=l8 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/pfet_01v8.sym} 260 0 0 1 {name=M4
L=0.9
W=1.75349
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 240 30 0 0 {name=l9 sig_type=std_logic lab=GATE}
C {devices/lab_pin.sym} 280 0 0 1 {name=l10 sig_type=std_logic lab=N1}
C {devices/lab_pin.sym} 240 -30 0 0 {name=l11 sig_type=std_logic lab=VIN}
C {devices/lab_pin.sym} 240 0 0 0 {name=l12 sig_type=std_logic lab=VIN}
C {sky130_fd_pr/nfet_01v8_lvt.sym} 260 140 0 1 {name=M2
L=0.5
W=0.852073
nf=1
mult=1
model=nfet_01v8_lvt
spiceprefix=X}
C {devices/lab_pin.sym} 240 110 0 0 {name=l13 sig_type=std_logic lab=GATE}
C {devices/lab_pin.sym} 280 140 0 1 {name=l14 sig_type=std_logic lab=VREF}
C {devices/lab_pin.sym} 240 170 0 0 {name=l15 sig_type=std_logic lab=TAIL}
C {devices/lab_pin.sym} 240 140 0 0 {name=l16 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 110 280 0 0 {name=M5
L=0.7
W=0.850748
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 130 250 0 1 {name=l17 sig_type=std_logic lab=TAIL}
C {devices/lab_pin.sym} 90 280 0 0 {name=l18 sig_type=std_logic lab=VB}
C {devices/lab_pin.sym} 130 310 0 1 {name=l19 sig_type=std_logic lab=VSS}
C {devices/lab_pin.sym} 130 280 0 1 {name=l20 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/pfet_01v8.sym} 460 0 0 0 {name=MP
L=0.16
W=740.191
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 480 30 0 1 {name=l21 sig_type=std_logic lab=VOUT}
C {devices/lab_pin.sym} 440 0 0 0 {name=l22 sig_type=std_logic lab=GATE}
C {devices/lab_pin.sym} 480 -30 0 1 {name=l23 sig_type=std_logic lab=VIN}
C {devices/lab_pin.sym} 480 0 0 1 {name=l24 sig_type=std_logic lab=VIN}
C {vsource.sym} 20 340 0 0 {name=V1 value=0.76128}
C {devices/lab_pin.sym} 20 310 0 1 {name=l25 sig_type=std_logic lab=VB}
C {devices/lab_pin.sym} 20 370 0 1 {name=l26 sig_type=std_logic lab=VSS}
N 20 30 20 110 {lab=N1}
N 240 30 240 110 {lab=GATE}
N 20 170 20 210 {lab=TAIL}
N 20 210 130 210 {lab=TAIL}
N 240 170 240 210 {lab=TAIL}
N 240 210 130 210 {lab=TAIL}
N 130 210 130 250 {lab=TAIL}
C {devices/ipin.sym} -80 480 0 0 {name=p27 lab=VREF}
C {devices/ipin.sym} 60 480 0 0 {name=p28 lab=FB}
C {devices/opin.sym} 200 480 0 0 {name=p29 lab=VOUT}
C {devices/iopin.sym} 340 480 0 0 {name=p30 lab=VIN}
C {devices/iopin.sym} 480 480 0 0 {name=p31 lab=VSS}
