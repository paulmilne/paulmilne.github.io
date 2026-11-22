// Scrubbable-number version of the wealth-to-income model in r/wealth_sd.R.
// d(beta)/dt = s + (q - g) * beta, so beta(t) = beta* + (beta0 - beta*) * exp(-(g - q) t) with beta* = s / (g - q).
// Drag a highlighted number left or right to change it.
import { WEST } from "./west_data.js";
export function beta(t, b0, g, s, q) { const k = g - q; if (Math.abs(k) < 1e-9) return b0 + s * t; const bs = s / k; return bs + (b0 - bs) * Math.exp(-k * t); }
export function mountWealth(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const css = el("style", null, `.wc{font:14px/1.7 system-ui,sans-serif;max-width:760px}.wc-n{color:#1f5fa8;border-bottom:1px dashed #1f5fa8;cursor:ew-resize;font-weight:600;user-select:none;touch-action:none;padding:0 2px}
  .wc-n:hover{background:#eef3fb}.wc-r{font-weight:700}.wc-row{display:flex;flex-wrap:wrap;gap:5px;margin:8px 0}.wc-b{color:#222;border:1px solid #bbb;border-radius:14px;padding:2px 9px;cursor:pointer;background:#fff;font-size:12px}
  .wc-b.on{background:#333;color:#fff;border-color:#333}.wc canvas{width:100%;height:260px}.wc-hint{font-size:12px;color:#666}`);
  const wrap = el("div", "wc"), row = el("div", "wc-row"), p = el("p"), cv = el("canvas"), hint = el("div", "wc-hint", "Drag the blue numbers left or right. The buttons load each country's recent growth, its fitted capital-gains rate and its current wealth ratio.");
  wrap.append(css, row, p, cv, hint); host.append(wrap);
  const V = { g: [1.0, -1, 5, 0.1, "%"], s: [10, 0, 25, 0.5, "%"], q: [1.4, -2, 5, 0.1, "%"], b0: [600, 100, 1200, 10, "%"], g2: [2.9, -1, 5, 0.1, "%"] };
  const span = {};
  p.innerHTML = `If national income grows by <span data-k="g"></span> a year, people save <span data-k="s"></span> of it, and the assets they hold gain <span data-k="q"></span> a year more than inflation, then private wealth, now <span data-k="b0"></span> of national income, <span class="wc-r" id="res"></span> With growth of <span data-k="g2"></span> instead, as in the 1970s and 1980s, <span class="wc-r" id="res2"></span>`;
  p.querySelectorAll("[data-k]").forEach((s) => { const k = s.dataset.k; s.className = "wc-n"; span[k] = s;
    let x0 = null, v0 = null; s.addEventListener("pointerdown", (e) => { x0 = e.clientX; v0 = V[k][0]; s.setPointerCapture(e.pointerId); });
    s.addEventListener("pointermove", (e) => { if (x0 == null) return; const [, lo, hi, st] = V[k]; V[k][0] = Math.max(lo, Math.min(hi, Math.round((v0 + (e.clientX - x0) / 6 * st) / st) * st)); update(); });
    s.addEventListener("pointerup", () => (x0 = null)); });
  ["USA", "GBR", "DEU", "FRA", "ITA", "ESP", "NLD", "SWE", "CAN", "AUS", "JPN", "KOR"].forEach((c) => { const b = el("button", "wc-b", WEST[c].name); b.onclick = () => { const m = WEST[c].model;
    V.g[0] = Math.round(1000 * m.g0824) / 10; V.q[0] = Math.round(1000 * m.q) / 10; V.b0[0] = Math.round(10 * m.beta24) * 10; V.g2[0] = Math.round(1000 * m.g7090) / 10; V.s[0] = 10;
    [...row.children].forEach((x) => x.classList.remove("on")); b.classList.add("on"); update(); }; row.append(b); });
  function phrase(g, s, q, b0) { const k = g - q; const b50 = beta(50, b0, g, s, q);
    if (k <= 0) return `has no ceiling: assets gain at least as fast as incomes grow, so wealth keeps rising relative to income, to <b>${Math.round(100 * b50)}%</b> after 50 years.`;
    const bs = s / k; return `heads towards <b>${Math.round(100 * bs)}%</b> of national income (${Math.round(100 * b50)}% after 50 years).`; }
  function update() {
    Object.entries(span).forEach(([k, s]) => { const v = V[k][0]; s.textContent = (k === "b0" ? v.toFixed(0) : v.toFixed(1)) + V[k][4]; });
    const g = V.g[0] / 100, s = V.s[0] / 100, q = V.q[0] / 100, b0 = V.b0[0] / 100, g2 = V.g2[0] / 100;
    p.querySelector("#res").innerHTML = phrase(g, s, q, b0); p.querySelector("#res2").innerHTML = phrase(g2, s, q, b0).replace("has no ceiling", "it would have no ceiling").replace("heads towards", "it would head towards");
    const d = window.devicePixelRatio || 1, W = cv.clientWidth || 700, H = cv.clientHeight || 260; cv.width = W * d; cv.height = H * d; const c = cv.getContext("2d"); c.setTransform(d, 0, 0, d, 0, 0);
    const L = 46, R = 12, T = 14, B = 24, N = 80, pts = (gg) => Array.from({ length: N + 1 }, (_, t) => [t, 100 * beta(t, b0, gg, s, q)]);
    const A = pts(g), Bp = pts(g2), all = [...A, ...Bp].map((x) => x[1]); const top = Math.min(3000, Math.max(...all, 100 * b0) * 1.08), step = [100, 200, 250, 500, 1000].find((k) => top / k <= 6) || 1000, hi = Math.ceil(top / step) * step, lo = 0;
    const X = (t) => L + (W - L - R) * t / N, Y = (v) => T + (H - T - B) * (1 - (Math.min(v, hi) - lo) / (hi - lo));
    c.clearRect(0, 0, W, H); c.font = "10px system-ui,sans-serif"; c.fillStyle = "#888"; c.strokeStyle = "#eee";
    for (let v = 0; v <= hi; v += step) { c.beginPath(); c.moveTo(L, Y(v)); c.lineTo(W - R, Y(v)); c.stroke(); c.fillText(v.toFixed(0) + "%", 4, Y(v) + 3); }
    for (let t = 0; t <= N; t += 20) c.fillText(`+${t} yrs`, Math.min(X(t) - 14, W - R - 40), H - 6);
    [[A, "#1f5fa8", [], "growth " + V.g[0].toFixed(1) + "%"], [Bp, "#2a9d6f", [6, 4], "growth " + V.g2[0].toFixed(1) + "%"]].forEach(([ps, col, dash, lab], i) => {
      c.strokeStyle = col; c.lineWidth = 2.2; c.setLineDash(dash); c.beginPath(); ps.forEach(([t, v], j) => (j ? c.lineTo(X(t), Y(v)) : c.moveTo(X(t), Y(v)))); c.stroke(); c.setLineDash([]);
      c.fillStyle = col; c.font = "11px system-ui,sans-serif"; c.fillText(lab, W - R - 110, T + 12 + 14 * i); });
  }
  update();
  if (typeof ResizeObserver !== "undefined") new ResizeObserver(() => update()).observe(cv);
}
