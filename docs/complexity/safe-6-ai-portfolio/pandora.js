// Weitzman's reservation value for an AI epic. X = T*A - B with probability p (feasible), A lognormal (median m, log-sd s).
// The index sigma solves p*T*E[(A - (B + sigma)/T)^+] = c, where c is the cost of finding out (analysis, spike, MVP).
// Test in decreasing order of index; stop testing when the best tested epic is worth more than every untested index.
function erf(x) { const t = 1 / (1 + 0.3275911 * Math.abs(x)), y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x); return x >= 0 ? y : -y; }
const Phi = x => 0.5 * (1 + erf(x / Math.SQRT2));
export function call(m, s, K) {               // E[(A-K)^+]
  if (K <= 0) return m * Math.exp(s * s / 2) - K;
  if (s < 1e-9) return Math.max(m - K, 0);
  const d1 = (Math.log(m / K) + s * s) / s; return m * Math.exp(s * s / 2) * Phi(d1) - K * Phi(d1 - s);
}
export function index(p, m, s, T, B, c) {
  let lo = -1e5, hi = 1e6;
  for (let i = 0; i < 100; i++) { const mid = (lo + hi) / 2, f = p * T * call(m, s, (B + mid) / T) - c; if (f > 0) lo = mid; else hi = mid; }
  return (lo + hi) / 2;
}
export const EXAMPLES = [
  ['Customer-contact summaries', 0.8, 300, 0.5, 400, 60], ['Invoice-to-order matching', 0.7, 150, 0.4, 250, 40],
  ['Spares demand forecasting', 0.5, 250, 0.9, 300, 60], ['Field-engineer assistant', 0.5, 200, 1.0, 350, 50],
  ['Leak detection (with sensor enabler)', 0.4, 400, 1.0, 900, 120], ['Contract clause review', 0.6, 60, 0.6, 300, 40]];
const k = v => (v < 0 ? '−£' : '£') + Math.abs(Math.round(v)).toLocaleString('en-GB') + 'k';
export function mountPandora(host) {
  const F = [['p', 'chance it is feasible', 0.05], ['m', 'median annual value if it works (£k)', 10], ['s', 'uncertainty in that value (log s.d.)', 0.05],
             ['T', 'years of value before the horizon', 0.25], ['B', 'cost to build (£k)', 10], ['c', 'cost of finding out (£k)', 5]];
  host.innerHTML = `<div class="pb-box"><div class="pb-in"><label class="pb-lab">Example <select class="pb-ex">${EXAMPLES.map(e => `<option>${e[0]}</option>`).join('')}</select></label>
    ${F.map(([key, l, st]) => `<label class="pb-lab">${l}<input type="number" step="${st}" data-k="${key}"></label>`).join('')}</div>
    <div class="pb-out"><div class="pb-res"></div><table class="pb-tab"><thead><tr><th>epic</th><th>expected net value if built blind</th><th>WSJF rank</th><th>index</th><th>index rank</th></tr></thead><tbody></tbody></table></div></div>`;
  const ins = [...host.querySelectorAll('input[data-k]')], ex = host.querySelector('.pb-ex'), res = host.querySelector('.pb-res'), tb = host.querySelector('tbody');
  const read = () => Object.fromEntries(ins.map(i => [i.dataset.k, +i.value]));
  function load() { const e = EXAMPLES.find(e => e[0] === ex.value); const v = { p: e[1], m: e[2], s: e[3], T: 2, B: e[4], c: e[5] }; ins.forEach(i => i.value = v[i.dataset.k]); draw(); }
  function draw() {
    const q = read(), mean = q.m * Math.exp(q.s * q.s / 2), env = q.p * q.T * mean - q.B, idx = index(q.p, q.m, q.s, q.T, q.B, q.c);
    res.innerHTML = `Mean annual value if it works: <b>${k(mean)}</b><br>Expected net value if built without testing: <b>${k(env)}</b><br>
      Weitzman index: <b>${k(idx)}</b> — ${idx > 0 ? 'worth finding out' : 'not worth testing at this cost'}${idx > 0 && env <= 0 ? ', even though building it blind would lose money' : ''}.`;
    const rows = EXAMPLES.map(e => { const mm = e[2] * Math.exp(e[3] ** 2 / 2); return { n: e[0], env: e[1] * 2 * mm - e[4], w: e[1] * mm / e[4], i: index(e[1], e[2], e[3], 2, e[4], e[5]) }; });
    const wr = [...rows].sort((a, b) => b.w - a.w).map(r => r.n), ir = [...rows].sort((a, b) => b.i - a.i).map(r => r.n);
    tb.innerHTML = [...rows].sort((a, b) => b.i - a.i).map(r => `<tr><td>${r.n}</td><td>${k(r.env)}</td><td>${wr.indexOf(r.n) + 1}</td><td>${k(r.i)}</td><td>${ir.indexOf(r.n) + 1}</td></tr>`).join('');
  }
  ex.onchange = load; ins.forEach(i => i.oninput = draw); load();
}
