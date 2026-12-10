#!/bin/bash
# Monte Carlo for Limits to Growth Part 2: three Latin hypercube samples of 4,000 runs each. Run from src/world3.
set -e; mkdir -p derived
node mc.mjs 4000 20261206 > derived/mc_runs.json
node mc.mjs 4000 777 > derived/mc_runs_b.json
node mc.mjs 4000 4242 > derived/mc_runs_c.json
