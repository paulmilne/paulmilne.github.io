#!/bin/bash
# Downloads for the Bonds series, Part 5 (the US 10-year yield). Run from src/bonds; writes to data/.
# Downloaded 7 December 2026. FRED series are revised rarely, but re-running fetches the latest observations.
set -e; mkdir -p data && cd data
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
# FRED stalls on browser user agents, so its files are fetched with curl's own user agent over HTTP/1.1
fred() { curl -sfL --http1.1 -m 60 --retry 3 -o "fred_$1.csv" "https://fred.stlouisfed.org/graph/fredgraph.csv?id=$1"; sleep 1; }
get() { curl -m 120 -sfL --http1.1 --retry 4 --retry-delay 10 -A "$UA" -o "$1" "$2"; sleep 1; }
# FRED (Federal Reserve Bank of St. Louis):
#  GS10 monthly 10-year constant-maturity yield (1953+), DGS10 daily (1962+), DGS2, DGS3MO and TB3MS (3-month bill, 1934+) for the curve,
#  FEDFUNDS effective fed funds rate, CPIAUCSL CPI-U, DFII10 10-year TIPS real yield (2003+),
#  T10YIE 10-year breakeven inflation (2003+), THREEFYTP10 Kim-Wright 10-year term premium (1990+),
#  USREC NBER recession indicator, GFDEGDQ188S federal debt as % of GDP
for s in GS10 DGS10 DGS2 DGS3MO TB3MS FEDFUNDS CPIAUCSL DFII10 T10YIE THREEFYTP10 USREC GFDEGDQ188S; do
  fred $s; done
# Robert Shiller, Irrational Exuberance data (monthly long rate from 1871, CPI)
get shiller_ie_data.xls "http://www.econ.yale.edu/~shiller/data/ie_data.xls"
# MeasuringWorth, Officer, "What Was the Interest Rate Then?" US and UK long-term rates (annual; US 1798+, UK 1729+)
curl -sfL --http1.1 -m 120 -A "$UA" -o measuringworth_long.html -d "data9=on&data10=on&data11=on&data12=on&year_source=1729&year_result=2026" \
  "https://www.measuringworth.com/datasets/interestrates/result.php"
# Federal Reserve Bank of New York, Adrian-Crump-Moench (ACM) term structure model: 10-year term premium (1961+)
get acm_term_premium.xls "https://www.newyorkfed.org/medialibrary/media/research/data_indicators/ACMTermPremium.xls"

# --- Part 1 (history and purpose), downloaded 7 December 2026 ---
# Schmelzing (2020), Bank of England Staff Working Paper 845: global real interest rates 1311-2018
get schmelzing_swp845.xlsx "https://www.bankofengland.co.uk/-/media/boe/files/working-paper/2020/eight-centuries-of-global-real-interest-rates-r-g-and-the-suprasecular-decline-1311-2018-data.xlsx"
# US Treasury, Fiscal Data: Historical Debt Outstanding (total public debt, annual from 1790)
curl -sfL --http1.1 -m 120 -o us_debt_outstanding.json \
  "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v2/accounting/od/debt_outstanding?sort=record_date&page%5Bsize%5D=1000"
# MeasuringWorth: US nominal GDP, annual from 1790 (Johnston and Williamson)
curl -sfL --http1.1 -m 120 -A "$UA" -o measuringworth_usgdp.html -d "use%5B%5D=NOMINALGDP&year_source=1790&year_result=2026" \
  "https://www.measuringworth.com/datasets/usgdp/result.php"
# FRED: nominal GDP (quarterly), federal debt held by the public, and holdings by the Federal Reserve and by foreign investors
for s in GDP FYGFDPUN GFDEBTN FDHBFRBN FDHBFIN IRLTLT01GBM156N; do fred $s; done
# ONS: public sector net debt excluding public sector banks, % of GDP (HF6X, financial years)
get ons_hf6x.csv "https://www.ons.gov.uk/generator?format=csv&uri=/economy/governmentpublicsectorandtaxes/publicsectorfinance/timeseries/hf6x/pusf"
# Part 1 also uses the Bank of England Millennium of Macroeconomic Data (src/capitalism/data/boe_millennium.xlsx), sheets A29 and A31

# --- Part 2 (bond maths), downloaded 7 December 2026 ---
# FRED: Treasury constant-maturity yields across the curve (daily)
for s in DGS1MO DGS6MO DGS1 DGS3 DGS5 DGS7 DGS20 DGS30; do fred $s; done
# Federal Reserve Board: Gurkaynak, Sack and Wright (2007) fitted US Treasury zero-coupon yield curve, daily from 1961
get feds200628.csv "https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv"

# --- Part 3 (inflation, interest rates and policy), downloaded 8 December 2026 ---
# FRED: Taylor-rule inputs (real GDP, CBO potential GDP, core PCE prices), Fed Treasury holdings, federal interest outlays,
# Japanese 10-year yield, and OECD long-term yields and CPI inflation for a cross-country Fisher comparison
for s in GDPC1 GDPPOT PCEPILFE TREAST FYOIGDA188S A091RC1Q027SBEA; do fred $s; done
for c in US GB DE FR IT ES NL BE AT IE PT GR FI DK SE NO CH JP KR AU NZ CA MX CL CO ZA CZ HU PL IS IL TR IN BR ID; do
  fred IRLTLT01${c}M156N; fred CPALTT01${c}M659N; done
# Bank of England statistical database: daily 10- and 20-year nominal par gilt yields, 2022
curl -sfL --http1.1 -m 120 -A "$UA" -o boe_gilts_2022.csv \
  "https://www.bankofengland.co.uk/boeapps/database/_iadb-fromshowcolumns.asp?csv.x=yes&Datefrom=01/Jun/2022&Dateto=31/Dec/2022&SeriesCodes=IUDMNPY,IUDLNPY&CSVF=TN&UsingCodes=Y&VPD=Y&VFD=N"

# --- Part 4 (issuance and trading), downloaded 8 December 2026 ---
# US Treasury Fiscal Data API: results of every Treasury marketable-securities auction since 1979 (two pages of 10,000 records)
F="record_date,cusip,security_type,security_term,auction_date,issue_date,reopening,cash_management_bill_cmb,inflation_index_security,floating_rate,offering_amt,total_accepted,total_tendered,comp_accepted,comp_tendered,noncomp_accepted,bid_to_cover_ratio,high_yield,low_yield,avg_med_yield,high_discnt_rate,primary_dealer_accepted,primary_dealer_tendered,direct_bidder_accepted,indirect_bidder_accepted,soma_accepted,allocation_pctage,auction_format"
for p in 1 2; do curl -sgfL --http1.1 -m 180 --retry 3 -o "us_auctions_p$p.json" \
  "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query?fields=$F&page[size]=10000&page[number]=$p&sort=auction_date"; sleep 1; done
# TreasuryDirect auction-results web service: the latest 60 days of auctions, which the Fiscal Data API publishes with a lag
for t in Bill Note Bond TIPS FRN CMB; do curl -sfL --http1.1 -m 120 --retry 3 -o "td_recent_$t.json" \
  "https://www.treasurydirect.gov/TA_WS/securities/auctioned?format=json&type=$t&days=60"; sleep 1; done
# FRED: SOFR and its volume, the Fed's overnight reverse repo facility, interest on reserve balances (IORB, IOER before July 2021),
# the fed funds target range, and the Fed's standing repo operations
for s in SOFR SOFRVOL RRPONTSYD IORB IOER DFEDTARU DFEDTARL RPONTSYD; do fred $s; done
# CFTC Commitments of Traders, Traders in Financial Futures (futures only), Treasury futures, via the CFTC public reporting API
curl -sgfL --http1.1 -m 180 -A "$UA" -o cftc_tff_treasuries.json \
  "https://publicreporting.cftc.gov/resource/gpe5-46if.json?\$limit=50000&\$select=report_date_as_yyyy_mm_dd,contract_market_name,cftc_contract_market_code,open_interest_all,dealer_positions_long_all,dealer_positions_short_all,asset_mgr_positions_long,asset_mgr_positions_short,lev_money_positions_long,lev_money_positions_short&\$where=cftc_contract_market_code%20in(%27042601%27,%27044601%27,%27043602%27,%27043607%27,%27020601%27,%27020604%27)"
# UK Debt Management Office: results of outright gilt auctions since April 1998 (report D2.1A, Excel export)
curl -sfL --http1.1 -m 120 -o dmo_gilt_auctions.xls "https://www.dmo.gov.uk/umbraco/surface/DataExport/GetDataExport?reportCode=D2.1A&exportFormatValue=xls&parameters=%26COB%3D%26OutputFileName%3DOutrightAuctionResults"
