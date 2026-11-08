#!/usr/bin/env bash
# Build the TikZ figures in this folder (needs a TeX installation with pdflatex; the PNG needs Ghostscript).
#
#   docs/figures/build.sh            every figure
#   docs/figures/build.sh fig3_layout_framework
#
# For each <name>.tex:  <name>.pdf (manuscript), and for the README  <name>_status.pdf + .png with the stage
# overlay (\FigStatus defined) when the source has one, else <name>.png.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
names=("$@"); [ ${#names[@]} -eq 0 ] && names=($(ls *.tex | sed 's/\.tex$//'))
render() {   # render <pdf> <stem>: a 300 dpi PNG for the README
  gs -q -dSAFER -dBATCH -dNOPAUSE -sDEVICE=png16m -r300 -dTextAlphaBits=4 -dGraphicsAlphaBits=4 \
     -sOutputFile="$2.png" "$1"
}
for n in "${names[@]}"; do
  pdflatex -interaction=nonstopmode -halt-on-error "$n.tex" > /dev/null
  echo "$n.pdf"
  if grep -q '\\ifdefined\\FigStatus' "$n.tex"; then
    pdflatex -interaction=nonstopmode -halt-on-error -jobname="${n}_status" "\def\FigStatus{}\input{$n}" > /dev/null
    render "${n}_status.pdf" "${n}_status"; echo "${n}_status.pdf .png"
  else
    render "$n.pdf" "$n"; echo "$n.png"
  fi
done
rm -f -- *.aux *.log
