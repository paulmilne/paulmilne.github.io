#!/bin/sh
# Compile each circuitikz schematic to PDF and SVG, and copy the SVGs into the post folders.
cd "$(dirname "$0")"
for f in crystal_set trf regen superhet complete; do
  pdflatex -interaction=nonstopmode -halt-on-error "$f.tex" > /dev/null || { echo "FAILED: $f"; tail -20 "$f.log"; exit 1; }
  pdf2svg "$f.pdf" "$f.svg"
  rm -f "$f.aux" "$f.log"
done
cp crystal_set.svg ../../../electronics/radio-1-crystal-set/
cp trf.svg ../../../electronics/radio-2-trf/
cp regen.svg ../../../electronics/radio-3-regeneration/
cp superhet.svg ../../../electronics/radio-4-superhet/
cp complete.svg ../../../electronics/radio-5-complete/
echo "built: crystal_set trf regen superhet complete (.pdf, .svg)"
