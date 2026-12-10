// AI use-case calculator: the unit economics of a model that assists or automates a task done by people.
// Per case the model handles: saving = (t0 - t_review) * wage - (1 - q) * [ r * t0 * wage + (1 - r) * c_err ] - c_inf
//   t0: minutes a person takes today; t_review: minutes to check the model's output; q: share the model gets right;
//   r: share of wrong outputs the reviewer catches (then redoes the case by hand); c_err: cost of an error that gets through;
//   c_inf: inference cost per case.  Annual net = volume * adoption * saving - fixed run cost.  Payback = build cost / annual net.
export function perCase(p, q = p.q) {
  const w = p.wage / 60;
  return (p.t0 - p.trev) * w - (1 - q) * (p.r * p.t0 * w + (1 - p.r) * p.cerr) - p.cinf;
}
export function annual(p, q = p.q) { return p.N * p.u * perCase(p, q) - p.F; }
export function breakEvenQ(p) {            // accuracy at which the annual net value is zero (linear in q)
  const a0 = annual(p, 0), a1 = annual(p, 1);
  if (a1 <= 0) return null; if (a0 >= 0) return 0; return -a0 / (a1 - a0);
}
const PRESETS = {
  'Invoice-to-order matching': { N: 120000, t0: 6, wage: 35, trev: 1, r: 0.9, cerr: 40, cinf: 0.05, q: 0.9, u: 0.8, F: 60000, B: 250000 },
  'Customer-contact summaries': { N: 900000, t0: 2.5, wage: 28, trev: 0.5, r: 0.8, cerr: 6, cinf: 0.02, q: 0.92, u: 0.7, F: 120000, B: 400000 },
  'Contract clause review': { N: 1500, t0: 90, wage: 75, trev: 45, r: 0.9, cerr: 2000, cinf: 3, q: 0.85, u: 0.6, F: 80000, B: 300000 },
};
const FIELDS = [
  ['N', 'cases a year', 1], ['t0', 'minutes a person takes today', 0.5], ['wage', 'loaded cost per hour (£)', 1],
  ['trev', 'minutes to review the model\'s output', 0.1], ['r', 'share of model errors the reviewer catches', 0.05],
  ['cerr', 'cost of an error that gets through (£)', 1], ['cinf', 'inference cost per case (£)', 0.01],
  ['q', 'share of cases the model gets right', 0.01], ['u', 'adoption: share of cases sent to the model', 0.05],
  ['F', 'fixed run cost a year (£): hosting, monitoring, retraining', 1000], ['B', 'build cost (£)', 1000],
];
const fmt = v => (v < 0 ? '−£' : '£') + Math.abs(v).toLocaleString('en-GB', { maximumFractionDigits: 0 });
export function mountCalc(host) {
  host.innerHTML = `<div class="ac-box"><div class="ac-in"><label class="ac-lab">Start from an example
    <select class="ac-preset">${Object.keys(PRESETS).map(k => `<option>${k}</option>`).join('')}</select></label>
    ${FIELDS.map(([k, l, s]) => `<label class="ac-lab">${l}<input type="number" step="${s}" data-k="${k}"></label>`).join('')}</div>
    <div class="ac-out"><canvas class="ac-cv" width="440" height="260"></canvas><div class="ac-res"></div></div></div>`;
  const inputs = [...host.querySelectorAll('input[data-k]')], sel = host.querySelector('.ac-preset'), cv = host.querySelector('canvas'), res = host.querySelector('.ac-res');
  const load = name => { const p = PRESETS[name]; inputs.forEach(i => i.value = p[i.dataset.k]); draw(); };
  const read = () => Object.fromEntries(inputs.map(i => [i.dataset.k, +i.value]));
  function draw() {
    const p = read(), ctx = cv.getContext('2d'), W = cv.width, H = cv.height, L = 58, Rm = 10, T = 14, Bm = 34;
    const qs = Array.from({ length: 101 }, (_, i) => 0.5 + i * 0.005), vs = qs.map(q => annual(p, q));
    const lo = Math.min(0, ...vs), hi = Math.max(0, ...vs), X = q => L + (q - 0.5) / 0.5 * (W - L - Rm), Y = v => T + (hi - v) / (hi - lo || 1) * (H - T - Bm);
    ctx.clearRect(0, 0, W, H); ctx.font = '11px sans-serif'; ctx.fillStyle = '#444'; ctx.strokeStyle = '#ccc';
    for (const q of [0.5, 0.6, 0.7, 0.8, 0.9, 1]) { ctx.beginPath(); ctx.moveTo(X(q), T); ctx.lineTo(X(q), H - Bm); ctx.stroke(); ctx.fillText((q * 100) + '%', X(q) - 12, H - Bm + 14); }
    ctx.fillText('share of cases the model gets right', L + 90, H - 4);
    ctx.strokeStyle = '#000'; ctx.beginPath(); ctx.moveTo(L, Y(0)); ctx.lineTo(W - Rm, Y(0)); ctx.stroke(); ctx.fillText('£0', 30, Y(0) + 4);
    ctx.fillText(fmt(hi), 2, T + 8); ctx.fillText(fmt(lo), 2, H - Bm);
    ctx.strokeStyle = '#1f5fa8'; ctx.lineWidth = 2; ctx.beginPath(); qs.forEach((q, i) => i ? ctx.lineTo(X(q), Y(vs[i])) : ctx.moveTo(X(q), Y(vs[i]))); ctx.stroke(); ctx.lineWidth = 1;
    if (p.q >= 0.5 && p.q <= 1) { ctx.fillStyle = '#d9622b'; ctx.beginPath(); ctx.arc(X(p.q), Y(annual(p)), 5, 0, 7); ctx.fill(); }
    const a = annual(p), be = breakEvenQ(p), pc = perCase(p);
    res.innerHTML = `Net value per case handled: <b>${(pc < 0 ? '−£' : '£') + Math.abs(pc).toFixed(2)}</b><br>
      Net value a year: <b>${fmt(a)}</b><br>
      Payback on the build: <b>${a > 0 ? (12 * p.B / a).toFixed(0) + ' months' : 'never at this accuracy'}</b><br>
      Three-year net (undiscounted): <b>${fmt(3 * a - p.B)}</b><br>
      Break-even accuracy: <b>${be === null ? 'none: loses money even when always right' : (100 * be).toFixed(1) + '%'}</b>`;
  }
  sel.onchange = () => load(sel.value); inputs.forEach(i => i.oninput = draw); load(sel.value);
}
