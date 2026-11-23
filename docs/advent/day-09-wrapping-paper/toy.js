// Penrose tilings by substitution of Robinson triangles (after Jeff Preshing's construction).
// Each click of "Subdivide" splits every triangle into smaller ones by the golden ratio; pairs of triangles form the tiles.
import { C, el, shell, stage, bar, button, choice, out, hint } from "../toylib.js";
const G = (1 + Math.sqrt(5)) / 2;
const add = (a, b) => [a[0] + b[0], a[1] + b[1]], sub = (a, b) => [a[0] - b[0], a[1] - b[1]], mul = (a, k) => [a[0] * k, a[1] * k];
const PAL = { paper: ["#c0392b", "#1e7a4f", "#f4e7c5"], gold: ["#d4a017", "#0e3b2c", "#fff4d0"], frost: ["#7fb6ff", "#e8f2ff", "#1c3a6b"], classic: ["#e0603a", "#3a78c2", "#ffffff"] };
export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.7, () => ready && draw()), b1 = bar(w), b2 = bar(w), o = out(w);
  hint(w, "Scroll (or pinch) to zoom towards the pointer, drag to move around, and click a spot to zoom in on it by the golden ratio. The tiling subdivides itself as you zoom in. Subdivide or go back a generation, try the colourways, and show the triangles the tiles are made from.");
  let kind = "rhombs", showTri = false, gen = 5, pal = "paper", zoom = 1, cx = 0, cy = 0, tris = [];
  function wheel() { const T = []; for (let i = 0; i < 10; i++) { let B = [Math.cos((2 * i - 1) * Math.PI / 10), Math.sin((2 * i - 1) * Math.PI / 10)], Cc = [Math.cos((2 * i + 1) * Math.PI / 10), Math.sin((2 * i + 1) * Math.PI / 10)];
    if (i % 2 === 0) [B, Cc] = [Cc, B]; T.push([0, [0, 0], B, Cc]); } return T; }
  function subdivide(T) { const R = [];
    for (const [c, A, B, Cc] of T) {
      if (kind === "rhombs") { if (c === 0) { const P = add(A, mul(sub(B, A), 1 / G)); R.push([0, Cc, P, B], [1, P, Cc, A]); }
        else { const Q = add(B, mul(sub(A, B), 1 / G)), Rr = add(B, mul(sub(Cc, B), 1 / G)); R.push([1, Rr, Cc, A], [1, Q, Rr, B], [0, Rr, Q, A]); } }
      else { if (c === 0) { const Q = add(A, mul(sub(B, A), 1 / G)), Rr = add(B, mul(sub(Cc, B), 1 / G)); R.push([1, Rr, Q, B], [0, Q, A, Rr], [0, Cc, A, Rr]); }
        else { const P = add(Cc, mul(sub(A, Cc), 1 / G)); R.push([1, B, P, A], [0, P, Cc, B]); } } }
    return R; }
  function build() { let T = wheel(); for (let k = 0; k < gen; k++) T = subdivide(T); tris = T; }
  const scale = () => Math.max(st.W, st.H) * 0.62 * zoom;
  function draw() {
    const c = st.ctx, W = st.W, H = st.H, s = scale(), [c0, c1, line] = PAL[pal];
    c.fillStyle = line; c.fillRect(0, 0, W, H);
    const X = (p) => W / 2 + (p[0] - cx) * s, Y = (p) => H / 2 + (p[1] - cy) * s;
    // only draw triangles that are on screen, so deep zooms stay quick
    const hw = W / 2 / s + 0.02, hh = H / 2 / s + 0.02, vis = (t) => { const xs = [t[1][0], t[2][0], t[3][0]], ys = [t[1][1], t[2][1], t[3][1]];
      return Math.max(...xs) > cx - hw && Math.min(...xs) < cx + hw && Math.max(...ys) > cy - hh && Math.min(...ys) < cy + hh; };
    const shown = tris.filter(vis);
    for (const [col, A, B, Cc] of shown) { c.fillStyle = c.strokeStyle = col ? c1 : c0; c.lineWidth = 0.8; c.beginPath(); c.moveTo(X(A), Y(A)); c.lineTo(X(B), Y(B)); c.lineTo(X(Cc), Y(Cc)); c.closePath(); c.fill(); c.stroke(); }
    c.strokeStyle = line; c.lineWidth = Math.max(0.6, 2.2 - gen * 0.2) * Math.min(2, Math.sqrt(zoom)); c.lineJoin = "round";
    for (const [, A, B, Cc] of shown) { c.beginPath(); c.moveTo(X(Cc), Y(Cc)); c.lineTo(X(A), Y(A)); c.lineTo(X(B), Y(B)); if (showTri) c.closePath(); c.stroke(); }
    const n0 = tris.filter((t) => t[0] === 0).length, n1 = tris.length - n0;
    const names = kind === "rhombs" ? ["thin rhombs", "thick rhombs"] : ["kites", "darts"];
    const a = kind === "rhombs" ? n1 / 2 : n0 / 2, bb = kind === "rhombs" ? n0 / 2 : n1 / 2;
    st.hud.textContent = `generation ${gen} · zoom ×${zoom.toFixed(2)}`;
    o.innerHTML = `${Math.round(a).toLocaleString()} ${kind === "rhombs" ? names[1] : names[0]} and ${Math.round(bb).toLocaleString()} ${kind === "rhombs" ? names[0] : names[1]}: ratio <b>${(a / bb).toFixed(4)}</b> (the golden ratio is ${G.toFixed(4)}).`;
  }
  button(b1, "Subdivide", () => { if (gen < 9) { gen++; build(); draw(); } }, "go");
  button(b1, "Back", () => { if (gen > 0) { gen--; build(); draw(); } });
  choice(b1, [[false, "Tiles"], [true, "Show the triangles"]], false, (v) => { showTri = v; draw(); });
  button(b1, "Zoom in", () => zoomAt(st.W / 2, st.H / 2, G));
  button(b1, "Zoom out", () => zoomAt(st.W / 2, st.H / 2, 1 / G));
  button(b1, "Reset view", () => { zoom = 1; cx = cy = 0; gen = 5; build(); draw(); });
  b2.append(el("span", null, "Colourway:&nbsp;"));
  // share the colourway with the 3D wrapping views further down the page
  const announce = () => { window.__penrosePal = PAL[pal]; window.dispatchEvent(new CustomEvent("penrose-palette", { detail: PAL[pal] })); };
  choice(b2, [["paper", "Wrapping paper"], ["gold", "Gold and green"], ["frost", "Frost"], ["classic", "Classic"]], "paper", (v) => { pal = v; draw(); announce(); });
  announce();
  // zoom by factor f keeping the point under screen position (px, py) fixed; subdivide further as the tiles grow
  function zoomAt(px, py, f) {
    const s0 = scale(), wx = cx + (px - st.W / 2) / s0, wy = cy + (py - st.H / 2) / s0;
    zoom = Math.max(0.4, Math.min(G ** 14, zoom * f)); const s1 = scale(); cx = wx - (px - st.W / 2) / s1; cy = wy - (py - st.H / 2) / s1;
    let grew = false; while (zoom > G ** (gen - 3) && gen < 9) { gen++; grew = true; } if (grew) build(); draw();
  }
  st.cv.style.touchAction = "none"; st.cv.style.cursor = "grab";
  st.cv.addEventListener("wheel", (e) => { e.preventDefault(); const [px, py] = st.pos(e); zoomAt(px, py, Math.exp(-e.deltaY * 0.0015)); }, { passive: false });
  const ptrs = new Map(); let moved = false, pinch0 = null;
  st.cv.addEventListener("pointerdown", (e) => { try { st.cv.setPointerCapture(e.pointerId); } catch (_) {} ptrs.set(e.pointerId, st.pos(e)); moved = false; st.cv.style.cursor = "grabbing";
    if (ptrs.size === 2) { const [a, b] = [...ptrs.values()]; pinch0 = Math.hypot(a[0] - b[0], a[1] - b[1]); } });
  st.cv.addEventListener("pointermove", (e) => { if (!ptrs.has(e.pointerId)) return; const p = st.pos(e), q = ptrs.get(e.pointerId);
    if (ptrs.size === 2) { ptrs.set(e.pointerId, p); const [a, b] = [...ptrs.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]);
      if (pinch0) { zoomAt((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, d / pinch0); pinch0 = d; } moved = true; return; }
    const dx = p[0] - q[0], dy = p[1] - q[1]; if (Math.abs(dx) + Math.abs(dy) > 2) moved = true;
    if (moved) { const s0 = scale(); cx -= dx / s0; cy -= dy / s0; ptrs.set(e.pointerId, p); draw(); } });
  const up = (e) => { if (!ptrs.has(e.pointerId)) return; const p = ptrs.get(e.pointerId); ptrs.delete(e.pointerId); if (ptrs.size < 2) pinch0 = null;
    if (!ptrs.size) { st.cv.style.cursor = "grab"; if (!moved && e.type === "pointerup") zoomAt(p[0], p[1], G); } };
  st.cv.addEventListener("pointerup", up); st.cv.addEventListener("pointercancel", up);
  build(); ready = true; draw();
}
