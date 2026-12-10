#!/bin/sh
# Run every simulation in the wire-break probe posts and write the CSV files beside Part 1.
# Needs ngspice (tested with ngspice 42) and Python 3 with numpy.
cd "$(dirname "$0")"
python3 cable.py          # analytic dead/live ratios (printed)
python3 run_cable.py      # ngspice RC ladder: signal along the cable      -> spice_cable.csv
python3 run_rbreak.py     # ngspice: resistive (partial) break             -> spice_rbreak.csv
python3 ac.py             # ngspice AC: probe tip to second collector      -> spice_rx_ac.csv
python3 det.py            # ngspice transient sweep: detector transfer     -> spice_det.csv
python3 scan.py           # ngspice transient: probe swept across a break  -> spice_scan.csv
