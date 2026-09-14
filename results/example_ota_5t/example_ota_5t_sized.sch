v {xschem version=3.4.8 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {EXAMPLE -- 5-transistor OTA (circuit only).\nPorts, devices and default sizes only: no sources, no stimuli, no\nsimulator directives -- those live in the testbenches.} 60 -560 0 0 0.6 0.6 {}
N 320 -280 320 -370 {}
N 620 -280 620 -370 {}
N 320 -220 320 -190 {}
N 320 -190 470 -190 {}
N 470 -190 620 -190 {}
N 620 -190 620 -220 {}
N 470 -190 470 -150 {}
N 280 -250 220 -250 {}
N 580 -250 520 -250 {}
N 280 -400 220 -400 {}
N 580 -400 520 -400 {}
N 430 -120 370 -120 {}
N 620 -330 700 -330 {}
N 320 -430 320 -470 {}
N 620 -430 620 -470 {}
N 320 -400 380 -400 {}
N 620 -400 680 -400 {}
N 320 -250 380 -250 {}
N 620 -250 680 -250 {}
N 470 -120 530 -120 {}
N 470 -90 470 -50 {}
C {sky130_fd_pr/pfet_01v8.sym} 300 -400 0 0 {name=M3
L=1
W=8
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {sky130_fd_pr/pfet_01v8.sym} 600 -400 0 0 {name=M4
L=1
W=8
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {sky130_fd_pr/nfet_01v8.sym} 300 -250 0 0 {name=M1
L=0.5
W=24
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {sky130_fd_pr/nfet_01v8.sym} 600 -250 0 0 {name=M2
L=0.5
W=24
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {sky130_fd_pr/nfet_01v8.sym} 450 -120 0 0 {name=M5
L=1
W=24
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {devices/lab_wire.sym} 320 -330 0 0 {name=p1 sig_type=std_logic lab=n1}
C {devices/lab_wire.sym} 620 -330 0 0 {name=p2 sig_type=std_logic lab=out}
C {devices/lab_wire.sym} 470 -190 0 0 {name=p3 sig_type=std_logic lab=tail}
C {devices/ipin.sym} 220 -250 0 1 {name=P4 lab=inp}
C {devices/ipin.sym} 520 -250 0 1 {name=P5 lab=inn}
C {devices/lab_pin.sym} 220 -400 0 1 {name=p6 sig_type=std_logic lab=n1}
C {devices/lab_pin.sym} 520 -400 0 1 {name=p7 sig_type=std_logic lab=n1}
C {devices/ipin.sym} 370 -120 0 1 {name=P8 lab=vb}
C {devices/opin.sym} 700 -330 0 0 {name=P9 lab=out}
C {devices/iopin.sym} 320 -470 0 0 {name=P10 lab=VDD}
C {devices/lab_pin.sym} 620 -470 0 0 {name=p11 sig_type=std_logic lab=VDD}
C {devices/lab_pin.sym} 380 -400 0 0 {name=p12 sig_type=std_logic lab=VDD}
C {devices/lab_pin.sym} 680 -400 0 0 {name=p13 sig_type=std_logic lab=VDD}
C {devices/lab_pin.sym} 380 -250 0 0 {name=p14 sig_type=std_logic lab=VSS}
C {devices/lab_pin.sym} 680 -250 0 0 {name=p15 sig_type=std_logic lab=VSS}
C {devices/lab_pin.sym} 530 -120 0 0 {name=p16 sig_type=std_logic lab=VSS}
C {devices/iopin.sym} 470 -50 0 0 {name=P17 lab=VSS}
