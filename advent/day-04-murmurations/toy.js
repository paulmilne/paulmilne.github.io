// Reynolds' boids: each bird steers by three local rules (separation, alignment, cohesion) using only its neighbours.
// Click to release a hawk; the birds within sight of it flee, and the flock splits and re-forms.
import { C, el, shell, stage, bar, button, loop, out, hint, rng } from "../toylib.js";
export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.6, () => ready && sky()), b = bar(w), o = out(w);
  hint(w, "Click the sky to release a hawk. Switch the rules off one at a time to see what each one does.");
  const N = 320, R = rng(4), V = 90, B = [];
  const rules = { sep: true, ali: true, coh: true };
  let hawk = null;
  function reset() { B.length = 0; for (let i = 0; i < N; i++) { const a = R() * 6.28; B.push({ x: st.W * (0.3 + 0.4 * R()), y: st.H * (0.3 + 0.4 * R()), vx: V * Math.cos(a), vy: V * Math.sin(a) }); } }
  [["sep", "Separation"], ["ali", "Alignment"], ["coh", "Cohesion"]].forEach(([k, t]) => { const bt = button(b, t + ": on", () => { rules[k] = !rules[k]; bt.textContent = t + (rules[k] ? ": on" : ": off"); bt.classList.toggle("on", rules[k]); }); bt.classList.add("on"); });
  button(b, "Scatter", reset);
  let bg = null;
  function sky() { bg = st.ctx.createLinearGradient(0, 0, 0, st.H); bg.addColorStop(0, "#1b2a55"); bg.addColorStop(0.65, "#7a4a6b"); bg.addColorStop(1, "#e0905a"); }
  st.cv.addEventListener("pointerdown", (e) => { const [x, y] = st.pos(e); hawk = { x, y, vx: 0, vy: 0, t: 6 }; });
  const cell = 40; let grid = new Map();
  function step(dt) {
    const W = st.W, H = st.H; grid = new Map();
    B.forEach((p, i) => { const k = ((p.x / cell) | 0) + "," + ((p.y / cell) | 0); (grid.get(k) || grid.set(k, []).get(k)).push(i); });
    if (hawk) { let best = null, bd = 1e9; B.forEach((p) => { const d = (p.x - hawk.x) ** 2 + (p.y - hawk.y) ** 2; if (d < bd) { bd = d; best = p; } });
      const dx = best.x - hawk.x, dy = best.y - hawk.y, d = Math.hypot(dx, dy) || 1; hawk.vx += (dx / d * 150 - hawk.vx) * 2 * dt; hawk.vy += (dy / d * 150 - hawk.vy) * 2 * dt;
      hawk.x += hawk.vx * dt; hawk.y += hawk.vy * dt; hawk.t -= dt; if (hawk.t < 0) hawk = null; }
    let order = 0;
    B.forEach((p) => {
      let n = 0, ax = 0, ay = 0, cx = 0, cy = 0, sx = 0, sy = 0; const gx = (p.x / cell) | 0, gy = (p.y / cell) | 0;
      for (let a = -1; a <= 1; a++) for (let c = -1; c <= 1; c++) { const L = grid.get((gx + a) + "," + (gy + c)); if (!L) continue;
        for (const j of L) { const q = B[j]; if (q === p) continue; const dx = q.x - p.x, dy = q.y - p.y, d2 = dx * dx + dy * dy; if (d2 > 1600) continue;
          n++; ax += q.vx; ay += q.vy; cx += dx; cy += dy; if (d2 < 140) { sx -= dx / (d2 + 1) * 12; sy -= dy / (d2 + 1) * 12; } } }
      let fx = 0, fy = 0;
      if (n) { if (rules.ali) { fx += (ax / n - p.vx) * 1.6; fy += (ay / n - p.vy) * 1.6; } if (rules.coh) { fx += cx / n * 1.2; fy += cy / n * 1.2; } if (rules.sep) { fx += sx * 40; fy += sy * 40; } }
      if (hawk) { const dx = p.x - hawk.x, dy = p.y - hawk.y, d2 = dx * dx + dy * dy; if (d2 < 9000) { fx += dx / Math.sqrt(d2 + 1) * 900; fy += dy / Math.sqrt(d2 + 1) * 900; } }
      const m = 50; if (p.x < m) fx += (m - p.x) * 6; if (p.x > W - m) fx -= (p.x - W + m) * 6; if (p.y < m) fy += (m - p.y) * 6; if (p.y > H - m) fy -= (p.y - H + m) * 6;
      p.vx += fx * dt; p.vy += fy * dt; const v = Math.hypot(p.vx, p.vy), vt = Math.max(60, Math.min(170, v)); p.vx *= vt / (v || 1); p.vy *= vt / (v || 1);
    });
    let mx = 0, my = 0; B.forEach((p) => { p.x += p.vx * dt; p.y += p.vy * dt; const v = Math.hypot(p.vx, p.vy); mx += p.vx / v; my += p.vy / v; });
    order = Math.hypot(mx, my) / N; return order;
  }
  function draw(order) {
    const c = st.ctx; c.fillStyle = bg; c.fillRect(0, 0, st.W, st.H);
    c.fillStyle = "rgba(15,15,30,0.9)";
    B.forEach((p) => { const a = Math.atan2(p.vy, p.vx), s = 4; c.beginPath(); c.moveTo(p.x + s * Math.cos(a), p.y + s * Math.sin(a)); c.lineTo(p.x + s * Math.cos(a + 2.5), p.y + s * Math.sin(a + 2.5)); c.lineTo(p.x + s * Math.cos(a - 2.5), p.y + s * Math.sin(a - 2.5)); c.fill(); });
    if (hawk) { const a = Math.atan2(hawk.vy, hawk.vx); c.fillStyle = C.red; c.beginPath(); c.moveTo(hawk.x + 11 * Math.cos(a), hawk.y + 11 * Math.sin(a)); c.lineTo(hawk.x + 9 * Math.cos(a + 2.4), hawk.y + 9 * Math.sin(a + 2.4)); c.lineTo(hawk.x + 9 * Math.cos(a - 2.4), hawk.y + 9 * Math.sin(a - 2.4)); c.fill(); }
    st.hud.textContent = `${N} birds · alignment of the flock ${(100 * order).toFixed(0)}%`;
  }
  sky(); reset(); ready = true;
  loop(st.box, (dt) => { const o1 = step(dt); draw(o1); });
}
