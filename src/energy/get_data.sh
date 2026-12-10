#!/bin/bash
# Downloads for "UK Energy" (economics/energy-1 to energy-4). Run from src/energy; writes to data/.
# Downloaded 5 December 2026. Re-running fetches the latest vintages.
set -e; mkdir -p data && cd data
# Our World in Data: energy dataset (Energy Institute Statistical Review 2025, substitution method; Shift Project; Ember 2026) and codebook
curl -sL -o owid_energy.csv https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv
curl -sL -o owid_energy_codebook.csv https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-codebook.csv
# Our World in Data: CO2 and greenhouse gas emissions (Global Carbon Project and others)
curl -sL -o owid_co2.csv https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv
# Brent spot price, daily (US EIA, compiled by datasets/oil-prices)
curl -sL -o brent_daily.csv https://raw.githubusercontent.com/datasets/oil-prices/main/data/brent-daily.csv
cd ..
# NSTA field production (PPRS) from the NSTA open data ArcGIS service: writes data/nsta_pprs_*.csv and .json
python3 get_nsta.py
# Hansard spoken contributions mentioning people, institutions and policy phrases: writes data/hansard_mentions.csv and hansard_party.csv
python3 get_hansard.py
# Part 1 also uses the Bank of England's "A millennium of macroeconomic data" v3.1, downloaded by ../productivity/get_data.sh
# Part 2 also uses ../productivity/part2_results.json (DESNZ Energy Prices International Comparisons, table 5.4.1)
