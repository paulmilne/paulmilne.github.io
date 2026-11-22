// The travelling-salesman problem on 25 UK towns. Click towns to draw your own round trip,
// then let the computer try: nearest neighbour, then 2-opt (reverse any stretch of the route that makes it shorter).
import { C, el, shell, stage, bar, button, loop, out, hint } from "../toylib.js";
const T = [["London", 51.507, -0.128], ["Birmingham", 52.486, -1.89], ["Manchester", 53.481, -2.243], ["Liverpool", 53.408, -2.991], ["Leeds", 53.8, -1.549],
  ["Newcastle", 54.978, -1.617], ["Glasgow", 55.864, -4.252], ["Edinburgh", 55.953, -3.189], ["Aberdeen", 57.15, -2.094], ["Inverness", 57.478, -4.225],
  ["Belfast", 54.597, -5.93], ["Cardiff", 51.481, -3.179], ["Bristol", 51.454, -2.588], ["Plymouth", 50.376, -4.143], ["Southampton", 50.909, -1.404],
  ["Norwich", 52.63, 1.297], ["Cambridge", 52.205, 0.122], ["Nottingham", 52.954, -1.158], ["York", 53.96, -1.081], ["Carlisle", 54.893, -2.936],
  ["Oxford", 51.752, -1.258], ["Exeter", 50.718, -3.534], ["Brighton", 50.823, -0.137], ["Hull", 53.767, -0.327], ["Dundee", 56.462, -2.971]];
const n = T.length, rad = Math.PI / 180;
const D = T.map(([, a1, o1]) => T.map(([, a2, o2]) => { const dl = (a2 - a1) * rad, dn = (o2 - o1) * rad, h = Math.sin(dl / 2) ** 2 + Math.cos(a1 * rad) * Math.cos(a2 * rad) * Math.sin(dn / 2) ** 2; return 2 * 6371 * Math.asin(Math.sqrt(h)); }));
const len = (t) => t.reduce((s, c, i) => s + D[c][t[(i + 1) % t.length]], 0);
export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.95, () => ready && draw()), b = bar(w), o = out(w);
  hint(w, "Click the towns one after another to plan a round trip. When every town is visited, the route closes itself.");
  let mine = [], comp = null, best = null, msg = "", anim = null;
  const lo = (x) => x * Math.cos(54.5 * rad), X0 = lo(-6.3), X1 = lo(1.6), Y0 = 58.0, Y1 = 50.0;
  const P = (i) => { const pad = 40, sx = (st.W - 2 * pad) / (X1 - X0), sy = (st.H - 2 * pad) / (Y0 - Y1), s = Math.min(sx, sy), ox = (st.W - s * (X1 - X0)) / 2;
    return [ox + (lo(T[i][2]) - X0) * s, pad + (Y0 - T[i][1]) * s]; };
  button(b, "Let the computer try", () => solve(), "go");
  button(b, "Undo", () => { mine.pop(); draw(); });
  button(b, "Clear", () => { mine = []; comp = null; msg = ""; draw(); });
  function* twoOpt(t) { let improved = true; while (improved) { improved = false;
      for (let i = 0; i < n - 1; i++) for (let k = i + 2; k < n; k++) { const a = t[i], b2 = t[i + 1], c = t[k], d = t[(k + 1) % n]; if (d === a) continue;
        if (D[a][c] + D[b2][d] < D[a][b2] + D[c][d] - 1e-9) { const seg = t.slice(i + 1, k + 1).reverse(); t.splice(i + 1, seg.length, ...seg); improved = true; yield t.slice(); } } } }
  function solve() {
    const start = mine[0] ?? 0, vis = new Set([start]), t = [start]; while (t.length < n) { const last = t[t.length - 1]; let bj = -1, bd = 1e9; for (let j = 0; j < n; j++) if (!vis.has(j) && D[last][j] < bd) { bd = D[last][j]; bj = j; } t.push(bj); vis.add(bj); }
    comp = t.slice(); const nn = len(t); const g = twoOpt(t); let steps = 0;
    anim = () => { const r = g.next(); if (r.done) { anim = null; best = Math.min(best ?? 1e9, len(comp)); msg = `Nearest neighbour gave ${Math.round(nn).toLocaleString()} km; ${steps} 2-opt swaps cut it to <b>${Math.round(len(comp)).toLocaleString()} km</b>.`; return; } comp = r.value; steps++; msg = `Improving… ${Math.round(len(comp)).toLocaleString()} km`; };
  }
  st.cv.addEventListener("click", (e) => { const [x, y] = st.pos(e); let bi = -1, bd = 400; for (let i = 0; i < n; i++) { const [px, py] = P(i), d = (px - x) ** 2 + (py - y) ** 2; if (d < bd) { bd = d; bi = i; } }
    if (bi >= 0 && !mine.includes(bi)) { mine.push(bi); draw(); } });
  function route(t, col, wd, closed, dash) { const c = st.ctx; if (t.length < 2) return; c.strokeStyle = col; c.lineWidth = wd; c.setLineDash(dash || []); c.beginPath(); t.forEach((i, k) => { const [x, y] = P(i); k ? c.lineTo(x, y) : c.moveTo(x, y); }); if (closed) c.closePath(); c.stroke(); c.setLineDash([]); }
  function draw() {
    const c = st.ctx; c.fillStyle = C.night; c.fillRect(0, 0, st.W, st.H);
    if (comp) route(comp, "rgba(255,207,90,0.9)", 2.4, true);
    route(mine, "#ff6b6b", 2.6, mine.length === n, [7, 5]);
    c.font = "11px system-ui,sans-serif";
    T.forEach(([name], i) => { const [x, y] = P(i), on = mine.includes(i); c.fillStyle = on ? "#ff6b6b" : C.snow; c.beginPath(); c.arc(x, y, on ? 5 : 4, 0, 7); c.fill(); c.fillStyle = "rgba(220,232,255,0.85)"; c.fillText(name, x + 7, y + 4); });
    const ml = mine.length === n ? len(mine) : null;
    st.hud.innerHTML = `${n} towns · ${(3.1e23).toExponential(1).replace("e+", " × 10^")} possible round trips`;
    o.innerHTML = (mine.length ? `Your route: ${mine.length}/${n} towns` + (ml ? `, <b>${Math.round(ml).toLocaleString()} km</b>` : `, ${Math.round(mine.slice(1).reduce((s, cc, k) => s + D[mine[k]][cc], 0)).toLocaleString()} km so far`) + ". " : "") + msg +
      (ml && comp && !anim ? (ml <= len(comp) + 0.5 ? " <b>You matched or beat the computer!</b>" : ` You were ${(100 * (ml / len(comp) - 1)).toFixed(1)}% longer.`) : "");
  }
  ready = true; draw();
  loop(st.box, () => { if (anim) { for (let k = 0; k < 1; k++) anim && anim(); draw(); } });
}
