// Modelling the Earth, Part 7: place weather stations on a Lorenz-96 world and watch data assimilation keep up.
// Click round the ring to add or remove stations; choose how the observations are used.
const DATA = {"N":40,"F":8.0,"dt":0.01,"steps":5,"sigo":1.0,"start":[1.5144,-2.4671,-1.0689,9.2779,4.9953,3.0443,5.0942,7.0547,4.4208,-0.4901,1.4416,-1.944,0.3863,-1.0745,2.3339,10.5346,2.0043,2.5622,5.9593,4.964,4.0521,0.3166,-3.2702,3.144,2.9858,2.0346,7.561,3.4034,1.1526,5.5287,5.0733,-2.4719,4.0017,7.2697,6.7339,3.2278,-4.49,-0.5588,-0.7349,5.7777],"sd":3.637,"bcorr":[1.0,0.0407,-0.0742,-0.0025,-0.0,0.0,0.0,-0.0,-0.0,0.0,-0.0,0.0,0.0,0.0,-0.0,-0.0,0.0,0.0,-0.0,-0.0,-0.0,-0.0,-0.0,-0.0,-0.0,-0.0,-0.0,0.0,0.0,0.0,-0.0,-0.0,-0.0,-0.0,0.0,0.0,-0.0,-0.0027,-0.0767,0.0519],"bs":0.8,"nudge":0.3,"infl":1.05,"loc":4.0,"ne":20};

export function mount(host) {
  const css = `
  .da{font:14px/1.4 system-ui,sans-serif;max-width:760px;user-select:none;-webkit-user-select:none}
  .da .bar{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
  .da button{font:13px system-ui,sans-serif;padding:5px 10px;border:1px solid #bbb;border-radius:6px;background:#f7f7f7;cursor:pointer}
  .da button.on{background:#1f5f8b;color:#fff;border-color:#1f5f8b}
  .da .lab{align-self:center;color:#555;font-size:12px;margin-left:4px}
  .da .row{display:grid;grid-template-columns:1fr 1fr;gap:6px}
  .da canvas{display:block;width:100%;border:1px solid #ddd;border-radius:6px;background:#fff;touch-action:manipulation}
  .da .read{font-size:13px;margin:6px 0;color:#222;min-height:2.8em}
  .da .read b{font-variant-numeric:tabular-nums}`;
  host.innerHTML = `<style>${css}</style><div class="da">
   <div class="bar"><span class="lab">method:</span>
    <button data-m="free">none</button><button data-m="nudge">nudging</button><button data-m="oi">optimal interpolation</button><button data-m="enkf" class="on">ensemble Kalman filter</button></div>
   <div class="bar"><span class="lab">stations:</span>
    <button data-s="1">all 40</button><button data-s="2" class="on">every other</button><button data-s="4">every 4th</button><button data-s="8">every 8th</button><button data-s="0">none</button>
    <button data-a="play">Pause</button></div>
   <div class="row"><canvas class="ring" width="380" height="380"></canvas><canvas class="err" width="380" height="380"></canvas></div>
   <div class="read"></div>
  </div>`;
  const root = host.querySelector('.da'), cr = root.querySelector('.ring'), ce = root.querySelector('.err'), rd = root.querySelector('.read');
  const gr = cr.getContext('2d'), ge = ce.getContext('2d');
  const { N, F, dt, steps, sigo, ne, infl, loc, bs, nudge } = DATA;
  // seeded random numbers
  let seed = 12345; const rand = () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const randn = () => { let u = 0; while (!u) u = rand(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * rand()); };

  const l96 = (x, o) => { for (let i = 0; i < N; i++) o[i] = (x[(i + 1) % N] - x[(i + N - 2) % N]) * x[(i + N - 1) % N] - x[i] + F; };
  const k1 = new Float64Array(N), k2 = new Float64Array(N), k3 = new Float64Array(N), k4 = new Float64Array(N), tmp = new Float64Array(N);
  function rk4(x) {
    for (let s = 0; s < steps; s++) {
      l96(x, k1); for (let i = 0; i < N; i++) tmp[i] = x[i] + dt / 2 * k1[i];
      l96(tmp, k2); for (let i = 0; i < N; i++) tmp[i] = x[i] + dt / 2 * k2[i];
      l96(tmp, k3); for (let i = 0; i < N; i++) tmp[i] = x[i] + dt * k3[i];
      l96(tmp, k4); for (let i = 0; i < N; i++) x[i] += dt / 6 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]);
    }
  }
  const dist = (i, j) => { const d = Math.abs(i - j); return Math.min(d, N - d); };
  function gc(d, c) {
    const z = d / c;
    if (z <= 1) return -0.25 * z ** 5 + 0.5 * z ** 4 + 0.625 * z ** 3 - 5 / 3 * z ** 2 + 1;
    if (z <= 2) return z ** 5 / 12 - 0.5 * z ** 4 + 0.625 * z ** 3 + 5 / 3 * z ** 2 - 5 * z + 4 - 2 / (3 * z);
    return 0;
  }
  function solve(A, B) {   // solves A X = B (A n x n, B n x m), Gaussian elimination with pivoting; returns X
    const n = A.length, m = B[0].length, M = A.map((r, i) => [...r, ...B[i]]);
    for (let c = 0; c < n; c++) {
      let p = c; for (let r = c + 1; r < n; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r;
      [M[c], M[p]] = [M[p], M[c]];
      for (let r = 0; r < n; r++) if (r !== c) { const f = M[r][c] / M[c][c]; if (f) for (let k = c; k < n + m; k++) M[r][k] -= f * M[c][k]; }
    }
    return M.map((r, i) => r.slice(n).map(v => v / M[i][i]));
  }

  let method = 'enkf', every = 2, playing = true, mask = [], truth, E, xa, hist = [], cycle = 0;
  const setMask = k => { mask = []; for (let i = 0; i < N; i++) mask.push(k > 0 && i % k === 0); };
  function reset() {
    E = []; for (let m = 0; m < ne; m++) E.push(Float64Array.from(truth, v => v + 2 * randn()));
    xa = Float64Array.from(truth, v => v + 2 * randn()); hist = [];
  }
  truth = Float64Array.from(DATA.start); setMask(every); reset();

  function assimilate() {
    rk4(truth);
    const obsIdx = []; for (let i = 0; i < N; i++) if (mask[i]) obsIdx.push(i);
    const y = obsIdx.map(i => truth[i] + sigo * randn()), p = obsIdx.length;
    if (method === 'enkf') {
      for (const e of E) rk4(e);
      const mean = new Float64Array(N); for (const e of E) for (let i = 0; i < N; i++) mean[i] += e[i] / ne;
      for (const e of E) for (let i = 0; i < N; i++) e[i] = mean[i] + infl * (e[i] - mean[i]);
      if (p) {
        // P H^T and H P H^T from the ensemble, localised
        const A = E.map(e => Array.from(e, (v, i) => v - mean[i]));
        const PHt = Array.from({ length: N }, (_, i) => obsIdx.map(j => { let s = 0; for (const a of A) s += a[i] * a[j]; return s / (ne - 1) * gc(dist(i, j), loc); }));
        const S = obsIdx.map((i, a) => obsIdx.map((j, b) => PHt[i][b] + (a === b ? sigo * sigo : 0)));
        for (const e of E) {
          const d = obsIdx.map((j, a) => [y[a] + sigo * randn() - e[j]]);
          const w = solve(S, d);
          for (let i = 0; i < N; i++) { let s = 0; for (let b = 0; b < p; b++) s += PHt[i][b] * w[b][0]; e[i] += s; }
        }
      }
      xa = new Float64Array(N); for (const e of E) for (let i = 0; i < N; i++) xa[i] += e[i] / ne;
    } else {
      rk4(xa);
      if (method === 'nudge') obsIdx.forEach((j, a) => xa[j] += nudge * (y[a] - xa[j]));
      if (method === 'oi' && p) {
        const B = (i, j) => bs * bs * DATA.bcorr[dist(i, j)];
        const S = obsIdx.map(i => obsIdx.map(j => B(i, j) + (i === j ? sigo * sigo : 0)));
        const w = solve(S, obsIdx.map((j, a) => [y[a] - xa[j]]));
        const inc = new Float64Array(N); for (let i = 0; i < N; i++) for (let b = 0; b < p; b++) inc[i] += B(i, obsIdx[b]) * w[b][0];
        for (let i = 0; i < N; i++) xa[i] += inc[i];
      }
    }
    let e2 = 0; for (let i = 0; i < N; i++) e2 += (xa[i] - truth[i]) ** 2;
    hist.push(Math.sqrt(e2 / N)); if (hist.length > 240) hist.shift(); cycle++;
    return y.map((v, a) => [obsIdx[a], v]);
  }

  // ---- drawing ----
  const W = cr.width, H = cr.height, cx = W / 2, cy = H / 2, R0 = 100, K = 4.5;
  const pt = (i, v) => { const a = -Math.PI / 2 + 2 * Math.PI * i / N, r = R0 + K * v; return [cx + r * Math.cos(a), cy + r * Math.sin(a)]; };
  let lastObs = [];
  function drawRing() {
    gr.clearRect(0, 0, W, H);
    gr.strokeStyle = '#eee'; gr.beginPath(); gr.arc(cx, cy, R0, 0, 7); gr.stroke();
    if (method === 'enkf') { gr.strokeStyle = 'rgba(31,95,139,0.15)'; gr.lineWidth = 1; for (const e of E) poly(e); }
    gr.strokeStyle = '#222'; gr.lineWidth = 2; poly(truth);
    gr.strokeStyle = '#d35400'; gr.lineWidth = 2; if (method !== 'free' || true) poly(xa);
    for (const [i, v] of lastObs) { const [x, y] = pt(i, v); gr.fillStyle = '#d4a017'; gr.beginPath(); gr.arc(x, y, 3.2, 0, 7); gr.fill(); }
    for (let i = 0; i < N; i++) {
      const a = -Math.PI / 2 + 2 * Math.PI * i / N, x = cx + 178 * Math.cos(a), y = cy + 178 * Math.sin(a);
      gr.fillStyle = mask[i] ? '#d4a017' : '#ddd'; gr.beginPath(); gr.arc(x, y, mask[i] ? 6 : 4, 0, 7); gr.fill();
    }
    gr.fillStyle = '#666'; gr.font = '11px system-ui';
    gr.fillText('truth (black), estimate (orange), stations (gold)', 8, 14);
    gr.fillText('click the outer ring to add or remove a station', 8, H - 8);
  }
  function poly(x) { gr.beginPath(); for (let i = 0; i <= N; i++) { const [a, b] = pt(i % N, x[i % N]); i ? gr.lineTo(a, b) : gr.moveTo(a, b); } gr.stroke(); }
  function drawErr() {
    const L = 40, R = ce.width - 10, T = 24, B = ce.height - 34, ly = v => B - (B - T) * (Math.log10(Math.max(v, 0.05)) + 1.3) / 2.3;
    ge.clearRect(0, 0, ce.width, ce.height); ge.font = '11px system-ui'; ge.fillStyle = '#666';
    for (const v of [0.1, 0.3, 1, 3, 10]) { ge.strokeStyle = '#eee'; ge.beginPath(); ge.moveTo(L, ly(v)); ge.lineTo(R, ly(v)); ge.stroke(); ge.fillText(v, 8, ly(v) + 4); }
    ge.strokeStyle = '#222'; ge.setLineDash([4, 4]); ge.beginPath(); ge.moveTo(L, ly(sigo)); ge.lineTo(R, ly(sigo)); ge.stroke(); ge.setLineDash([]);
    ge.fillText('observation error', R - 100, ly(sigo) - 4);
    ge.strokeStyle = '#999'; ge.setLineDash([2, 3]); ge.beginPath(); ge.moveTo(L, ly(DATA.sd)); ge.lineTo(R, ly(DATA.sd)); ge.stroke(); ge.setLineDash([]);
    ge.fillText('no information (climatology)', R - 160, ly(DATA.sd) - 4);
    ge.strokeStyle = '#d35400'; ge.lineWidth = 2; ge.beginPath();
    hist.forEach((v, i) => { const x = L + (R - L) * i / 239; i ? ge.lineTo(x, ly(v)) : ge.moveTo(x, ly(v)); }); ge.stroke(); ge.lineWidth = 1;
    ge.fillStyle = '#666'; ge.fillText('RMS error of the estimate, last 60 days', L, 14); ge.fillText('60 days ago', L, B + 16); ge.fillText('now', R - 22, B + 16);
  }
  function read() {
    const n = Math.min(hist.length, 80), m = n ? hist.slice(-n).reduce((a, b) => a + b, 0) / n : NaN;
    rd.innerHTML = `Day ${(cycle / 4).toFixed(1)}. Stations: <b>${mask.filter(Boolean).length}</b> of 40, each read every 6 hours with an error of ±${sigo}. ` +
      `Mean error over the last ${(n / 4).toFixed(0)} days: <b>${isNaN(m) ? '—' : m.toFixed(2)}</b>.`;
  }

  cr.addEventListener('pointerdown', e => {
    const r = cr.getBoundingClientRect(), x = (e.clientX - r.left) * W / r.width - cx, y = (e.clientY - r.top) * H / r.height - cy;
    if (Math.hypot(x, y) < 150) return;
    let a = Math.atan2(y, x) + Math.PI / 2; if (a < 0) a += 2 * Math.PI;
    const i = Math.round(a / (2 * Math.PI) * N) % N; mask[i] = !mask[i]; every = -1; setBtn(); drawRing();
  });
  root.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.m) { method = b.dataset.m; reset(); }
    if (b.dataset.s !== undefined) { every = +b.dataset.s; setMask(every); }
    if (b.dataset.a === 'play') { playing = !playing; b.textContent = playing ? 'Pause' : 'Play'; }
    setBtn(); drawRing(); drawErr(); read();
  });
  function setBtn() {
    root.querySelectorAll('[data-m]').forEach(x => x.classList.toggle('on', x.dataset.m === method));
    root.querySelectorAll('[data-s]').forEach(x => x.classList.toggle('on', +x.dataset.s === every));
  }
  let last = 0;
  function tick(t) {
    if (!host.isConnected) return;
    if (playing && t - last > 90) { lastObs = assimilate(); drawRing(); drawErr(); read(); last = t; }
    requestAnimationFrame(tick);
  }
  setBtn(); drawRing(); drawErr(); read(); requestAnimationFrame(tick);
}
