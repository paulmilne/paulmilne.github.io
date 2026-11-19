// A feedback loop: plant G(s) = 1/((s+1)(0.5s+1)), controller K + Ki/s, and a pure delay tau in the loop.
// Left: the Nyquist plot of the loop transfer function L(jw), with the critical point -1. Right: the response
// of the output to a unit step in the reference, simulated in the time domain.
const cx = (re, im) => ({ re, im }), mul = (a, b) => cx(a.re * b.re - a.im * b.im, a.re * b.im + a.im * b.re);
const div = (a, b) => { const d = b.re * b.re + b.im * b.im; return cx((a.re * b.re + a.im * b.im) / d, (a.im * b.re - a.re * b.im) / d); };
export function loopTF(w, K, Ki, tau) {
  const C = cx(K, -Ki / w), D = cx(Math.cos(w * tau), -Math.sin(w * tau)), G = div(cx(1, 0), mul(cx(1, w), cx(1, 0.5 * w)));
  return mul(mul(C, D), G);
}
export function simulate(K, Ki, tau, T = 30, dt = 0.002) {
  const n = Math.round(T / dt), d = Math.round(tau / dt), es = new Float64Array(n + d + 1); let x1 = 0, x2 = 0, z = 0; const ys = [];
  for (let i = 0; i < n; i++) { const e = 1 - x2; es[i + d] = e; z += e * dt; const u = K * es[i] + Ki * z;
    x1 += dt * (-x1 + u); x2 += dt * 2 * (x1 - x2); if (i % 25 === 0) ys.push([i * dt, x2]); if (!isFinite(x2) || Math.abs(x2) > 1e6) break; }
  return ys;
}
export function margins(K, Ki, tau) {
  let gm = Infinity, pm = null, prevPh = null, prevMag = null, wpc = null;
  for (let k = 0; k < 6000; k++) { const w = Math.pow(10, -3 + 5 * k / 6000), L = loopTF(w, K, Ki, tau);
    const mag = Math.hypot(L.re, L.im), ph = -Math.atan2(Ki / w, K) - w * tau - Math.atan(w) - Math.atan(0.5 * w);   // unwrapped phase
    if (prevPh !== null && prevPh > -Math.PI && ph <= -Math.PI && wpc === null) { wpc = w; gm = 1 / mag; }
    if (prevMag !== null && prevMag >= 1 && mag < 1 && pm === null) pm = 180 + ph * 180 / Math.PI;
    prevPh = ph; prevMag = mag; }
  return { gm, pm, wpc };
}
export function mountTF(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "tf-wrap"), ctl = el("div", "tf-ctl"), plots = el("div", "tf-plots"), out = el("div", "tf-out");
  const cvN = el("canvas", "tf-canvas"), cvS = el("canvas", "tf-canvas"); plots.append(cvN, cvS); wrap.append(ctl, plots, out); host.append(wrap);
  const mk = (lab, min, max, step, val) => { const l = el("label", "tf-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); l.append(s, i); ctl.append(l); return [i, s, lab]; };
  const sl = [mk("Proportional gain K", 0, 10, 0.05, 3), mk("Integral gain Kᵢ", 0, 3, 0.05, 0), mk("Delay τ", 0, 1.5, 0.01, 0.3)];
  function setup(cv) { const w = Math.min(Math.max(((host.clientWidth || 700) - 20) / 2, 260), 380), d = window.devicePixelRatio || 1;
    cv.style.width = w + "px"; cv.style.height = Math.round(w * 0.8) + "px"; cv.width = w * d; cv.height = Math.round(w * 0.8) * d; }
  function axes(ctx, W, H, d, X, Y, xt, yt, xl, yl) {
    ctx.strokeStyle = "#eee"; ctx.lineWidth = d; ctx.fillStyle = "#888"; ctx.font = `${9 * d}px sans-serif`; ctx.textAlign = "center";
    xt.forEach(v => { ctx.beginPath(); ctx.moveTo(X(v), 8 * d); ctx.lineTo(X(v), H - 22 * d); ctx.stroke(); ctx.fillText(String(v), X(v), H - 10 * d); });
    ctx.textAlign = "right"; yt.forEach(v => { ctx.beginPath(); ctx.moveTo(30 * d, Y(v)); ctx.lineTo(W - 6 * d, Y(v)); ctx.stroke(); ctx.fillText(String(v), 26 * d, Y(v) + 3 * d); });
    ctx.textAlign = "center"; ctx.fillStyle = "#555"; ctx.fillText(xl, (W + 30 * d) / 2, H - 1 * d); ctx.save(); ctx.translate(9 * d, H / 2); ctx.rotate(-Math.PI / 2); ctx.fillText(yl, 0, 0); ctx.restore();
  }
  function draw() {
    const [K, Ki, tau] = sl.map(s => +s[0].value); sl.forEach(([i, s, lab]) => s.textContent = `${lab} = ${(+i.value).toFixed(2)}`);
    const d = window.devicePixelRatio || 1;
    // Nyquist
    let ctx = cvN.getContext("2d"), W = cvN.width, H = cvN.height; ctx.clearRect(0, 0, W, H);
    const xr = [-3, 5], yr = [-4, 2], X = (v) => 30 * d + (W - 36 * d) * (v - xr[0]) / (xr[1] - xr[0]), Y = (v) => 8 * d + (H - 30 * d) * (yr[1] - v) / (yr[1] - yr[0]);
    axes(ctx, W, H, d, X, Y, [-2, 0, 2, 4], [-4, -2, 0, 2], "Re L(jω)", "Im L(jω)");
    ctx.save(); ctx.beginPath(); ctx.rect(30 * d, 8 * d, W - 36 * d, H - 30 * d); ctx.clip();
    for (const sgn of [1, -1]) { ctx.strokeStyle = "#1f5fa8"; ctx.lineWidth = (sgn > 0 ? 2 : 1) * d; ctx.setLineDash(sgn > 0 ? [] : [3 * d, 3 * d]); ctx.beginPath();
      for (let k = 0; k <= 3000; k++) { const w = Math.pow(10, -2 + 4 * k / 3000), L = loopTF(w, K, Ki, tau); const x = X(L.re), y = Y(sgn * L.im); k ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke(); }
    ctx.setLineDash([]); ctx.restore();
    ctx.fillStyle = "#d9622b"; ctx.beginPath(); ctx.arc(X(-1), Y(0), 4 * d, 0, 7); ctx.fill(); ctx.fillText("−1", X(-1), Y(0) - 8 * d);
    // step response
    ctx = cvS.getContext("2d"); W = cvS.width; H = cvS.height; ctx.clearRect(0, 0, W, H);
    const tr = [0, 30], vr = [-0.5, 2], Xs = (v) => 30 * d + (W - 36 * d) * (v - tr[0]) / (tr[1] - tr[0]), Ys = (v) => 8 * d + (H - 30 * d) * (vr[1] - v) / (vr[1] - vr[0]);
    axes(ctx, W, H, d, Xs, Ys, [0, 10, 20, 30], [0, 1, 2], "time", "output");
    ctx.strokeStyle = "#222"; ctx.setLineDash([4 * d, 3 * d]); ctx.beginPath(); ctx.moveTo(Xs(0), Ys(1)); ctx.lineTo(Xs(30), Ys(1)); ctx.stroke(); ctx.setLineDash([]);
    const ys = simulate(K, Ki, tau); ctx.save(); ctx.beginPath(); ctx.rect(30 * d, 8 * d, W - 36 * d, H - 30 * d); ctx.clip();
    ctx.strokeStyle = "#2a9d6f"; ctx.lineWidth = 2 * d; ctx.beginPath(); ys.forEach(([t, y], k) => k ? ctx.lineTo(Xs(t), Ys(y)) : ctx.moveTo(Xs(t), Ys(y))); ctx.stroke(); ctx.restore();
    const m = margins(K, Ki, tau), last = ys[ys.length - 1][1], unstable = m.gm < 1;
    const ss = Ki > 0 ? 0 : 1 / (1 + K);
    out.innerHTML = `<span><b>${unstable ? '<span style="color:#d9622b">Unstable</span>' : '<span style="color:#2a9d6f">Stable</span>'}</b></span>
      <span>Gain margin: ${isFinite(m.gm) ? m.gm.toFixed(2) + "×" : "∞"}</span>
      <span>Phase margin: ${m.pm === null ? "∞ (loop gain never reaches 1)" : m.pm.toFixed(0) + "°"}</span>
      <span>Steady-state error: ${unstable ? "—" : ss.toFixed(3)}${Ki > 0 && !unstable ? " (integrator)" : ""}</span>`;
  }
  sl.forEach(s => s[0].oninput = draw);
  const resize = () => { setup(cvN); setup(cvS); draw(); }; resize(); window.addEventListener("resize", resize);
}
