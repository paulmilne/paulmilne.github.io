#!/bin/sh
# Compile the circuitikz schematic to PDF and SVG, make a PNG thumbnail, and copy both into the post.
cd "$(dirname "$0")"
f=note_gen
pdflatex -interaction=nonstopmode -halt-on-error "$f.tex" > /dev/null || { echo "FAILED: $f"; tail -20 "$f.log"; exit 1; }
pdf2svg "$f.pdf" "$f.svg"
sips -s format png -s formatOptions best --resampleWidth 1200 "$f.pdf" --out "$f.png" > /dev/null
rm -f "$f.aux" "$f.log"
cp "$f.svg" "$f.png" ../../../electronics/prof-note-generator/
echo "built: $f (.pdf, .svg, .png)"
