"""The case-study report: every number from the projects' own result files.

    python docs/report/make_report.py      # -> docs/report/case_studies.tex, then pdflatex

Reads, per case: ``results/forward/surrogate.json`` (the drawn circuit, model
against SPICE; each pass's p90 error on fresh points), ``results/inverse/design.json``
(the specs, the chosen design, SPICE's confirmation). The prose is in
narrative.py; the tables are generated.
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
FIG = HERE / "fig"

UNITS = {"_db": "dB", "_mhz": "MHz", "_khz": "kHz", "_deg": "deg", "_ua": "uA", "_uw": "uW", "_v": "V",
         "_nv_rthz": "nV/rtHz", "_mv_per_v": "mV/V", "_mv_per_ma": "mV/mA", "_mv": "mV", "_uv_per_c": "uV/C",
         "_um2": "um2", "_us": "us", "_pct_per_v": "%/V"}
NICE = {"gain_db": "gain", "gbw_mhz": "GBW", "pm_deg": "phase margin", "pm_max_deg": "PM at load-step top",
        "isup_ua": "supply current", "power_uw": "power", "vnoise_nv_rthz": "input noise", "vout_v": "V$_\\mathrm{out}$",
        "load_reg_mv_per_ma": "load regulation", "line_reg_mv_per_v": "line regulation", "iq_ua": "quiescent current",
        "lg_db": "loop gain", "ugf_khz": "unity-gain freq.", "psrr_db": "PSRR", "vref_v": "V$_\\mathrm{REF}$",
        "line_mv_per_v": "line sensitivity", "vref_pp_mv": "curvature (pk-pk)", "tc20_uv_per_c": "TC at 20$^\\circ$C",
        "vocm_v": "output CM", "cmrr_db": "CMRR", "area_um2": "gate area", "load_tran_mv": "load-step dip",
        "line_tran_mv": "line-step dip", "slew_up_vus": "slew (up)", "slew_dn_vus": "slew (down)",
        "startup_us": "startup", "isink_ua": "sink current", "isource_ua": "source current",
        "isink_line_pct_per_v": "line sensitivity (sink)", "isink_pp_ua": "sink drift (pk-pk)",
        "isource_pp_ua": "source drift (pk-pk)"}
TEXUNIT = {"dB": "dB", "MHz": "MHz", "kHz": "kHz", "deg": "$^\\circ$", "uA": "$\\mu$A", "uW": "$\\mu$W", "V": "V",
           "nV/rtHz": "nV/$\\sqrt{\\mathrm{Hz}}$", "mV/V": "mV/V", "mV/mA": "mV/mA", "mV": "mV",
           "uV/C": "$\\mu$V/$^\\circ$C", "um2": "$\\mu$m$^2$", "us": "$\\mu$s", "%/V": "\\%/V", "": ""}


def unit(metric: str) -> str:
    for suffix, u in sorted(UNITS.items(), key=lambda kv: -len(kv[0])):
        if metric.endswith(suffix):
            return TEXUNIT[u]
    return ""


def nice(metric: str) -> str:
    return NICE.get(metric, metric.replace("_", "\\_"))


def fmt(v, nd=4) -> str:
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return "--"
    return f"{v:.{nd}g}"


def load(path: Path):
    return json.loads(path.read_text()) if path.is_file() else None


# ----------------------------------------------------------------------
def forward_tables(project: str):
    """(baseline table, accuracy table, summary dict) of a project's forward model."""
    s = load(REPO / "projects" / project / "results/forward/surrogate.json")
    if s is None:
        return "", "", {}
    rows = []
    for m, b in s["baseline"]["metrics"].items():
        tol = s["tolerance"].get(m, {})
        kind = tol.get("kind")
        err = f"{b['error']:+.2f} {'\\%' if kind in ('rel', 'mix') else unit(m)}"
        rows.append(f"{nice(m)} & {fmt(b['model'])} & {fmt(b['spice'])} & {err} \\\\")
    base = ("\\begin{tabular}{lrrr}\\toprule metric & model & SPICE & error \\\\ \\midrule\n"
            + "\n".join(rows) + "\n\\bottomrule\\end{tabular}")
    last = s["passes"][-1]
    rows = []
    for m, st in last["metrics"].items():
        tol = s["tolerance"].get(m, {})
        kind, val, floor = tol.get("kind"), tol.get("value"), tol.get("floor")
        u = "\\%" if kind in ("rel", "mix") else unit(m)
        tstr = (f"{fmt(val, 3)}\\% + {fmt(floor, 3)}" if kind == "mix" else f"{fmt(val, 3)} {u}") if val is not None else "--"
        ok = last["within_tolerance"].get(m)
        rows.append(f"{nice(m)} & {fmt(st['tables']['p90'], 3)} & {fmt(st['devices']['p90'], 3)} & "
                    f"{fmt(st['surrogate']['p90'], 3)} & {tstr} & {'yes' if ok else 'no'} \\\\")
    acc = ("\\begin{tabular}{lrrrrc}\\toprule metric & bare tables & + widths & surrogate & tolerance & inside \\\\ \\midrule\n"
           + "\n".join(rows) + "\n\\bottomrule\\end{tabular}")
    summary = {"converged_at": s.get("converged_at_pass"), "passes": len(s["passes"]),
               "points": sum(p["points"] for p in s["passes"]), "fingers": s.get("fingers", {}).get("mode", "single")}
    return base, acc, summary


def inverse_table(project: str):
    d = load(REPO / "projects" / project / "results/inverse/design.json")
    if d is None:
        return "", {}
    rows, unverified, failed = [], [], []
    for sp in d["specs"]:
        # a SPICE-only spec SPICE reported nothing for (CS5's startup: the transient
        # stalls) is unverified, not failed
        c = sp.get("confirmed")
        blank = sp.get("spice_only") and (c is None or (isinstance(c, float) and c != c))
        if not sp.get("met"):
            (unverified if blank else failed).append(sp["metric"])
        lo, hi = sp.get("min"), sp.get("max")
        bound = (f"$\\geq$ {fmt(lo)}" if lo is not None and hi is None else f"$\\leq$ {fmt(hi)}" if hi is not None and lo is None
                 else f"{fmt(lo)} -- {fmt(hi)}")
        rows.append(f"{nice(sp['metric'])} & {bound} {unit(sp['metric'])} & "
                    f"{fmt(sp.get('surrogate')) if not sp.get('spice_only') else 'SPICE only'} & {fmt(sp.get('confirmed'))} & "
                    f"{'yes' if sp.get('met') else 'unverified' if blank else '\\textbf{no}'} \\\\")
    obj = d["objective"]
    key = obj.get("minimize") or obj.get("maximize")
    tab = ("\\begin{tabular}{llrrc}\\toprule metric & spec & surrogate & SPICE & met \\\\ \\midrule\n"
           + "\n".join(rows) + "\n\\bottomrule\\end{tabular}")
    return tab, {"objective": key, "surrogate": obj.get("surrogate"), "spice": obj.get("spice"),
                 "all_met": d.get("all_specs_met"), "unverified": unverified, "failed": failed,
                 "search": d.get("search", {}), "rounds": len(d.get("rounds", []))}


def copy_fig(project: str, rel: str, name: str) -> str | None:
    src = REPO / "projects" / project / "results" / rel
    if not src.is_file():
        return None
    FIG.mkdir(parents=True, exist_ok=True)
    dst = FIG / name
    shutil.copyfile(src, dst)
    return f"fig/{name}"


# ----------------------------------------------------------------------
# the document
# ----------------------------------------------------------------------
CASES = [
    # (id, title, project, PDK, gold standard, published reference)
    ("CS1", "Low-dropout regulator", "ldo-tt08", "SKY130",
     "devstdin, Tiny Tapeout 8 (\\texttt{tt\\_um\\_devstdin\\_LDO\\_OSC}), silicon proven",
     "devstdin's LDO artefacts: 1.8\\,V out of 3.3\\,V, PM $\\geq 45^\\circ$ at 50\\,pF, PSRR $\\geq 40$\\,dB at 10\\,Hz"),
    ("CS2", "Two-stage OTA", "ota-tt08", "SKY130",
     "devstdin, Tiny Tapeout 8 (the bandgap's OTA), silicon proven",
     "devstdin: 96.4\\,dB and 97$^\\circ$ at their conditions"),
    ("CS3", "FDDA (instrumentation-amplifier core)", "fdda-ina", "SKY130",
     "SkillSurf, SMACD 2026 (os-ina-pso-smacd\\_2026)", "the study's netlist and specs"),
    ("CS4a", "Bandgap reference (PNP)", "bgr-tt08", "SKY130",
     "devstdin, Tiny Tapeout 8 (\\texttt{bmbg}), silicon proven",
     "devstdin: 1.226\\,V, $-3.1\\,\\mu$V/$^\\circ$C, 7.4\\,mV over $-40\\ldots140^\\circ$C"),
    ("CS4b", "Bandgap reference (all-CMOS)", "bgr-ihp", "IHP SG13G2",
     "IHP-AnalogAcademy, module 1", "none stated in IHP's text; its design in SPICE is the reference"),
    ("CS5", "Vth current reference", "vthref-tt08", "SKY130",
     "devstdin, Tiny Tapeout 8 artefacts (\\texttt{vthref}); its on-chip status is not stated there",
     "devstdin: a 10\\,$\\mu$A reference; output-current curvature $\\leq 1\\,\\mu$A (sink and source), startup $\\leq 20$\\,ms"),
]


def tex_escape(s: str) -> str:
    return s.replace("_", "\\_").replace("%", "\\%")


def status_row(cid, title, project, pdk_name, *_):
    _, _, fs = forward_tables(project)
    _, inv = inverse_table(project)
    if fs:
        fw = (f"converged, pass {fs['converged_at']}" if fs["converged_at"] is not None
              else f"not converged ({fs['passes']} passes)")
    else:
        fw = "--"
    if inv:
        iv = ("all specs met in SPICE" if inv["all_met"] else
              f"every spec SPICE measured met; {', '.join(nice(m) for m in inv['unverified'])} unverified"
              if inv["unverified"] and not inv["failed"] else "not every spec met")
        iv += f"; {nice(inv['objective'])} {fmt(inv['spice'])} {unit(inv['objective'])}"
    else:
        iv = "--"
    return f"{cid} & {title} & {pdk_name} & {fw} & {iv} \\\\"


def case_section(cid, title, project, pdk_name, gold, published, narrative: str) -> str:
    base, acc, fs = forward_tables(project)
    inv_tab, inv = inverse_table(project)
    parity = copy_fig(project, "forward/plots/parity.png", f"{project}_parity.png")
    specs = copy_fig(project, "inverse/plots/specs.png", f"{project}_specs.png")
    L = [f"\\section{{{cid}: {title} ({pdk_name})}}", f"\\textbf{{Gold standard.}} {gold}. "
         f"\\textbf{{Published reference.}} {published}. \\textbf{{Project.}} \\texttt{{projects/{tex_escape(project)}}}.\\par\\medskip",
         narrative]
    if base:
        L += ["\\subsection*{The drawn circuit: model against SPICE}",
              "\\begin{center}\\small " + base + "\\end{center}"]
    if acc:
        L += [f"\\subsection*{{The forward model on fresh points (pass {fs['passes'] - 1}, p90 of $|$error$|$)}}",
              f"{fs['points']} SPICE points in {fs['passes']} pass(es); finger plan: {fs['fingers']}. "
              "\\emph{Bare tables}: the lookup tables alone; \\emph{+ widths}: with the width "
              "characterization; \\emph{surrogate}: with the metric calibration fitted on earlier passes.",
              "\\begin{center}\\small " + acc + "\\end{center}"]
    if parity:
        L += ["\\begin{center}\\includegraphics[width=0.62\\linewidth]{" + parity + "}\\end{center}"]
    if inv_tab:
        s = inv["search"]
        L += ["\\subsection*{Inverse sizing: the specs, searched on the surrogate, confirmed in SPICE}",
              f"Objective: minimise {nice(inv['objective'])} --- surrogate {fmt(inv['surrogate'])}, "
              f"SPICE {fmt(inv['spice'])} {unit(inv['objective'])}. Search: {s.get('screen', '--')} screened, "
              f"{s.get('optimise', '--')} optimised, {inv['rounds']} SPICE round(s).",
              "\\begin{center}\\small " + inv_tab + "\\end{center}"]
    if specs:
        L += ["\\begin{center}\\includegraphics[width=0.72\\linewidth]{" + specs + "}\\end{center}"]
    return "\n".join(L)


PREAMBLE = r"""\documentclass[10pt,a4paper]{article}
\usepackage[margin=2.1cm]{geometry}
\usepackage{graphicx,booktabs,array,xcolor,hyperref,tabularx}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\hypersetup{colorlinks=true,linkcolor=black,urlcolor=blue!50!black}
\setlength{\parskip}{0.45em}\setlength{\parindent}{0pt}\sloppy
\title{Analog sizing on silicon-proven designs\\\large Six case studies of the gm/ID forward model and inverse flow, on SKY130 and IHP SG13G2}
\author{llm-analog-sizing, branch \texttt{forward-inverse-flow}}
\date{%DATE%}
\begin{document}\maketitle
"""


def build(narr: dict, date: str) -> Path:
    L = [PREAMBLE.replace("%DATE%", date)]
    L += [narr["summary"],
          "\\begin{center}\\small\\begin{tabularx}{\\linewidth}{l>{\\raggedright}X l>{\\raggedright}X>{\\raggedright\\arraybackslash}X}"
          "\\toprule case & circuit & PDK & forward model & inverse sizing \\\\ \\midrule"]
    L += [status_row(*c) for c in CASES]
    L += ["\\bottomrule\\end{tabularx}\\end{center}", narr["findings"], narr["method"]]
    for c in CASES:
        L.append(case_section(*c, narr.get(c[0], "")))
    L.append(narr["limits"])
    L.append(narr["appendix"])
    L.append("\\end{document}\n")
    out = HERE / "case_studies.tex"
    out.write_text("\n\n".join(L))
    return out


def main() -> Path:
    import subprocess
    import sys
    from datetime import date

    sys.path.insert(0, str(HERE))
    import narrative as N

    narr = {"summary": getattr(N, "SUMMARY", "\\section{Summary}"), "findings": getattr(N, "FINDINGS", ""),
            "method": N.METHOD, "limits": N.LIMITS, "appendix": N.APPENDIX,
            **{c[0]: getattr(N, c[0], "") for c in CASES}}
    tex = build(narr, date.today().strftime("%d %B %Y"))
    for _ in range(2):        # twice: references
        r = subprocess.run(["/Library/TeX/texbin/pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                            tex.name], cwd=HERE, capture_output=True, text=True)
        if r.returncode:
            print(r.stdout[-3000:])
            raise SystemExit("pdflatex failed")
    pdf = REPO / "docs" / "case-studies-report.pdf"
    shutil.copyfile(HERE / "case_studies.pdf", pdf)
    return pdf


if __name__ == "__main__":
    print(main())
