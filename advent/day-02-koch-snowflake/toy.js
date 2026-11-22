// The Koch snowflake: each generation replaces every edge by four edges a third as long.
// Click the picture to zoom in threefold where you click, which shows the curve is the same at every scale.
import { C, el, shell, stage, bar, button, choice, out, hint } from "../toylib.js";
export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.72, () => ready && draw()), b = bar(w), o = out(w);
  hint(w, "Click the picture to zoom in on any part of the edge; Reset zooms back out.");
  let gen = 3, inward = false, zoom = 1, cx = 0, cy = 0, pts = [];
  const base = () => { const h = Math.sqrt(3) / 2; return [[0, -1], [h, 0.5], [-h, 0.5]]; };
  function build() {
    let P = base(); const sgn = inward ? -1 : 1;
    for (let g = 0; g < gen; g++) { const Q = []; for (let i = 0; i < P.length; i++) { const [x1, y1] = P[i], [x2, y2] = P[(i + 1) % P.length], dx = (x2 - x1) / 3, dy = (y2 - y1) / 3;
      const a = [x1 + dx, y1 + dy], c = [x1 + 2 * dx, y1 + 2 * dy], ang = -Math.PI / 3 * sgn, tip = [a[0] + dx * Math.cos(ang) - dy * Math.sin(ang), a[1] + dx * Math.sin(ang) + dy * Math.cos(ang)];
      Q.push([x1, y1], a, tip, c); } P = Q; }
    pts = P;
  }
  function draw() {
    const c = st.ctx, W = st.W, H = st.H, s = 0.4 * H * zoom; c.fillStyle = C.night; c.fillRect(0, 0, W, H);
    const X = (x) => W / 2 + (x - cx) * s, Y = (y) => H / 2 + 20 * (zoom === 1 ? 1 : 0) + (y - cy) * s;
    c.beginPath(); pts.forEach(([x, y], i) => (i ? c.lineTo(X(x), Y(y)) : c.moveTo(X(x), Y(y)))); c.closePath();
    const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "rgba(160,205,255,0.35)"); g.addColorStop(1, "rgba(90,140,230,0.25)"); c.fillStyle = g; c.fill();
    c.strokeStyle = C.snow; c.lineWidth = 1.4; c.stroke();
    const n = 3 * 4 ** gen, per = 3 * (4 / 3) ** gen, area = 1 + (inward ? -1 : 1) * (3 / 5) * (1 - (4 / 9) ** gen) * (gen ? 1 : 0);
    st.hud.textContent = `generation ${gen} · zoom ×${zoom.toLocaleString()}`;
    o.innerHTML = `<b>${n.toLocaleString()}</b> edges · perimeter <b>${per.toFixed(3)}</b> × the triangle's · area <b>${area.toFixed(4)}</b> × the triangle's` +
      (gen >= 6 ? ` · limit: perimeter ∞, area ${inward ? "2/5" : "8/5"}` : "");
  }
  button(b, "Next generation", () => { if (gen < 7) { gen++; build(); draw(); } }, "go");
  button(b, "Previous", () => { if (gen > 0) { gen--; build(); draw(); } });
  choice(b, [[false, "Snowflake"], [true, "Anti-snowflake"]], false, (v) => { inward = v; build(); draw(); });
  button(b, "Reset", () => { gen = 0; zoom = 1; cx = 0; cy = 0; build(); draw(); });
  st.cv.addEventListener("click", (e) => { const [px, py] = st.pos(e), s = 0.4 * st.H * zoom; cx += (px - st.W / 2) / s; cy += (py - st.H / 2 - (zoom === 1 ? 20 : 0)) / s; zoom *= 3; if (gen < 7 && zoom > 3 ** (gen - 2)) { gen = Math.min(7, gen + 1); build(); } draw(); });
  build(); ready = true; draw();
}
