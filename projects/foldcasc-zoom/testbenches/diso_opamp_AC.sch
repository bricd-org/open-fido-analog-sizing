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
C {vsource.sym} -400 200 0 0 {name=Vcm value='VCM_V'}
C {devices/lab_pin.sym} -400 170 0 1 {name=l3 sig_type=std_logic lab=CM}
C {devices/gnd.sym} -400 230 0 0 {name=lg4 lab=0}
C {dut_opamp.sym} 0 0 0 0 {name=xa}
C {devices/lab_pin.sym} -160 -10 0 0 {name=l5 sig_type=std_logic lab=CM}
C {devices/lab_pin.sym} -160 10 0 0 {name=l6 sig_type=std_logic lab=INNa}
C {devices/lab_pin.sym} 160 -10 0 1 {name=l7 sig_type=std_logic lab=OUTa}
C {devices/lab_pin.sym} -70 -50 0 0 {name=l8 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} -70 50 0 0 {name=lg9 lab=0}
C {capa.sym} 160 260 0 0 {name=CLa value='CL_F'}
C {devices/lab_pin.sym} 160 230 0 1 {name=l10 sig_type=std_logic lab=OUTa}
C {devices/gnd.sym} 160 290 0 0 {name=lg11 lab=0}
C {ind.sym} 260 260 0 0 {name=LFBa value=4G}
C {devices/lab_pin.sym} 260 230 0 1 {name=l12 sig_type=std_logic lab=OUTa}
C {devices/lab_pin.sym} 260 290 0 1 {name=l13 sig_type=std_logic lab=INNa}
C {capa.sym} 340 260 0 0 {name=CINa value=4G}
C {devices/lab_pin.sym} 340 230 0 1 {name=l14 sig_type=std_logic lab=INNa}
C {devices/lab_pin.sym} 340 290 0 1 {name=l15 sig_type=std_logic lab=ACa}
C {vsource.sym} 340 420 0 0 {name=Vaca value="dc 0 ac 1"}
C {devices/lab_pin.sym} 340 390 0 1 {name=l16 sig_type=std_logic lab=ACa}
C {devices/gnd.sym} 340 450 0 0 {name=lg17 lab=0}
C {vsource.sym} -400 400 0 0 {name=Vcmb value="dc 'VCM_V' ac 1"}
C {devices/lab_pin.sym} -400 370 0 1 {name=l18 sig_type=std_logic lab=CMb}
C {devices/gnd.sym} -400 430 0 0 {name=lg19 lab=0}
C {dut_opamp.sym} 700 0 0 0 {name=xb}
C {devices/lab_pin.sym} 540 -10 0 0 {name=l20 sig_type=std_logic lab=CMb}
C {devices/lab_pin.sym} 540 10 0 0 {name=l21 sig_type=std_logic lab=INNb}
C {devices/lab_pin.sym} 860 -10 0 1 {name=l22 sig_type=std_logic lab=OUTb}
C {devices/lab_pin.sym} 630 -50 0 0 {name=l23 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} 630 50 0 0 {name=lg24 lab=0}
C {capa.sym} 860 260 0 0 {name=CLb value='CL_F'}
C {devices/lab_pin.sym} 860 230 0 1 {name=l25 sig_type=std_logic lab=OUTb}
C {devices/gnd.sym} 860 290 0 0 {name=lg26 lab=0}
C {ind.sym} 960 260 0 0 {name=LFBb value=4G}
C {devices/lab_pin.sym} 960 230 0 1 {name=l27 sig_type=std_logic lab=OUTb}
C {devices/lab_pin.sym} 960 290 0 1 {name=l28 sig_type=std_logic lab=INNb}
C {capa.sym} 1040 260 0 0 {name=CINb value=4G}
C {devices/lab_pin.sym} 1040 230 0 1 {name=l29 sig_type=std_logic lab=INNb}
C {devices/lab_pin.sym} 1040 290 0 1 {name=l30 sig_type=std_logic lab=CMb}
C {vsource.sym} -400 600 0 0 {name=Vsupc value="dc 'VDD_V' ac 1"}
C {devices/lab_pin.sym} -400 570 0 1 {name=l31 sig_type=std_logic lab=VDDc}
C {devices/gnd.sym} -400 630 0 0 {name=lg32 lab=0}
C {dut_opamp.sym} 1400 0 0 0 {name=xc}
C {devices/lab_pin.sym} 1240 -10 0 0 {name=l33 sig_type=std_logic lab=CM}
C {devices/lab_pin.sym} 1240 10 0 0 {name=l34 sig_type=std_logic lab=OUTc}
C {devices/lab_pin.sym} 1560 -10 0 1 {name=l35 sig_type=std_logic lab=OUTc}
C {devices/lab_pin.sym} 1330 -50 0 0 {name=l36 sig_type=std_logic lab=VDDc}
C {devices/gnd.sym} 1330 50 0 0 {name=lg37 lab=0}
C {capa.sym} 1560 260 0 0 {name=CLc value='CL_F'}
C {devices/lab_pin.sym} 1560 230 0 1 {name=l38 sig_type=std_logic lab=OUTc}
C {devices/gnd.sym} 1560 290 0 0 {name=lg39 lab=0}
C {devices/code_shown.sym} 2200 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  ac dec 20 0.1 10g
  * loop gain: DC gain at 1 Hz [dB], unity-gain frequency [MHz], phase margin [deg]
  * relative to the low-frequency phase
  let gph = 180/pi * cph(v(OUTa))
  meas ac gain_db find vdb(OUTa) at=1
  meas ac gbw_hz when vdb(OUTa)=0
  meas ac ph_dc find gph at=1
  meas ac ph_u find gph when vdb(OUTa)=0
  let gbw_mhz = gbw_hz / 1e6
  * (a phase that rises instead, as from a right-half-plane pole, counts against it)
  let dph = ph_u - ph_dc
  let pm_deg = 180 - abs(dph) - (dph + abs(dph))
  * CMRR at 1 Hz [dB]: differential gain over common-mode gain
  meas ac acm_db find vdb(OUTb) at=1
  let cmrr_db = gain_db - acm_db
  * PSRR at 1 Hz [dB]: supply to output of the closed-loop buffer
  meas ac asup_db find vdb(OUTc) at=1
  let psrr_db = -asup_db
  echo MEAS gain_db $&gain_db
  echo MEAS gbw_mhz $&gbw_mhz
  echo MEAS pm_deg $&pm_deg
  echo MEAS cmrr_db $&cmrr_db
  echo MEAS psrr_db $&psrr_db
  write
  quit 0
.endc"}
