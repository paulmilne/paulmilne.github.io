// Development explorer: pick up to four countries and an indicator; reform episodes are marked on each line.
// Data: Maddison Project GDP per head, life expectancy, child mortality (via Our World in Data) and the World Bank's
// $3-a-day extreme poverty rate.
import { DEV } from "./dev_data.js";
const IND = { gdp: ["GDP per head (2011 international $, log scale)", true], life: ["life expectancy at birth (years)", false],
  child: ["children dying before age 5 (%)", false], poverty: ["share living on under $3 a day (%)", false] };
const COLS = ["#1f5fa8", "#d9622b", "#2a9d6f", "#7b4fa8"];
export function mountExplorer(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "dv-wrap"), top = el("div", "dv-top"), cv = el("canvas", "dv-canvas"), note = el("div", "dv-note"); wrap.append(top, cv, note); host.append(wrap);
  const sels = [0, 1, 2, 3].map((i) => { const s = el("select", "dv-sel"); s.append(el("option", null, "—")); DEV.countries.forEach((c) => { const o = el("option", null, c); o.value = c; s.append(o); }); top.append(s); return s; });
  ["South Korea", "North Korea", "China", "India"].forEach((c, i) => (sels[i].value = c));
  const ind = el("select", "dv-sel"); Object.entries(IND).forEach(([k, [t]]) => { const o = el("option", null, t); o.value = k; ind.append(o); }); top.append(ind);
  const from = el("select", "dv-sel"); [1900, 1950, 1970, 1990].forEach((y) => { const o = el("option", null, "from " + y); o.value = y; from.append(o); }); from.value = 1950; top.append(from);
  function draw() {
    const k = ind.value, [label, log] = IND[k], y0 = +from.value, chosen = sels.map((s) => s.value).filter((v) => DEV.data[v]);
    const series = chosen.map((c) => DEV.data[c][k].filter(([y]) => y >= y0));
    const all = series.flat(); if (!all.length) { note.textContent = "No data for this choice."; return; }
    const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth || 720, 760), H = 330; cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d;
    const c = cv.getContext("2d"); c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H);
    const L = 56, R = 12, T = 14, Bm = 30, xs = all.map((p) => p[0]), vs = all.map((p) => p[1]).filter((v) => !log || v > 0);
    const x0 = Math.max(y0, Math.min(...xs)), x1 = Math.max(...xs), f = log ? Math.log10 : (v) => v;
    let lo = f(Math.min(...vs)), hi = f(Math.max(...vs)); if (!log) { lo = Math.min(0, lo); } const pad = (hi - lo) * 0.05; lo -= log ? pad : 0; hi += pad;
    const X = (y) => L + (W - L - R) * (y - x0) / (x1 - x0 || 1), Y = (v) => T + (H - T - Bm) * (1 - (f(v) - lo) / (hi - lo || 1));
    c.font = "10px sans-serif"; c.fillStyle = "#888"; c.strokeStyle = "#eee";
    const ticks = log ? [100, 300, 1000, 3000, 10000, 30000, 100000].filter((t) => f(t) >= lo && f(t) <= hi) : Array.from({ length: 6 }, (_, i) => lo + (hi - lo) * i / 5);
    ticks.forEach((t) => { const v = log ? t : t, yy = log ? Y(t) : T + (H - T - Bm) * (1 - (t - lo) / (hi - lo)); c.beginPath(); c.moveTo(L, yy); c.lineTo(W - R, yy); c.stroke(); c.fillText(log ? t.toLocaleString() : t.toFixed(t > 20 ? 0 : 1), 4, yy + 3); });
    for (let y = Math.ceil(x0 / 10) * 10; y <= x1; y += (x1 - x0 > 80 ? 20 : 10)) c.fillText(String(y), X(y) - 12, H - 12);
    series.forEach((s, i) => { c.strokeStyle = COLS[i]; c.lineWidth = 2; c.beginPath(); s.forEach(([y, v], j) => (j ? c.lineTo(X(y), Y(v)) : c.moveTo(X(y), Y(v)))); c.stroke();
      const last = s[s.length - 1]; if (last) { c.fillStyle = COLS[i]; c.fillText(chosen[i], Math.min(X(last[0]) - 60, W - 90), Y(last[1]) - 6); }
      (DEV.events[chosen[i]] || []).forEach(([ey, et]) => { const p = s.find(([y]) => y >= ey); if (!p) return; c.fillStyle = COLS[i]; c.beginPath(); c.arc(X(p[0]), Y(p[1]), 4, 0, 7); c.fill(); }); });
    const ev = chosen.flatMap((cn, i) => (DEV.events[cn] || []).filter(([y]) => y >= x0).map(([y, t]) => `<span style="color:${COLS[i]}">●</span> ${cn} ${y}: ${t}`));
    note.innerHTML = `${label}. ` + (ev.length ? "Marked episodes: " + ev.join("; ") + "." : "") + " Dots mark episodes; they are not evidence of cause on their own.";
  }
  [...sels, ind, from].forEach((s) => (s.onchange = draw)); draw();
}
