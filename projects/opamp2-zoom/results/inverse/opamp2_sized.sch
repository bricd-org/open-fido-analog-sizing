v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
C {sky130_fd_pr/pfet_01v8.sym} 0 0 0 0 {name=MB
L=0.7
W=0.974618
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 20 30 0 1 {name=l1 sig_type=std_logic lab=NB}
C {devices/lab_pin.sym} -20 0 0 0 {name=l2 sig_type=std_logic lab=NB}
C {devices/lab_pin.sym} 20 -30 0 1 {name=l3 sig_type=std_logic lab=VDD}
C {devices/lab_pin.sym} 20 0 0 1 {name=l4 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 260 0 0 0 {name=MT
L=0.7
W=1.9422
nf=2
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 280 30 0 1 {name=l5 sig_type=std_logic lab=TAIL}
C {devices/lab_pin.sym} 240 0 0 0 {name=l6 sig_type=std_logic lab=NB}
C {devices/lab_pin.sym} 280 -30 0 1 {name=l7 sig_type=std_logic lab=VDD}
C {devices/lab_pin.sym} 280 0 0 1 {name=l8 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 520 0 0 0 {name=M7
L=0.7
W=2.19227
nf=2
mult=2
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 540 30 0 1 {name=l9 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} 500 0 0 0 {name=l10 sig_type=std_logic lab=NB}
C {devices/lab_pin.sym} 540 -30 0 1 {name=l11 sig_type=std_logic lab=VDD}
C {devices/lab_pin.sym} 540 0 0 1 {name=l12 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 780 0 0 0 {name=M1
L=0.19
W=2.49148
nf=2
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 800 30 0 1 {name=l13 sig_type=std_logic lab=N1}
C {devices/lab_pin.sym} 760 0 0 0 {name=l14 sig_type=std_logic lab=INN}
C {devices/lab_pin.sym} 800 -30 0 1 {name=l15 sig_type=std_logic lab=TAIL}
C {devices/lab_pin.sym} 800 0 0 1 {name=l16 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 1040 0 0 0 {name=M2
L=0.19
W=2.49148
nf=2
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 1060 30 0 1 {name=l17 sig_type=std_logic lab=N2}
C {devices/lab_pin.sym} 1020 0 0 0 {name=l18 sig_type=std_logic lab=INP}
C {devices/lab_pin.sym} 1060 -30 0 1 {name=l19 sig_type=std_logic lab=TAIL}
C {devices/lab_pin.sym} 1060 0 0 1 {name=l20 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 0 200 0 0 {name=M3
L=0.6
W=0.426391
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 20 170 0 1 {name=l21 sig_type=std_logic lab=N1}
C {devices/lab_pin.sym} -20 200 0 0 {name=l22 sig_type=std_logic lab=N1}
C {devices/lab_pin.sym} 20 230 0 1 {name=l23 sig_type=std_logic lab=VSS}
C {devices/lab_pin.sym} 20 200 0 1 {name=l24 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 260 200 0 0 {name=M4
L=0.6
W=0.426391
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 280 170 0 1 {name=l25 sig_type=std_logic lab=N2}
C {devices/lab_pin.sym} 240 200 0 0 {name=l26 sig_type=std_logic lab=N1}
C {devices/lab_pin.sym} 280 230 0 1 {name=l27 sig_type=std_logic lab=VSS}
C {devices/lab_pin.sym} 280 200 0 1 {name=l28 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 520 200 0 0 {name=M6
L=0.3
W=1.62142
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 540 170 0 1 {name=l29 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} 500 200 0 0 {name=l30 sig_type=std_logic lab=N2}
C {devices/lab_pin.sym} 540 230 0 1 {name=l31 sig_type=std_logic lab=VSS}
C {devices/lab_pin.sym} 540 200 0 1 {name=l32 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/res_xhigh_po_1p41.sym} 780 200 0 0 {name=RZ
W=1.41
L=60.193
model=res_xhigh_po_1p41
spiceprefix=X
mult=1}
C {devices/lab_pin.sym} 780 170 0 1 {name=l33 sig_type=std_logic lab=N2}
C {devices/lab_pin.sym} 780 230 0 1 {name=l34 sig_type=std_logic lab=NZ}
C {devices/lab_pin.sym} 760 200 0 0 {name=l35 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1040 200 0 0 {name=CC
model=cap_mim_m3_1
W=8.148
L=8.148
MF=1
spiceprefix=X}
C {devices/lab_pin.sym} 1040 170 0 1 {name=l36 sig_type=std_logic lab=NZ}
C {devices/lab_pin.sym} 1040 230 0 1 {name=l37 sig_type=std_logic lab=OUT}
C {isource.sym} 0 400 0 0 {name=IB value=2.97999e-06}
C {devices/lab_pin.sym} 0 370 0 1 {name=l38 sig_type=std_logic lab=NB}
C {devices/lab_pin.sym} 0 430 0 1 {name=l39 sig_type=std_logic lab=VSS}
C {devices/ipin.sym} -80 900 0 0 {name=p40 lab=INP}
C {devices/ipin.sym} 60 900 0 0 {name=p41 lab=INN}
C {devices/opin.sym} 200 900 0 0 {name=p42 lab=OUT}
C {devices/iopin.sym} 340 900 0 0 {name=p43 lab=VDD}
C {devices/iopin.sym} 480 900 0 0 {name=p44 lab=VSS}
