v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
C {sky130_fd_pr/nfet_01v8_lvt.sym} 0 0 0 0 {name=M1
L=0.5
W=1.07483
nf=1
mult=1
model=nfet_01v8_lvt
spiceprefix=X}
C {devices/lab_pin.sym} 20 -30 0 1 {name=l1 sig_type=std_logic lab=N1}
C {devices/lab_pin.sym} -20 0 0 0 {name=l2 sig_type=std_logic lab=FB}
C {devices/lab_pin.sym} 20 30 0 1 {name=l3 sig_type=std_logic lab=TAIL}
C {devices/lab_pin.sym} 20 0 0 1 {name=l4 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8_lvt.sym} 260 0 0 0 {name=M2
L=0.5
W=1.07483
nf=1
mult=1
model=nfet_01v8_lvt
spiceprefix=X}
C {devices/lab_pin.sym} 280 -30 0 1 {name=l5 sig_type=std_logic lab=GATE}
C {devices/lab_pin.sym} 240 0 0 0 {name=l6 sig_type=std_logic lab=VREF}
C {devices/lab_pin.sym} 280 30 0 1 {name=l7 sig_type=std_logic lab=TAIL}
C {devices/lab_pin.sym} 280 0 0 1 {name=l8 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/pfet_01v8.sym} 520 0 0 0 {name=M3
L=1
W=5.42379
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 540 30 0 1 {name=l9 sig_type=std_logic lab=N1}
C {devices/lab_pin.sym} 500 0 0 0 {name=l10 sig_type=std_logic lab=N1}
C {devices/lab_pin.sym} 540 -30 0 1 {name=l11 sig_type=std_logic lab=VIN}
C {devices/lab_pin.sym} 540 0 0 1 {name=l12 sig_type=std_logic lab=VIN}
C {sky130_fd_pr/pfet_01v8.sym} 780 0 0 0 {name=M4
L=1
W=5.42379
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 800 30 0 1 {name=l13 sig_type=std_logic lab=GATE}
C {devices/lab_pin.sym} 760 0 0 0 {name=l14 sig_type=std_logic lab=N1}
C {devices/lab_pin.sym} 800 -30 0 1 {name=l15 sig_type=std_logic lab=VIN}
C {devices/lab_pin.sym} 800 0 0 1 {name=l16 sig_type=std_logic lab=VIN}
C {sky130_fd_pr/nfet_01v8.sym} 0 200 0 0 {name=M5
L=0.4
W=1.09574
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 20 170 0 1 {name=l17 sig_type=std_logic lab=TAIL}
C {devices/lab_pin.sym} -20 200 0 0 {name=l18 sig_type=std_logic lab=VB}
C {devices/lab_pin.sym} 20 230 0 1 {name=l19 sig_type=std_logic lab=VSS}
C {devices/lab_pin.sym} 20 200 0 1 {name=l20 sig_type=std_logic lab=VSS}
C {vsource.sym} 260 200 0 0 {name=V1 value=0.762616}
C {devices/lab_pin.sym} 260 170 0 1 {name=l21 sig_type=std_logic lab=VB}
C {devices/lab_pin.sym} 260 230 0 1 {name=l22 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/pfet_01v8.sym} 520 200 0 0 {name=MP
L=0.16
W=804.37
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 540 230 0 1 {name=l23 sig_type=std_logic lab=VOUT}
C {devices/lab_pin.sym} 500 200 0 0 {name=l24 sig_type=std_logic lab=GATE}
C {devices/lab_pin.sym} 540 170 0 1 {name=l25 sig_type=std_logic lab=VIN}
C {devices/lab_pin.sym} 540 200 0 1 {name=l26 sig_type=std_logic lab=VIN}
C {devices/ipin.sym} 780 200 0 0 {name=p27 lab=VREF}
C {devices/ipin.sym} 0 400 0 0 {name=p28 lab=FB}
C {devices/opin.sym} 260 400 0 0 {name=p29 lab=VOUT}
C {devices/iopin.sym} 520 400 0 0 {name=p30 lab=VIN}
C {devices/iopin.sym} 780 400 0 0 {name=p31 lab=VSS}
