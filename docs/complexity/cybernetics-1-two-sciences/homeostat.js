// Ashby's homeostat (1948), simulated. Four units; each needle obeys x'' = -x' + sum_j a_ij x_j, plus a little noise.
// If a needle reaches its limit (|x| = 1), that unit's uniselector steps: its input weights a_i. are redrawn from
// 25 values between -1 and 1. The machine keeps re-wiring itself until it finds a configuration in which every
// needle stays inside its limits. Same model as src/cybernetics/homeostat.py.
const LEV = Array.from({ length: 25 }, (_, k) => -1 + k / 12);
const COLS = ["#1f5fa8", "#d9622b", "#2a9d6f", "#7b4fa3"];
export function mountHomeostat(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "hs-wrap"), dials = el("div", "hs-dials"), cv = el("canvas", "hs-canvas"), ctl = el("div", "hs-ctl"), out = el("div", "hs-out");
  wrap.append(dials, cv, ctl, out); host.append(wrap);
  const n = 4, rnd = Math.random, pick = () => LEV[Math.floor(rnd() * 25)];
  let A, x, v, steps, hist, t, quiet, running = true;
  const dialCv = [];
  for (let i = 0; i < n; i++) { const d = el("div", "hs-dial"), c = el("canvas"), lab = el("div", "hs-dlab", `unit ${i + 1}`); d.append(c, lab); dials.append(d); dialCv.push([c, lab]); }
  const bKick = el("button", "hs-btn", "Kick the needles"), bRev = el("button", "hs-btn", "Reverse unit 1's output"), bJam = el("button", "hs-btn", "Re-wire everything at random"),
        bPause = el("button", "hs-btn", "Pause");
  ctl.append(bKick, bRev, bJam, bPause);
  function reset() { A = Array.from({ length: n }, () => Array.from({ length: n }, pick)); x = Array.from({ length: n }, () => (rnd() - 0.5) * 0.6); v = new Array(n).fill(0);
    steps = new Array(n).fill(0); hist = []; t = 0; quiet = 0; }
  function step(dt) {
    const a = x.map((_, i) => -v[i] + A[i].reduce((s, w, j) => s + w * x[j], 0) + (rnd() - 0.5) * 0.04);
    for (let i = 0; i < n; i++) { v[i] += dt * a[i]; x[i] += dt * v[i];
      if (Math.abs(x[i]) > 1) { A[i] = A[i].map(pick); steps[i]++; x[i] = Math.sign(x[i]); v[i] = 0; hist.push({ t, i, sw: true }); quiet = 0; } }
    t += dt; quiet += dt;
  }
  const trace = [];
  function drawDial(c, i) {
    const d = window.devicePixelRatio || 1, W = 110, H = 70; c.style.width = W + "px"; c.style.height = H + "px"; c.width = W * d; c.height = H * d;
    const ctx = c.getContext("2d"), cx = W * d / 2, cy = H * d - 8 * d, R = 52 * d;
    ctx.lineWidth = 3 * d; ctx.strokeStyle = "#ddd"; ctx.beginPath(); ctx.arc(cx, cy, R, Math.PI, 2 * Math.PI); ctx.stroke();
    ctx.strokeStyle = "#d9622b"; ctx.beginPath(); ctx.arc(cx, cy, R, Math.PI, Math.PI + 0.12); ctx.stroke(); ctx.beginPath(); ctx.arc(cx, cy, R, 2 * Math.PI - 0.12, 2 * Math.PI); ctx.stroke();
    const ang = x[i] * (Math.PI / 2 - 0.06);
    ctx.strokeStyle = COLS[i]; ctx.lineWidth = 2.5 * d; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + R * 0.95 * Math.sin(ang + 0), cy - R * 0.95 * Math.cos(ang)); ctx.stroke();
    ctx.fillStyle = "#333"; ctx.beginPath(); ctx.arc(cx, cy, 3 * d, 0, 7); ctx.fill();
  }
  function drawTrace() {
    const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth || 640, 700), H = 150;
    if (cv.width !== W * d) { cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d; }
    const ctx = cv.getContext("2d"); ctx.clearRect(0, 0, cv.width, cv.height);
    const span = 60, t0 = Math.max(0, t - span), X = (s) => 8 * d + (cv.width - 16 * d) * (s - t0) / span, Y = (y) => cv.height / 2 - y * (cv.height / 2 - 14 * d);
    ctx.strokeStyle = "#ccc"; ctx.setLineDash([3 * d, 3 * d]); [-1, 1].forEach(y => { ctx.beginPath(); ctx.moveTo(0, Y(y)); ctx.lineTo(cv.width, Y(y)); ctx.stroke(); }); ctx.setLineDash([]);
    for (let i = 0; i < n; i++) { ctx.strokeStyle = COLS[i]; ctx.lineWidth = 1.3 * d; ctx.beginPath(); let first = true;
      for (const p of trace) if (p[0] >= t0) { const xx = X(p[0]), yy = Y(p[1][i]); first ? ctx.moveTo(xx, yy) : ctx.lineTo(xx, yy); first = false; } ctx.stroke(); }
    for (const h of hist) if (h.t >= t0) { ctx.fillStyle = COLS[h.i]; ctx.beginPath(); const xx = X(h.t); ctx.moveTo(xx - 4 * d, 2 * d); ctx.lineTo(xx + 4 * d, 2 * d); ctx.lineTo(xx, 9 * d); ctx.fill(); }
  }
  function report() {
    const settled = quiet > 25 && x.every(z => Math.abs(z) < 0.5);
    dialCv.forEach(([c, lab], i) => { drawDial(c, i); lab.textContent = `unit ${i + 1}: ${steps[i]} steps`; });
    out.innerHTML = `<span>Uniselector steps so far: <b>${steps.reduce((a, b) => a + b, 0)}</b></span>
      <span>${settled ? '<b style="color:#2a9d6f">Stable configuration found</b>' : quiet > 8 ? "Settling…" : '<span style="color:#d9622b">Searching</span>'}</span>`;
  }
  let last = 0;
  function loop(ts) {
    if (running && document.body.contains(host)) {
      const frames = 1 / 60 * 6;   // simulated time per animation frame
      for (let k = 0; k < 60; k++) step(frames / 60);
      trace.push([t, x.slice()]); while (trace.length && trace[0][0] < t - 62) trace.shift();
      if (ts - last > 60) { drawTrace(); report(); last = ts; }
    }
    if (document.body.contains(host)) requestAnimationFrame(loop);
  }
  bKick.onclick = () => { x = x.map((z, i) => Math.max(-0.95, Math.min(0.95, z + [0.8, -0.6, 0.5, -0.4][i]))); quiet = 0; };
  bRev.onclick = () => { for (let i = 0; i < n; i++) A[i][0] = -A[i][0]; quiet = 0; };
  bJam.onclick = () => { A = A.map(r => r.map(pick)); quiet = 0; };
  bPause.onclick = () => { running = !running; bPause.textContent = running ? "Pause" : "Run"; };
  reset(); requestAnimationFrame(loop);
}
