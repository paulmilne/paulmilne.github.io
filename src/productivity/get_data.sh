#!/bin/bash
# Downloads for "The Productivity Puzzle", Part 1. Run from src/productivity; writes to data/.
# Downloaded 24 November 2026. Re-running fetches the latest vintages, which ONS revises regularly.
set -e; mkdir -p data && cd data
# ONS LZVB: UK whole economy output per hour worked, seasonally adjusted, index 2024 = 100
# (dataset PRDY, Labour productivity release of 17 November 2026)
curl -sL -o ons_lzvb.csv "https://www.ons.gov.uk/generator?format=csv&uri=/employmentandlabourmarket/peopleinwork/labourproductivity/timeseries/lzvb/prdy"
# Penn World Table 11.0 (Feenstra, Inklaar and Timmer; released 7 October 2025), Dataverse doi:10.34894/FABVLR
curl -sL -o pwt110.xlsx "https://dataverse.nl/api/access/datafile/554105"
curl -sL -o pwt110_whatsnew.pdf "https://dataverse.nl/api/access/datafile/554031"
# --- Part 2 (downloaded 24 November 2026) ---
O="https://www.ons.gov.uk/file?uri=/employmentandlabourmarket/peopleinwork/labourproductivity/datasets"
# ONS Output per hour worked by division, UK (edition of 18 August 2026; GVA, hours and output per hour for 79 industry groups)
curl -sL -A "Mozilla/5.0" -o ons_oph_division.xlsx "$O/outputperhourworkedbydivisionuk/current/prodbydivoph.xlsx"
# ONS Regional labour productivity, UK: 2024 (dataset PRODBYREG, published 24 November 2026)
curl -sL -A "Mozilla/5.0" -o ons_prodbyreg.xlsx "https://www.ons.gov.uk/file?uri=/economy/economicoutputandproductivity/productivitymeasures/datasets/annualregionallabourproductivity/1998to2024/prodbyregaccessible.xlsx"
# DESNZ Energy Prices international comparisons, table 5.4.1 non-domestic electricity prices in the EU (published 28 May 2026)
curl -sL -o desnz_table_541.xlsx "https://assets.publishing.service.gov.uk/media/6a1565099819be865f421cda/table_541.xlsx"
# PWT 11.0 capital detail and user guide (asset coverage of the capital measures)
curl -sL -o pwt110_capital_detail.xlsx "https://dataverse.nl/api/access/datafile/554029"
curl -sL -o pwt110_user_guide.pdf "https://dataverse.nl/api/access/datafile/554025"
# --- Explainer: cheap labour (downloaded 25 November 2026) ---
curl -sL -A "Mozilla/5.0" -o ons_kab9.csv "https://www.ons.gov.uk/generator?format=csv&uri=/employmentandlabourmarket/peopleinwork/earningsandworkinghours/timeseries/kab9/emp"
curl -sL -A "Mozilla/5.0" -o ons_l522.csv "https://www.ons.gov.uk/generator?format=csv&uri=/economy/inflationandpriceindices/timeseries/l522/mm23"
# --- Explainer: recession scars (downloaded 25 November 2026) ---
curl -sL -A "Mozilla/5.0" -o ons_ihxw.csv "https://www.ons.gov.uk/generator?format=csv&uri=/economy/grossdomesticproductgdp/timeseries/ihxw/pn2"
# --- Part 3 (downloaded 25 November 2026) ---
for s in npqx/cxnv npel/cxnv ybha/pn2 abmi/pn2; do id=${s%%/*}
  curl -sL -A "Mozilla/5.0" -o ons_$id.csv "https://www.ons.gov.uk/generator?format=csv&uri=/economy/grossdomesticproductgdp/timeseries/$s"; done

# Part 6 (long view): Bank of England Millennium of Macroeconomic Data v3.1, and Maddison Project Database 2023 (doi:10.34894/INZBF2)
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
curl -sL -A "$UA" -o data/boe_millennium.xlsx "https://www.bankofengland.co.uk/-/media/boe/files/statistics/research-datasets/a-millennium-of-macroeconomic-data-for-the-uk.xlsx"
curl -sL -o data/mpd2023_web.xlsx "https://dataverse.nl/api/access/datafile/421302"

# Part 8 (welfare and inactivity): ONS Labour Market Statistics (all series) and OBR October 2026 EFO charts and tables
curl -sL -A "$UA" -o data/ons_lms.csv "https://www.ons.gov.uk/file?uri=/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/datasets/labourmarketstatistics/current/lms.csv"
curl -sL -A "$UA" -o data/obr_efo_oct2026_charts.zip "https://obr.uk/download/october-2026-economic-and-fiscal-outlook-charts-and-tables-zip-file/"

# Part 9: OECD Revenue Statistics (tax revenue, % of GDP, general government)
for c in T_1100 T_1200 T_2000 T_4000 T_5000; do
  curl -sL -o oecd_rev_$c.csv "https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_REV_COMP_OECD@DF_RSOECD,/..S13.$c..PT_B1GQ.A?startPeriod=1990&format=csvfilewithlabels"
done
python3 -c "import pandas as pd,glob; pd.concat([pd.read_csv(f) for f in sorted(glob.glob('oecd_rev_T_*.csv'))]).to_csv('oecd_rev.csv',index=False)"
curl -sL -o oecd_rev_total.csv "https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_REV_COMP_OECD@DF_RSOECD,/..S13._T..PT_B1GQ.A?startPeriod=1965&format=csvfilewithlabels"
# Part 9 also uses the OBR public finances databank (October 2026), saved as obr_databank_oct2026.xlsx from https://obr.uk/data/

# Part 10: OECD product market regulation, employment protection and house prices
curl -sL -A "Mozilla/5.0" -o oecd_pmr.csv "https://sdmx.oecd.org/public/rest/data/OECD.ECO.GCRD,DSD_PMR@DF_PMR,/all?format=csvfilewithlabels"
curl -sL -A "Mozilla/5.0" -o oecd_epl.csv "https://sdmx.oecd.org/public/rest/data/OECD.ELS.JAI,DSD_EPL@DF_EPL,/all?format=csvfilewithlabels"
curl -sL -A "Mozilla/5.0" -o oecd_hpi.csv "https://sdmx.oecd.org/public/rest/data/OECD.ECO.MPD,DSD_AN_HOUSE_PRICES@DF_HOUSE_PRICES,/.A..?format=csvfilewithlabels"

# Part 11 (energy, population and productivity), downloaded 5 December 2026
# ONS ASHE Table 6 (paid hours and earnings by age group), 2026 provisional
curl -sL -A "$UA" -o ashe_table6_2026p.zip "https://www.ons.gov.uk/file?uri=/employmentandlabourmarket/peopleinwork/earningsandworkinghours/datasets/agegroupashetable6/2026provisional/ashetable62026provisional.zip"
mkdir -p ashe6 && unzip -oq ashe_table6_2026p.zip -d ashe6
# HMRC payrolled employments and median pay by nationality, July 2014 to December 2025 (PAYE RTI)
curl -sL -o hmrc_rti_nationality_pay.ods "https://assets.publishing.service.gov.uk/media/6a0f2f745e28c5cac81cf021/Monthly_counts_and_median_pay_of_payrolled_employments_in_the_UK__by_nationality.ods"
curl -sL -o hmrc_rti_nationality_industry.ods "https://assets.publishing.service.gov.uk/media/6a0f2f7429bb11891b1cf038/Monthly_counts_of_payrolled_employments_by_region_and_industry_SIC_codes__A-U___UK__EU_and_non_EU.ods"
# Part 11 also uses the population series' downloads in src/population/data (run src/population/get_data.sh first)
