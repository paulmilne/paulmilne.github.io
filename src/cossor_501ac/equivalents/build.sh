#!/bin/sh
# Compile the equivalent-circuit pages and copy one SVG per stage into the explainer.
cd "$(dirname "$0")"
pdflatex -interaction=nonstopmode -halt-on-error equivalents.tex > /dev/null || { echo "FAILED"; tail -20 equivalents.log; exit 1; }
X=../../../explainers/valves-in-a-superhet
i=1
for n in rectifier detector triode oscillator if output mixer; do
  pdf2svg equivalents.pdf "$X/eqc_$n.svg" $i
  i=$((i+1))
done
rm -f equivalents.aux equivalents.log
echo "built: 7 equivalent-circuit SVGs"
