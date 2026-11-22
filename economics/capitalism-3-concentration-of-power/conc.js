// The Part 3 concentration model, re-implemented with a fourth-order Runge–Kutta integrator and checked against the
// deSolve solution in R (src/capitalism/r/concentration_sd.R). S = share of the leading firms, M = their moat.
export const BASE = { g: 0.5, eps: 0.15, A: 0.10, Sc: 0.2, m0: 0.02, m1: 0.3, kappa: 4, delta: 0.3 };
export function deriv([S, M], p) {
  const adv = (M * M) / (M * M + 1), capture = p.g * adv * S * (1 - S), erosion = (p.eps + p.A) * (S - p.Sc) * (1 - adv);
  const profit = S * (p.m0 + p.m1 * S); return [capture - erosion, p.kappa * profit * (1 - p.A) - p.delta * M];
}
export function simulate(p, S0, M0, T = 60, h = 0.05) {
  let y = [S0, M0]; const out = [[0, S0, M0]];
  const add = (a, b, k) => a.map((v, i) => v + k * b[i]);
  for (let k = 1; k <= Math.round(T / h); k++) {
    const k1 = deriv(y, p), k2 = deriv(add(y, k1, h / 2), p), k3 = deriv(add(y, k2, h / 2), p), k4 = deriv(add(y, k3, h), p);
    y = y.map((v, i) => v + (h / 6) * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]));
    if (k % 10 === 0) out.push([k * h, y[0], y[1]]);
  }
  return out;
}
export function mountConc(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "cc-wrap"), ctl = el("div", "cc-ctl"), cv = el("canvas", "cc-canvas"), out = el("div", "cc-out"); wrap.append(ctl, cv, out); host.append(wrap);
  const mk = (min, max, step, val) => { const l = el("label", "cc-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); l.append(s, i); ctl.append(l); return [i, s]; };
  const [sA, lA] = mk(0, 0.4, 0.01, 0.10), [sD, lD] = mk(0.1, 0.6, 0.01, 0.30), [sE, lE] = mk(0.02, 0.4, 0.01, 0.15), [sS, lS] = mk(0.2, 0.9, 0.01, 0.35);
  function draw() {
    const p = { ...BASE, A: +sA.value, delta: +sD.value, eps: +sE.value }, S0 = +sS.value, M0 = 0.8 + 3 * Math.max(0, S0 - 0.35);
    lA.textContent = `Competition policy A: ${p.A.toFixed(2)}`; lD.textContent = `Technological change δ (moat decay): ${p.delta.toFixed(2)}`;
    lE.textContent = `Entry and rivalry ε: ${p.eps.toFixed(2)}`; lS.textContent = `Starting share of the leaders: ${S0.toFixed(2)}`;
    const r = simulate(p, S0, M0), rLong = simulate(p, S0, M0, 300, 0.1);
    const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth || 700, 720), H = 240; cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d;
    const c = cv.getContext("2d"); c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H);
    const L = 40, X = (t) => L + (W - L - 10) * t / 60, Y = (v) => 10 + (H - 40) * (1 - v);
    c.strokeStyle = "#eee"; c.fillStyle = "#888"; c.font = "10px sans-serif";
    [0, 0.2, 0.4, 0.6, 0.8, 1].forEach((v) => { c.beginPath(); c.moveTo(L, Y(v)); c.lineTo(W - 10, Y(v)); c.stroke(); c.fillText(v.toFixed(1), 8, Y(v) + 3); });
    [0, 10, 20, 30, 40, 50, 60].forEach((t) => c.fillText(String(t), X(t) - 6, H - 14)); c.fillText("years", W / 2, H - 2);
    c.setLineDash([4, 3]); c.strokeStyle = "#aaa"; c.beginPath(); c.moveTo(L, Y(p.Sc)); c.lineTo(W - 10, Y(p.Sc)); c.stroke(); c.setLineDash([]);
    c.strokeStyle = "#b03a2e"; c.lineWidth = 2.2; c.beginPath(); r.forEach(([t, S], i) => (i ? c.lineTo(X(t), Y(S)) : c.moveTo(X(t), Y(S)))); c.stroke();
    c.strokeStyle = "#1f5fa8"; c.lineWidth = 1.4; c.beginPath(); r.forEach(([t, , M], i) => { const a = M * M / (M * M + 1); i ? c.lineTo(X(t), Y(a)) : c.moveTo(X(t), Y(a)); }); c.stroke();
    c.fillStyle = "#b03a2e"; c.fillText("share of the leading firms", L + 6, 22); c.fillStyle = "#1f5fa8"; c.fillText("advantage from the moat (0–1)", L + 6, 36);
    const Sf = rLong[rLong.length - 1][1];
    out.innerHTML = `Long-run share of the leaders: <b>${Sf.toFixed(2)}</b> ${Sf > 0.5 ? "(<b>entrenched</b>: the reinforcing loop dominates)" : "(<b>contestable</b>: competition holds share near its competitive level of 0.20)"}. ` +
      `Try raising A until an entrenched market tips back, then lower it again: it does not re-entrench at the same point. That gap is the hysteresis in the figure above.`;
  }
  [sA, sD, sE, sS].forEach((i) => (i.oninput = draw)); draw();
}
