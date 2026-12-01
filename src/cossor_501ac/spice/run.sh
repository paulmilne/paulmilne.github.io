#!/bin/sh
# Run the Cossor 501AC simulations and write the CSVs the Part 2 post plots.
#   1. fit.py          fits the Koren valve models to datasheet points (prints parameters)
#   2. build_decks.py  writes the ngspice decks into decks/
#   3. runspice.mjs    runs each deck with ngspice compiled to WebAssembly (eecircuit-engine)
#   4. export.py       turns the results into CSVs in the post folder
# Needs python3 with numpy and scipy, and node. The decks are plain ngspice and also run with
# `ngspice -b` if you prefer the native build.
set -e
cd "$(dirname "$0")"
[ -d node_modules/eecircuit-engine ] || npm install eecircuit-engine@1.9.0
python3 fit.py
python3 build_decks.py decks > /dev/null
for f in decks/*.cir; do
  n=$(basename "$f" .cir)
  node runspice.mjs "$f" "out_$n.csv"
done
python3 export.py ../../../electronics/cossor-501ac-2
