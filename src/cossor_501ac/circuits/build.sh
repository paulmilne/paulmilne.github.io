#!/bin/sh
# Compile the Cossor 501AC circuitikz schematic to PDF and SVG and copy the SVG into both posts.
cd "$(dirname "$0")"
pdflatex -interaction=nonstopmode -halt-on-error cossor_501ac.tex > /dev/null || { echo "FAILED"; tail -20 cossor_501ac.log; exit 1; }
pdf2svg cossor_501ac.pdf cossor_501ac.svg
rm -f cossor_501ac.aux cossor_501ac.log
cp cossor_501ac.svg ../../../electronics/cossor-501ac/
cp cossor_501ac.svg ../../../electronics/cossor-501ac-2/
echo "built: cossor_501ac (.pdf, .svg)"
