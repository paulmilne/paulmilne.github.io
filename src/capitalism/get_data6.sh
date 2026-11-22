#!/bin/bash
# Downloads for Part 6 (the rich West). Run from src/capitalism; writes to data6/ (large: keep out of git).
set -e; mkdir -p data6 && cd data6
# OECD Data Explorer (SDMX): income distribution, house prices, average wages, earnings deciles
for x in "OECD.WISE.INE,DSD_WISE_IDD@DF_IDD,1.0 idd" "OECD.ECO.MPD,DSD_AN_HOUSE_PRICES@DF_HOUSE_PRICES,1.0 house" "OECD.ELS.SAE,DSD_EARNINGS@AV_AN_WAGE,1.0 avwage" "OECD.ELS.SAE,DSD_EARNINGS@DEC_I,1.0 deciles"; do
  set -- $x; curl -s -o oecd_$2.csv "https://sdmx.oecd.org/public/rest/data/$1/all?startPeriod=1970&format=csvfilewithlabels"; sleep 3; done
# World Inequality Database bulk file (~800 MB); keep twelve countries and the variables used
curl -s -o wid_all.zip https://wid.world/bulk_download/wid_all_data.zip
mkdir -p wid && for c in US GB DE FR IT ES NL SE CA AU JP KR; do unzip -o -q wid_all.zip "WID_data_$c.csv" -d wid; done
awk -F';' 'FNR==1 && NR!=1{next} NR==1 || ($4>=1970 && ($2 ~ /^(aptinc992j|adiinc992j|sptinc992j|sdiinc992j|shweal992j|inyixx999i|xlcusp999i|anninc992i|npopul992i|ahweal992j)$/))' wid/WID_data_*.csv > wid_west.csv
awk -F';' 'FNR==1{next} $2 ~ /^(whweal999i|wpweal999i|wnweal999i)$/' wid/WID_data_*.csv > wid_wealthratio.csv
gzip -kf wid_west.csv wid_wealthratio.csv oecd_*.csv
# World Bank PIP line-up medians for the 36 Pew countries and China
mkdir -p pipmed
for c in CAN USA FRA ITA GBR ESP GRC NLD DEU SWE HUN POL AUS JPN KOR MYS LKA THA SGP PHL IDN BGD IND TUR TUN ISR ZAF KEN NGA GHA COL PER MEX BRA CHL ARG CHN; do for y in 2004 2014 2019 2023; do echo $c $y; done; done |
  xargs -P 8 -n 2 sh -c 'curl -s -o pipmed/$0_$1.json "https://api.worldbank.org/pip/v1/pip?country=$0&year=$1&povline=3&fill_gaps=true&format=json"'
# Our World in Data
for s in gdp-per-capita-worldbank labor-productivity-per-hour-pennworldtable material-footprint-per-capita labor-share-of-gdp; do
  curl -s -o owid_$s.csv "https://ourworldindata.org/grapher/$s.csv?v=1&csvType=full&useColumnShortNames=true"; done
# Penn World Table labour share via FRED (only the US, France and Italy downloaded reliably)
mkdir -p fred && for c in USA FRA ITA; do curl -s -o fred/LABSHP${c}156NRUG.csv "https://fred.stlouisfed.org/graph/fredgraph.csv?id=LABSHP${c}156NRUG"; sleep 2; done
# Pew Spring 2024 "children better or worse off" figures: transcribed by hand from Pew's chart into pew_children_2024.csv
curl -s -o pew_children.png "https://www.pewresearch.org/wp-content/uploads/sites/20/2025/01/pg_2025.01.09_inequality_3_01.png"
