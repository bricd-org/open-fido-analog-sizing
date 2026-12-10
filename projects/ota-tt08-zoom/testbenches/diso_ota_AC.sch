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
C {vsource.sym} -400 400 0 0 {name=Vsupb value="dc 'VDD_V' ac 1"}
C {devices/lab_pin.sym} -400 370 0 1 {name=l3 sig_type=std_logic lab=VDDb}
C {devices/gnd.sym} -400 430 0 0 {name=lg4 lab=0}
C {vsource.sym} -400 200 0 0 {name=Vcm value='VCM_V'}
C {devices/lab_pin.sym} -400 170 0 1 {name=l5 sig_type=std_logic lab=CM}
C {devices/gnd.sym} -400 230 0 0 {name=lg6 lab=0}
C {dut_ota_tt08.sym} 0 0 0 0 {name=xa}
C {devices/lab_pin.sym} -160 -20 0 0 {name=l7 sig_type=std_logic lab=CM}
C {devices/lab_pin.sym} -160 0 0 0 {name=l8 sig_type=std_logic lab=INNa}
C {devices/lab_pin.sym} -160 20 0 0 {name=l9 sig_type=std_logic lab=IBa}
C {devices/lab_pin.sym} 160 -20 0 1 {name=l10 sig_type=std_logic lab=OUTa}
C {devices/lab_pin.sym} -70 -60 0 0 {name=l11 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} -70 60 0 0 {name=lg12 lab=0}
C {isource.sym} -120 260 0 0 {name=Iba value='IB_A'}
C {devices/lab_pin.sym} -120 230 0 1 {name=l13 sig_type=std_logic lab=IBa}
C {devices/gnd.sym} -120 290 0 0 {name=lg14 lab=0}
C {capa.sym} 120 260 0 0 {name=CLa value='CL_F'}
C {devices/lab_pin.sym} 120 230 0 1 {name=l15 sig_type=std_logic lab=OUTa}
C {devices/gnd.sym} 120 290 0 0 {name=lg16 lab=0}
C {ind.sym} 220 260 0 0 {name=LFBa value=4G}
C {devices/lab_pin.sym} 220 230 0 1 {name=l17 sig_type=std_logic lab=OUTa}
C {devices/lab_pin.sym} 220 290 0 1 {name=l18 sig_type=std_logic lab=FBa}
C {vsource.sym} 220 420 0 0 {name=Vsha value="'VOUT_V - VCM_V'"}
C {devices/lab_pin.sym} 220 390 0 1 {name=l19 sig_type=std_logic lab=FBa}
C {devices/lab_pin.sym} 220 450 0 1 {name=l20 sig_type=std_logic lab=INNa}
C {capa.sym} 300 260 0 0 {name=CINa value=4G}
C {devices/lab_pin.sym} 300 230 0 1 {name=l21 sig_type=std_logic lab=INNa}
C {devices/lab_pin.sym} 300 290 0 1 {name=l22 sig_type=std_logic lab=ACa}
C {vsource.sym} 300 420 0 0 {name=Vaca value="dc 0 ac 1"}
C {devices/lab_pin.sym} 300 390 0 1 {name=l23 sig_type=std_logic lab=ACa}
C {devices/gnd.sym} 300 450 0 0 {name=lg24 lab=0}
C {dut_ota_tt08.sym} 900 0 0 0 {name=xb}
C {devices/lab_pin.sym} 740 -20 0 0 {name=l25 sig_type=std_logic lab=CM}
C {devices/lab_pin.sym} 740 0 0 0 {name=l26 sig_type=std_logic lab=INNb}
C {devices/lab_pin.sym} 740 20 0 0 {name=l27 sig_type=std_logic lab=IBb}
C {devices/lab_pin.sym} 1060 -20 0 1 {name=l28 sig_type=std_logic lab=OUTb}
C {devices/lab_pin.sym} 830 -60 0 0 {name=l29 sig_type=std_logic lab=VDDb}
C {devices/gnd.sym} 830 60 0 0 {name=lg30 lab=0}
C {isource.sym} 780 260 0 0 {name=Ibb value='IB_A'}
C {devices/lab_pin.sym} 780 230 0 1 {name=l31 sig_type=std_logic lab=IBb}
C {devices/gnd.sym} 780 290 0 0 {name=lg32 lab=0}
C {capa.sym} 1020 260 0 0 {name=CLb value='CL_F'}
C {devices/lab_pin.sym} 1020 230 0 1 {name=l33 sig_type=std_logic lab=OUTb}
C {devices/gnd.sym} 1020 290 0 0 {name=lg34 lab=0}
C {ind.sym} 1120 260 0 0 {name=LFBb value=4G}
C {devices/lab_pin.sym} 1120 230 0 1 {name=l35 sig_type=std_logic lab=OUTb}
C {devices/lab_pin.sym} 1120 290 0 1 {name=l36 sig_type=std_logic lab=FBb}
C {vsource.sym} 1120 420 0 0 {name=Vshb value="'VOUT_V - VCM_V'"}
C {devices/lab_pin.sym} 1120 390 0 1 {name=l37 sig_type=std_logic lab=FBb}
C {devices/lab_pin.sym} 1120 450 0 1 {name=l38 sig_type=std_logic lab=INNb}
C {capa.sym} 1200 260 0 0 {name=CINb value=4G}
C {devices/lab_pin.sym} 1200 230 0 1 {name=l39 sig_type=std_logic lab=INNb}
C {devices/lab_pin.sym} 1200 290 0 1 {name=l40 sig_type=std_logic lab=ACb}
C {vsource.sym} 1200 420 0 0 {name=Vacb value=0}
C {devices/lab_pin.sym} 1200 390 0 1 {name=l41 sig_type=std_logic lab=ACb}
C {devices/gnd.sym} 1200 450 0 0 {name=lg42 lab=0}
C {devices/code_shown.sym} 1100 -200 0 0 {name=COMMANDS
only_toplevel=false
value="* KLU solver: with the 4 G servo, SPARSE 1.3 mis-pivots on some sizings
* and returns a garbage AC response (gain 100 dB, unity gain at 1 kHz)
.options klu
.control
  save all
  ac dec 20 0.1 10g
  * open-loop gain [dB] at 1 Hz, unity-gain frequency [MHz], phase margin [deg]
  * relative to the low-frequency phase (the input drives INN: inverting)
  let ad = v(OUTa)
  let gph = 180/pi * cph(ad)
  meas ac gain_db find vdb(OUTa) at=1
  meas ac gbw_hz when vdb(OUTa)=0
  meas ac ph_dc find gph at=1
  meas ac ph_u find gph when vdb(OUTa)=0
  let gbw_mhz = gbw_hz / 1e6
  let pm_deg = 180 + (ph_u - ph_dc)
  * positive-supply rejection at 10 Hz [dB]: differential gain over supply gain
  let psr = db(v(OUTa)) - db(v(OUTb))
  meas ac psrr_db find psr at=10
  echo MEAS gain_db $&gain_db
  echo MEAS gbw_mhz $&gbw_mhz
  echo MEAS pm_deg $&pm_deg
  echo MEAS psrr_db $&psrr_db
  write
  quit 0
.endc"}
