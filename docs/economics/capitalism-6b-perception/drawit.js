// "You draw it": the reader sketches what they think happened to median post-tax income after 2007,
// then the data are drawn over the guess. Data: World Inequality Database, median post-tax income per adult (2000 = 100).
import { WEST } from "./west_data.js";
const ORDER = ["GBR", "USA", "DEU", "FRA", "ITA", "ESP", "NLD", "SWE", "CAN", "AUS", "JPN", "KOR"];
const Y0 = 1980, YS = 2007, Y1 = 2024;
export function mountDrawIt(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const css = el("style", null, `.dw{font:13px system-ui,sans-serif;max-width:760px}.dw-row{display:flex;flex-wrap:wrap;gap:5px;margin:4px 0 8px}
  .dw-b{color:#222;border:1px solid #bbb;border-radius:14px;padding:3px 10px;cursor:pointer;background:#fff;font-size:12px}.dw-b.on{background:#333;color:#fff;border-color:#333}
  .dw canvas{width:100%;height:320px;touch-action:none;cursor:crosshair}.dw-go{border:0;border-radius:4px;padding:6px 14px;background:#1f5fa8;color:#fff;cursor:pointer;font-size:13px}
  .dw-go:disabled{background:#aaa;cursor:default}.dw-out{margin-top:8px;min-height:2.6em;font-size:13px}`);
  const wrap = el("div", "dw"), row = el("div", "dw-row"), cv = el("canvas"), bar = el("div", "dw-row"), go = el("button", "dw-go", "Show me what happened"), reset = el("button", "dw-b", "Start again"), out = el("div", "dw-out");
  bar.append(go, reset); wrap.append(css, row, cv, bar, out); host.append(wrap);
  let iso = "GBR", guess = {}, shown = false, anim = 0, drawing = false, last = null;
  ORDER.forEach((c) => { const b = el("button", "dw-b" + (c === iso ? " on" : ""), WEST[c].name); b.onclick = () => { iso = c; [...row.children].forEach((x) => x.classList.remove("on")); b.classList.add("on"); clear(); }; row.append(b); });
  const data = () => Object.fromEntries(WEST[iso].median.map(([y, v]) => [y, v]));
  const lo = () => Math.min(50, ...WEST[iso].median.map((p) => p[1])) - 5, hi = () => Math.max(160, ...WEST[iso].median.map((p) => p[1])) + 5;
  let G = null;
  function geom() { const d = window.devicePixelRatio || 1, W = cv.clientWidth || 700, H = cv.clientHeight || 320; cv.width = W * d; cv.height = H * d; const c = cv.getContext("2d"); c.setTransform(d, 0, 0, d, 0, 0);
    const L = 44, R = 14, T = 16, B = 24, a = lo(), b = hi(); G = { c, W, H, L, R, T, B, X: (y) => L + (W - L - R) * (y - Y0) / (Y1 - Y0), Y: (v) => T + (H - T - B) * (1 - (v - a) / (b - a)), iY: (py) => a + (b - a) * (1 - (py - T) / (H - T - B)), iX: (px) => Y0 + (Y1 - Y0) * (px - L) / (W - L - R) }; }
  function draw() {
    geom(); const { c, W, H, L, R, T, B, X, Y } = G, D = data();
    c.clearRect(0, 0, W, H); c.font = "10px system-ui,sans-serif"; c.strokeStyle = "#eee"; c.fillStyle = "#888";
    for (let v = Math.ceil(lo() / 20) * 20; v <= hi(); v += 20) { c.beginPath(); c.moveTo(L, Y(v)); c.lineTo(W - R, Y(v)); c.stroke(); c.fillText(String(v), 8, Y(v) + 3); }
    for (let y = 1980; y <= 2020; y += 10) c.fillText(String(y), X(y) - 12, H - 6);
    c.fillStyle = "rgba(31,95,168,0.06)"; c.fillRect(X(YS), T, X(Y1) - X(YS), H - T - B);
    c.fillStyle = "#1f5fa8"; c.font = "11px system-ui,sans-serif"; if (!Object.keys(guess).length && !shown) c.fillText("draw your guess here →", X(YS) + 10, T + 14);
    c.strokeStyle = "#999"; c.beginPath(); c.moveTo(L, Y(100)); c.lineTo(W - R, Y(100)); c.stroke();
    c.strokeStyle = "#111"; c.lineWidth = 2.2; c.beginPath(); for (let y = Y0; y <= YS; y++) if (D[y] != null) (y === Y0 ? c.moveTo(X(y), Y(D[y])) : c.lineTo(X(y), Y(D[y]))); c.stroke();
    const gy = Object.keys(guess).map(Number).sort((a, b) => a - b);
    if (gy.length) { c.strokeStyle = "#d9622b"; c.lineWidth = 2.2; c.setLineDash([6, 4]); c.beginPath(); c.moveTo(X(YS), Y(D[YS])); gy.forEach((y) => c.lineTo(X(y), Y(guess[y]))); c.stroke(); c.setLineDash([]); }
    if (shown) { const upto = YS + Math.round((Y1 - YS) * anim); c.strokeStyle = "#111"; c.lineWidth = 2.6; c.beginPath(); c.moveTo(X(YS), Y(D[YS])); for (let y = YS + 1; y <= upto; y++) if (D[y] != null) c.lineTo(X(y), Y(D[y])); c.stroke(); }
    c.fillStyle = "#333"; c.font = "11px system-ui,sans-serif"; c.fillText(`${WEST[iso].name}: median post-tax income per adult, 2000 = 100`, L, 11);
    go.disabled = shown || !(guess[Y1] != null);
  }
  function setGuess(px, py) { const y = Math.round(G.iX(px)); if (y <= YS || y > Y1) return; const v = Math.max(lo(), Math.min(hi(), G.iY(py)));
    if (last && Math.abs(y - last[0]) > 1) { const [y0, v0] = last, s = Math.sign(y - y0); for (let k = y0 + s; k !== y; k += s) if (k > YS) guess[k] = v0 + (v - v0) * (k - y0) / (y - y0); }
    guess[y] = v; last = [y, v]; }
  const pos = (e) => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  cv.addEventListener("pointerdown", (e) => { if (shown) return; drawing = true; last = null; cv.setPointerCapture(e.pointerId); setGuess(...pos(e)); draw(); });
  cv.addEventListener("pointermove", (e) => { if (!drawing) return; setGuess(...pos(e)); draw(); });
  cv.addEventListener("pointerup", () => { drawing = false; for (let y = YS + 1; y <= Y1; y++) if (guess[y] == null) { const ys = Object.keys(guess).map(Number); const nb = ys.reduce((a, b) => Math.abs(b - y) < Math.abs(a - y) ? b : a, ys[0]); if (nb != null) guess[y] = guess[nb]; } draw(); });
  go.onclick = () => { shown = true; const t0 = performance.now(); const step = (t) => { anim = Math.min(1, (t - t0) / 900); draw(); if (anim < 1) requestAnimationFrame(step); else report(); }; requestAnimationFrame(step); };
  reset.onclick = () => clear();
  function clear() { guess = {}; shown = false; anim = 0; out.innerHTML = "Drag across the shaded area to sketch your guess from 2008 to 2024, then press the button."; draw(); }
  function report() { const D = data(), a = D[Y1], g = guess[Y1], ch = (v) => (100 * (v / D[YS] - 1));
    const gr = 100 * (Math.pow(a / D[YS], 1 / (Y1 - YS)) - 1), pre = 100 * (Math.pow(D[YS] / D[Y0], 1 / (YS - Y0)) - 1);
    out.innerHTML = `You drew a change of <b>${ch(g) >= 0 ? "+" : ""}${ch(g).toFixed(0)}%</b> from 2007 to 2024. The data show <b>${ch(a) >= 0 ? "+" : ""}${ch(a).toFixed(0)}%</b>: ${gr.toFixed(1)}% a year, against ${pre.toFixed(1)}% a year from 1980 to 2007. ` +
      (Math.abs(ch(g) - ch(a)) < 5 ? "Close." : ch(g) < ch(a) ? "Things went better than you guessed." : "Things went worse than you guessed."); }
  clear();
  if (typeof ResizeObserver !== "undefined") new ResizeObserver(() => draw()).observe(cv);
}
