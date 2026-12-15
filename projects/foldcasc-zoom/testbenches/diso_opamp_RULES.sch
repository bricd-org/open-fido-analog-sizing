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
C {dut_opamp.sym} 0 0 0 0 {name=x1}
C {devices/lab_pin.sym} -160 -10 0 0 {name=l5 sig_type=std_logic lab=CM}
C {devices/lab_pin.sym} -160 10 0 0 {name=l6 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} 160 -10 0 1 {name=l7 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} -70 -50 0 0 {name=l8 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} -70 50 0 0 {name=lg9 lab=0}
C {capa.sym} 160 260 0 0 {name=CL value='CL_F'}
C {devices/lab_pin.sym} 160 230 0 1 {name=l10 sig_type=std_logic lab=OUT}
C {devices/gnd.sym} 160 290 0 0 {name=lg11 lab=0}
C {devices/code_shown.sym} 1600 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all @m.x1.xdut.xmb0.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xmb0.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xmb0.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xmb0.msky130_fd_pr__pfet_01v8[vdsat] @m.x1.xdut.xmb1.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xmb1.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xmb1.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xmb1.msky130_fd_pr__pfet_01v8[vdsat] @m.x1.xdut.xmb2.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xmb2.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xmb2.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xmb2.msky130_fd_pr__pfet_01v8[vdsat] @m.x1.xdut.xmt.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xmt.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xmt.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xmt.msky130_fd_pr__pfet_01v8[vdsat] @m.x1.xdut.xmn0.msky130_fd_pr__nfet_01v8[vgs] @m.x1.xdut.xmn0.msky130_fd_pr__nfet_01v8[vth] @m.x1.xdut.xmn0.msky130_fd_pr__nfet_01v8[vds] @m.x1.xdut.xmn0.msky130_fd_pr__nfet_01v8[vdsat] @m.x1.xdut.xmn1.msky130_fd_pr__nfet_01v8[vgs] @m.x1.xdut.xmn1.msky130_fd_pr__nfet_01v8[vth] @m.x1.xdut.xmn1.msky130_fd_pr__nfet_01v8[vds] @m.x1.xdut.xmn1.msky130_fd_pr__nfet_01v8[vdsat] @m.x1.xdut.xmps2.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xmps2.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xmps2.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xmps2.msky130_fd_pr__pfet_01v8[vdsat] @m.x1.xdut.xmns2.msky130_fd_pr__nfet_01v8[vgs] @m.x1.xdut.xmns2.msky130_fd_pr__nfet_01v8[vth] @m.x1.xdut.xmns2.msky130_fd_pr__nfet_01v8[vds] @m.x1.xdut.xmns2.msky130_fd_pr__nfet_01v8[vdsat] @m.x1.xdut.xm1.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xm1.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xm1.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xm1.msky130_fd_pr__pfet_01v8[vdsat] @m.x1.xdut.xm2.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xm2.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xm2.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xm2.msky130_fd_pr__pfet_01v8[vdsat] @m.x1.xdut.xmsl.msky130_fd_pr__nfet_01v8[vgs] @m.x1.xdut.xmsl.msky130_fd_pr__nfet_01v8[vth] @m.x1.xdut.xmsl.msky130_fd_pr__nfet_01v8[vds] @m.x1.xdut.xmsl.msky130_fd_pr__nfet_01v8[vdsat] @m.x1.xdut.xmsr.msky130_fd_pr__nfet_01v8[vgs] @m.x1.xdut.xmsr.msky130_fd_pr__nfet_01v8[vth] @m.x1.xdut.xmsr.msky130_fd_pr__nfet_01v8[vds] @m.x1.xdut.xmsr.msky130_fd_pr__nfet_01v8[vdsat] @m.x1.xdut.xmcnl.msky130_fd_pr__nfet_01v8[vgs] @m.x1.xdut.xmcnl.msky130_fd_pr__nfet_01v8[vth] @m.x1.xdut.xmcnl.msky130_fd_pr__nfet_01v8[vds] @m.x1.xdut.xmcnl.msky130_fd_pr__nfet_01v8[vdsat] @m.x1.xdut.xmcnr.msky130_fd_pr__nfet_01v8[vgs] @m.x1.xdut.xmcnr.msky130_fd_pr__nfet_01v8[vth] @m.x1.xdut.xmcnr.msky130_fd_pr__nfet_01v8[vds] @m.x1.xdut.xmcnr.msky130_fd_pr__nfet_01v8[vdsat] @m.x1.xdut.xmcpl.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xmcpl.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xmcpl.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xmcpl.msky130_fd_pr__pfet_01v8[vdsat] @m.x1.xdut.xmcpr.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xmcpr.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xmcpr.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xmcpr.msky130_fd_pr__pfet_01v8[vdsat] @m.x1.xdut.xmpl.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xmpl.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xmpl.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xmpl.msky130_fd_pr__pfet_01v8[vdsat] @m.x1.xdut.xmpr.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xmpr.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xmpr.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xmpr.msky130_fd_pr__pfet_01v8[vdsat]
  op
  let vovm = (abs(@m.x1.xdut.xmb0.msky130_fd_pr__pfet_01v8[vgs]) - abs(@m.x1.xdut.xmb0.msky130_fd_pr__pfet_01v8[vth]))
  let vdsm = (abs(@m.x1.xdut.xmb0.msky130_fd_pr__pfet_01v8[vds]) - abs(@m.x1.xdut.xmb0.msky130_fd_pr__pfet_01v8[vdsat]))
  let t = (abs(@m.x1.xdut.xmb1.msky130_fd_pr__pfet_01v8[vgs]) - abs(@m.x1.xdut.xmb1.msky130_fd_pr__pfet_01v8[vth]))
  let vovm = (vovm + t - abs(vovm - t)) / 2
  let t = (abs(@m.x1.xdut.xmb1.msky130_fd_pr__pfet_01v8[vds]) - abs(@m.x1.xdut.xmb1.msky130_fd_pr__pfet_01v8[vdsat]))
  let vdsm = (vdsm + t - abs(vdsm - t)) / 2
  let t = (abs(@m.x1.xdut.xmb2.msky130_fd_pr__pfet_01v8[vgs]) - abs(@m.x1.xdut.xmb2.msky130_fd_pr__pfet_01v8[vth]))
  let vovm = (vovm + t - abs(vovm - t)) / 2
  let t = (abs(@m.x1.xdut.xmb2.msky130_fd_pr__pfet_01v8[vds]) - abs(@m.x1.xdut.xmb2.msky130_fd_pr__pfet_01v8[vdsat]))
  let vdsm = (vdsm + t - abs(vdsm - t)) / 2
  let t = (abs(@m.x1.xdut.xmt.msky130_fd_pr__pfet_01v8[vgs]) - abs(@m.x1.xdut.xmt.msky130_fd_pr__pfet_01v8[vth]))
  let vovm = (vovm + t - abs(vovm - t)) / 2
  let t = (abs(@m.x1.xdut.xmt.msky130_fd_pr__pfet_01v8[vds]) - abs(@m.x1.xdut.xmt.msky130_fd_pr__pfet_01v8[vdsat]))
  let vdsm = (vdsm + t - abs(vdsm - t)) / 2
  let t = (abs(@m.x1.xdut.xmn0.msky130_fd_pr__nfet_01v8[vgs]) - abs(@m.x1.xdut.xmn0.msky130_fd_pr__nfet_01v8[vth]))
  let vovm = (vovm + t - abs(vovm - t)) / 2
  let t = (abs(@m.x1.xdut.xmn0.msky130_fd_pr__nfet_01v8[vds]) - abs(@m.x1.xdut.xmn0.msky130_fd_pr__nfet_01v8[vdsat]))
  let vdsm = (vdsm + t - abs(vdsm - t)) / 2
  let t = (abs(@m.x1.xdut.xmn1.msky130_fd_pr__nfet_01v8[vgs]) - abs(@m.x1.xdut.xmn1.msky130_fd_pr__nfet_01v8[vth]))
  let vovm = (vovm + t - abs(vovm - t)) / 2
  let t = (abs(@m.x1.xdut.xmn1.msky130_fd_pr__nfet_01v8[vds]) - abs(@m.x1.xdut.xmn1.msky130_fd_pr__nfet_01v8[vdsat]))
  let vdsm = (vdsm + t - abs(vdsm - t)) / 2
  let t = (abs(@m.x1.xdut.xmps2.msky130_fd_pr__pfet_01v8[vgs]) - abs(@m.x1.xdut.xmps2.msky130_fd_pr__pfet_01v8[vth]))
  let vovm = (vovm + t - abs(vovm - t)) / 2
  let t = (abs(@m.x1.xdut.xmps2.msky130_fd_pr__pfet_01v8[vds]) - abs(@m.x1.xdut.xmps2.msky130_fd_pr__pfet_01v8[vdsat]))
  let vdsm = (vdsm + t - abs(vdsm - t)) / 2
  let t = (abs(@m.x1.xdut.xmns2.msky130_fd_pr__nfet_01v8[vgs]) - abs(@m.x1.xdut.xmns2.msky130_fd_pr__nfet_01v8[vth]))
  let vovm = (vovm + t - abs(vovm - t)) / 2
  let t = (abs(@m.x1.xdut.xmns2.msky130_fd_pr__nfet_01v8[vds]) - abs(@m.x1.xdut.xmns2.msky130_fd_pr__nfet_01v8[vdsat]))
  let vdsm = (vdsm + t - abs(vdsm - t)) / 2
  let t = (abs(@m.x1.xdut.xm1.msky130_fd_pr__pfet_01v8[vgs]) - abs(@m.x1.xdut.xm1.msky130_fd_pr__pfet_01v8[vth]))
  let vovm = (vovm + t - abs(vovm - t)) / 2
  let t = (abs(@m.x1.xdut.xm1.msky130_fd_pr__pfet_01v8[vds]) - abs(@m.x1.xdut.xm1.msky130_fd_pr__pfet_01v8[vdsat]))
  let vdsm = (vdsm + t - abs(vdsm - t)) / 2
  let t = (abs(@m.x1.xdut.xm2.msky130_fd_pr__pfet_01v8[vgs]) - abs(@m.x1.xdut.xm2.msky130_fd_pr__pfet_01v8[vth]))
  let vovm = (vovm + t - abs(vovm - t)) / 2
  let t = (abs(@m.x1.xdut.xm2.msky130_fd_pr__pfet_01v8[vds]) - abs(@m.x1.xdut.xm2.msky130_fd_pr__pfet_01v8[vdsat]))
  let vdsm = (vdsm + t - abs(vdsm - t)) / 2
  let t = (abs(@m.x1.xdut.xmsl.msky130_fd_pr__nfet_01v8[vgs]) - abs(@m.x1.xdut.xmsl.msky130_fd_pr__nfet_01v8[vth]))
  let vovm = (vovm + t - abs(vovm - t)) / 2
  let t = (abs(@m.x1.xdut.xmsl.msky130_fd_pr__nfet_01v8[vds]) - abs(@m.x1.xdut.xmsl.msky130_fd_pr__nfet_01v8[vdsat]))
  let vdsm = (vdsm + t - abs(vdsm - t)) / 2
  let t = (abs(@m.x1.xdut.xmsr.msky130_fd_pr__nfet_01v8[vgs]) - abs(@m.x1.xdut.xmsr.msky130_fd_pr__nfet_01v8[vth]))
  let vovm = (vovm + t - abs(vovm - t)) / 2
  let t = (abs(@m.x1.xdut.xmsr.msky130_fd_pr__nfet_01v8[vds]) - abs(@m.x1.xdut.xmsr.msky130_fd_pr__nfet_01v8[vdsat]))
  let vdsm = (vdsm + t - abs(vdsm - t)) / 2
  let t = (abs(@m.x1.xdut.xmcnl.msky130_fd_pr__nfet_01v8[vgs]) - abs(@m.x1.xdut.xmcnl.msky130_fd_pr__nfet_01v8[vth]))
  let vovm = (vovm + t - abs(vovm - t)) / 2
  let t = (abs(@m.x1.xdut.xmcnl.msky130_fd_pr__nfet_01v8[vds]) - abs(@m.x1.xdut.xmcnl.msky130_fd_pr__nfet_01v8[vdsat]))
  let vdsm = (vdsm + t - abs(vdsm - t)) / 2
  let t = (abs(@m.x1.xdut.xmcnr.msky130_fd_pr__nfet_01v8[vgs]) - abs(@m.x1.xdut.xmcnr.msky130_fd_pr__nfet_01v8[vth]))
  let vovm = (vovm + t - abs(vovm - t)) / 2
  let t = (abs(@m.x1.xdut.xmcnr.msky130_fd_pr__nfet_01v8[vds]) - abs(@m.x1.xdut.xmcnr.msky130_fd_pr__nfet_01v8[vdsat]))
  let vdsm = (vdsm + t - abs(vdsm - t)) / 2
  let t = (abs(@m.x1.xdut.xmcpl.msky130_fd_pr__pfet_01v8[vgs]) - abs(@m.x1.xdut.xmcpl.msky130_fd_pr__pfet_01v8[vth]))
  let vovm = (vovm + t - abs(vovm - t)) / 2
  let t = (abs(@m.x1.xdut.xmcpl.msky130_fd_pr__pfet_01v8[vds]) - abs(@m.x1.xdut.xmcpl.msky130_fd_pr__pfet_01v8[vdsat]))
  let vdsm = (vdsm + t - abs(vdsm - t)) / 2
  let t = (abs(@m.x1.xdut.xmcpr.msky130_fd_pr__pfet_01v8[vgs]) - abs(@m.x1.xdut.xmcpr.msky130_fd_pr__pfet_01v8[vth]))
  let vovm = (vovm + t - abs(vovm - t)) / 2
  let t = (abs(@m.x1.xdut.xmcpr.msky130_fd_pr__pfet_01v8[vds]) - abs(@m.x1.xdut.xmcpr.msky130_fd_pr__pfet_01v8[vdsat]))
  let vdsm = (vdsm + t - abs(vdsm - t)) / 2
  let t = (abs(@m.x1.xdut.xmpl.msky130_fd_pr__pfet_01v8[vgs]) - abs(@m.x1.xdut.xmpl.msky130_fd_pr__pfet_01v8[vth]))
  let vovm = (vovm + t - abs(vovm - t)) / 2
  let t = (abs(@m.x1.xdut.xmpl.msky130_fd_pr__pfet_01v8[vds]) - abs(@m.x1.xdut.xmpl.msky130_fd_pr__pfet_01v8[vdsat]))
  let vdsm = (vdsm + t - abs(vdsm - t)) / 2
  let t = (abs(@m.x1.xdut.xmpr.msky130_fd_pr__pfet_01v8[vgs]) - abs(@m.x1.xdut.xmpr.msky130_fd_pr__pfet_01v8[vth]))
  let vovm = (vovm + t - abs(vovm - t)) / 2
  let t = (abs(@m.x1.xdut.xmpr.msky130_fd_pr__pfet_01v8[vds]) - abs(@m.x1.xdut.xmpr.msky130_fd_pr__pfet_01v8[vdsat]))
  let vdsm = (vdsm + t - abs(vdsm - t)) / 2
  let a = vovm - 0.0
  let b = vdsm - 0.0
  let mrg = (a + b - abs(a - b)) / 2
  let min_vov_mv = vovm * 1e3
  let min_vdsm_mv = vdsm * 1e3
  echo MEAS min_vov_mv $&min_vov_mv
  echo MEAS min_vdsm_mv $&min_vdsm_mv
  write
  quit 0
.endc"}
