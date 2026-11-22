// Copper resource simulator: the Part 4 stock-and-flow model, re-implemented in JavaScript (RK4) and checked against
// the deSolve solution in R (src/capitalism/r/copper_sd.R). Demand = world GDP x copper intensity; in-use stock K;
// end-of-life scrap K/L, of which a fraction rho is recycled; mining = demand - recycled scrap.
import { CU } from "./copper_data.js";
const last = CU.gdp_years[CU.gdp_years.length - 1], gLast = CU.gdp[CU.gdp.length - 1];
function gdpAt(t, g) {
  if (t <= last) { let i = CU.gdp_years.findIndex((y) => y >= t); if (i <= 0) return CU.gdp[0]; const t0 = CU.gdp_years[i - 1], t1 = CU.gdp_years[i]; return CU.gdp[i - 1] + (CU.gdp[i] - CU.gdp[i - 1]) * (t - t0) / (t1 - t0); }
  return gLast * Math.exp(Math.log(1 + g) * (t - last));
}
export function simulate({ g = 0.025, a2 = null, boost = 0, rhoTarget = null, L = 30 } = {}) {
  const { I0, a, rho } = CU.fit, A2 = a2 == null ? a : a2, RT = rhoTarget == null ? rho : rhoTarget;
  const flows = (t, K) => {
    const brk = a2 == null ? 3000 : 2025;
    const I = I0 * Math.exp(-a * (Math.min(t, brk) - 1950) - A2 * Math.max(0, t - brk)) * (1 + boost * Math.max(0, Math.min(1, (t - 2025) / 15)));
    const r = t <= 2025 ? rho : rho + (RT - rho) * Math.min(1, (t - 2025) / 25);
    const D = gdpAt(t, g) * I, scrap = K / L, rec = r * scrap; return { D, rec, mined: Math.max(0, D - rec), dK: D - scrap };
  };
  const D0 = gdpAt(1900, g) * I0 * Math.exp(-a * (1900 - 1950)); let K = D0 * L * 0.6, C = 0; const out = [];
  const h = 0.05;
  for (let t = 1900; t <= 2100 + 1e-9; t += h) {
    const tt = Math.round(t * 100) / 100;
    if (Math.abs(tt - Math.round(tt)) < 1e-6) { const f = flows(tt, K); out.push({ t: Math.round(tt), ...f, K, C }); }
    const k1 = flows(tt, K), k2 = flows(tt + h / 2, K + h / 2 * k1.dK), k3 = flows(tt + h / 2, K + h / 2 * k2.dK), k4 = flows(tt + h, K + h * k3.dK);
    K += h / 6 * (k1.dK + 2 * k2.dK + 2 * k3.dK + k4.dK); C += h / 6 * (k1.mined + 2 * k2.mined + 2 * k3.mined + k4.mined);
  }
  return out;
}
export function mountCopper(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "cu-wrap"), ctl = el("div", "cu-ctl"), cv = el("canvas", "cu-canvas"), out = el("div", "cu-out"); wrap.append(ctl, cv, out); host.append(wrap);
  const mk = (min, max, step, val) => { const l = el("label", "cu-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); l.append(s, i); ctl.append(l); return [i, s]; };
  const [sg, lg] = mk(0, 4, 0.1, 2.5), [sa, la] = mk(-1, 3, 0.1, +(100 * CU.fit.a).toFixed(1)), [sr, lr] = mk(20, 95, 1, 45), [sl, ll] = mk(15, 60, 1, 30);
  function draw() {
    const p = { g: +sg.value / 100, a2: +sa.value / 100, rhoTarget: +sr.value / 100, L: +sl.value };
    lg.textContent = `World GDP growth after 2022: ${(+sg.value).toFixed(1)}% a year`; la.textContent = `Copper per $ of GDP falls by ${(+sa.value).toFixed(1)}% a year after 2025 (history: ${(100 * CU.fit.a).toFixed(1)}%)`;
    lr.textContent = `End-of-life recycling by 2050: ${sr.value}% (today about 45%)`; ll.textContent = `Average product lifetime: ${sl.value} years`;
    const r = simulate(p).filter((x) => x.t >= 1950), c15 = r.find((x) => x.t === 2015).C;
    const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth || 720, 760), H = 260; cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d;
    const c = cv.getContext("2d"); c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H);
    const Lm = 44, X = (t) => Lm + (W - Lm - 12) * (t - 1950) / 150, ymax = Math.max(40, ...r.map((x) => x.D)) * 1.05, Y = (v) => 12 + (H - 40) * (1 - v / ymax);
    c.font = "10px sans-serif"; c.fillStyle = "#888"; c.strokeStyle = "#eee";
    for (let v = 0; v <= ymax; v += ymax > 120 ? 50 : 10) { c.beginPath(); c.moveTo(Lm, Y(v)); c.lineTo(W - 12, Y(v)); c.stroke(); c.fillText(String(v), 6, Y(v) + 3); }
    for (let t = 1950; t <= 2100; t += 25) c.fillText(String(t), X(t) - 12, H - 12);
    const line = (f, col, w) => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); r.forEach((x, i) => (i ? c.lineTo(X(x.t), Y(f(x))) : c.moveTo(X(x.t), Y(f(x))))); c.stroke(); };
    line((x) => x.D, "#888", 1.2); line((x) => x.mined, "#1f5fa8", 2.2); line((x) => x.rec, "#2a9d6f", 1.6);
    c.fillStyle = "#000"; Object.entries(CU.obs).forEach(([t, v]) => { if (+t >= 1950) { c.beginPath(); c.arc(X(+t), Y(v), 1.8, 0, 7); c.fill(); } });
    c.fillStyle = "#1f5fa8"; c.fillText("mined", Lm + 8, 24); c.fillStyle = "#2a9d6f"; c.fillText("recycled", Lm + 50, 24); c.fillStyle = "#888"; c.fillText("total demand (Mt a year; dots = observed mining)", Lm + 106, 24);
    const yId = r.find((x) => x.C - c15 > 1500), yAll = r.find((x) => x.C - c15 > 5000), e = r[r.length - 1];
    out.innerHTML = `In 2100: demand <b>${e.D.toFixed(0)} Mt</b> a year, mining <b>${e.mined.toFixed(0)} Mt</b>, recycled supply ${(100 * e.rec / e.D).toFixed(0)}% of demand. ` +
      `Cumulative mining since 2015: <b>${((e.C - c15) / 1000).toFixed(1)} billion tonnes</b>. ` +
      `Identified unmined resources (1.5 bn t) ${yId ? "used up by <b>" + yId.t + "</b>" : "not used up by 2100"}; identified plus estimated undiscovered (5.0 bn t) ${yAll ? "used up by <b>" + yAll.t + "</b>" : "not used up by 2100"}.`;
  }
  [sg, sa, sr, sl].forEach((i) => (i.oninput = draw)); draw();
}
