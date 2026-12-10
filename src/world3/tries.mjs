// Outcomes for the "things to try" list in Part 2, run through the same simulator module the page uses.
const m = await import(process.argv[2]);
const base = { nri: 1, policy: 2002, pp: false, yt: false, ero: false, res: false, fam: false, cap: false, capv: 350, alic: 14, pptd: 20, tdt: 20, extra: {} };
const cases = {
  bau_nri3: { ...base, nri: 3 },
  bau_nri4: { ...base, nri: 4 },
  bau2_tech_only_2002: { ...base, nri: 2, pp: true, yt: true, ero: true, res: true },
  bau2_family_only_2002: { ...base, nri: 2, fam: true },
  sw_2040: { ...base, nri: 2, pp: true, yt: true, ero: true, res: true, fam: true, cap: true, policy: 2040 },
  ct_2025: { ...base, nri: 2, pp: true, yt: true, ero: true, res: true, policy: 2025 },
  bau_alic20: { ...base, alic: 20 },
  bau2_pptd100: { ...base, nri: 2, pptd: 100 },
};
const out = {};
for (const [k, s] of Object.entries(cases)) { const S = m.summary(m.annual(m.w3Run(m.overrides(s)))); out[k] = { popPeakYear: S.popPeakYear, popPeakBn: +(S.popPeak / 1e9).toFixed(2), pop2100Bn: +(S.pop2100 / 1e9).toFixed(2), iopcPeakYear: S.iopcPeakYear, le2100: +S.le2100.toFixed(1) }; }
// pollution check for the three-times-resources case
{ const R = m.annual(m.w3Run(m.overrides(cases.bau_nri3))), B = m.annual(m.w3Run(m.overrides(base)));
  out.bau_nri3.nrfr2050 = +R.nrfr[R.year.indexOf(2050)].toFixed(2); out.bau_nri3.ppolxPeak = +Math.max(...R.ppolx).toFixed(1); out.bau_ppolxPeak = +Math.max(...B.ppolx).toFixed(1); }
console.log(JSON.stringify(out, null, 1));
