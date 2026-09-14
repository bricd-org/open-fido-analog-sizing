v {xschem version=3.4.8 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {EXAMPLE -- 5-transistor OTA testbench.
The single worked example shipped with this repo: `asz run example_ota_5t`.
Copy it as the starting point for your own designs in topologies/.} 60 -740 0 0 0.6 0.6 {}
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
N 320 -430 320 -470 {}
N 620 -430 620 -470 {}
N 320 -400 380 -400 {}
N 620 -400 680 -400 {}
N 320 -250 380 -250 {}
N 620 -250 680 -250 {}
N 470 -120 530 -120 {}
N 470 -90 470 -50 {}
N 780 -330 780 -370 {}
N 780 -270 780 -230 {}
N 60 -650 60 -690 {}
N 60 -590 60 -550 {}
N 220 -650 220 -690 {}
N 220 -590 220 -550 {}
N 380 -650 380 -690 {}
N 380 -590 380 -550 {}
N 540 -650 540 -690 {}
N 540 -590 540 -550 {}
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
W=16
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {sky130_fd_pr/nfet_01v8.sym} 600 -250 0 0 {name=M2
L=0.5
W=16
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {sky130_fd_pr/nfet_01v8.sym} 450 -120 0 0 {name=M5
L=1
W=12
nf=1
mult=1
model=nfet_01v8
spiceprefix=X}
C {devices/lab_wire.sym} 320 -330 0 0 {name=p1 sig_type=std_logic lab=n1}
C {devices/lab_wire.sym} 620 -330 0 0 {name=p2 sig_type=std_logic lab=out}
C {devices/lab_wire.sym} 470 -190 0 0 {name=p3 sig_type=std_logic lab=tail}
C {devices/lab_pin.sym} 220 -250 0 1 {name=p4 sig_type=std_logic lab=inp}
C {devices/lab_pin.sym} 520 -250 0 1 {name=p5 sig_type=std_logic lab=inn}
C {devices/lab_pin.sym} 220 -400 0 1 {name=p6 sig_type=std_logic lab=n1}
C {devices/lab_pin.sym} 520 -400 0 1 {name=p7 sig_type=std_logic lab=n1}
C {devices/lab_pin.sym} 370 -120 0 1 {name=p8 sig_type=std_logic lab=vb}
C {devices/lab_pin.sym} 320 -470 0 0 {name=p9 sig_type=std_logic lab=VDD}
C {devices/lab_pin.sym} 620 -470 0 0 {name=p10 sig_type=std_logic lab=VDD}
C {devices/lab_pin.sym} 380 -400 0 0 {name=p11 sig_type=std_logic lab=VDD}
C {devices/lab_pin.sym} 680 -400 0 0 {name=p12 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} 380 -250 0 0 {name=l1 lab=0}
C {devices/gnd.sym} 680 -250 0 0 {name=l2 lab=0}
C {devices/gnd.sym} 530 -120 0 0 {name=l3 lab=0}
C {devices/gnd.sym} 470 -50 0 0 {name=l4 lab=0}
C {devices/capa.sym} 780 -300 0 0 {name=C1
m=1
value=1p
footprint=1206
device="ceramic capacitor"}
C {devices/lab_pin.sym} 780 -370 0 0 {name=p13 sig_type=std_logic lab=out}
C {devices/gnd.sym} 780 -230 0 0 {name=l5 lab=0}
C {devices/vsource.sym} 60 -620 0 0 {name=V1 value="1.8"}
C {devices/lab_pin.sym} 60 -690 0 0 {name=p14 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} 60 -550 0 0 {name=l6 lab=0}
C {devices/vsource.sym} 220 -620 0 0 {name=V2 value="0.75"}
C {devices/lab_pin.sym} 220 -690 0 0 {name=p15 sig_type=std_logic lab=vb}
C {devices/gnd.sym} 220 -550 0 0 {name=l7 lab=0}
C {devices/vsource.sym} 380 -620 0 0 {name=V3 value="dc 0.9 ac 0.5"}
C {devices/lab_pin.sym} 380 -690 0 0 {name=p16 sig_type=std_logic lab=inp}
C {devices/gnd.sym} 380 -550 0 0 {name=l8 lab=0}
C {devices/vsource.sym} 540 -620 0 0 {name=V4 value="dc 0.9 ac -0.5"}
C {devices/lab_pin.sym} 540 -690 0 0 {name=p17 sig_type=std_logic lab=inn}
C {devices/gnd.sym} 540 -550 0 0 {name=l9 lab=0}
C {devices/code_shown.sym} 900 -640 0 0 {name=COMMANDS
only_toplevel=false
value=".lib $PDK_ROOT/sky130A/libs.tech/combined/sky130.lib.spice tt

.control
  save all
  op
  write
  set appendwrite
  ac dec 20 1 1G
  write
  quit 0
.endc"}
