// Explainer: forcing. Choose a forcing (or draw one) and a system; see the response.
const DATA = {"C": 8.0, "LAM": 1.3, "F2X": 3.93};
export function mount(host) {
  const { C, LAM, F2X } = DATA;
  const YEARS = 200, N = 2000, DT = YEARS / N, FMIN = -4, FMAX = 8, FC = 3.0;   // FC: threshold of the fold system
  const css = `
  .fx{font:14px system-ui,sans-serif;max-width:780px}
  .fx .bar{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:4px 0}
  .fx .lab{font-size:12px;color:#555;margin-right:4px;min-width:62px}
  .fx button{font:13px system-ui,sans-serif;padding:5px 10px;border:1px solid #bbb;border-radius:6px;background:#f7f7f7;cursor:pointer}
  .fx button.on{background:#1f5f8b;color:#fff;border-color:#1f5f8b}
  .fx canvas{display:block;width:100%;border:1px solid #ddd;border-radius:6px;background:#fff;touch-action:none;margin-top:4px}
  .fx canvas.f{cursor:crosshair}
  .fx .read{font-size:13px;margin-top:5px;min-height:2.6em}`;
  const FORC = [['step', 'Step'], ['pulse', 'Pulse'], ['ramp', 'Ramp'], ['sin11', 'Sine, 11 yr'], ['sin100', 'Sine, 100 yr'], ['noise', 'Noise']];
  const SYS = [['fast', 'Upper ocean (τ ≈ 6 yr)'], ['slow', 'Deeper ocean (τ ≈ 60 yr)'], ['fold', 'System with a fold']];
  host.innerHTML = `<style>${css}</style><div class="fx">
    <div class="bar"><span class="lab">forcing:</span>${FORC.map(([k, l]) => `<button data-f="${k}">${l}</button>`).join('')}</div>
    <div class="bar"><span class="lab">system:</span>${SYS.map(([k, l]) => `<button data-s="${k}">${l}</button>`).join('')}</div>
    <div class="bar"><span class="lab"></span><span style="font-size:12px;color:#555">or drag across the top panel to draw your own forcing</span></div>
    <canvas class="f" width="760" height="190"></canvas><canvas class="r" width="760" height="210"></canvas>
    <div class="read"></div></div>`;
  const root = host.querySelector('.fx'), cf = root.querySelector('canvas.f'), cr = root.querySelector('canvas.r'), rd = root.querySelector('.read');
  const gf = cf.getContext('2d'), gr = cr.getContext('2d');
  const L = 50, R = cf.width - 10, T = 18, Bf = cf.height - 24, Br = cr.height - 24;
  const xs = yr => L + (R - L) * yr / YEARS, ix = x => Math.max(0, Math.min(N, Math.round((x - L) / (R - L) * N)));
  const yF = F => Bf - (Bf - T) * (F - FMIN) / (FMAX - FMIN), iF = y => Math.max(FMIN, Math.min(FMAX, FMIN + (Bf - y) / (Bf - T) * (FMAX - FMIN)));
  let F = new Float64Array(N + 1), sys = 'fast', forc = 'step';
  let seed = 1; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(2 * Math.PI * rnd());

  function setForcing(k) {
    forc = k; seed = 11;
    for (let i = 0; i <= N; i++) {
      const t = i * DT;
      F[i] = k === 'step' ? (t >= 10 ? F2X : 0)
        : k === 'pulse' ? (t >= 20 && t < 21 ? -3 : 0)
        : k === 'ramp' ? Math.min(6, 6 * Math.max(0, t - 10) / 150)
        : k === 'sin11' ? 2 * Math.sin(2 * Math.PI * t / 11)
        : k === 'sin100' ? 2 * Math.sin(2 * Math.PI * t / 100)
        : 0;
    }
    if (k === 'noise') { let w = 0; for (let i = 0; i <= N; i++) { if (i % 10 === 0) w = 1.2 * gauss(); F[i] = w; } }   // a new value each year
  }
  function simulate() {
    const y = new Float64Array(N + 1);
    if (sys === 'fold') {              // Stommel-Cessi: dy/dt = mu - y|1-y|, one time unit = 10 years, mu = 0.25 F / FC; shown as q = 1 - y
      let v = 0; y[0] = 1;
      for (let i = 1; i <= N; i++) {
        const mu = 0.25 * F[i - 1] / FC, h = DT / 10 / 4;
        for (let k = 0; k < 4; k++) { const f = s => mu - s * Math.abs(1 - s); const k1 = f(v), k2 = f(v + h / 2 * k1); v += h * k2; }
        y[i] = 1 - v;
      }
    } else {
      const c = sys === 'fast' ? C : 10 * C; let v = 0;
      for (let i = 1; i <= N; i++) { const h = DT / 2; for (let k = 0; k < 2; k++) v += h * (F[i - 1] - LAM * v) / c; y[i] = v; }
    }
    return y;
  }
  function axes(g, B, lo, hi, yv, label, ticks) {
    g.clearRect(0, 0, g.canvas.width, g.canvas.height); g.font = '11px system-ui'; g.fillStyle = '#666'; g.strokeStyle = '#eee'; g.lineWidth = 1;
    for (const v of ticks) { const y = yv(v); g.beginPath(); g.moveTo(L, y); g.lineTo(R, y); g.stroke(); g.fillText(String(v), 8, y + 4); }
    for (let yr = 0; yr <= YEARS; yr += 25) { g.fillText(String(yr), xs(yr) - 8, B + 16); }
    g.save(); g.translate(12, (T + B) / 2 + 40); g.rotate(-Math.PI / 2); g.restore();
    g.fillStyle = '#333'; g.fillText(label, L + 6, T + 10);
    g.strokeStyle = '#bbb'; g.beginPath(); g.moveTo(L, yv(0)); g.lineTo(R, yv(0)); g.stroke();
  }
  function line(g, arr, yv, col, w) {
    g.strokeStyle = col; g.lineWidth = w; g.beginPath();
    for (let i = 0; i <= N; i++) { const x = xs(i * DT), y = yv(arr[i]); i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke();
  }
  function draw() {
    const y = simulate();
    axes(gf, Bf, FMIN, FMAX, yF, sys === 'fold' ? 'Forcing (threshold in red)' : 'Forcing (W m⁻²)', [-4, -2, 0, 2, 4, 6, 8]);
    if (sys === 'fold') { gf.strokeStyle = '#b03a2e'; gf.setLineDash([5, 4]); gf.beginPath(); gf.moveTo(L, yF(FC)); gf.lineTo(R, yF(FC)); gf.stroke(); gf.setLineDash([]); }
    line(gf, F, yF, '#d9622b', 2);
    let lo, hi, ticks, lab;
    if (sys === 'fold') { lo = -0.6; hi = 1.2; ticks = [-0.5, 0, 0.5, 1]; lab = 'Strength of the circulation (1 = start, below 0 = reversed)'; }
    else { lo = Math.min(-1.5, ...y) - 0.2; hi = Math.max(1.5, ...y) + 0.3; lo = Math.floor(lo); hi = Math.ceil(hi); ticks = []; for (let v = lo; v <= hi; v++) ticks.push(v); lab = 'Response ΔT (K); dotted: F/λ, the equilibrium for the forcing at each moment'; }
    const yR = v => Br - (Br - T) * (v - lo) / (hi - lo);
    axes(gr, Br, lo, hi, yR, lab, ticks);
    if (sys !== 'fold') { const eq = F.map(v => v / LAM); gr.setLineDash([3, 3]); line(gr, eq, yR, '#999', 1); gr.setLineDash([]); }
    line(gr, y, yR, '#1f5fa8', 2.2);
    rd.innerHTML = readout(y);
  }
  function readout(y) {
    const tau = (sys === 'fast' ? C : 10 * C) / LAM;
    if (sys === 'fold') {
      const tipped = y[N] < 0.3, over = F.some(v => v > FC);
      const i1 = y.findIndex(v => v < 0); let i0 = 0; for (let k = 1; k <= Math.max(i1, 0); k++) if (F[k] > FC && F[k - 1] <= FC) i0 = k;
      if (tipped) return `<b>Tipped.</b> The forcing passed the threshold in year ${(i0 * DT).toFixed(0)} and stayed above it long enough; the circulation reversed in year ${(i1 * DT).toFixed(0)} and ends at ${y[N].toFixed(2)}. It will not come back unless the forcing goes well below the threshold.`;
      return over ? `The forcing went past the threshold, but not for long enough: the circulation ends at ${y[N].toFixed(2)} and recovers when the forcing drops.` :
        `The forcing stays below the threshold, so the circulation only bends: it ends at ${y[N].toFixed(2)}. Here the forcing is a parameter that reshapes the system, not an input added to it.`;
    }
    if (forc === 'sin11' || forc === 'sin100') {
      const P = forc === 'sin11' ? 11 : 100, w = 2 * Math.PI / P;
      return `Relaxation time τ = ${tau.toFixed(0)} years. ${P === 11 ? 'An' : 'A'} ${P}-year cycle reaches <b>${(100 / Math.sqrt(1 + (w * tau) ** 2)).toFixed(0)}%</b> of its equilibrium response and peaks <b>${(Math.atan(w * tau) / w).toFixed(1)} years</b> late. The slower the system, the more it averages fast forcing away.`;
    }
    if (forc === 'noise') {
      let m = 0, s = 0; for (let i = N / 4; i <= N; i++) m += y[i]; m /= (3 * N / 4 + 1); for (let i = N / 4; i <= N; i++) s += (y[i] - m) ** 2; s = Math.sqrt(s / (3 * N / 4));
      return `Year-to-year random forcing with no trend. The response wanders slowly (standard deviation ${s.toFixed(2)} K) because the system adds up the kicks and forgets them over τ = ${tau.toFixed(0)} years: Hasselmann's red noise.`;
    }
    const eq = F[N] / LAM;
    return `Relaxation time τ = ${tau.toFixed(0)} years. In year ${YEARS} the forcing is ${F[N].toFixed(2)} W m⁻², whose equilibrium is ${eq.toFixed(2)} K; the response is <b>${y[N].toFixed(2)} K</b>${Math.abs(eq) > 0.05 ? ` (${(100 * y[N] / eq).toFixed(0)}%)` : ''}. Peak response ${Math.max(...y).toFixed(2)} K, lowest ${Math.min(...y).toFixed(2)} K.`;
  }
  function mark() {
    root.querySelectorAll('button[data-f]').forEach(b => b.classList.toggle('on', b.dataset.f === forc));
    root.querySelectorAll('button[data-s]').forEach(b => b.classList.toggle('on', b.dataset.s === sys));
  }
  root.querySelectorAll('button[data-f]').forEach(b => b.onclick = () => { setForcing(b.dataset.f); mark(); draw(); });
  root.querySelectorAll('button[data-s]').forEach(b => b.onclick = () => { sys = b.dataset.s; mark(); draw(); });
  let drag = false, last = null;
  const pos = e => { const r = cf.getBoundingClientRect(); return [(e.clientX - r.left) * cf.width / r.width, (e.clientY - r.top) * cf.height / r.height]; };
  function paint(e) {
    const [x, y] = pos(e), i = ix(x), v = iF(y);
    if (last) { const [i0, v0] = last, a = Math.min(i0, i), b = Math.max(i0, i); for (let k = a; k <= b; k++) F[k] = b === a ? v : v0 + (v - v0) * (k - i0) / (i - i0); }
    else F[i] = v;
    last = [i, v]; forc = 'drawn'; mark(); draw();
  }
  cf.addEventListener('pointerdown', e => { drag = true; last = null; cf.setPointerCapture(e.pointerId); paint(e); });
  cf.addEventListener('pointermove', e => { if (drag) paint(e); });
  cf.addEventListener('pointerup', () => { drag = false; last = null; });
  setForcing('step'); mark(); draw();
}
