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
C {vsource.sym} -400 400 0 0 {name=Vmid value='VDD_V/2'}
C {devices/lab_pin.sym} -400 370 0 1 {name=l5 sig_type=std_logic lab=MID}
C {devices/gnd.sym} -400 430 0 0 {name=lg6 lab=0}
C {dut_opamp3.sym} 0 0 0 0 {name=xa}
C {devices/lab_pin.sym} -160 -10 0 0 {name=l7 sig_type=std_logic lab=CM}
C {devices/lab_pin.sym} -160 10 0 0 {name=l8 sig_type=std_logic lab=INNa}
C {devices/lab_pin.sym} 160 -10 0 1 {name=l9 sig_type=std_logic lab=OUTa}
C {devices/lab_pin.sym} -70 -50 0 0 {name=l10 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} -70 50 0 0 {name=lg11 lab=0}
C {res.sym} 120 260 0 0 {name=RLa value='RL_OHM'}
C {devices/lab_pin.sym} 120 230 0 1 {name=l12 sig_type=std_logic lab=OUTa}
C {devices/lab_pin.sym} 120 290 0 1 {name=l13 sig_type=std_logic lab=MID}
C {vsource.sym} 280 260 0 0 {name=Vinja value="dc 0 ac 1"}
C {devices/lab_pin.sym} 280 230 0 1 {name=l14 sig_type=std_logic lab=INNa}
C {devices/lab_pin.sym} 280 290 0 1 {name=l15 sig_type=std_logic lab=OUTa}
C {dut_opamp3.sym} 900 0 0 0 {name=xb}
C {devices/lab_pin.sym} 740 -10 0 0 {name=l16 sig_type=std_logic lab=CM}
C {devices/lab_pin.sym} 740 10 0 0 {name=l17 sig_type=std_logic lab=INNb}
C {devices/lab_pin.sym} 1060 -10 0 1 {name=l18 sig_type=std_logic lab=OUTb}
C {devices/lab_pin.sym} 830 -50 0 0 {name=l19 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} 830 50 0 0 {name=lg20 lab=0}
C {res.sym} 1020 260 0 0 {name=RLb value='RL_OHM'}
C {devices/lab_pin.sym} 1020 230 0 1 {name=l21 sig_type=std_logic lab=OUTb}
C {devices/lab_pin.sym} 1020 290 0 1 {name=l22 sig_type=std_logic lab=MID}
C {capa.sym} 1100 260 0 0 {name=CLb value='CL_F'}
C {devices/lab_pin.sym} 1100 230 0 1 {name=l23 sig_type=std_logic lab=OUTb}
C {devices/gnd.sym} 1100 290 0 0 {name=lg24 lab=0}
C {vsource.sym} 1180 260 0 0 {name=Vinjb value="dc 0 ac 1"}
C {devices/lab_pin.sym} 1180 230 0 1 {name=l25 sig_type=std_logic lab=INNb}
C {devices/lab_pin.sym} 1180 290 0 1 {name=l26 sig_type=std_logic lab=OUTb}
C {devices/code_shown.sym} 1100 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  ac dec 50 0.1 1g
  * open-loop gain A = -v(OUT)/v(INN); the margin from its low-frequency phase, folded
  * into (-180, 180] -- every margin lies there, and an unwrapped phase can be a turn off
  let ada = -v(OUTa)/v(INNa)
  let ada_db = db(ada)
  let gpha = 180/pi * cph(ada)
  meas ac gain_db find ada_db at=1
  meas ac gbw_hz when ada_db=0
  meas ac pha_dc find gpha at=1
  meas ac pha_u find gpha when ada_db=0
  let gbw_mhz = gbw_hz / 1e6
  let pma = 180 + (pha_u - pha_dc)
  let pm_deg = pma - 360 * floor((pma + 180) / 360)
  let adb = -v(OUTb)/v(INNb)
  let adb_db = db(adb)
  let gphb = 180/pi * cph(adb)
  meas ac phb_dc find gphb at=1
  meas ac phb_u find gphb when adb_db=0
  let pmb = 180 + (phb_u - phb_dc)
  let pm_cl_deg = pmb - 360 * floor((pmb + 180) / 360)
  echo MEAS gain_db $&gain_db
  echo MEAS gbw_mhz $&gbw_mhz
  echo MEAS pm_deg $&pm_deg
  echo MEAS pm_cl_deg $&pm_cl_deg
  write
  quit 0
.endc"}
