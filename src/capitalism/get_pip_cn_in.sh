#!/bin/zsh
# China and India headcounts at the same 80 poverty lines as get_pip.sh (World Bank PIP, line-up estimates), so that
# the global distribution can be recomputed without them.
cd "$(dirname $0)/data" && mkdir -p pipcty && cd pipcty
lines=$(python3 -c "import math; print(' '.join(f'{10**(math.log10(0.4)+k*(math.log10(600)-math.log10(0.4))/79):.4g}' for k in range(80)))")
for c in CHN IND; do for y in 1990 2000 2010 2019 2024; do for z in ${=lines}; do
  [ -s ${c}_${y}_$z.json ] || echo "$c $y $z"; done; done; done | xargs -P 8 -n 3 sh -c 'curl -sS --http1.1 --max-time 90 -o "$0_$1_$2.json" "https://api.worldbank.org/pip/v1/pip?country=$0&year=$1&povline=$2&fill_gaps=true&format=json"'
ls | wc -l
