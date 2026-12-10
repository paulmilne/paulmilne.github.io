#!/bin/bash
# Source files for the "Bricks, Mortar and Money" property series. Run from src/property; writes to data/raw/.
# The tidy CSVs in data/ were extracted from these files on 6 December 2026 (see data/SOURCES.md for which sheet and
# rows each CSV comes from). Publishers revise these tables, so re-running fetches later editions.
# The series also reuses files already in the repository: the Bank of England's Millennium of Macroeconomic Data
# (src/capitalism/data/boe_millennium.xlsx), the OECD house price indicators (src/productivity/data/oecd_hpi.csv), ONS
# CPIH and average weekly earnings (src/productivity/data/ons_l522.csv, ons_kab9.csv) and the ONS population estimates
# and projections (src/population/data/).
set -e; mkdir -p data/raw && cd data/raw
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
get() { curl -sfL --retry 4 --retry-delay 20 -A "$UA" -o "$1" "$2"; sleep 2; }
A=https://assets.publishing.service.gov.uk/media
# MHCLG live tables: dwelling stock by tenure (104), house building historical series (244 England; 241 UK, 245 Wales,
# 246 Scotland, 247 Northern Ireland, discontinued in 2019), components of net supply (120), social housing sales (678)
get LiveTable104.ods $A/6a0dcbcc40a9c699fd826eec/LiveTable104.ods
get LiveTable244.ods $A/6ab3e27a997a4b2950ccedf8/LiveTable244.ods
get LiveTable241.xlsx $A/5d94affaed915d55461b180a/Discontinued-LiveTable241.xlsx
get LiveTable245.xlsx $A/5d94b006e5274a1b2c54be4e/Discontinued-LiveTable245.xlsx
get LiveTable246.xlsx $A/5d94b012ed915d5540d5b08e/Discontinued-LiveTable246.xlsx
get LiveTable247.xlsx $A/5d94b01fed915d55461b180b/Discontinued-LiveTable247.xlsx
get Live_Table_120.ods $A/6b06ea6cc49f083f621bd6b2/Live_Table_120.ods
get LT_678.ods $A/6a2c1d161f6fa5c3377e5eaa/LT_678.ods
# Valuation Office Agency: Council Tax stock of properties 2026 (build period, table CTSOP4.0) and business floorspace 2026
get CT_SoP_Summary_Tables_2026.ods $A/6aa926a2086ce7c57b818495/2026_CT_SoP_Summary_Tables.ods
get NDR_Business_Floorspace_Tables_2026.xlsx $A/6ac8f1caf1ba855cc196aa13/NDR_Business_Floorspace_Tables_2026.xlsx
# Scottish Government: stock by tenure, 1993-2025
get scotland_stock_by_tenure_2025.xlsx "https://www.gov.scot/binaries/content/documents/govscot/publications/statistics/2018/09/housing-statistics-stock-by-tenure/documents/stock-by-tenure-2017/stock-by-tenure-2017/govscot%3Adocument/2025%2B-%2BStock%2Bby%2Btenure.xlsx"
# Land and Property Services (Northern Ireland): housing stock 2008-2026 (Table 1.20)
get ni_housing_stock_2008_2026.xlsx "https://www.finance-ni.gov.uk/sites/default/files/2026-06/Housing%20Stock%20Tables%202008%20-%202026.xlsx"
