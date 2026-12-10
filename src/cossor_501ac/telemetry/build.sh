#!/bin/sh
# Build the Part 5 sensor schematic, run the models and the demonstration fit.
set -e
cd "$(dirname "$0")"
pdflatex -interaction=nonstopmode -halt-on-error sensors.tex > /dev/null || { echo "FAILED"; tail -20 sensors.log; exit 1; }
pdftocairo -svg sensors.pdf sensors.svg
rm -f sensors.aux sensors.log
mkdir -p ../../../electronics/cossor-501ac-5
cp sensors.svg ../../../electronics/cossor-501ac-5/
python3 surge.py > part5.txt
python3 thermal.py >> part5.txt
echo "built: sensors.svg, fit_demo.csv, part5.txt"
