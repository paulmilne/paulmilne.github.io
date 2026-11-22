// Lotka–Volterra predator and prey, solved with RK4:
//   dR/dt = a R (1 − R/K) − b R F,   dF/dt = d R F − c F
// Click anywhere on the phase plane (right) to start from that many rabbits and foxes. With no carrying capacity (K = ∞)
// every start gives its own closed cycle; with a finite K the cycles spiral in to a steady balance.
import { C, el, shell, stage, bar, choice, button, loop, out, hint } from "../toylib.js";
export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.5, () => ready && draw()), b = bar(w), o = out(w);
  hint(w, "Click on the right-hand panel to choose how many rabbits and foxes you start with. Each click adds a new run.");
  const a = 1.0, bb = 0.05, c = 0.8, d = 0.02; let K = Infinity, runs = [], t = 0;
  const f = (R, F) => [a * R * (1 - (isFinite(K) ? R / K : 0)) - bb * R * F, d * R * F - c * F];
  choice(b, [[Infinity, "Unlimited grass"], [300, "Limited grass (K = 300)"], [120, "Scarce grass (K = 120)"]], Infinity, (v) => { K = v; runs = runs.map((r) => ({ ...r, pts: [r.pts[0]], ts: [0] })); });
  button(b, "Clear", () => { runs = []; });
  const COLS = ["#ffcf5a", "#7fd3ff", "#ff6b6b", "#b6ff8a", "#ff9ff3", "#ffa96b"];
  function add(R, F) { runs.push({ pts: [[R, F]], ts: [0], col: COLS[runs.length % COLS.length] }); if (runs.length > 6) runs.shift(); }
  add(60, 10);
  function rk(R, F, h) { const k1 = f(R, F), k2 = f(R + h / 2 * k1[0], F + h / 2 * k1[1]), k3 = f(R + h / 2 * k2[0], F + h / 2 * k2[1]), k4 = f(R + h * k3[0], F + h * k3[1]);
    return [Math.max(0, R + h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])), Math.max(0, F + h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]))]; }
  const RM = 200, FM = 70;
  const geo = () => { const W = st.W, H = st.H, mid = W * 0.55; return { tx0: 40, tx1: mid - 20, px0: mid + 30, px1: W - 16, y0: 44, y1: H - 30 }; };
  function draw() {
    const g = geo(), x = st.ctx, W = st.W, H = st.H; x.fillStyle = C.night; x.fillRect(0, 0, W, H);
    x.strokeStyle = "rgba(255,255,255,.25)"; x.strokeRect(g.tx0, g.y0, g.tx1 - g.tx0, g.y1 - g.y0); x.strokeRect(g.px0, g.y0, g.px1 - g.px0, g.y1 - g.y0);
    x.fillStyle = C.ice; x.font = "11px system-ui,sans-serif"; x.fillText("rabbits (solid) and foxes (dashed) over time", g.tx0, g.y0 - 5); x.fillText("phase plane: foxes against rabbits", g.px0, g.y0 - 5);
    x.fillText("rabbits →", g.px1 - 56, g.y1 + 16); x.save(); x.translate(g.px0 - 8, g.y0 + 70); x.rotate(-Math.PI / 2); x.fillText("foxes →", 0, 0); x.restore();
    const R0 = c / d, F0 = (a / bb) * (isFinite(K) ? 1 - R0 / K : 1); const PX = (R) => g.px0 + (g.px1 - g.px0) * R / RM, PY = (F) => g.y1 - (g.y1 - g.y0) * F / FM;
    if (F0 > 0) { x.fillStyle = "#fff"; x.beginPath(); x.arc(PX(R0), PY(F0), 3.5, 0, 7); x.fill(); x.fillText("balance", PX(R0) + 6, PY(F0) - 4); }
    const TW = 25, TX = (s, tEnd) => g.tx0 + (g.tx1 - g.tx0) * (s - Math.max(0, tEnd - TW)) / TW, TY = (v) => g.y1 - (g.y1 - g.y0) * v / RM;
    runs.forEach((r) => { x.strokeStyle = r.col; x.lineWidth = 1.8; x.beginPath(); r.pts.forEach(([R, F], k) => (k ? x.lineTo(PX(R), PY(F)) : x.moveTo(PX(R), PY(F)))); x.stroke();
      const [R, F] = r.pts[r.pts.length - 1]; x.fillStyle = r.col; x.beginPath(); x.arc(PX(R), PY(F), 4, 0, 7); x.fill();
      const tEnd = r.ts[r.ts.length - 1]; x.save(); x.beginPath(); x.rect(g.tx0, g.y0, g.tx1 - g.tx0, g.y1 - g.y0); x.clip();
      for (const [idx, dash, sc] of [[0, [], 1], [1, [5, 4], RM / FM]]) { x.setLineDash(dash); x.beginPath(); r.pts.forEach((p, k) => { const X = TX(r.ts[k], tEnd), Y = TY(p[idx] * sc); k ? x.lineTo(X, Y) : x.moveTo(X, Y); }); x.stroke(); }
      x.setLineDash([]); x.restore(); });
    const last = runs[runs.length - 1]; st.hud.textContent = last ? `${Math.round(last.pts[last.pts.length - 1][0])} rabbits · ${Math.round(last.pts[last.pts.length - 1][1])} foxes` : "";
  }
  st.cv.addEventListener("click", (e) => { const g = geo(), [px, py] = st.pos(e); if (px < g.px0 || px > g.px1 || py < g.y0 || py > g.y1) return; add(RM * (px - g.px0) / (g.px1 - g.px0), FM * (g.y1 - py) / (g.y1 - g.y0)); });
  ready = true;
  loop(st.box, (dt) => { const h = 0.02, n = Math.round(dt * 3 / h); runs.forEach((r) => { for (let k = 0; k < n; k++) { const [R, F] = r.pts[r.pts.length - 1]; r.pts.push(rk(R, F, h)); r.ts.push(r.ts[r.ts.length - 1] + h); }
      if (r.pts.length > 4000) { r.pts.splice(0, 1000); r.ts.splice(0, 1000); } }); draw(); });
}
