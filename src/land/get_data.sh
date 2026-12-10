#!/bin/bash
# Source files for the "Land" series. Run from src/land; writes to data/raw/.
# Publishers revise these tables, so re-running fetches later editions. The tidy CSVs in data/ are extracted by the
# part scripts on first run (see the comments in common.py for sheets and rows).
# HM Land Registry's datasets of UK and overseas companies that own property (formerly CCOD and OCOD) need a free
# account at https://use-land-property-data.service.gov.uk/ and cannot be fetched by this script; save the full CSVs
# in data/raw/ (for example CCOD_FULL_2026_12.csv) and run: python3 ccod_slim.py data/raw/CCOD_FULL_2026_12.csv
# which writes the much smaller data/ccod_slim.csv.gz used by part2.py.
set -e; mkdir -p data/raw && cd data/raw
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
get() { curl -sfL --retry 4 --retry-delay 20 -A "$UA" -o "$1" "$2"; sleep 2; }
A=https://assets.publishing.service.gov.uk/media
ONS=https://www.ons.gov.uk/file?uri=
# --- Land use
# MHCLG Land use in England 2022 (stock, by local authority) and land use change 2019-22
get land_use_stock_2022.ods $A/63590544d3bf7f0bda9c614b/Live_Tables_-_Land_Use_Stock_2022.ods
get lucs_hectarage_2019_22.ods $A/64df926dc8dee400127f1ec8/LUCS_-_hectarage_live_tables_-_2019-22.ods
# Defra agricultural land use, UK (June survey, time series) and England (incl. ownership and tenure)
get defra_ag_land_use_uk_2025.ods $A/693818df5cc812f50aa41e46/Agricultural-land-use-uk-june25-20251211.ods
get defra_land_for_animal_feed_2025.ods $A/6942c2e19273c48f554cf539/Land-use-for-animal-feed-251217.ods
get defra_ag_land_use_england_2026.ods $A/6ab25f7e997a4b2950ccecee/Agricultural_land_use_in_england-20260924.ods
# Forest Research woodland area time series
get fr_woodland_area_2026.ods https://cdn.forestresearch.gov.uk/2026/10/woodland-area_2026-10-22.ods
# MHCLG green belt statistics 2024-25
get green_belt_2024_25.ods $A/68e619b3ef1c2f72bc1e4ebd/Live_Tables_-_Green_Belt_Statistics_2024-25.ods
# --- Land value
# ONS national balance sheet: time series and reference tables
get ons_nbs.xlsx "${ONS}/economy/nationalaccounts/uksectoraccounts/datasets/nationalbalancesheet/current/nbs.xlsx"
get ons_nbs_reference_2025.xlsx "${ONS}/economy/nationalaccounts/uksectoraccounts/datasets/thenationalbalancesheetestimates/current/nbsreferencetables2025.xlsx"
# MHCLG/VOA land value estimates for policy appraisal, 2019 and 2023
get land_values_2019.xlsx $A/5f770df5d3bf7f7c30a588c6/VOA_land_values_2019.xlsx
get land_values_2023.xlsx $A/69b2d95f912f3f96bf687b1c/Land_value_estimates_for_policy_appraisal_2023.xlsx
# ONS Open Geography: local authority district boundaries (ultra-generalised, BUC), December 2022 and May 2023
Q="FeatureServer/0/query?where=1%3D1&outFields=*&outSR=4326&f=geojson"
AG=https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services
get lad_dec2022_buc.geojson "$AG/Local_Authority_Districts_December_2022_UK_BUC_V2/$Q"
get lad_may2023_buc.geojson "$AG/Local_Authority_Districts_May_2023_UK_BUC_V2/$Q"
# ONS land by type (dwellings, other buildings and structures), 1995-2021, and ad hoc land under cultivation, 1995-2020
G="https://www.ons.gov.uk/generator?uri=/economy/nationalaccounts/uksectoraccounts/articles"
get ons_land_by_type_1995_2021.csv "$G/improvingestimatesoflandunderlyingotherbuildingsandstructuresinthenationalbalancesheetuk/2022/58c34c2c&format=csv"
get ons_land_cultivation_adhoc_14396.xlsx "${ONS}/economy/nationalaccounts/uksectoraccounts/adhocs/14396landundercultivationotherbuildingsandstructuresestimatesfrom1995to2020/nbsusergroup.1.xlsx"
# Defra: agricultural land ownership and tenure, England (June survey)
get defra_ag_land_ownership_england.ods $A/6ab3a480fe72ed1e2b02ef11/England_land_ownership_and_land_tenure_dataset_20260924.ods
# Companies House bulk data (free, no sign-in), for the Register of Overseas Entities: the people with significant
# control snapshot and the basic company data, both about 3 GB zipped. ch_filter.py extracts the overseas entities
# into data/roe_entities.csv and data/roe_owners.jsonl.gz (no names of individuals are kept).
mkdir -p ch && cd ch
CH=https://download.companieshouse.gov.uk
D=$(curl -sfL "$CH/en_pscdata.html" | grep -oE 'persons-with-significant-control-snapshot-[0-9-]+\.zip' | head -1)
get psc_snapshot.zip "$CH/$D"
D=$(curl -sfL "$CH/en_output.html" | grep -oE 'BasicCompanyDataAsOneFile-[0-9-]+\.zip' | head -1)
get basic_company_data.zip "$CH/$D"
cd ..
echo "Now run, from src/land: python3 ch_filter.py data/raw/ch/basic_company_data.zip data/raw/ch/psc_snapshot.zip"
