#!/bin/bash
# Downloads for the World section, Part 1 (the UK's flows in and out). Run from src/world; writes to data/.
# Downloaded 6 December 2026. ONS, DESNZ and the World Bank revise these files; re-running fetches the latest editions.
set -e; mkdir -p data/dukes && cd data
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
ons() { curl -sfL --retry 4 --retry-delay 20 -A "$UA" -o "$1" "https://www.ons.gov.uk/file?uri=$2"; sleep 2; }
gen() { curl -sfL --retry 4 --retry-delay 20 -A "$UA" -o "$1" "https://www.ons.gov.uk/generator?format=csv&uri=$2"; sleep 2; }
B=/economy/nationalaccounts/balanceofpayments/datasets
# --- Trade, income and investment: ONS Pink Book 2026 (balance of payments, published October 2026)
ons pinkbook2026_ch1.xlsx $B/1summaryofbalanceofpaymentsthepinkbook2016/thepinkbook2026/chapter1.xlsx
ons pinkbook2026_ch8.xlsx $B/8internationalinvestmentpositionthepinkbook2016/thepinkbook2026/chapter8.xlsx
ons pinkbook2026_ch9.xlsx $B/9geographicalbreakdownofthecurrentaccountthepinkbook2016/thepinkbook2026/chapter9.xlsx
ons pinkbook2026_ch10.xlsx $B/10geographicalbreakdownoftheukinternationalinvestmentpositionthepinkbook2016/thepinkbook2026/chapter10.xlsx
# Foreign direct investment involving UK companies (directional), inward and outward publication tables
ons fdi_inward.xlsx /businessindustryandtrade/business/businessinnovation/datasets/foreigndirectinvestmentinvolvingukcompanies2013inwardtables/current/publicationtablesinward.xlsx
ons fdi_outward.xlsx /businessindustryandtrade/business/businessinnovation/datasets/foreigndirectinvestmentinvolvingukcompaniesoutwardtables/current/publicationtablesoutward.xlsx
# UK trade in services by service type and partner country (to 2026 Q2)
ons services_type_country.xlsx /businessindustryandtrade/internationaltrade/datasets/uktradeinservicesservicetypebypartnercountrynonseasonallyadjusted/current/servicetypebycountry2026q2.xlsx
# Exports and imports of goods and services (IKBH, IKBI) and nominal GDP (YBHA), annual, current prices
gen ons_ikbh.csv /economy/nationalaccounts/balanceofpayments/timeseries/ikbh/ukea
gen ons_ikbi.csv /economy/nationalaccounts/balanceofpayments/timeseries/ikbi/ukea
gen ons_ybha.csv /economy/grossdomesticproductgdp/timeseries/ybha/pn2
# --- Energy: DESNZ Digest of UK Energy Statistics (DUKES) 2026, chapters 3-5 and annexes F and G
UAG="Mozilla/5.0"; for p in petroleum-chapter-3 natural-gas-chapter-4 electricity-chapter-5; do
  curl -sL -A "$UAG" "https://www.gov.uk/government/statistics/$p-digest-of-united-kingdom-energy-statistics-dukes" | grep -oE 'https://assets[^"]+\.xlsx'; done | sort -u > dukes/links.txt
curl -sL -A "$UAG" "https://www.gov.uk/government/statistics/dukes-foreign-trade-statistics" | grep -oE 'https://assets[^"]+\.xlsx' | sort -u >> dukes/links.txt
while read u; do curl -sfL -A "$UAG" -o "dukes/$(basename "$u")" "$u"; done < dukes/links.txt
# --- People: UN DESA International Migrant Stock 2024 (destination by origin), as repackaged by datahub.io
curl -sfL -o migrant_stock_destination_origin.csv "https://datahub.io/core/international-migrant-stock/_r/-/data/destination-origin.csv"
# World Bank: personal remittances received and paid (UK), GDP in US dollars (all countries) and country metadata
WB="https://api.worldbank.org/v2"
curl -sfL -o wb_remit_received_gbr.json "$WB/country/GBR/indicator/BX.TRF.PWKR.CD.DT?format=json&per_page=100"
curl -sfL -o wb_remit_paid_gbr.json "$WB/country/GBR/indicator/BM.TRF.PWKR.CD.DT?format=json&per_page=100"
curl -sfL -o wb_gdp_usd.json "$WB/country/all/indicator/NY.GDP.MKTP.CD?format=json&per_page=20000&date=2000:2025"
curl -sfL -o wb_countries.json "$WB/country?format=json&per_page=400"
# --- Communications: TeleGeography submarine cable map data (CC BY-NC-SA 3.0)
T="https://www.submarinecablemap.com/api/v3"
curl -sfL -o cable_geo.json "$T/cable/cable-geo.json"
curl -sfL -o landing_point_geo.json "$T/landing-point/landing-point-geo.json"
curl -sfL -o cables_uk.json "$T/country/united-kingdom.json"
mkdir -p cables && python3 -c "
import json; d=json.load(open('cables_uk.json')); print('\n'.join(c['id'] for c in d['cables']))" > cables/uk_ids.txt
while read id; do curl -sfL -o "cables/$id.json" "$T/cable/$id.json"; sleep .3; done < cables/uk_ids.txt
# --- Our World in Data: trade as a share of GDP (World Bank and Penn World Table), for international comparison
curl -sfL -o owid_trade_share.csv "https://ourworldindata.org/grapher/trade-as-share-of-gdp.csv?v=1&csvType=full&useColumnShortNames=true"

# Natural Earth land polygons (public domain) for the cable map
curl -sSfL --retry 3 -o ne_50m_land.geojson https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_land.geojson

# --- Food: Defra production-to-supply ("self-sufficiency") ratio 1956-2025 (Food statistics in your pocket, July 2026)
curl -sSfL --retry 3 -A "$UAG" -o food_supply_ratio.csv "https://assets.publishing.service.gov.uk/media/6a3cfdf9eaee00074150f4ab/fsp-csv-production-supply-ratio-09jul2026.csv"
# Defra UK trade in food, feed and drink, 2025 updated (October 2026): current prices and real terms by SITC group
curl -sSfL --retry 3 -A "$UAG" -o ffd_trade_2025.ods "https://assets.publishing.service.gov.uk/media/6ac397a1241ecad55a97938a/FFD_stats_publication_tables_base25_2025.ods"
# ONS CPI annual rates: food and non-alcoholic beverages (D7G8) and all items (D7G7)
gen ons_d7g8.csv /economy/inflationandpriceindices/timeseries/d7g8/mm23
gen ons_d7g7.csv /economy/inflationandpriceindices/timeseries/d7g7/mm23

# --- Shipping: global shipping lanes (Benden 2022, after the CIA Map of the World's Oceans; CC BY 4.0)
curl -sSfL --retry 3 -o shipping_lanes.geojson "https://raw.githubusercontent.com/newzealandpaul/Shipping-Lanes/main/data/Shipping_Lanes_v1.geojson"
# IMF PortWatch (AIS-based): chokepoint locations, daily transits through 28 chokepoints since 2019, and UK port locations
PW="https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services"
curl -sSfL --retry 3 -o pw_chokepoints.json "$PW/PortWatch_chokepoints_database/FeatureServer/0/query?where=1%3D1&outFields=*&outSR=4326&f=geojson"
curl -sSfL --retry 3 -o pw_ports_gbr.json "$PW/PortWatch_ports_database/FeatureServer/0/query?where=ISO3%3D%27GBR%27&outFields=*&outSR=4326&f=geojson"
python3 - "$PW" <<'PY'
import json, sys, urllib.request, time
base = sys.argv[1] + "/Daily_Chokepoints_Data/FeatureServer/0/query"
rows, off = [], 0
while True:
    q = f"{base}?where=1%3D1&outFields=date,portname,n_total,n_cargo,n_tanker,n_container,capacity&orderByFields=ObjectId&resultOffset={off}&resultRecordCount=10000&f=json"
    d = json.load(urllib.request.urlopen(q, timeout=120)); f = d.get("features", [])
    rows += [x["attributes"] for x in f]; off += len(f)
    if not f or not d.get("exceededTransferLimit"): break
    time.sleep(1)
json.dump(rows, open("pw_chokepoints_daily.json", "w")); print("chokepoint days:", len(rows))
PY
# --- DfT port freight annual statistics 2025 (July 2026): tonnage by port, by port and route, and map table
DFT="https://assets.publishing.service.gov.uk/media"
curl -sSfL --retry 3 -A "$UAG" -o dft_port0101.ods "$DFT/6a62202b2dc18ebe4c3b2b06/port0101.ods"
curl -sSfL --retry 3 -A "$UAG" -o dft_port0302.ods "$DFT/6a6220cfe2d191f0bc8b6dfc/port0302.ods"
curl -sSfL --retry 3 -A "$UAG" -o dft_port0304.ods "$DFT/6a6221092dc18ebe4c3b2b0b/port0304.ods"
