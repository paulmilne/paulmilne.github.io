#!/bin/zsh
# World headcount at 80 log-spaced poverty lines ($0.40–$600 a day, 2021 PPP) from the World Bank PIP API, for selected years.
# Together these trace the global distribution (its CDF) in each year, for the growth-incidence ("elephant") curve.
cd "$(dirname $0)/data" && mkdir -p pipgrp2 && cd pipgrp2
for y in 1990 2000 2010 2019 2024; do
for z in $(python3 -c "import math; print(' '.join(f'{10**(math.log10(0.4)+k*(math.log10(600)-math.log10(0.4))/79):.4g}' for k in range(80)))"); do
  [ -s pl_${y}_$z.json ] && continue
  curl -sS --http1.1 --max-time 60 -o pl_${y}_$z.json "https://api.worldbank.org/pip/v1/pip-grp?country=WLD&year=$y&povline=$z&group_by=wb&format=json"
done; done
ls | wc -l
