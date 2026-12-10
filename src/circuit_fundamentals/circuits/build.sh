#!/bin/sh
# Compile every schematic to PDF, SVG and PNG and copy them into the post folders.
# Needs pdflatex (with circuitikz), pdf2svg, and sips (macOS) or pdftoppm (poppler).
cd "$(dirname "$0")"
POSTS=../../../electronics/circuit-fundamentals
for f in p1_*.tex p2_*.tex p3_*.tex; do
  n=${f%.tex}
  pdflatex -interaction=nonstopmode -halt-on-error "$f" > /dev/null || { echo "FAILED: $n"; tail -25 "$n.log"; exit 1; }
  pdf2svg "$n.pdf" "$n.svg"
  if command -v sips > /dev/null; then
    sips -s format png -s formatOptions best --resampleWidth 1200 "$n.pdf" --out "$n.png" > /dev/null
  else
    pdftoppm -png -singlefile -scale-to-x 1200 -scale-to-y -1 "$n.pdf" "$n"
  fi
  rm -f "$n.aux" "$n.log"
  case $n in
    p1_*) dest=$POSTS/part-1-dc-networks ;;
    p2_*) dest=$POSTS/part-2-ac-impedance ;;
    p3_*) dest=$POSTS/part-3-time-frequency ;;
  esac
  cp "$n.svg" "$n.png" "$dest/"
  echo "built: $n -> $dest"
done
# the four-variable diagram and the bridge also appear on the relationship map
cp p1_variables.svg p1_variables.png $POSTS/relationship-map/
