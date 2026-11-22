#!/bin/zsh
# Downloads the public datasets used by "Capitalism: A Stress Test" into data/. Re-runnable: skips files already present.
# The World Bank PIP poverty-line queries are in get_pip.sh (slow: about 400 requests).
cd "$(dirname $0)/data"
get() { [ -s "$1" ] && return; for i in 1 2 3; do curl -sSL --max-time 120 -o "$1.tmp" "$2" && [ -s "$1.tmp" ] && mv "$1.tmp" "$1" && echo "ok $1" && return; sleep 3; done; echo "FAIL $1"; rm -f "$1.tmp"; }
owid() { get "$1" "https://ourworldindata.org/grapher/$2.csv?v=1&csvType=full&useColumnShortNames=true"; }
# Our World in Data (Maddison GDP, health, poverty, WID top shares, government spending, land, water, minerals)
owid gdppc_maddison.csv gdp-per-capita-maddison-project-database
owid life_expectancy.csv life-expectancy
owid child_mortality.csv child-mortality
owid extreme_poverty.csv share-of-population-in-extreme-poverty
owid owid_income-share-top-1-before-tax-wid.csv income-share-top-1-before-tax-wid
owid owid_wealth-share-richest-1-percent.csv wealth-share-richest-1-percent
owid owid_historical-gov-spending-gdp.csv historical-gov-spending-gdp
owid owid_social-spending-oecd-longrun.csv social-spending-oecd-longrun
owid owid_years-of-schooling.csv years-of-schooling
owid labor_share_pwt.csv labor-share-of-gdp
owid agri_land_long.csv total-agricultural-area-over-the-long-term
owid agri_land.csv agricultural-land
owid water_withdrawals.csv annual-freshwater-withdrawals
owid owid_global-freshwater-use-over-the-long-run.csv global-freshwater-use-over-the-long-run
owid owid_global-mine-production-minerals.csv global-mine-production-minerals
get pip_owid.csv "https://raw.githubusercontent.com/owid/poverty-data/main/datasets/pip_dataset.csv"
get co2.csv "https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv"
# FRED (BLS productivity and pay, BEA profits and GDP)
for s in PRS85006173 OPHNFB COMPRNFB HCOMPBS IPDNBS CP GDP A939RX0Q048SBEA MEHOINUSA672N MSPUS LES1252881600Q CPIAUCSL PCEPI A576RC1 W270RE1A156NBEA; do get fred_$s.csv "https://fred.stlouisfed.org/graph/fredgraph.csv?id=$s"; done
# UK: Bank of England millennium dataset; ONS productivity, earnings and prices
get boe_millennium.xlsx "https://www.bankofengland.co.uk/-/media/boe/files/statistics/research-datasets/a-millennium-of-macroeconomic-data-for-the-uk.xlsx"
get ons_lzvb.csv "https://www.ons.gov.uk/generator?format=csv&uri=/employmentandlabourmarket/peopleinwork/labourproductivity/timeseries/lzvb/prdy"
get ons_kab9.csv "https://www.ons.gov.uk/generator?format=csv&uri=/employmentandlabourmarket/peopleinwork/earningsandworkinghours/timeseries/kab9/emp"
get ons_l522.csv "https://www.ons.gov.uk/generator?format=csv&uri=/economy/inflationandpriceindices/timeseries/l522/mm23"
# US Federal Reserve Distributional Financial Accounts; Census Business Dynamics Statistics; Epoch AI
get dfa.zip "https://www.federalreserve.gov/releases/z1/dataviz/download/zips/dfa.zip"
get bds.csv "https://www2.census.gov/programs-surveys/bds/tables/time-series/2022/bds2022.csv"
get epoch_notable.csv "https://epoch.ai/data/notable_ai_models.csv"
# UN SDG 12.2.1 material footprint (total and per capita, world and regions)
for c in EN_MAT_FTPRTN EN_MAT_FTPRPC; do get sdg_$c.json "https://unstats.un.org/sdgapi/v1/sdg/Series/Data?seriesCode=$c&pageSize=100000"; done
echo done
