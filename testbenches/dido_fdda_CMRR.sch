v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N -120 -45 -160 -45 {lab=INPD}
N -120 -15 -160 -15 {lab=FBP1}
N -120 15 -160 15 {lab=INND}
N -120 45 -160 45 {lab=FBN1}
N 120 -15 180 -15 {lab=OUTP1}
N 120 15 180 15 {lab=OUTN1}
N -30 -90 -30 -150 {lab=VDD}
N 30 90 30 150 {lab=0}
N 420 -30 420 -90 {lab=VDD}
N 420 30 420 90 {lab=0}
N 640 -30 640 -90 {lab=INPD}
N 640 30 640 90 {lab=0}
N 860 -30 860 -90 {lab=INND}
N 860 30 860 90 {lab=0}
N -120 295 -160 295 {lab=INPC}
N -120 325 -160 325 {lab=FBP2}
N -120 355 -160 355 {lab=INNC}
N -120 385 -160 385 {lab=FBN2}
N 120 325 180 325 {lab=OUTP2}
N 120 355 180 355 {lab=OUTN2}
N -30 250 -30 190 {lab=VDD}
N 30 430 30 490 {lab=0}
N 420 310 420 250 {lab=INPC}
N 420 370 420 430 {lab=0}
N 640 310 640 250 {lab=INNC}
N 640 370 640 430 {lab=0}
N 0 650 0 590 {lab=OUTP1}
N 0 710 0 770 {lab=0}
N 220 650 220 590 {lab=OUTN1}
N 220 710 220 770 {lab=0}
N 440 650 440 590 {lab=FBP1}
N 440 710 440 770 {lab=OUTP1}
N 660 650 660 590 {lab=FBN1}
N 660 710 660 770 {lab=OUTN1}
N 880 650 880 590 {lab=FBP1}
N 880 710 880 770 {lab=0}
N 1100 650 1100 590 {lab=FBN1}
N 1100 710 1100 770 {lab=0}
N 1320 650 1320 590 {lab=OUTP2}
N 1320 710 1320 770 {lab=0}
N 1540 650 1540 590 {lab=OUTN2}
N 1540 710 1540 770 {lab=0}
N 1760 650 1760 590 {lab=FBP2}
N 1760 710 1760 770 {lab=OUTP2}
N 1980 650 1980 590 {lab=FBN2}
N 1980 710 1980 770 {lab=OUTN2}
N 2200 650 2200 590 {lab=FBP2}
N 2200 710 2200 770 {lab=0}
N 2420 650 2420 590 {lab=FBN2}
N 2420 710 2420 770 {lab=0}
C {dut_fdda.sym} 0 0 0 0 {name=x1}
C {devices/lab_pin.sym} -160 -45 0 1 {name=l1 sig_type=std_logic lab=INPD}
C {devices/lab_pin.sym} -160 -15 0 1 {name=l2 sig_type=std_logic lab=FBP1}
C {devices/lab_pin.sym} -160 15 0 1 {name=l3 sig_type=std_logic lab=INND}
C {devices/lab_pin.sym} -160 45 0 1 {name=l4 sig_type=std_logic lab=FBN1}
C {devices/lab_pin.sym} 180 -15 0 0 {name=l5 sig_type=std_logic lab=OUTP1}
C {devices/lab_pin.sym} 180 15 0 0 {name=l6 sig_type=std_logic lab=OUTN1}
C {devices/lab_pin.sym} -30 -150 0 0 {name=l7 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} 30 150 0 0 {name=g8 lab=0}
C {devices/vsource.sym} 420 0 0 0 {name=Vsup
value='VDD_V'
savecurrent=false}
C {devices/lab_pin.sym} 420 -90 0 0 {name=l9 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} 420 90 0 0 {name=g10 lab=0}
C {devices/vsource.sym} 640 0 0 0 {name=Vdmp
value="dc 'VCM_V' ac 0.5"
savecurrent=false}
C {devices/lab_pin.sym} 640 -90 0 0 {name=l11 sig_type=std_logic lab=INPD}
C {devices/gnd.sym} 640 90 0 0 {name=g12 lab=0}
C {devices/vsource.sym} 860 0 0 0 {name=Vdmn
value="dc 'VCM_V' ac -0.5"
savecurrent=false}
C {devices/lab_pin.sym} 860 -90 0 0 {name=l13 sig_type=std_logic lab=INND}
C {devices/gnd.sym} 860 90 0 0 {name=g14 lab=0}
C {dut_fdda.sym} 0 340 0 0 {name=x2}
C {devices/lab_pin.sym} -160 295 0 1 {name=l15 sig_type=std_logic lab=INPC}
C {devices/lab_pin.sym} -160 325 0 1 {name=l16 sig_type=std_logic lab=FBP2}
C {devices/lab_pin.sym} -160 355 0 1 {name=l17 sig_type=std_logic lab=INNC}
C {devices/lab_pin.sym} -160 385 0 1 {name=l18 sig_type=std_logic lab=FBN2}
C {devices/lab_pin.sym} 180 325 0 0 {name=l19 sig_type=std_logic lab=OUTP2}
C {devices/lab_pin.sym} 180 355 0 0 {name=l20 sig_type=std_logic lab=OUTN2}
C {devices/lab_pin.sym} -30 190 0 0 {name=l21 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} 30 490 0 0 {name=g22 lab=0}
C {devices/vsource.sym} 420 340 0 0 {name=Vcmp
value="dc 'VCM_V' ac 1"
savecurrent=false}
C {devices/lab_pin.sym} 420 250 0 0 {name=l23 sig_type=std_logic lab=INPC}
C {devices/gnd.sym} 420 430 0 0 {name=g24 lab=0}
C {devices/vsource.sym} 640 340 0 0 {name=Vcmn
value="dc 'VCM_V' ac 1"
savecurrent=false}
C {devices/lab_pin.sym} 640 250 0 0 {name=l25 sig_type=std_logic lab=INNC}
C {devices/gnd.sym} 640 430 0 0 {name=g26 lab=0}
C {devices/capa.sym} 0 680 0 0 {name=Clp1
m=1
value='CL_F'
footprint=1206
device="ceramic capacitor"}
C {devices/lab_pin.sym} 0 590 0 0 {name=l27 sig_type=std_logic lab=OUTP1}
C {devices/gnd.sym} 0 770 0 0 {name=g28 lab=0}
C {devices/capa.sym} 220 680 0 0 {name=Cln1
m=1
value='CL_F'
footprint=1206
device="ceramic capacitor"}
C {devices/lab_pin.sym} 220 590 0 0 {name=l29 sig_type=std_logic lab=OUTN1}
C {devices/gnd.sym} 220 770 0 0 {name=g30 lab=0}
C {devices/ind.sym} 440 680 0 0 {name=Lfbp1
m=1
value=4G
footprint=1206
device=inductor}
C {devices/lab_pin.sym} 440 590 0 0 {name=l31 sig_type=std_logic lab=FBP1}
C {devices/lab_pin.sym} 440 770 0 0 {name=l32 sig_type=std_logic lab=OUTP1}
C {devices/ind.sym} 660 680 0 0 {name=Lfbn1
m=1
value=4G
footprint=1206
device=inductor}
C {devices/lab_pin.sym} 660 590 0 0 {name=l33 sig_type=std_logic lab=FBN1}
C {devices/lab_pin.sym} 660 770 0 0 {name=l34 sig_type=std_logic lab=OUTN1}
C {devices/capa.sym} 880 680 0 0 {name=Cfbp1
m=1
value=4G
footprint=1206
device="ceramic capacitor"}
C {devices/lab_pin.sym} 880 590 0 0 {name=l35 sig_type=std_logic lab=FBP1}
C {devices/gnd.sym} 880 770 0 0 {name=g36 lab=0}
C {devices/capa.sym} 1100 680 0 0 {name=Cfbn1
m=1
value=4G
footprint=1206
device="ceramic capacitor"}
C {devices/lab_pin.sym} 1100 590 0 0 {name=l37 sig_type=std_logic lab=FBN1}
C {devices/gnd.sym} 1100 770 0 0 {name=g38 lab=0}
C {devices/capa.sym} 1320 680 0 0 {name=Clp2
m=1
value='CL_F'
footprint=1206
device="ceramic capacitor"}
C {devices/lab_pin.sym} 1320 590 0 0 {name=l39 sig_type=std_logic lab=OUTP2}
C {devices/gnd.sym} 1320 770 0 0 {name=g40 lab=0}
C {devices/capa.sym} 1540 680 0 0 {name=Cln2
m=1
value='CL_F'
footprint=1206
device="ceramic capacitor"}
C {devices/lab_pin.sym} 1540 590 0 0 {name=l41 sig_type=std_logic lab=OUTN2}
C {devices/gnd.sym} 1540 770 0 0 {name=g42 lab=0}
C {devices/ind.sym} 1760 680 0 0 {name=Lfbp2
m=1
value=4G
footprint=1206
device=inductor}
C {devices/lab_pin.sym} 1760 590 0 0 {name=l43 sig_type=std_logic lab=FBP2}
C {devices/lab_pin.sym} 1760 770 0 0 {name=l44 sig_type=std_logic lab=OUTP2}
C {devices/ind.sym} 1980 680 0 0 {name=Lfbn2
m=1
value=4G
footprint=1206
device=inductor}
C {devices/lab_pin.sym} 1980 590 0 0 {name=l45 sig_type=std_logic lab=FBN2}
C {devices/lab_pin.sym} 1980 770 0 0 {name=l46 sig_type=std_logic lab=OUTN2}
C {devices/capa.sym} 2200 680 0 0 {name=Cfbp2
m=1
value=4G
footprint=1206
device="ceramic capacitor"}
C {devices/lab_pin.sym} 2200 590 0 0 {name=l47 sig_type=std_logic lab=FBP2}
C {devices/gnd.sym} 2200 770 0 0 {name=g48 lab=0}
C {devices/capa.sym} 2420 680 0 0 {name=Cfbn2
m=1
value=4G
footprint=1206
device="ceramic capacitor"}
C {devices/lab_pin.sym} 2420 590 0 0 {name=l49 sig_type=std_logic lab=FBN2}
C {devices/gnd.sym} 2420 770 0 0 {name=g50 lab=0}
C {devices/code_shown.sym} -80 1100 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all
  ac dec 20 0.1 100meg

  * Copy 1 gives the differential gain, copy 2 the common-mode-to-differential
  * gain, both from the same sweep at the same operating point. Each input
  * amplitude is formed from the node voltages themselves rather than assumed,
  * so the ratio stays right whatever the feedback network does to the second
  * input pair: at AC it holds FBP/FBN at ground, which is why a common-mode
  * drive of 1 on the two driven terminals is a common-mode input of 0.5.
  let vin_dm = (v(INPD) - v(FBP1)) - (v(INND) - v(FBN1))
  let vin_cm = (v(INPC) + v(FBP2) + v(INNC) + v(FBN2)) / 4

  let adm_db = db((v(OUTP1) - v(OUTN1)) / vin_dm)
  let acm_db = db((v(OUTP2) - v(OUTN2)) / vin_cm)
  let cmrr_v = adm_db - acm_db

  * Two rejection figures, because they answer different questions.
  *
  * cmrr_db is the classical one: differential gain over the common-mode to
  * DIFFERENTIAL conversion gain. In a matched netlist the two halves are
  * identical, so that conversion is zero by symmetry and what comes back is
  * the solver's noise floor -- around 200 dB, whatever the sizes are. It is
  * reported because it is the number the specification was written against,
  * NOT because a large value means the circuit is good.
  *
  * cmrr_cm_db is the one that depends on the devices: differential gain over
  * the common-mode to COMMON-MODE gain, which is what the CMFB loop actually
  * suppresses. Size the circuit against this one.
  let vout_cm2  = (v(OUTP2) + v(OUTN2)) / 2
  let acmcm_db  = db(vout_cm2 / vin_cm)
  let cmrr_cm_v = adm_db - acmcm_db

  meas ac cmrr_db find cmrr_v at=1e3
  meas ac cmrr_cm_db find cmrr_cm_v at=1e3

  echo MEAS cmrr_db $&cmrr_db
  echo MEAS cmrr_cm_db $&cmrr_cm_db

  write
  quit 0
.endc"}
T {copy 1 -- differential excitation} -80 -170 0 0 0.3 0.3 {}
T {copy 2 -- common-mode excitation} -80 170 0 0 0.3 0.3 {}
T {loads and DC feedback, one set per copy} -80 510 0 0 0.3 0.3 {}
