// The Koch snowflake: each generation replaces every edge by four edges a third as long.
// Scroll or pinch to zoom, drag to pan, click to zoom in threefold: the curve looks the same at every scale.
// The edge is drawn recursively, refining only the parts that are on screen, so zooming never runs out of detail.
import { C, el, shell, stage, bar, button, choice, out, hint } from "../toylib.js";
export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.72, () => ready && draw()), b = bar(w), b2 = bar(w), o = out(w);
  hint(w, "Scroll (or pinch) to zoom towards the pointer, drag to move around, and click a spot to zoom in on it threefold, the scale at which the snowflake repeats itself. The edge gains detail as you zoom.");
  let gen = 3, inward = false, zoom = 1, cx = 0, cy = 0.05, anim = null;
  const h = Math.sqrt(3) / 2, BASE = [[0, -1], [h, 0.5], [-h, 0.5]], MAXZ = 3 ** 12;
  const scale = () => 0.4 * st.H * zoom;
  // generation actually drawn: the chosen one, or more when zoomed in so the edge stays detailed
  // one extra generation per threefold zoom, so a zoomed-in view looks like the generation you chose
  const depth = () => gen + Math.max(0, Math.min(12, Math.floor(Math.log(zoom) / Math.log(3) + 0.2)));
  function draw() {
    const c = st.ctx, W = st.W, H = st.H, s = scale(), sgn = inward ? -1 : 1, D = gen === 0 ? 0 : depth();
    c.fillStyle = C.night; c.fillRect(0, 0, W, H);
    const X = (x) => W / 2 + (x - cx) * s, Y = (y) => H / 2 + (y - cy) * s;
    c.beginPath(); c.moveTo(X(BASE[0][0]), Y(BASE[0][1]));
    // emit the Koch curve from p to q: skip refining pieces that are off screen or smaller than a pixel
    function edge(p, q, d) {
      const dx = (q[0] - p[0]) / 3, dy = (q[1] - p[1]) / 3, len = Math.hypot(dx, dy) * 3 * s;
      if (d === 0 || len < 1.5) { c.lineTo(X(q[0]), Y(q[1])); return; }
      const a = [p[0] + dx, p[1] + dy], cc = [p[0] + 2 * dx, p[1] + 2 * dy], ang = -Math.PI / 3 * sgn;
      const tip = [a[0] + dx * Math.cos(ang) - dy * Math.sin(ang), a[1] + dx * Math.sin(ang) + dy * Math.cos(ang)];
      // the whole curve over p–q lies inside the triangle p, q, tip: if that is off screen, a straight chord will do
      const xs = [X(p[0]), X(q[0]), X(tip[0])], ys = [Y(p[1]), Y(q[1]), Y(tip[1])];
      if (Math.max(...xs) < -4 || Math.min(...xs) > W + 4 || Math.max(...ys) < -4 || Math.min(...ys) > H + 4) { c.lineTo(X(q[0]), Y(q[1])); return; }
      edge(p, a, d - 1); edge(a, tip, d - 1); edge(tip, cc, d - 1); edge(cc, q, d - 1);
    }
    for (let i = 0; i < 3; i++) edge(BASE[i], BASE[(i + 1) % 3], D);
    c.closePath();
    const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "rgba(160,205,255,0.35)"); g.addColorStop(1, "rgba(90,140,230,0.25)"); c.fillStyle = g; c.fill();
    c.strokeStyle = C.snow; c.lineWidth = 1.4; c.lineJoin = "round"; c.stroke();
    const n = 3 * 4 ** gen, per = 3 * (4 / 3) ** gen, area = 1 + (inward ? -1 : 1) * (3 / 5) * (1 - (4 / 9) ** gen) * (gen ? 1 : 0);
    st.hud.textContent = `generation ${gen}${D > gen ? ` (drawn to ${D})` : ""} · zoom ×${zoom < 10 ? zoom.toFixed(2) : Math.round(zoom).toLocaleString()}`;
    o.innerHTML = `<b>${n.toLocaleString()}</b> edges · perimeter <b>${per.toFixed(3)}</b> × the triangle's · area <b>${area.toFixed(4)}</b> × the triangle's` +
      (gen >= 6 ? ` · limit: perimeter ∞, area ${inward ? "2/5" : "8/5"}` : "");
  }
  // zoom by factor f about screen point (px, py), optionally animated
  function zoomAt(px, py, f, smooth) {
    const s0 = scale(), wx = cx + (px - st.W / 2) / s0, wy = cy + (py - st.H / 2) / s0;
    const z1 = Math.max(0.5, Math.min(MAXZ, zoom * f)), s1 = 0.4 * st.H * z1, tx = wx - (px - st.W / 2) / s1, ty = wy - (py - st.H / 2) / s1;
    if (!smooth) { zoom = z1; cx = tx; cy = ty; draw(); return; }
    // glide: zoom in log space towards the target, keeping the clicked point under the pointer
    anim = { z0: zoom, z1, wx, wy, px, py, t: 0 }; if (!anim.raf) step(performance.now());
  }
  let last = 0;
  function step(now) {
    if (!anim) return; const dt = last ? Math.min(0.05, (now - last) / 1000) : 0.016; last = now;
    anim.t = Math.min(1, anim.t + dt / 0.55); const e = anim.t < 0.5 ? 2 * anim.t * anim.t : 1 - 2 * (1 - anim.t) ** 2;
    zoom = anim.z0 * (anim.z1 / anim.z0) ** e; const s = scale(); cx = anim.wx - (anim.px - st.W / 2) / s; cy = anim.wy - (anim.py - st.H / 2) / s; draw();
    if (anim.t < 1) requestAnimationFrame(step); else { anim = null; last = 0; }
  }
  button(b, "Next generation", () => { if (gen < 7) { gen++; draw(); } }, "go");
  button(b, "Previous", () => { if (gen > 0) { gen--; draw(); } });
  choice(b, [[false, "Snowflake"], [true, "Anti-snowflake"]], false, (v) => { inward = v; draw(); });
  button(b2, "Zoom in ×3", () => zoomAt(st.W / 2, st.H / 2, 3, true));
  button(b2, "Zoom out", () => zoomAt(st.W / 2, st.H / 2, 1 / 3, true));
  button(b2, "Reset view", () => { anim = null; zoom = 1; cx = 0; cy = 0.05; draw(); });
  button(b2, "Start again", () => { anim = null; gen = 0; zoom = 1; cx = 0; cy = 0.05; draw(); });

  const cv = st.cv; cv.style.touchAction = "none"; cv.style.cursor = "grab";
  cv.addEventListener("wheel", (e) => { e.preventDefault(); anim = null; const [px, py] = st.pos(e); zoomAt(px, py, Math.exp(-e.deltaY * 0.0015), false); }, { passive: false });
  const ptrs = new Map(); let moved = false, pinch0 = null;
  cv.addEventListener("pointerdown", (e) => { try { cv.setPointerCapture(e.pointerId); } catch (_) {} ptrs.set(e.pointerId, st.pos(e)); moved = false; anim = null; cv.style.cursor = "grabbing";
    if (ptrs.size === 2) { const [a, bq] = [...ptrs.values()]; pinch0 = Math.hypot(a[0] - bq[0], a[1] - bq[1]); } });
  cv.addEventListener("pointermove", (e) => { if (!ptrs.has(e.pointerId)) return; const p = st.pos(e), q = ptrs.get(e.pointerId);
    if (ptrs.size === 2) { ptrs.set(e.pointerId, p); const [a, bq] = [...ptrs.values()], d = Math.hypot(a[0] - bq[0], a[1] - bq[1]);
      if (pinch0) { zoomAt((a[0] + bq[0]) / 2, (a[1] + bq[1]) / 2, d / pinch0, false); pinch0 = d; } moved = true; return; }
    const dx = p[0] - q[0], dy = p[1] - q[1]; if (Math.abs(dx) + Math.abs(dy) > 3) moved = true;
    if (moved) { const s = scale(); cx -= dx / s; cy -= dy / s; ptrs.set(e.pointerId, p); draw(); } });
  const up = (e) => { if (!ptrs.has(e.pointerId)) return; const p = ptrs.get(e.pointerId); ptrs.delete(e.pointerId); if (ptrs.size < 2) pinch0 = null;
    if (!ptrs.size) { cv.style.cursor = "grab"; if (!moved && e.type === "pointerup") zoomAt(p[0], p[1], 3, true); } };
  cv.addEventListener("pointerup", up); cv.addEventListener("pointercancel", up);
  ready = true; draw();
}
