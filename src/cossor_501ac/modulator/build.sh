#!/bin/sh
# Build the modulator schematic (PDF and SVG) and the design numbers, and copy the results into the post.
set -e
cd "$(dirname "$0")"
pdflatex -interaction=nonstopmode -halt-on-error modulator.tex > /dev/null || { echo "FAILED"; tail -20 modulator.log; exit 1; }
pdftocairo -svg modulator.pdf modulator.svg
rm -f modulator.aux modulator.log
cp modulator.svg ../../../electronics/cossor-501ac-3/
python3 analysis.py > design.txt
echo "built: modulator.svg, spectrum.csv, spurs.csv, design.txt"
