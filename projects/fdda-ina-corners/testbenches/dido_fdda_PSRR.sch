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
C {vsource.sym} -400 300 0 0 {name=VsupS value="dc 'VDD_V' ac 1"}
C {devices/lab_pin.sym} -400 270 0 1 {name=l3 sig_type=std_logic lab=VDDS}
C {devices/gnd.sym} -400 330 0 0 {name=lg4 lab=0}
C {dut_fdda.sym} 0 0 0 0 {name=x1}
C {devices/lab_pin.sym} -160 -30 0 0 {name=l5 sig_type=std_logic lab=PP}
C {devices/lab_pin.sym} -160 -10 0 0 {name=l6 sig_type=std_logic lab=PN}
C {devices/lab_pin.sym} -160 10 0 0 {name=l7 sig_type=std_logic lab=NP}
C {devices/lab_pin.sym} -160 30 0 0 {name=l8 sig_type=std_logic lab=NN}
C {devices/lab_pin.sym} 160 -30 0 1 {name=l9 sig_type=std_logic lab=OP}
C {devices/lab_pin.sym} 160 -10 0 1 {name=l10 sig_type=std_logic lab=ON}
C {devices/lab_pin.sym} -70 -70 0 0 {name=l11 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} -70 70 0 0 {name=lg12 lab=0}
C {ind.sym} -120 260 0 0 {name=LFB1 value=4G}
C {devices/lab_pin.sym} -120 230 0 1 {name=l13 sig_type=std_logic lab=PN}
C {devices/lab_pin.sym} -120 290 0 1 {name=l14 sig_type=std_logic lab=OP}
C {ind.sym} -40 260 0 0 {name=LFB2 value=4G}
C {devices/lab_pin.sym} -40 230 0 1 {name=l15 sig_type=std_logic lab=NN}
C {devices/lab_pin.sym} -40 290 0 1 {name=l16 sig_type=std_logic lab=ON}
C {capa.sym} 40 260 0 0 {name=CFB1 value=4G}
C {devices/lab_pin.sym} 40 230 0 1 {name=l17 sig_type=std_logic lab=PN}
C {devices/gnd.sym} 40 290 0 0 {name=lg18 lab=0}
C {capa.sym} 120 260 0 0 {name=CFB2 value=4G}
C {devices/lab_pin.sym} 120 230 0 1 {name=l19 sig_type=std_logic lab=NN}
C {devices/gnd.sym} 120 290 0 0 {name=lg20 lab=0}
C {capa.sym} 200 260 0 0 {name=CLP value='CL_F'}
C {devices/lab_pin.sym} 200 230 0 1 {name=l21 sig_type=std_logic lab=OP}
C {devices/gnd.sym} 200 290 0 0 {name=lg22 lab=0}
C {capa.sym} 280 260 0 0 {name=CLN value='CL_F'}
C {devices/lab_pin.sym} 280 230 0 1 {name=l23 sig_type=std_logic lab=ON}
C {devices/gnd.sym} 280 290 0 0 {name=lg24 lab=0}
C {vsource.sym} -120 420 0 0 {name=VPP value="dc 'VCM_V' ac 0.5"}
C {devices/lab_pin.sym} -120 390 0 1 {name=l25 sig_type=std_logic lab=PP}
C {devices/gnd.sym} -120 450 0 0 {name=lg26 lab=0}
C {vsource.sym} 0 420 0 0 {name=VNP value="dc 'VCM_V' ac -0.5"}
C {devices/lab_pin.sym} 0 390 0 1 {name=l27 sig_type=std_logic lab=NP}
C {devices/gnd.sym} 0 450 0 0 {name=lg28 lab=0}
C {dut_fdda.sym} 800 0 0 0 {name=xS}
C {devices/lab_pin.sym} 640 -30 0 0 {name=l29 sig_type=std_logic lab=PPS}
C {devices/lab_pin.sym} 640 -10 0 0 {name=l30 sig_type=std_logic lab=PNS}
C {devices/lab_pin.sym} 640 10 0 0 {name=l31 sig_type=std_logic lab=NPS}
C {devices/lab_pin.sym} 640 30 0 0 {name=l32 sig_type=std_logic lab=NNS}
C {devices/lab_pin.sym} 960 -30 0 1 {name=l33 sig_type=std_logic lab=OPS}
C {devices/lab_pin.sym} 960 -10 0 1 {name=l34 sig_type=std_logic lab=ONS}
C {devices/lab_pin.sym} 730 -70 0 0 {name=l35 sig_type=std_logic lab=VDDS}
C {devices/gnd.sym} 730 70 0 0 {name=lg36 lab=0}
C {ind.sym} 680 260 0 0 {name=LFB1S value=4G}
C {devices/lab_pin.sym} 680 230 0 1 {name=l37 sig_type=std_logic lab=PNS}
C {devices/lab_pin.sym} 680 290 0 1 {name=l38 sig_type=std_logic lab=OPS}
C {ind.sym} 760 260 0 0 {name=LFB2S value=4G}
C {devices/lab_pin.sym} 760 230 0 1 {name=l39 sig_type=std_logic lab=NNS}
C {devices/lab_pin.sym} 760 290 0 1 {name=l40 sig_type=std_logic lab=ONS}
C {capa.sym} 840 260 0 0 {name=CFB1S value=4G}
C {devices/lab_pin.sym} 840 230 0 1 {name=l41 sig_type=std_logic lab=PNS}
C {devices/gnd.sym} 840 290 0 0 {name=lg42 lab=0}
C {capa.sym} 920 260 0 0 {name=CFB2S value=4G}
C {devices/lab_pin.sym} 920 230 0 1 {name=l43 sig_type=std_logic lab=NNS}
C {devices/gnd.sym} 920 290 0 0 {name=lg44 lab=0}
C {capa.sym} 1000 260 0 0 {name=CLPS value='CL_F'}
C {devices/lab_pin.sym} 1000 230 0 1 {name=l45 sig_type=std_logic lab=OPS}
C {devices/gnd.sym} 1000 290 0 0 {name=lg46 lab=0}
C {capa.sym} 1080 260 0 0 {name=CLNS value='CL_F'}
C {devices/lab_pin.sym} 1080 230 0 1 {name=l47 sig_type=std_logic lab=ONS}
C {devices/gnd.sym} 1080 290 0 0 {name=lg48 lab=0}
C {vsource.sym} 680 420 0 0 {name=VPPS value='VCM_V'}
C {devices/lab_pin.sym} 680 390 0 1 {name=l49 sig_type=std_logic lab=PPS}
C {devices/gnd.sym} 680 450 0 0 {name=lg50 lab=0}
C {vsource.sym} 800 420 0 0 {name=VNPS value='VCM_V'}
C {devices/lab_pin.sym} 800 390 0 1 {name=l51 sig_type=std_logic lab=NPS}
C {devices/gnd.sym} 800 450 0 0 {name=lg52 lab=0}
C {devices/code_shown.sym} 1500 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  ac dec 40 1 1G
  * PSRR at 1 kHz [dB]: differential gain (x1) over the gain from the supply (xS)
  let psrr = db(v(OP) - v(ON)) - db(v(OPS) - v(ONS))
  meas ac psrr_db find psrr at=1e3
  echo MEAS psrr_db $&psrr_db
  write
  quit 0
.endc"}
