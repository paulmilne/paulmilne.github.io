# Queries the NSTA open data service for monthly field production (PPRS) and writes the summaries used in Part 4.
# The same aggregation was run on 5 December 2026 (data to September 2026); re-running picks up newer months.
# Outputs: data/nsta_pprs_annual.csv, nsta_pprs_cohorts.csv, nsta_pprs_top25.csv, nsta_pprs_field_cohorts.csv, nsta_pprs_summary.json
import json, math, urllib.parse, urllib.request, numpy as np, pandas as pd
URL = "https://services-eu1.arcgis.com/OZMfUznmLTnWccBc/arcgis/rest/services/UKCS_hydrocarbon_field_production_reports_PPRS_points_(WGS84)/FeatureServer/0/query"
BBL, SM3_PER_BOE = 6.2898, 164.2          # barrels per m3; standard m3 of gas per boe (5,800 scf)
STATS = [("sum", "OILPRODM3", "oil_m3"), ("sum", "AGASPROKSM", "agas_ksm3"), ("sum", "DGASPROKSM", "dgas_ksm3"), ("sum", "GCONDVOL", "cond_m3"),
         ("sum", "GASFLARVOL", "flare_ksm3"), ("sum", "GASVENTVOL", "vent_ksm3"), ("sum", "WATPRODVOL", "water_m3"), ("count", "OBJECTID", "n")]
def get(params):
    with urllib.request.urlopen(URL + "?" + urllib.parse.urlencode(params), timeout=120) as r: return json.loads(r.read())
rows, off = [], 0
while True:
    j = get({"where": "1=1", "groupByFieldsForStatistics": "FIELDNAME,PERIODYR,LOCATION", "orderByFields": "FIELDNAME,PERIODYR",
             "outStatistics": json.dumps([{"statisticType": t, "onStatisticField": f, "outStatisticFieldName": o} for t, f, o in STATS]),
             "resultOffset": off, "resultRecordCount": 2000, "f": "json"})
    feats = [f["attributes"] for f in j["features"]]; rows += feats
    if len(feats) < 2000 and not j.get("exceededTransferLimit"): break
    off += len(feats)
last_month = get({"where": "1=1", "outStatistics": json.dumps([{"statisticType": "max", "onStatisticField": "PERIODYRMN", "outStatisticFieldName": "m"}]), "f": "json"})["features"][0]["attributes"]["m"]
d = pd.DataFrame(rows).fillna(0); d = d[d.LOCATION == "Offshore"].copy(); d["year"] = d.PERIODYR.astype(int)
d["oil"] = (d.oil_m3 + d.cond_m3) * BBL; d["gas"] = (d.agas_ksm3 + d.dgas_ksm3) * 1000 / SM3_PER_BOE; d["boe"] = d.oil + d.gas
# 1. annual totals
g = d.groupby("year")
ann = pd.DataFrame({"n_fields": d[d.boe > 0].groupby("year").FIELDNAME.nunique(), "oil_cond_mboe": g.oil.sum() / 1e6, "gas_mboe": g.gas.sum() / 1e6,
                    "flare_ksm3": g.flare_ksm3.sum().round(), "vent_ksm3": g.vent_ksm3.sum().round(), "water_mm3": g.water_m3.sum() / 1e6})
ann.round(2).to_csv("data/nsta_pprs_annual.csv")
# 2. field summaries
f = d[d.boe > 0].groupby(["FIELDNAME", "year"]).boe.sum().unstack(fill_value=0)
info = pd.DataFrame({"first": f.apply(lambda r: r[r > 0].index.min(), axis=1), "last": f.apply(lambda r: r[r > 0].index.max(), axis=1),
                     "peak": f.idxmax(axis=1), "peakboe": f.max(axis=1), "cum": f.sum(axis=1), "y2025": f.get(2025, 0)})
coh = lambda y: "1975-79" if y <= 1979 else "1980s" if y < 1990 else "1990s" if y < 2000 else "2000s" if y < 2010 else "2010s" if y < 2020 else "2020s"
info["cohort"] = info["first"].map(coh)
cols = ["1975-79", "1980s", "1990s", "2000s", "2010s", "2020s"]
(f.groupby(info.cohort).sum().T[cols] / 1e6).round(2).to_csv("data/nsta_pprs_cohorts.csv", index_label="year")
top = info.sort_values("cum", ascending=False).head(25)
pd.DataFrame({"first": top["first"], "peak_year": top.peak, "peak_kboed": (top.peakboe / 365 / 1e3).round(1), "last": top["last"],
              "cum_mmboe": (top.cum / 1e6).round(0).astype(int), "y2025_kboed": (top.y2025 / 365 / 1e3).round(1)}).to_csv("data/nsta_pprs_top25.csv", index_label="field")
fc = info.groupby("cohort").agg(n_fields=("cum", "size"), median_cum_mmboe=("cum", lambda s: s.median() / 1e6), mean_cum_mmboe=("cum", lambda s: s.mean() / 1e6),
                                p90_cum_mmboe=("cum", lambda s: s.quantile(.9) / 1e6), median_peak_kboed=("peakboe", lambda s: s.median() / 365 / 1e3)).loc[cols]
fc.round(1).to_csv("data/nsta_pprs_field_cohorts.csv", index_label="cohort")
# 3. post-peak decline fits: fields that peaked by 2015, still producing in 2025, with at least 6 post-peak years
rates = []
for n, r in info.iterrows():
    if r.peak > 2015 or r.y2025 <= 0: continue
    ys = [y for y in f.columns if r.peak < y <= 2025 and f.loc[n, y] > 0]
    if len(ys) < 6: continue
    b = np.polyfit(ys, np.log([f.loc[n, y] for y in ys]), 1)[0]; rates.append(100 * (1 - math.exp(b)))
p25 = info.y2025[info.y2025 > 0].sort_values(ascending=False); half = int((p25.cumsum() < p25.sum() / 2).sum() + 1)
S = {"source": "NSTA PPRS field production, offshore fields", "latest_month": last_month, "fields_with_production": int(len(info)), "total_cum_mmboe": round(info.cum.sum() / 1e6),
     "top10_cum_share_pct": round(100 * info.cum.nlargest(10).sum() / info.cum.sum(), 1), "producing_2025": int(len(p25)), "kboed_2025": round(p25.sum() / 365 / 1e3),
     "fields_for_half_2025": half, "top10_share_2025_pct": round(100 * p25.head(10).sum() / p25.sum(), 1),
     "top10_2025": [[n, round(v / 365 / 1e3, 1), int(info.loc[n, "first"])] for n, v in p25.head(10).items()],
     "post_peak_decline_fits": len(rates), "post_peak_decline_pct_p10_p25_p50_p75_p90": [round(float(np.percentile(rates, q)), 1) for q in (10, 25, 50, 75, 90)],
     "weighted_field_age_2025": round(float(((2025 - info["first"]) * info.y2025).sum() / info.y2025.sum()), 1),
     "share_2025_from_fields_started_before_2005_pct": round(100 * info.y2025[info["first"] < 2005].sum() / info.y2025.sum(), 1)}
json.dump(S, open("data/nsta_pprs_summary.json", "w"), indent=1); print(json.dumps(S, indent=1))
