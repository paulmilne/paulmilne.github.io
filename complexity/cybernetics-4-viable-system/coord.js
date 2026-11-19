// System 2 in Beer's Viable System Model: n operational units draw on one shared stock and each corrects its
// deviation from target, seeing it with a delay tau. Without coordination every unit corrects the whole deviation,
// so the total loop gain is n k; with coordination c (0..1) each unit takes 1/(1 + c(n-1)) of it.
// The loop x' = -K x(t - tau) is stable when K tau < pi/2. Same model as src/cybernetics/vsm.py.
function prng(seed) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
function gauss(r) { let u = 0, v = 0; while (u === 0) u = r(); v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
export function coord(n, c, tau, k = 0.5, T = 120, dt = 0.01, seed = 7) {
  const r = prng(seed), steps = Math.round(T / dt), d = Math.round(tau / dt), g = k / (1 + c * (n - 1)), x = new Float64Array(steps + 1), U = [];
  for (let i = 0; i < steps; i++) {
    const xd = i >= d ? x[i - d] : 0; let tot = 0; const us = [];
    for (let j = 0; j < n; j++) { const u = Math.max(-3, Math.min(3, g * xd + 0.3 * gauss(r))); tot += u; us.push(u); }
    x[i + 1] = x[i] + dt * (-tot + 0.5 * gauss(r)); if (i % 20 === 0) U.push(us);
  }
  return { x, U, g, K: n * g };
}
export function mountCoord(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "co-wrap"), ctl = el("div", "co-ctl"), cv = el("canvas", "co-canvas"), out = el("div", "co-out"); wrap.append(ctl, cv, out); host.append(wrap);
  const mk = (min, max, step, val) => { const l = el("label", "co-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); l.append(s, i); ctl.append(l); return [i, s]; };
  const [sn, ln] = mk(1, 8, 1, 4), [sc, lc] = mk(0, 1, 0.05, 0), [st, lt] = mk(0.2, 2, 0.05, 1);
  const COLS = ["#1f5fa8", "#d9622b", "#2a9d6f", "#7b4fa3", "#b08d3c", "#c2185b", "#00838f", "#5d4037"];
  function draw() {
    const n = +sn.value, c = +sc.value, tau = +st.value;
    ln.textContent = `Operational units: ${n}`; lc.textContent = `System 2 coordination: ${c.toFixed(2)}`; lt.textContent = `Reporting delay τ: ${tau.toFixed(2)}`;
    const R = coord(n, c, tau), d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth || 640, 720), H = 260;
    cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d;
    const ctx = cv.getContext("2d"), split = 0.6, X = (t) => 34 * d + (cv.width - 40 * d) * t / 120;
    const Y1 = (v) => 8 * d + (cv.height * split - 16 * d) * (1 - (v + 10) / 20), Y2 = (v) => cv.height * split + 6 * d + (cv.height * (1 - split) - 26 * d) * (1 - (v + 3) / 6);
    ctx.font = `${9 * d}px sans-serif`; ctx.fillStyle = "#888"; ctx.strokeStyle = "#eee";
    [-10, -5, 0, 5, 10].forEach(v => { ctx.beginPath(); ctx.moveTo(34 * d, Y1(v)); ctx.lineTo(cv.width, Y1(v)); ctx.stroke(); ctx.fillText(String(v), 6 * d, Y1(v) + 3 * d); });
    [-3, 0, 3].forEach(v => { ctx.beginPath(); ctx.moveTo(34 * d, Y2(v)); ctx.lineTo(cv.width, Y2(v)); ctx.stroke(); ctx.fillText(String(v), 6 * d, Y2(v) + 3 * d); });
    ctx.fillStyle = "#555"; ctx.fillText("shared stock (deviation from target)", 40 * d, 18 * d); ctx.fillText("each unit's correction", 40 * d, cv.height * split + 16 * d);
    [0, 40, 80, 120].forEach(t => ctx.fillText(String(t), X(t) - 6 * d, cv.height - 4 * d));
    ctx.save(); ctx.beginPath(); ctx.rect(34 * d, 0, cv.width, cv.height * split); ctx.clip();
    ctx.strokeStyle = "#222"; ctx.lineWidth = 1.5 * d; ctx.beginPath(); for (let i = 0; i < R.x.length; i += 10) { const xx = X(i * 0.01), yy = Y1(R.x[i]); i ? ctx.lineTo(xx, yy) : ctx.moveTo(xx, yy); } ctx.stroke(); ctx.restore();
    ctx.save(); ctx.beginPath(); ctx.rect(34 * d, cv.height * split, cv.width, cv.height); ctx.clip();
    for (let j = 0; j < n; j++) { ctx.strokeStyle = COLS[j]; ctx.lineWidth = 1 * d; ctx.globalAlpha = 0.8; ctx.beginPath(); R.U.forEach((us, i) => { const xx = X(i * 0.2), yy = Y2(us[j]); i ? ctx.lineTo(xx, yy) : ctx.moveTo(xx, yy); }); ctx.stroke(); }
    ctx.restore(); ctx.globalAlpha = 1;
    const tail = Array.from(R.x.slice(2000)), m = tail.reduce((a, b) => a + b, 0) / tail.length, sd = Math.sqrt(tail.reduce((a, b) => a + (b - m) ** 2, 0) / tail.length);
    const Kt = R.K * tau;
    out.innerHTML = `<span>Total loop gain × delay: <b>${Kt.toFixed(2)}</b> ${Kt < Math.PI / 2 ? '<span style="color:#2a9d6f">&lt; π/2: stable</span>' : '<span style="color:#d9622b">&gt; π/2: the units oscillate together</span>'}</span>
      <span>Spread of the stock (std after t = 20): <b>${sd.toFixed(2)}</b></span>`;
  }
  [sn, sc, st].forEach(s => s.oninput = draw); draw(); window.addEventListener("resize", draw);
}
