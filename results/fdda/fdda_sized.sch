v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 20 30 20 80 {lab=TAIL_P}
N -20 0 -60 0 {lab=V_B1}
N 20 -30 20 -80 {lab=VDD}
N 20 0 70 0 {lab=VDD}
N 240 30 240 80 {lab=FOLD_N}
N 200 0 160 0 {lab=V_PP}
N 240 -30 240 -80 {lab=TAIL_P}
N 240 0 290 0 {lab=VDD}
N 460 30 460 80 {lab=FOLD_P}
N 420 0 380 0 {lab=V_PN}
N 460 -30 460 -80 {lab=TAIL_P}
N 460 0 510 0 {lab=VDD}
N 680 30 680 80 {lab=FOLD_P}
N 640 0 600 0 {lab=V_NP}
N 680 -30 680 -80 {lab=TAIL_N}
N 680 0 730 0 {lab=VDD}
N 900 30 900 80 {lab=FOLD_N}
N 860 0 820 0 {lab=V_NN}
N 900 -30 900 -80 {lab=TAIL_N}
N 900 0 950 0 {lab=VDD}
N 1120 30 1120 80 {lab=TAIL_N}
N 1080 0 1040 0 {lab=V_B1}
N 1120 -30 1120 -80 {lab=VDD}
N 1120 0 1170 0 {lab=VDD}
N 20 330 20 380 {lab=CASC_N}
N -20 300 -60 300 {lab=V_CMFB}
N 20 270 20 220 {lab=VDD}
N 20 300 70 300 {lab=VDD}
N 240 330 240 380 {lab=CASC_P}
N 200 300 160 300 {lab=V_CMFB}
N 240 270 240 220 {lab=VDD}
N 240 300 290 300 {lab=VDD}
N 460 330 460 380 {lab=V_ON}
N 420 300 380 300 {lab=V_B4}
N 460 270 460 220 {lab=CASC_N}
N 460 300 510 300 {lab=VDD}
N 680 330 680 380 {lab=V_OP}
N 640 300 600 300 {lab=V_B4}
N 680 270 680 220 {lab=CASC_P}
N 680 300 730 300 {lab=VDD}
N 20 570 20 520 {lab=V_ON}
N -20 600 -60 600 {lab=V_B3}
N 20 630 20 680 {lab=FOLD_N}
N 20 600 70 600 {lab=VSS}
N 240 570 240 520 {lab=V_OP}
N 200 600 160 600 {lab=V_B3}
N 240 630 240 680 {lab=FOLD_P}
N 240 600 290 600 {lab=VSS}
N 460 570 460 520 {lab=FOLD_N}
N 420 600 380 600 {lab=V_B2}
N 460 630 460 680 {lab=VSS}
N 460 600 510 600 {lab=VSS}
N 680 570 680 520 {lab=FOLD_P}
N 640 600 600 600 {lab=V_B2}
N 680 630 680 680 {lab=VSS}
N 680 600 730 600 {lab=VSS}
N 20 870 20 820 {lab=CM_D1}
N -20 900 -60 900 {lab=V_OP}
N 20 930 20 980 {lab=CM_TL1}
N 20 900 70 900 {lab=VSS}
N 240 870 240 820 {lab=V_CMFB}
N 200 900 160 900 {lab=V_CM}
N 240 930 240 980 {lab=CM_TL1}
N 240 900 290 900 {lab=VSS}
N 460 870 460 820 {lab=CM_D2}
N 420 900 380 900 {lab=V_ON}
N 460 930 460 980 {lab=CM_TL2}
N 460 900 510 900 {lab=VSS}
N 680 870 680 820 {lab=V_CMFB}
N 640 900 600 900 {lab=V_CM}
N 680 930 680 980 {lab=CM_TL2}
N 680 900 730 900 {lab=VSS}
N 900 870 900 820 {lab=CM_TL1}
N 860 900 820 900 {lab=V_B2}
N 900 930 900 980 {lab=VSS}
N 900 900 950 900 {lab=VSS}
N 1120 870 1120 820 {lab=CM_TL2}
N 1080 900 1040 900 {lab=V_B2}
N 1120 930 1120 980 {lab=VSS}
N 1120 900 1170 900 {lab=VSS}
N 20 1230 20 1280 {lab=CM_D1}
N -20 1200 -60 1200 {lab=CM_D1}
N 20 1170 20 1120 {lab=VDD}
N 20 1200 70 1200 {lab=VDD}
N 240 1230 240 1280 {lab=V_CMFB}
N 200 1200 160 1200 {lab=V_CMFB}
N 240 1170 240 1120 {lab=VDD}
N 240 1200 290 1200 {lab=VDD}
N 460 1230 460 1280 {lab=CM_D2}
N 420 1200 380 1200 {lab=CM_D2}
N 460 1170 460 1120 {lab=VDD}
N 460 1200 510 1200 {lab=VDD}
N 0 1470 0 1420 {lab=V_B1}
N 0 1530 0 1580 {lab=VSS}
N 220 1470 220 1420 {lab=V_B2}
N 220 1530 220 1580 {lab=VSS}
N 440 1470 440 1420 {lab=V_B3}
N 440 1530 440 1580 {lab=VSS}
N 660 1470 660 1420 {lab=V_B4}
N 660 1530 660 1580 {lab=VSS}
N 880 1470 880 1420 {lab=V_CM}
N 880 1530 880 1580 {lab=VSS}
C {sky130_fd_pr/pfet_01v8.sym} 0 0 0 0 {name=MP11
L=0.3
W=5.28086
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 20 80 0 0 {name=l1 sig_type=std_logic lab=TAIL_P}
C {devices/lab_pin.sym} -60 0 0 1 {name=l2 sig_type=std_logic lab=V_B1}
C {devices/iopin.sym} 20 -80 0 0 {name=P_VDD lab=VDD}
C {devices/lab_pin.sym} 70 0 0 0 {name=l4 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 220 0 0 0 {name=MP1
L=0.3
W=135.567
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 240 80 0 0 {name=l5 sig_type=std_logic lab=FOLD_N}
C {devices/ipin.sym} 160 0 0 1 {name=P_V_PP lab=V_PP}
C {devices/lab_pin.sym} 240 -80 0 0 {name=l7 sig_type=std_logic lab=TAIL_P}
C {devices/lab_pin.sym} 290 0 0 0 {name=l8 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 440 0 0 0 {name=MP2
L=0.3
W=135.567
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 460 80 0 0 {name=l9 sig_type=std_logic lab=FOLD_P}
C {devices/ipin.sym} 380 0 0 1 {name=P_V_PN lab=V_PN}
C {devices/lab_pin.sym} 460 -80 0 0 {name=l11 sig_type=std_logic lab=TAIL_P}
C {devices/lab_pin.sym} 510 0 0 0 {name=l12 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 660 0 0 0 {name=MP3
L=0.3
W=135.567
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 680 80 0 0 {name=l13 sig_type=std_logic lab=FOLD_P}
C {devices/ipin.sym} 600 0 0 1 {name=P_V_NP lab=V_NP}
C {devices/lab_pin.sym} 680 -80 0 0 {name=l15 sig_type=std_logic lab=TAIL_N}
C {devices/lab_pin.sym} 730 0 0 0 {name=l16 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 880 0 0 0 {name=MP4
L=0.3
W=135.567
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 900 80 0 0 {name=l17 sig_type=std_logic lab=FOLD_N}
C {devices/ipin.sym} 820 0 0 1 {name=P_V_NN lab=V_NN}
C {devices/lab_pin.sym} 900 -80 0 0 {name=l19 sig_type=std_logic lab=TAIL_N}
C {devices/lab_pin.sym} 950 0 0 0 {name=l20 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 1100 0 0 0 {name=MP12
L=0.3
W=5.28086
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 1120 80 0 0 {name=l21 sig_type=std_logic lab=TAIL_N}
C {devices/lab_pin.sym} 1040 0 0 1 {name=l22 sig_type=std_logic lab=V_B1}
C {devices/lab_pin.sym} 1120 -80 0 0 {name=l23 sig_type=std_logic lab=VDD}
C {devices/lab_pin.sym} 1170 0 0 0 {name=l24 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 0 300 0 0 {name=MP5
L=0.15
W=0.629198
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 20 380 0 0 {name=l25 sig_type=std_logic lab=CASC_N}
C {devices/lab_pin.sym} -60 300 0 1 {name=l26 sig_type=std_logic lab=V_CMFB}
C {devices/lab_pin.sym} 20 220 0 0 {name=l27 sig_type=std_logic lab=VDD}
C {devices/lab_pin.sym} 70 300 0 0 {name=l28 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 220 300 0 0 {name=MP6
L=0.15
W=0.629198
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 240 380 0 0 {name=l29 sig_type=std_logic lab=CASC_P}
C {devices/lab_pin.sym} 160 300 0 1 {name=l30 sig_type=std_logic lab=V_CMFB}
C {devices/lab_pin.sym} 240 220 0 0 {name=l31 sig_type=std_logic lab=VDD}
C {devices/lab_pin.sym} 290 300 0 0 {name=l32 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 440 300 0 0 {name=MP7
L=0.2
W=0.962097
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/opin.sym} 460 380 0 0 {name=P_V_ON lab=V_ON}
C {devices/lab_pin.sym} 380 300 0 1 {name=l34 sig_type=std_logic lab=V_B4}
C {devices/lab_pin.sym} 460 220 0 0 {name=l35 sig_type=std_logic lab=CASC_N}
C {devices/lab_pin.sym} 510 300 0 0 {name=l36 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 660 300 0 0 {name=MP8
L=0.2
W=0.962097
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/opin.sym} 680 380 0 0 {name=P_V_OP lab=V_OP}
C {devices/lab_pin.sym} 600 300 0 1 {name=l38 sig_type=std_logic lab=V_B4}
C {devices/lab_pin.sym} 680 220 0 0 {name=l39 sig_type=std_logic lab=CASC_P}
C {devices/lab_pin.sym} 730 300 0 0 {name=l40 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 0 600 0 0 {name=MN3
L=2
W=0.930179
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 20 520 0 0 {name=l41 sig_type=std_logic lab=V_ON}
C {devices/lab_pin.sym} -60 600 0 1 {name=l42 sig_type=std_logic lab=V_B3}
C {devices/lab_pin.sym} 20 680 0 0 {name=l43 sig_type=std_logic lab=FOLD_N}
C {devices/iopin.sym} 70 600 0 0 {name=P_VSS lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 220 600 0 0 {name=MN4
L=2
W=0.930179
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 240 520 0 0 {name=l45 sig_type=std_logic lab=V_OP}
C {devices/lab_pin.sym} 160 600 0 1 {name=l46 sig_type=std_logic lab=V_B3}
C {devices/lab_pin.sym} 240 680 0 0 {name=l47 sig_type=std_logic lab=FOLD_P}
C {devices/lab_pin.sym} 290 600 0 0 {name=l48 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 440 600 0 0 {name=MN9
L=0.5
W=0.745863
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 460 520 0 0 {name=l49 sig_type=std_logic lab=FOLD_N}
C {devices/lab_pin.sym} 380 600 0 1 {name=l50 sig_type=std_logic lab=V_B2}
C {devices/lab_pin.sym} 460 680 0 0 {name=l51 sig_type=std_logic lab=VSS}
C {devices/lab_pin.sym} 510 600 0 0 {name=l52 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 660 600 0 0 {name=MN10
L=0.5
W=0.745863
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 680 520 0 0 {name=l53 sig_type=std_logic lab=FOLD_P}
C {devices/lab_pin.sym} 600 600 0 1 {name=l54 sig_type=std_logic lab=V_B2}
C {devices/lab_pin.sym} 680 680 0 0 {name=l55 sig_type=std_logic lab=VSS}
C {devices/lab_pin.sym} 730 600 0 0 {name=l56 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 0 900 0 0 {name=MN1
L=0.16
W=21.7579
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 20 820 0 0 {name=l57 sig_type=std_logic lab=CM_D1}
C {devices/lab_pin.sym} -60 900 0 1 {name=l58 sig_type=std_logic lab=V_OP}
C {devices/lab_pin.sym} 20 980 0 0 {name=l59 sig_type=std_logic lab=CM_TL1}
C {devices/lab_pin.sym} 70 900 0 0 {name=l60 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 220 900 0 0 {name=MN2
L=0.16
W=21.7579
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 240 820 0 0 {name=l61 sig_type=std_logic lab=V_CMFB}
C {devices/lab_pin.sym} 160 900 0 1 {name=l62 sig_type=std_logic lab=V_CM}
C {devices/lab_pin.sym} 240 980 0 0 {name=l63 sig_type=std_logic lab=CM_TL1}
C {devices/lab_pin.sym} 290 900 0 0 {name=l64 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 440 900 0 0 {name=MN6
L=0.16
W=21.7579
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 460 820 0 0 {name=l65 sig_type=std_logic lab=CM_D2}
C {devices/lab_pin.sym} 380 900 0 1 {name=l66 sig_type=std_logic lab=V_ON}
C {devices/lab_pin.sym} 460 980 0 0 {name=l67 sig_type=std_logic lab=CM_TL2}
C {devices/lab_pin.sym} 510 900 0 0 {name=l68 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 660 900 0 0 {name=MN5
L=0.16
W=21.7579
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 680 820 0 0 {name=l69 sig_type=std_logic lab=V_CMFB}
C {devices/lab_pin.sym} 600 900 0 1 {name=l70 sig_type=std_logic lab=V_CM}
C {devices/lab_pin.sym} 680 980 0 0 {name=l71 sig_type=std_logic lab=CM_TL2}
C {devices/lab_pin.sym} 730 900 0 0 {name=l72 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 880 900 0 0 {name=MN7
L=0.5
W=0.745863
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 900 820 0 0 {name=l73 sig_type=std_logic lab=CM_TL1}
C {devices/lab_pin.sym} 820 900 0 1 {name=l74 sig_type=std_logic lab=V_B2}
C {devices/lab_pin.sym} 900 980 0 0 {name=l75 sig_type=std_logic lab=VSS}
C {devices/lab_pin.sym} 950 900 0 0 {name=l76 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 1100 900 0 0 {name=MN8
L=0.5
W=0.745863
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 1120 820 0 0 {name=l77 sig_type=std_logic lab=CM_TL2}
C {devices/lab_pin.sym} 1040 900 0 1 {name=l78 sig_type=std_logic lab=V_B2}
C {devices/lab_pin.sym} 1120 980 0 0 {name=l79 sig_type=std_logic lab=VSS}
C {devices/lab_pin.sym} 1170 900 0 0 {name=l80 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/pfet_01v8.sym} 0 1200 0 0 {name=MP9
L=0.15
W=1.47235
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 20 1280 0 0 {name=l81 sig_type=std_logic lab=CM_D1}
C {devices/lab_pin.sym} -60 1200 0 1 {name=l82 sig_type=std_logic lab=CM_D1}
C {devices/lab_pin.sym} 20 1120 0 0 {name=l83 sig_type=std_logic lab=VDD}
C {devices/lab_pin.sym} 70 1200 0 0 {name=l84 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 220 1200 0 0 {name=MP13
L=0.15
W=2.9447
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 240 1280 0 0 {name=l85 sig_type=std_logic lab=V_CMFB}
C {devices/lab_pin.sym} 160 1200 0 1 {name=l86 sig_type=std_logic lab=V_CMFB}
C {devices/lab_pin.sym} 240 1120 0 0 {name=l87 sig_type=std_logic lab=VDD}
C {devices/lab_pin.sym} 290 1200 0 0 {name=l88 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 440 1200 0 0 {name=MP10
L=0.15
W=1.47235
nf=1
mult=1
model=pfet_01v8
spiceprefix=X}
C {devices/lab_pin.sym} 460 1280 0 0 {name=l89 sig_type=std_logic lab=CM_D2}
C {devices/lab_pin.sym} 380 1200 0 1 {name=l90 sig_type=std_logic lab=CM_D2}
C {devices/lab_pin.sym} 460 1120 0 0 {name=l91 sig_type=std_logic lab=VDD}
C {devices/lab_pin.sym} 510 1200 0 0 {name=l92 sig_type=std_logic lab=VDD}
C {devices/vsource.sym} 0 1500 0 0 {name=V1 value=0.818315 savecurrent=false}
C {devices/lab_pin.sym} 0 1420 0 0 {name=l93 sig_type=std_logic lab=V_B1}
C {devices/lab_pin.sym} 0 1580 0 0 {name=l94 sig_type=std_logic lab=VSS}
C {devices/vsource.sym} 220 1500 0 0 {name=V2 value=0.786242 savecurrent=false}
C {devices/lab_pin.sym} 220 1420 0 0 {name=l95 sig_type=std_logic lab=V_B2}
C {devices/lab_pin.sym} 220 1580 0 0 {name=l96 sig_type=std_logic lab=VSS}
C {devices/vsource.sym} 440 1500 0 0 {name=V3 value=1.04935 savecurrent=false}
C {devices/lab_pin.sym} 440 1420 0 0 {name=l97 sig_type=std_logic lab=V_B3}
C {devices/lab_pin.sym} 440 1580 0 0 {name=l98 sig_type=std_logic lab=VSS}
C {devices/vsource.sym} 660 1500 0 0 {name=V4 value=0.551165 savecurrent=false}
C {devices/lab_pin.sym} 660 1420 0 0 {name=l99 sig_type=std_logic lab=V_B4}
C {devices/lab_pin.sym} 660 1580 0 0 {name=l100 sig_type=std_logic lab=VSS}
C {devices/vsource.sym} 880 1500 0 0 {name=V5 value=0.9 savecurrent=false}
C {devices/lab_pin.sym} 880 1420 0 0 {name=l101 sig_type=std_logic lab=V_CM}
C {devices/lab_pin.sym} 880 1580 0 0 {name=l102 sig_type=std_logic lab=VSS}
T {input stage -- two differential PMOS pairs on a common folded load} -70 -150 0 0 0.3 0.3 {}
T {folded-cascode output stage -- MP5/MP6 are the CMFB-controlled sources} -70 150 0 0 0.3 0.3 {}
T {cascode and tail NMOS of the folding branches} -70 450 0 0 0.3 0.3 {}
T {common-mode feedback -- senses (V_OP+V_ON)/2 against V_CM, drives V_CMFB} -70 750 0 0 0.3 0.3 {}
T {CMFB diode loads -- MP13 carries both halves, so MP9/MP10 are half as wide} -70 1050 0 0 0.3 0.3 {}
T {internal biasing -- part of the circuit, tunable like a device size} -70 1350 0 0 0.3 0.3 {}
T {input tail current sources MP11/MP12} -20 1595 0 0 0.15 0.15 {}
T {folding + CMFB tail sinks MN7..MN10} 200 1595 0 0 0.15 0.15 {}
T {NMOS cascode gates MN3/MN4} 420 1595 0 0 0.15 0.15 {}
T {PMOS cascode gates MP7/MP8} 640 1595 0 0 0.15 0.15 {}
T {output common-mode reference for the CMFB} 860 1595 0 0 0.15 0.15 {}
