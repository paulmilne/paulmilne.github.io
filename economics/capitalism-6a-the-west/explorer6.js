// Tile-map explorer for Part 6a. Click a tile to select a country (up to two); the four charts update together,
// and moving the pointer over any time chart moves a shared year marker across all of them.
// Data: World Inequality Database, OECD, Penn World Table (see west_data.js and src/capitalism/part6_jsdata.py).
import { WEST } from "./west_data.js";
const TILES = { CAN: [0, 0], GBR: [2, 0], SWE: [4, 0], USA: [0, 1], NLD: [3, 1], DEU: [4, 1], KOR: [6, 1], JPN: [7, 1], ESP: [2, 2], FRA: [3, 2], ITA: [4, 2], AUS: [7, 3] };
const SHORT = { USA: "US", GBR: "UK", DEU: "DE", FRA: "FR", ITA: "IT", ESP: "ES", NLD: "NL", SWE: "SE", CAN: "CA", AUS: "AU", JPN: "JP", KOR: "KR" };
const METRICS = {
  med07: ["median growth since 2007", "% a year", (v) => v.toFixed(1) + "%", true],
  top1chg: ["rise in top 1% income share since 1980", "points", (v) => (v > 0 ? "+" : "") + v.toFixed(1), false],
  wr: ["rise in wealth / income since 2000", "% of income", (v) => (v > 0 ? "+" : "") + v + "%", false],
  pti: ["house prices / income since 2000", "%", (v) => (v > 0 ? "+" : "") + v + "%", false],
  worse: ["expect children to be worse off", "%", (v) => v + "%", false],
};
const COL = ["#1f5fa8", "#d9622b"];
export function mountExplorer(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const css = el("style", null, `.wx{font:13px system-ui,sans-serif;max-width:780px}.wx-chips{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0 8px}
  .wx-chip{color:#222;border:1px solid #bbb;border-radius:14px;padding:3px 10px;cursor:pointer;background:#fff;font-size:12px}.wx-chip.on{background:#333;color:#fff;border-color:#333}
  .wx-map{position:relative;height:210px;margin-bottom:6px}.wx-tile{position:absolute;width:84px;height:46px;border-radius:6px;cursor:pointer;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:11px;color:#111;border:3px solid transparent;user-select:none}
  .wx-tile b{font-size:13px}.wx-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px}.wx-grid canvas{width:100%;height:190px}.wx-note{font-size:12px;color:#555;margin-top:6px}
  .wx-key{display:flex;gap:14px;font-size:12px;margin:2px 0 6px}.wx-key span{display:inline-flex;align-items:center;gap:5px}.wx-key i{width:14px;height:3px;display:inline-block}`);
  const wrap = el("div", "wx"), chips = el("div", "wx-chips"), map = el("div", "wx-map"), key = el("div", "wx-key"), grid = el("div", "wx-grid"), note = el("div", "wx-note");
  const modeRow = el("div", "wx-chips");
  wrap.append(css, el("div", null, "<b>Colour the map by:</b>"), chips, map, key, modeRow, grid, note); host.append(wrap);
  let metric = "med07", sel = ["GBR", "USA"], hoverYear = null, medMode = "index";
  // the median chart can show growth (an index) or the level in comparable money
  modeRow.append(el("span", null, "Median income chart:&nbsp;"));
  [["index", "growth (2000 = 100)"], ["usd", "US$ per adult (PPP, 2025 prices)"]].forEach(([k, t]) => { const b = el("button", "wx-chip" + (k === medMode ? " on" : ""), t);
    b.onclick = () => { medMode = k; [...modeRow.querySelectorAll("button")].forEach((x) => x.classList.remove("on")); b.classList.add("on"); drawCharts(); }; modeRow.append(b); });
  Object.entries(METRICS).forEach(([k, [t]]) => { const c = el("button", "wx-chip" + (k === metric ? " on" : ""), t); c.onclick = () => { metric = k; [...chips.children].forEach((x) => x.classList.remove("on")); c.classList.add("on"); drawMap(); }; chips.append(c); });
  const tiles = {};
  Object.entries(TILES).forEach(([iso, [cx, cy]]) => { const t = el("div", "wx-tile"); t.style.left = cx * 94 + "px"; t.style.top = cy * 52 + "px"; t.onclick = () => { sel = sel.includes(iso) ? sel.filter((s) => s !== iso) : [...sel, iso].slice(-2); drawMap(); drawCharts(); }; tiles[iso] = t; map.append(t); });
  const cvs = ["median", "gic", "wealth", "pay"].map(() => { const c = el("canvas"); grid.append(c); return c; });
  function colour(v, lo, hi, good) { let f = (v - lo) / (hi - lo || 1); if (good) f = 1 - f; f = Math.max(0, Math.min(1, f)); const a = [42, 157, 111], b = [244, 241, 222], r = [176, 58, 46];
    const m = f < 0.5 ? a.map((x, i) => x + (b[i] - x) * f * 2) : b.map((x, i) => x + (r[i] - x) * (f - 0.5) * 2); return `rgb(${m.map(Math.round).join(",")})`; }
  function drawMap() {
    const vals = Object.keys(TILES).map((i) => WEST[i].m[metric]), lo = Math.min(...vals), hi = Math.max(...vals), [t, u, fmt, good] = METRICS[metric];
    Object.entries(tiles).forEach(([iso, d]) => { const v = WEST[iso].m[metric]; d.style.background = colour(v, lo, hi, good); const k = sel.indexOf(iso); d.style.borderColor = k >= 0 ? COL[k] : "transparent"; d.innerHTML = `<b>${SHORT[iso]}</b>${fmt(v)}`; d.title = `${WEST[iso].name}: ${t} ${fmt(v)}`; });
    key.innerHTML = sel.map((s, k) => `<span><i style="background:${COL[k]}"></i>${WEST[s].name}</span>`).join("") + (sel.length ? "" : "<span>Click a tile to choose a country (up to two).</span>");
    note.textContent = `Tiles: ${t}; ${good ? 'green = faster growth, red = slower' : 'green = smaller rise, red = larger'}. Selected tiles have a coloured border. Move the pointer over a time chart to compare years.`;
  }
  function setup(cv) { const d = window.devicePixelRatio || 1, W = cv.clientWidth || 380, H = cv.clientHeight || 190; cv.width = W * d; cv.height = H * d; const c = cv.getContext("2d"); c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H); return [c, W, H]; }
  function chart(cv, title, series, o) {
    const [c, W, H] = setup(cv), L = 40, R = 8, T = 20, B = 22, all = series.flatMap((s) => [...s.pts.filter((p) => p[1] != null), ...(s.dot && s.dot[1] != null ? [[s.pts.length ? s.pts[0][0] : 0, s.dot[1]]] : [])]);
    c.font = "bold 11px system-ui,sans-serif"; c.fillStyle = "#222"; c.fillText(title, L, 12);
    if (!all.length) { c.font = "11px sans-serif"; c.fillText("choose a country", L, H / 2); return null; }
    const x0 = o.x0 ?? Math.min(...all.map((p) => p[0])), x1 = o.x1 ?? Math.max(...all.map((p) => p[0]));
    let lo = Math.min(...all.map((p) => p[1]), o.ylo ?? Infinity), hi = Math.max(...all.map((p) => p[1]), o.yhi ?? -Infinity); const pad = (hi - lo) * 0.06; lo -= pad; hi += pad;
    const X = (x) => L + (W - L - R) * (x - x0) / (x1 - x0), Y = (v) => T + (H - T - B) * (1 - (v - lo) / (hi - lo));
    c.font = "10px system-ui,sans-serif"; c.strokeStyle = "#eee"; c.fillStyle = "#888"; c.lineWidth = 1;
    for (let i = 0; i <= 4; i++) { const v = lo + (hi - lo) * i / 4, y = Y(v); c.beginPath(); c.moveTo(L, y); c.lineTo(W - R, y); c.stroke(); c.fillText(o.yfmt ? o.yfmt(v) : Math.abs(v) >= 10 ? v.toFixed(0) : v.toFixed(1), 2, y + 3); }
    (o.xt || []).forEach((x) => c.fillText(String(x), Math.min(X(x) - 10, W - R - 26), H - 6));
    if (o.ref != null) { c.strokeStyle = "#999"; c.beginPath(); c.moveTo(L, Y(o.ref)); c.lineTo(W - R, Y(o.ref)); c.stroke(); }
    series.forEach((s) => { c.strokeStyle = s.col; c.lineWidth = s.w || 2; c.setLineDash(s.dash || []); c.beginPath(); let on = false; s.pts.forEach(([x, v]) => { if (v == null) { on = false; return; } on ? c.lineTo(X(x), Y(v)) : c.moveTo(X(x), Y(v)); on = true; }); c.stroke(); c.setLineDash([]);
      if (s.dot) { c.fillStyle = s.col; c.beginPath(); c.arc(X(s.dot[0]), Y(s.dot[1]), 3.5, 0, 7); c.fill(); } });
    if (o.legend) { c.font = "10px system-ui,sans-serif"; o.legend.forEach(([t, dash], i) => { const x = W - R - 120, y = (o.legBottom ? H - B - 26 : T + 8) + i * 13; c.strokeStyle = "#555"; c.setLineDash(dash); c.beginPath(); c.moveTo(x, y); c.lineTo(x + 18, y); c.stroke(); c.setLineDash([]); c.fillStyle = "#555"; c.fillText(t, x + 22, y + 3); }); }
    if (o.time && hoverYear != null && hoverYear >= x0 && hoverYear <= x1) {
      c.strokeStyle = "#333"; c.lineWidth = 1; c.beginPath(); c.moveTo(X(hoverYear), T); c.lineTo(X(hoverYear), H - B); c.stroke();
      c.font = "10px system-ui,sans-serif"; let k = 0; c.fillStyle = "#333"; c.fillText(String(hoverYear), X(hoverYear) + 3, T + 8);
      series.forEach((s) => { const p = s.pts.find((q) => q[0] === hoverYear); if (p && p[1] != null && s.lab) { c.fillStyle = s.col; const t = `${s.lab}: ${o.hfmt ? o.hfmt(p[1]) : p[1].toFixed(0)}`, tw = c.measureText(t).width; c.fillText(t, X(hoverYear) > W / 2 ? X(hoverYear) - tw - 4 : X(hoverYear) + 4, T + 20 + 12 * k++); } });
    }
    return { X, x0, x1, L, R, W };
  }
  const geo = {};
  function drawCharts() {
    const since = (base, yr) => (v) => `${v >= base ? "+" : "−"}${Math.abs(100 * (v / base - 1)).toFixed(0)}% since ${yr}`;
    const usd = (v) => "$" + Math.round(v).toLocaleString("en-GB"), usdk = (v) => "$" + Math.round(v / 1000) + "k";
    geo.median = medMode === "index"
      ? chart(cvs[0], "Median post-tax income, real (2000 = 100)", sel.map((s, k) => ({ pts: WEST[s].median, col: COL[k], lab: SHORT[s] })), { x0: 1980, x1: 2024, xt: [1980, 1990, 2000, 2010, 2020], ref: 100, time: true, hfmt: since(100, 2000) })
      : chart(cvs[0], "Median income per adult (US$ PPP, 2025 prices)", sel.map((s, k) => ({ pts: WEST[s].medusd, col: COL[k], lab: SHORT[s] })), { x0: 1980, x1: 2024, xt: [1980, 1990, 2000, 2010, 2020], time: true, yfmt: usdk, hfmt: usd });
    const g = []; sel.forEach((s, k) => { const p = (a) => a.map((v, i) => [i, v]).slice(1, 99);
      g.push({ pts: p(WEST[s].gic80), col: COL[k], dot: [99.5, WEST[s].top1_80] }, { pts: p(WEST[s].gic07), col: COL[k], dash: [5, 4], w: 1.6, dot: [99.5, WEST[s].top1_07] }); });
    chart(cvs[1], "Growth at each percentile (% a year; dot = top 1%)", g, { x0: 0, x1: 100, xt: [0, 25, 50, 75, 100], ref: 0, legend: [["1980–2024", []], ["2007–2024", [5, 4]]] });
    geo.wealth = chart(cvs[2], "Private wealth (% of national income)", sel.map((s, k) => ({ pts: WEST[s].wealth, col: COL[k], lab: SHORT[s] })), { x0: 1970, x1: 2024, xt: [1970, 1980, 1990, 2000, 2010, 2020], time: true, yfmt: (v) => v.toFixed(0) + "%", hfmt: (v) => v.toFixed(0) + "% of income" });
    const pw = []; sel.forEach((s, k) => pw.push({ pts: WEST[s].prod, col: COL[k], lab: SHORT[s] + " output/hr" }, { pts: WEST[s].wage, col: COL[k], dash: [5, 4], w: 1.6, lab: SHORT[s] + " wage" }));
    geo.pay = chart(cvs[3], "Output per hour vs average real wage (1995 = 100)", pw, { x0: 1995, x1: 2025, xt: [1995, 2005, 2015, 2025], ref: 100, time: true, hfmt: since(100, 1995), legBottom: true, legend: [["output per hour", []], ["average wage", [5, 4]]] });
  }
  [[0, "median"], [2, "wealth"], [3, "pay"]].forEach(([i, k]) => {
    cvs[i].addEventListener("pointermove", (e) => { const G = geo[k]; if (!G) return; const r = cvs[i].getBoundingClientRect(), x = e.clientX - r.left; const yr = Math.round(G.x0 + (G.x1 - G.x0) * (x - G.L) / (G.W - G.L - G.R)); hoverYear = Math.max(G.x0, Math.min(G.x1, yr)); drawCharts(); });
    cvs[i].addEventListener("pointerleave", () => { hoverYear = null; drawCharts(); });
  });
  drawMap(); requestAnimationFrame(drawCharts);
  if (typeof ResizeObserver !== "undefined") new ResizeObserver(() => drawCharts()).observe(grid);
}
