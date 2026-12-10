#!/bin/bash
# Downloads for the "Who we are" population series. Run from src/population; writes to data/.
# Downloaded 5 December 2026. ONS revises these files; re-running fetches the latest editions,
# so a few figures may differ from the posts.
set -e; mkdir -p data && cd data
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
get() { curl -sfL --retry 4 --retry-delay 20 -A "$UA" -o "$1" "https://www.ons.gov.uk/file?uri=$2"; sleep 2; }
P=/peoplepopulationandcommunity
# Mid-year population estimates: mid-2025 tables, the 2011-2025 back series (components of change), and 1838-2025 totals
get mye25tablesuk.xlsx $P/populationandmigration/populationestimates/datasets/populationestimatesforukenglandandwalesscotlandandnorthernireland/mid2025/mye25tablesuk.xlsx
get myebtablesuk20112025.xlsx $P/populationandmigration/populationestimates/datasets/populationestimatesforukenglandandwalesscotlandandnorthernireland/mid2011tomid2025/myebtablesuk20112025.xlsx
get ukpopulationestimates18382025.xlsx $P/populationandmigration/populationestimates/datasets/populationestimatesforukenglandandwalesscotlandandnorthernireland/ukpopulationestimates1838to2025/ukpopulationestimates18382025.xlsx
# National life tables, UK, 1980-82 to latest
get nltuk.xlsx $P/birthsdeathsandmarriages/lifeexpectancies/datasets/nationallifetablesunitedkingdomreferencetables/current/nltuk198020223.xlsx
# 2024-based national population projections, principal projection UK summary
get ukpppsummary_2024.xlsx $P/populationandmigration/populationprojections/datasets/tablea11principalprojectionuksummary/2024based/ukpppsummary.xlsx
# Long-term international migration, provisional, year ending June 2026 (published November 2026)
get ltim_nov2026.xlsx $P/populationandmigration/internationalmigration/datasets/longterminternationalimmigrationemigrationandnetmigrationflowsprovisional/yearendingjune2026/nov2026publicationspreadsheetfinal.xlsx
# Births in England and Wales: birth registrations 2025 (live births, TFR, age-specific fertility, mean age; long time series)
get births_2025.xlsx $P/birthsdeathsandmarriages/livebirths/datasets/birthsinenglandandwalesbirthregistrations/2025/2025birthregistrations.xlsx
# Births by parents' country of birth, England and Wales, 2025
get births_parentscob_2025.xlsx $P/birthsdeathsandmarriages/livebirths/datasets/parentscountryofbirth/2025/2025birthbyparentscountry.xlsx
# Childbearing for women born in different years (completed cohort fertility), England and Wales, 2024
get cohort_fertility_2024.xlsx $P/birthsdeathsandmarriages/conceptionandfertilityrates/datasets/childbearingforwomenbornindifferentyearsreferencetable/current/finalisingcohorttables2024finalforupload.xlsx
# Vital statistics in the UK: births, deaths and marriages (UK series from 1887)
get vital_statistics_uk.xlsx $P/populationandmigration/populationestimates/datasets/vitalstatisticspopulationandhealthreferencetables/current/annualreferencetables2021.xlsx
# 2024-based national population projections: table of contents (links to every table and variant)
get npp2024_contents.xlsx $P/populationandmigration/populationprojections/datasets/2014basednationalpopulationprojectionstableofcontents/2024basednationalpopulationprojectionstableofcontents/2024basednationalpopulationprojectionstableofcontents.xlsx
# Health state life expectancies, UK
get healthy_le_uk.xlsx $P/healthandsocialcare/healthandlifeexpectancies/datasets/healthstatelifeexpectancyallagesuk/current/healthylifeexpectancyuk.xlsx
# 2024-based projections: all UK variants as open data (zip), the zero net migration (natural change only) summary,
# and earlier principal projections (2022-, 2018- and 2016-based) to show how projections have changed
get npp2024_uk_opendata.zip $P/populationandmigration/populationprojections/datasets/z1zippedpopulationprojectionsdatafilesuk/2024based/uk1.zip
get ukppzsummary_2024.xlsx $P/populationandmigration/populationprojections/datasets/tablej11zeronetmigrationnaturalchangeonlyvariantuksummary/2024based/ukppzsummary.xlsx
get ukpppsummary_2022.xlsx $P/populationandmigration/populationprojections/datasets/tablea11principalprojectionuksummary/2022based/ukpppsummary.xlsx
get ukpppsummary_2018.xls $P/populationandmigration/populationprojections/datasets/tablea11principalprojectionuksummary/2018based/ukpppsummary18.xls
get ukpppsummary_2016.xls $P/populationandmigration/populationprojections/datasets/tablea11principalprojectionuksummary/2016based/ukpppsummary16.xls
mkdir -p npp2024 && (cd npp2024 && unzip -oq ../npp2024_uk_opendata.zip)
# Healthy life expectancy by national area deprivation, England, 2013-15 to 2022-24
get hle_imd_england.xlsx $P/healthandsocialcare/healthinequalities/datasets/healthylifeexpectancybynationalareadeprivationenglandtimeseries/between2013to2015and2022to2024/hleimd2224eng.xlsx
# Earlier editions of the provisional migration estimates, to show how the estimates were revised (publication month in the name)
L=$P/populationandmigration/internationalmigration/datasets/longterminternationalimmigrationemigrationandnetmigrationflowsprovisional
mkdir -p ltim_vintages
get ltim_vintages/2022-11.xlsx $L/yearendingjune2022/longterminternationalmigrationprovisionalyejune2020toyejune2022.xlsx
get ltim_vintages/2023-05.xlsx $L/yearendingdecember2022/longterminternationalmigrationprovisional2018to2022corrected.xlsx
get ltim_vintages/2023-11.xlsx $L/yearendingjune2023/june23ltimaccessible.xlsx
get ltim_vintages/2024-05.xlsx $L/yearendingdecember2023/december23ltimaccessible.xlsx
get ltim_vintages/2024-11.xlsx $L/yearendingjune2024/ltimspreadsheetnov2024finalv2.xlsx
get ltim_vintages/2025-05.xlsx $L/yearendingdecember2024/ltimmay25v5.0.xlsx
get ltim_vintages/2025-11.xlsx $L/yearendingjune2025/ltimnov25.xlsx
get ltim_vintages/2026-05.xlsx $L/yearendingdecember2025/may2026publicationspreadsheet.xlsx
cp ltim_nov2026.xlsx ltim_vintages/2026-11.xlsx
# Our World in Data: fertility, life expectancy and median age for international comparisons (UN World Population
# Prospects 2024, with long-run historical sources for life expectancy and fertility)
for g in children-born-per-woman life-expectancy median-age; do
  curl -sfL -o owid_$g.csv "https://ourworldindata.org/grapher/$g.csv?v=1&csvType=full&useColumnShortNames=true"; done
