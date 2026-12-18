// Modelling the Earth, Part 18: draw a freshwater path, see whether the overturning survives it.
// Stommel's model in Cessi's form, dy/dt = mu - y|1 - y|, q = q0 (1 - y), with Part 9's Atlantic-like scaling.
const DATA = {"Q0": 20.0, "F_PER_MU": 2.143, "YEARS_PER_UNIT": 79.0, "F_FOLD": 0.536, "YEARS": 1500};

export function mount(host) {
  const { Q0, F_PER_MU, YEARS_PER_UNIT, F_FOLD, YEARS } = DATA;
  const N = 300, dtY = YEARS / N;                       // forcing stored every 5 years
  const css = `
  .am{font:14px/1.4 system-ui,sans-serif;max-width:760px;user-select:none;-webkit-user-select:none}
  .am .bar{display:flex;flex-wrap:wrap;gap:6px;margin:5px 0;align-items:center}
  .am .lab{color:#555;font-size:12px}
  .am button{font:13px system-ui,sans-serif;padding:5px 10px;border:1px solid #bbb;border-radius:6px;background:#f7f7f7;cursor:pointer}
  .am button.on{background:#1f5f8b;color:#fff;border-color:#1f5f8b}
  .am canvas{display:block;width:100%;border:1px solid #ddd;border-radius:6px;background:#fff;touch-action:none;margin-top:4px}
  .am canvas.f{cursor:crosshair}
  .am .read{font-size:13px;margin-top:5px;min-height:2.6em}`;
  const PRE = [['below', 'Stay below'], ['brief', 'Brief overshoot'], ['long', 'Long overshoot'], ['big', 'Big, brief overshoot'], ['ramp', 'Slow ramp, then back']];
  host.innerHTML = `<style>${css}</style><div class="am">
    <div class="bar"><span class="lab">start from:</span>${PRE.map(([k, l]) => `<button data-p="${k}">${l}</button>`).join('')}</div>
    <div class="bar"><span class="lab">then drag across the top panel to draw your own freshwater path</span></div>
    <canvas class="f" width="760" height="200"></canvas><canvas class="q" width="760" height="200"></canvas>
    <div class="read"></div></div>`;
  const root = host.querySelector('.am'), cf = root.querySelector('canvas.f'), cq = root.querySelector('canvas.q'), rd = root.querySelector('.read');
  const gf = cf.getContext('2d'), gq = cq.getContext('2d');
  const L = 46, R = cf.width - 10, T = 16, B = cf.height - 24;
  const xs = yr => L + (R - L) * yr / YEARS, ix = x => Math.max(0, Math.min(N, Math.round((x - L) / (R - L) * N)));
  const FMAX = 1.0, yf = F => B - (B - T) * F / FMAX, iF = y => Math.max(0, Math.min(FMAX, (B - y) / (B - T) * FMAX));
  let F = new Float64Array(N + 1);

  function preset(k) {
    for (let i = 0; i <= N; i++) {
      const t = i * dtY, bump = (a, b, h, base) => t < a || t > b ? base : base + h * Math.sin(Math.PI * (t - a) / (b - a));
      F[i] = k === 'below' ? bump(100, 900, 0.12, 0.38)
        : k === 'brief' ? bump(100, 500, 0.24, 0.40)
        : k === 'long' ? bump(100, 1450, 0.30, 0.40)
        : k === 'big' ? bump(100, 450, 0.60, 0.40)
        : Math.max(0, t < 750 ? 0.2 + 0.6 * t / 750 : 0.8 - 0.6 * (t - 750) / 750);
    }
    root.querySelectorAll('[data-p]').forEach(b => b.classList.toggle('on', b.dataset.p === k));
    update();
  }
  function simulate() {                                   // RK4, 4 sub-steps per 5-year forcing step
    const out = new Float64Array(N + 1), mu0 = F[0] / F_PER_MU;
    let y = mu0 <= 0.25 ? (1 - Math.sqrt(1 - 4 * mu0)) / 2 : (1 + Math.sqrt(1 + 4 * mu0)) / 2;   // start in equilibrium, strong branch if it exists
    out[0] = y; const h = dtY / YEARS_PER_UNIT / 4;
    for (let i = 0; i < N; i++) {
      for (let s = 0; s < 4; s++) {
        const m = (F[i] + (F[i + 1] - F[i]) * (s + 0.5) / 4) / F_PER_MU, f = y => m - y * Math.abs(1 - y);
        const k1 = f(y), k2 = f(y + h / 2 * k1), k3 = f(y + h / 2 * k2), k4 = f(y + h * k3); y += h / 6 * (k1 + 2 * k2 + 2 * k3 + k4);
      }
      out[i + 1] = y;
    }
    return out;
  }
  function axes(g, cv, ylab, ticks, ys) {
    g.clearRect(0, 0, cv.width, cv.height); g.font = '11px system-ui'; g.strokeStyle = '#eee'; g.fillStyle = '#777';
    ticks.forEach(v => { g.beginPath(); g.moveTo(L, ys(v)); g.lineTo(R, ys(v)); g.stroke(); g.fillText(v, 8, ys(v) + 4); });
    for (let yr = 0; yr <= YEARS; yr += 250) g.fillText(yr, xs(yr) - 8, cv.height - 6);
    g.fillText(ylab, L + 4, 11);
  }
  function update() {
    const y = simulate(), q = Array.from(y, v => Q0 * (1 - v));
    axes(gf, cf, 'freshwater forcing (Sv)', [0, 0.25, 0.5, 0.75, 1], yf);
    gf.strokeStyle = '#b03a2e'; gf.setLineDash([5, 3]); gf.beginPath(); gf.moveTo(L, yf(F_FOLD)); gf.lineTo(R, yf(F_FOLD)); gf.stroke(); gf.setLineDash([]);
    gf.fillStyle = '#b03a2e'; gf.fillText(`threshold ${F_FOLD.toFixed(2)} Sv`, R - 110, yf(F_FOLD) - 4);
    gf.fillStyle = 'rgba(176,58,46,0.12)'; gf.beginPath(); gf.moveTo(xs(0), yf(F_FOLD));
    for (let i = 0; i <= N; i++) gf.lineTo(xs(i * dtY), yf(Math.max(F_FOLD, F[i]))); gf.lineTo(xs(YEARS), yf(F_FOLD)); gf.fill();
    gf.strokeStyle = '#1f5fa8'; gf.lineWidth = 2.2; gf.beginPath(); for (let i = 0; i <= N; i++) { const p = [xs(i * dtY), yf(F[i])]; i ? gf.lineTo(...p) : gf.moveTo(...p); } gf.stroke(); gf.lineWidth = 1;
    const ysq = v => B - (B - T) * (v + 10) / 35;
    axes(gq, cq, 'Atlantic overturning (Sv; negative = reversed)', [-10, 0, 10, 20], ysq);
    gq.strokeStyle = '#bbb'; gq.beginPath(); gq.moveTo(L, ysq(0)); gq.lineTo(R, ysq(0)); gq.stroke();
    const collapsed = q[N] < 0;
    gq.strokeStyle = collapsed ? '#b03a2e' : '#2a9d6f'; gq.lineWidth = 2.2; gq.beginPath(); q.forEach((v, i) => { const p = [xs(i * dtY), ysq(Math.max(-10, Math.min(25, v)))]; i ? gq.lineTo(...p) : gq.moveTo(...p); }); gq.stroke(); gq.lineWidth = 1;
    // readout
    let above = 0, peak = 0, first = -1; for (let i = 0; i <= N; i++) if (F[i] > F_FOLD) { above += dtY; peak = Math.max(peak, F[i] - F_FOLD); if (first < 0) first = i; }
    const iLow = q.findIndex(v => v < 0);
    rd.innerHTML = (above ? `Above the threshold for <b>${above.toFixed(0)} years</b>, by up to <b>${peak.toFixed(2)} Sv</b>. ` : 'The forcing never crosses the threshold. ') +
      (collapsed ? `<b>The overturning collapses</b>: it reverses in year ${iLow * dtY}${first >= 0 && iLow >= first ? `, ${(iLow - first) * dtY} years after the threshold was first crossed` : ''}, and ends at ${q[N].toFixed(1)} Sv.`
                 : `<b>The overturning survives</b>, ending at ${q[N].toFixed(1)} Sv (minimum ${Math.min(...q).toFixed(1)} Sv).`);
  }
  let last = null;
  const at = e => { const b = cf.getBoundingClientRect(), s = cf.width / b.width; return [(e.clientX - b.left) * s, (e.clientY - b.top) * s]; };
  function paint(x, y) {
    const i1 = ix(x), v1 = iF(y);
    if (last) { const [i0, v0] = last, lo = Math.min(i0, i1), hi = Math.max(i0, i1); for (let i = lo; i <= hi; i++) F[i] = hi === lo ? v1 : v0 + (v1 - v0) * (i - i0) / (i1 - i0); }
    else F[i1] = v1;
    last = [i1, v1]; update();
  }
  cf.addEventListener('pointerdown', e => { cf.setPointerCapture(e.pointerId); last = null; root.querySelectorAll('[data-p]').forEach(b => b.classList.remove('on')); paint(...at(e)); });
  cf.addEventListener('pointermove', e => { if (e.buttons) paint(...at(e)); });
  cf.addEventListener('pointerup', () => { last = null; });
  root.addEventListener('click', e => { const b = e.target.closest('button'); if (b && b.dataset.p) preset(b.dataset.p); });
  preset('brief');
}
