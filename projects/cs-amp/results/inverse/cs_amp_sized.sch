v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N -0 -80 0 -30 {lab=OUT}
N 0 30 0 60 {lab=VSS}
N -90 0 -40 0 {lab=IN}
N 0 0 50 0 {lab=VSS}
N 50 -0 80 -0 {lab=VSS}
N 0 60 80 60 {lab=VSS}
N -0 -60 80 -60 {lab=OUT}
N 80 0 80 60 {lab=VSS}
N 0 -90 0 -80 {lab=OUT}
N 0 -180 0 -150 {lab=VDD}
N 0 60 0 90 {lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} -20 0 0 0 {name=M1
W=69.5533
L=0.8
nf=1 
mult=1
ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')"
pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')"
as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')"
ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')"
nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')"
sa=0 sb=0 sd=0
model=nfet_01v8
spiceprefix=X
}
C {ipin.sym} -90 0 0 0 {name=P4 lab=IN}
C {opin.sym} 80 -60 0 0 {name=P9 lab=OUT}
C {iopin.sym} 0 -180 0 1 {name=p1 lab=VDD}
C {iopin.sym} 0 90 0 1 {name=p7 lab=VSS}
C {isource.sym} 0 -120 0 0 {name=I0 value=3.25974e-05}
