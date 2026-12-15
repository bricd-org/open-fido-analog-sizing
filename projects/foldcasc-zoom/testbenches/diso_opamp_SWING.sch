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
C {vsource.sym} -400 400 0 0 {name=Vin value='VCM_V'}
C {devices/lab_pin.sym} -400 370 0 1 {name=l5 sig_type=std_logic lab=IN}
C {devices/gnd.sym} -400 430 0 0 {name=lg6 lab=0}
C {res.sym} -200 260 0 0 {name=RIN value=1Meg}
C {devices/lab_pin.sym} -200 230 0 1 {name=l7 sig_type=std_logic lab=IN}
C {devices/lab_pin.sym} -200 290 0 1 {name=l8 sig_type=std_logic lab=INN}
C {res.sym} 260 260 0 0 {name=RFB value=1Meg}
C {devices/lab_pin.sym} 260 230 0 1 {name=l9 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} 260 290 0 1 {name=l10 sig_type=std_logic lab=INN}
C {dut_opamp.sym} 0 0 0 0 {name=x1}
C {devices/lab_pin.sym} -160 -10 0 0 {name=l11 sig_type=std_logic lab=CM}
C {devices/lab_pin.sym} -160 10 0 0 {name=l12 sig_type=std_logic lab=INN}
C {devices/lab_pin.sym} 160 -10 0 1 {name=l13 sig_type=std_logic lab=OUT}
C {devices/lab_pin.sym} -70 -50 0 0 {name=l14 sig_type=std_logic lab=VDD}
C {devices/gnd.sym} -70 50 0 0 {name=lg15 lab=0}
C {capa.sym} 160 260 0 0 {name=CL value='CL_F'}
C {devices/lab_pin.sym} 160 230 0 1 {name=l16 sig_type=std_logic lab=OUT}
C {devices/gnd.sym} 160 290 0 0 {name=lg17 lab=0}
C {devices/code_shown.sym} 1600 -200 0 0 {name=COMMANDS
only_toplevel=false
value=".control
  save all @m.x1.xdut.xmb0.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xmb0.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xmb0.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xmb0.msky130_fd_pr__pfet_01v8[vdsat] @m.x1.xdut.xmb1.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xmb1.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xmb1.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xmb1.msky130_fd_pr__pfet_01v8[vdsat] @m.x1.xdut.xmb2.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xmb2.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xmb2.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xmb2.msky130_fd_pr__pfet_01v8[vdsat] @m.x1.xdut.xmt.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xmt.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xmt.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xmt.msky130_fd_pr__pfet_01v8[vdsat] @m.x1.xdut.xmn0.msky130_fd_pr__nfet_01v8[vgs] @m.x1.xdut.xmn0.msky130_fd_pr__nfet_01v8[vth] @m.x1.xdut.xmn0.msky130_fd_pr__nfet_01v8[vds] @m.x1.xdut.xmn0.msky130_fd_pr__nfet_01v8[vdsat] @m.x1.xdut.xmn1.msky130_fd_pr__nfet_01v8[vgs] @m.x1.xdut.xmn1.msky130_fd_pr__nfet_01v8[vth] @m.x1.xdut.xmn1.msky130_fd_pr__nfet_01v8[vds] @m.x1.xdut.xmn1.msky130_fd_pr__nfet_01v8[vdsat] @m.x1.xdut.xmps2.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xmps2.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xmps2.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xmps2.msky130_fd_pr__pfet_01v8[vdsat] @m.x1.xdut.xmns2.msky130_fd_pr__nfet_01v8[vgs] @m.x1.xdut.xmns2.msky130_fd_pr__nfet_01v8[vth] @m.x1.xdut.xmns2.msky130_fd_pr__nfet_01v8[vds] @m.x1.xdut.xmns2.msky130_fd_pr__nfet_01v8[vdsat] @m.x1.xdut.xm1.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xm1.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xm1.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xm1.msky130_fd_pr__pfet_01v8[vdsat] @m.x1.xdut.xm2.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xm2.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xm2.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xm2.msky130_fd_pr__pfet_01v8[vdsat] @m.x1.xdut.xmsl.msky130_fd_pr__nfet_01v8[vgs] @m.x1.xdut.xmsl.msky130_fd_pr__nfet_01v8[vth] @m.x1.xdut.xmsl.msky130_fd_pr__nfet_01v8[vds] @m.x1.xdut.xmsl.msky130_fd_pr__nfet_01v8[vdsat] @m.x1.xdut.xmsr.msky130_fd_pr__nfet_01v8[vgs] @m.x1.xdut.xmsr.msky130_fd_pr__nfet_01v8[vth] @m.x1.xdut.xmsr.msky130_fd_pr__nfet_01v8[vds] @m.x1.xdut.xmsr.msky130_fd_pr__nfet_01v8[vdsat] @m.x1.xdut.xmcnl.msky130_fd_pr__nfet_01v8[vgs] @m.x1.xdut.xmcnl.msky130_fd_pr__nfet_01v8[vth] @m.x1.xdut.xmcnl.msky130_fd_pr__nfet_01v8[vds] @m.x1.xdut.xmcnl.msky130_fd_pr__nfet_01v8[vdsat] @m.x1.xdut.xmcnr.msky130_fd_pr__nfet_01v8[vgs] @m.x1.xdut.xmcnr.msky130_fd_pr__nfet_01v8[vth] @m.x1.xdut.xmcnr.msky130_fd_pr__nfet_01v8[vds] @m.x1.xdut.xmcnr.msky130_fd_pr__nfet_01v8[vdsat] @m.x1.xdut.xmcpl.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xmcpl.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xmcpl.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xmcpl.msky130_fd_pr__pfet_01v8[vdsat] @m.x1.xdut.xmcpr.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xmcpr.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xmcpr.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xmcpr.msky130_fd_pr__pfet_01v8[vdsat] @m.x1.xdut.xmpl.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xmpl.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xmpl.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xmpl.msky130_fd_pr__pfet_01v8[vdsat] @m.x1.xdut.xmpr.msky130_fd_pr__pfet_01v8[vgs] @m.x1.xdut.xmpr.msky130_fd_pr__pfet_01v8[vth] @m.x1.xdut.xmpr.msky130_fd_pr__pfet_01v8[vds] @m.x1.xdut.xmpr.msky130_fd_pr__pfet_01v8[vdsat]
  dc vin 0 1.8 2m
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
  let b = vdsm - 0.01
  let mrg = (a + b - abs(a - b)) / 2
  * the sweep point whose output is nearest VCM, then outward while every rule holds
  let dv = abs(v(OUT) - v(CM))
  let n = length(dv)
  let ic = 0
  let k = 1
  while k < n
    if dv[k] < dv[ic]
      let ic = k
    end
    let k = k + 1
  end
  let lo = ic
  let hi = ic
  if mrg[ic] >= 0
    let go = 1
    while go > 0
      let go = 0
      if lo > 0
        if mrg[lo - 1] >= 0
          let lo = lo - 1
          let go = 1
        end
      end
    end
    let go = 1
    while go > 0
      let go = 0
      if hi < n - 1
        if mrg[hi + 1] >= 0
          let hi = hi + 1
          let go = 1
        end
      end
    end
    let vo = v(OUT)
    let swing_vpp = abs(vo[hi] - vo[lo])
  else
    let swing_vpp = 0
  end
  echo MEAS swing_vpp $&swing_vpp
  write
  quit 0
.endc"}
