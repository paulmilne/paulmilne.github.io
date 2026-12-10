#!/bin/bash
# Downloads for the World section's World3 posts. Run from src/world3; writes to data/.
# Downloaded 6 December 2026. The sources revise these series; re-running fetches the latest editions.
set -e; mkdir -p data && cd data
# --- World3 model code: PyWorld3-03 (World3-03, validated against STELLA; CeCILL 2.1), pinned to a commit
#     and the original PyWorld3 (World3 as in Dynamics of Growth in a Finite World, 1974) from PyPI
curl -sSfL --retry 3 -o pyworld3_03.tar.gz "https://codeload.github.com/TimSchell98/PyWorld3-03/tar.gz/1f1b2f40637e2c77202df8ed12d7f9fb225340d7"
# --- World Bank (World aggregate): population, crude birth and death rates, life expectancy,
#     manufacturing and industry value added (constant 2015 US$), gross fixed capital formation (constant)
WB="https://api.worldbank.org/v2/country/WLD/indicator"
for i in SP.POP.TOTL SP.DYN.CBRT.IN SP.DYN.CDRT.IN SP.DYN.LE00.IN NV.IND.MANF.KD NV.IND.TOTL.KD NE.GDI.FTOT.KD NY.GDP.MKTP.KD; do
  curl -sSfL --retry 3 -o "wb_$i.json" "$WB/$i?format=json&per_page=200"; sleep 1; done
# --- FAO food supply (kcal per person per day), via Our World in Data
curl -sSfL --retry 3 -o owid_calories.csv "https://ourworldindata.org/grapher/daily-per-capita-caloric-supply.csv?v=1&csvType=full&useColumnShortNames=true"
# --- Energy Institute fossil fuel consumption and Global Carbon Budget CO2, via Our World in Data's GitHub datasets
curl -sSfL --retry 3 -o owid_energy.csv "https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv"
curl -sSfL --retry 3 -o owid_co2.csv "https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv"
# --- NOAA Global Monitoring Laboratory: annual mean CO2 at Mauna Loa, 1959 onwards
curl -sSfL --retry 3 -o noaa_co2_mlo.csv "https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_annmean_mlo.csv"
# --- UNDP Human Development Report 2025: composite indices time series (HDI, schooling), 1990-2023
curl -sSfL --retry 3 -o hdr25.csv "https://hdr.undp.org/sites/default/files/2025_HDR/HDR25_Composite_indices_complete_time_series.csv"
