// Monte Carlo over uncertain World3-03 parameters (no policy changes), using the validated JS engine.
// Usage: node mc.mjs N SEED > derived/mc_runs.json. Ranges are set out in the Part 2 post.
import { createRequire } from 'module'; const require = createRequire(import.meta.url);
const { w3Run } = require('./world3_engine.js');
const N = +process.argv[2] || 4000, SEED = +process.argv[3] || 20261206;
function mulberry32(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const rnd = mulberry32(SEED);
const RANGES = { nri: [0.5e12, 3e12], alic: [10, 20], pptd: [10, 120], ppgf1: [0.5, 1.5], lyf1: [0.75, 1.5], palt: [2.4e9, 4.2e9], mtfn: [9, 14], icor: [2.4, 3.6], dcfsn: [3.0, 4.6] };
// Latin hypercube: one stratum per run for each parameter, shuffled
const keys = Object.keys(RANGES), strata = {};
for (const k of keys) { const p = [...Array(N).keys()]; for (let i = N - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; } strata[k] = p; }
const out = [];
for (let r = 0; r < N; r++) {
  const s = {}; for (const k of keys) { const [lo, hi] = RANGES[k]; s[k] = lo + (hi - lo) * (strata[k][r] + rnd()) / N; }
  const o = { nri: s.nri, alic1: s.alic, alic2: s.alic, pptd: s.pptd, ppgf1: s.ppgf1, lyf1: s.lyf1, palt: s.palt, mtfn: s.mtfn, icor1: s.icor, icor2: s.icor, dcfsn: s.dcfsn,
              pyear: 4000, pyear_pp_tech: 4000, pyear_y_tech: 4000, pyear_res_tech: 4000, pyear_fcaor: 4000 };
  const V = w3Run(o), at = (v, y) => V[v][Math.round((y - 1900) / 0.5)];
  const yrs = []; for (let y = 1900; y <= 2100; y += 5) yrs.push(y);
  out.push({ p: s, pop: yrs.map(y => at('pop', y)), iopc: yrs.map(y => at('iopc', y)), fpc: yrs.map(y => at('fpc', y)),
             pop2025: at('pop', 2025), iopc2019: at('iopc', 2019), iopc2025: at('iopc', 2025), fpc2015: at('fpc', 2015), fpc2024: at('fpc', 2024), le2024: at('le', 2024),
             pop2100: at('pop', 2100), le2100: at('le', 2100),
             popPeakYear: V.time[V.pop.indexOf(Math.max(...V.pop))], iopcPeakYear: V.time[V.iopc.indexOf(Math.max(...V.iopc))], popPeak: Math.max(...V.pop), iopcPeak: Math.max(...V.iopc),
             iopc2100: at('iopc', 2100) });
}
console.log(JSON.stringify({ N, SEED, RANGES, years: Array.from({ length: 41 }, (_, i) => 1900 + 5 * i), runs: out }));
