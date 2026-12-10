v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 0 0 0 0 {name=MMIR1
L=5
W=12.3209
nf=2
mult=1
model=pfet_g5v0d10v5
spiceprefix=X}
C {devices/lab_pin.sym} 20 30 0 1 {name=l1 sig_type=std_logic lab=IB}
C {devices/lab_pin.sym} -20 0 0 0 {name=l2 sig_type=std_logic lab=IB}
C {devices/lab_pin.sym} 20 -30 0 1 {name=l3 sig_type=std_logic lab=VDD}
C {devices/lab_pin.sym} 20 0 0 1 {name=l4 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 330 0 0 0 {name=MMIR2
L=5
W=3.27726
nf=1
mult=1
model=pfet_g5v0d10v5
spiceprefix=X}
C {devices/lab_pin.sym} 350 30 0 1 {name=l5 sig_type=std_logic lab=VT}
C {devices/lab_pin.sym} 310 0 0 0 {name=l6 sig_type=std_logic lab=IB}
C {devices/lab_pin.sym} 350 -30 0 1 {name=l7 sig_type=std_logic lab=VDD}
C {devices/lab_pin.sym} 350 0 0 1 {name=l8 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 800 0 0 0 {name=MMIR3
L=5
W=4.87857
nf=1
mult=1
model=pfet_g5v0d10v5
spiceprefix=X}
C {devices/lab_pin.sym} 820 30 0 1 {name=l9 sig_type=std_logic lab=VOUT}
C {devices/lab_pin.sym} 780 0 0 0 {name=l10 sig_type=std_logic lab=IB}
C {devices/lab_pin.sym} 820 -30 0 1 {name=l11 sig_type=std_logic lab=VDD}
C {devices/lab_pin.sym} 820 0 0 1 {name=l12 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 200 160 0 0 {name=MDL
L=1.5
W=45.664
nf=6
mult=1
model=pfet_g5v0d10v5
spiceprefix=X}
C {devices/lab_pin.sym} 220 190 0 1 {name=l13 sig_type=std_logic lab=VL}
C {devices/lab_pin.sym} 180 160 0 0 {name=l14 sig_type=std_logic lab=INN}
C {devices/lab_pin.sym} 220 130 0 1 {name=l15 sig_type=std_logic lab=VT}
C {devices/lab_pin.sym} 220 160 0 1 {name=l16 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 460 160 0 1 {name=MDR
L=1.5
W=45.664
nf=6
mult=1
model=pfet_g5v0d10v5
spiceprefix=X}
C {devices/lab_pin.sym} 440 190 0 0 {name=l17 sig_type=std_logic lab=VR}
C {devices/lab_pin.sym} 480 160 0 1 {name=l18 sig_type=std_logic lab=INP}
C {devices/lab_pin.sym} 440 130 0 0 {name=l19 sig_type=std_logic lab=VT}
C {devices/lab_pin.sym} 440 160 0 0 {name=l20 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 200 320 0 0 {name=MMIRL
L=3
W=36.1385
nf=4
mult=1
model=nfet_g5v0d10v5
spiceprefix=X}
C {devices/lab_pin.sym} 220 290 0 1 {name=l21 sig_type=std_logic lab=VL}
C {devices/lab_pin.sym} 180 320 0 0 {name=l22 sig_type=std_logic lab=VL}
C {devices/lab_pin.sym} 220 350 0 1 {name=l23 sig_type=std_logic lab=VSS}
C {devices/lab_pin.sym} 220 320 0 1 {name=l24 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 460 320 0 1 {name=MMIRR
L=3
W=36.1385
nf=4
mult=1
model=nfet_g5v0d10v5
spiceprefix=X}
C {devices/lab_pin.sym} 440 290 0 0 {name=l25 sig_type=std_logic lab=VR}
C {devices/lab_pin.sym} 480 320 0 1 {name=l26 sig_type=std_logic lab=VL}
C {devices/lab_pin.sym} 440 350 0 0 {name=l27 sig_type=std_logic lab=VSS}
C {devices/lab_pin.sym} 440 320 0 0 {name=l28 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 800 320 0 0 {name=MO
L=1.2
W=2.92356
nf=1
mult=1
model=nfet_g5v0d10v5
spiceprefix=X}
C {devices/lab_pin.sym} 820 290 0 1 {name=l29 sig_type=std_logic lab=VOUT}
C {devices/lab_pin.sym} 780 320 0 0 {name=l30 sig_type=std_logic lab=VR}
C {devices/lab_pin.sym} 820 350 0 1 {name=l31 sig_type=std_logic lab=VSS}
C {devices/lab_pin.sym} 820 320 0 1 {name=l32 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/res_xhigh_po_1p41.sym} 620 240 0 0 {name=R1
W=1.41
L=75.346
model=res_xhigh_po_1p41
spiceprefix=X
mult=1}
C {devices/lab_pin.sym} 620 210 0 1 {name=l33 sig_type=std_logic lab=CZ}
C {devices/lab_pin.sym} 620 270 0 1 {name=l34 sig_type=std_logic lab=VR}
C {devices/lab_pin.sym} 600 240 0 0 {name=l35 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/cap_mim_m3_1.sym} 700 160 0 0 {name=C1
model=cap_mim_m3_1
W=23.231
L=23.231
MF=1
spiceprefix=X}
C {devices/lab_pin.sym} 700 130 0 1 {name=l36 sig_type=std_logic lab=CZ}
C {devices/lab_pin.sym} 700 190 0 1 {name=l37 sig_type=std_logic lab=VOUT}
C {devices/ipin.sym} -80 500 0 0 {name=p38 lab=INP}
C {devices/ipin.sym} 80 500 0 0 {name=p39 lab=INN}
C {devices/opin.sym} 240 500 0 0 {name=p40 lab=VOUT}
C {devices/iopin.sym} 400 500 0 0 {name=p41 lab=IB}
C {devices/iopin.sym} 560 500 0 0 {name=p42 lab=VDD}
C {devices/iopin.sym} 720 500 0 0 {name=p43 lab=VSS}
