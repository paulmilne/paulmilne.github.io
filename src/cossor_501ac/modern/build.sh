#!/bin/sh
# Build the Part 4 additions schematic and print the design numbers.
set -e
cd "$(dirname "$0")"
pdflatex -interaction=nonstopmode -halt-on-error additions.tex > /dev/null || { echo "FAILED"; tail -20 additions.log; exit 1; }
pdftocairo -svg additions.pdf additions.svg
rm -f additions.aux additions.log
mkdir -p ../../../electronics/cossor-501ac-4
cp additions.svg ../../../electronics/cossor-501ac-4/
python3 part4.py > part4.txt
echo "built: additions.svg, part4.txt"
