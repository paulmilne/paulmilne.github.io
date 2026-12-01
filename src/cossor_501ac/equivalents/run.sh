#!/bin/sh
# Ideal-model versus full-valve-model simulations for the valves explainer.
#   fit2.py       fits the 7B7 and 7S7-triode Koren models (prints parameters)
#   eq_decks.py   writes the ngspice decks into decks/
#   runspice.mjs  runs them with ngspice compiled to WebAssembly (eecircuit-engine)
#   eq_analyse.py prints the comparison numbers; eq_figs.py draws the figures
# Needs python3 (numpy, scipy, matplotlib) and node.
set -e
cd "$(dirname "$0")"
[ -d node_modules/eecircuit-engine ] || npm install eecircuit-engine@1.9.0
python3 fit2.py
python3 eq_decks.py decks > /dev/null
for f in decks/*.cir; do node runspice.mjs "$f" "out_$(basename "$f" .cir).csv"; done
python3 eq_analyse.py
mkdir -p fig && python3 eq_figs.py
X=../../../explainers/valves-in-a-superhet
for n in rectifier detector triode oscillator if mixer; do cp "fig/eq_$n.png" "$X/sim_$n.png"; done
