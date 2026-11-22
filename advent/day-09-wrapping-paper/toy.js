// Penrose tilings by substitution of Robinson triangles (after Jeff Preshing's construction).
// Each click of "Subdivide" splits every triangle into smaller ones by the golden ratio; pairs of triangles form the tiles.
import { C, el, shell, stage, bar, button, choice, out, hint } from "../toylib.js";
const G = (1 + Math.sqrt(5)) / 2;
const add = (a, b) => [a[0] + b[0], a[1] + b[1]], sub = (a, b) => [a[0] - b[0], a[1] - b[1]], mul = (a, k) => [a[0] * k, a[1] * k];
const PAL = { paper: ["#c0392b", "#1e7a4f", "#f4e7c5"], gold: ["#d4a017", "#0e3b2c", "#fff4d0"], frost: ["#7fb6ff", "#e8f2ff", "#1c3a6b"], classic: ["#e0603a", "#3a78c2", "#ffffff"] };
export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.7, () => ready && draw()), b1 = bar(w), b2 = bar(w), o = out(w);
  hint(w, "Subdivide or go back a generation, try the colourways, and show the triangles the tiles are made from. Click the picture to zoom in by the golden ratio.");
  let kind = "rhombs", showTri = false, gen = 5, pal = "paper", zoom = 1, tris = [];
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
  function draw() {
    const c = st.ctx, W = st.W, H = st.H, s = Math.max(W, H) * 0.62 * zoom, [c0, c1, line] = PAL[pal];
    c.fillStyle = line; c.fillRect(0, 0, W, H);
    const X = (p) => W / 2 + p[0] * s, Y = (p) => H / 2 + p[1] * s;
    for (const [col, A, B, Cc] of tris) { c.fillStyle = c.strokeStyle = col ? c1 : c0; c.lineWidth = 0.8; c.beginPath(); c.moveTo(X(A), Y(A)); c.lineTo(X(B), Y(B)); c.lineTo(X(Cc), Y(Cc)); c.closePath(); c.fill(); c.stroke(); }
    c.strokeStyle = line; c.lineWidth = Math.max(0.6, 2.2 - gen * 0.2) * Math.min(2, Math.sqrt(zoom)); c.lineJoin = "round";
    for (const [, A, B, Cc] of tris) { c.beginPath(); c.moveTo(X(Cc), Y(Cc)); c.lineTo(X(A), Y(A)); c.lineTo(X(B), Y(B)); if (showTri) c.closePath(); c.stroke(); }
    const n0 = tris.filter((t) => t[0] === 0).length, n1 = tris.length - n0;
    const names = kind === "rhombs" ? ["thin rhombs", "thick rhombs"] : ["kites", "darts"];
    const a = kind === "rhombs" ? n1 / 2 : n0 / 2, bb = kind === "rhombs" ? n0 / 2 : n1 / 2;
    st.hud.textContent = `generation ${gen} · zoom ×${zoom.toFixed(2)}`;
    o.innerHTML = `${Math.round(a).toLocaleString()} ${kind === "rhombs" ? names[1] : names[0]} and ${Math.round(bb).toLocaleString()} ${kind === "rhombs" ? names[0] : names[1]}: ratio <b>${(a / bb).toFixed(4)}</b> (the golden ratio is ${G.toFixed(4)}).`;
  }
  button(b1, "Subdivide", () => { if (gen < 9) { gen++; build(); draw(); } }, "go");
  button(b1, "Back", () => { if (gen > 0) { gen--; build(); draw(); } });
  choice(b1, [[false, "Tiles"], [true, "Show the triangles"]], false, (v) => { showTri = v; draw(); });
  button(b1, "Reset zoom", () => { zoom = 1; draw(); });
  b2.append(el("span", null, "Colourway:&nbsp;"));
  choice(b2, [["paper", "Wrapping paper"], ["gold", "Gold and green"], ["frost", "Frost"], ["classic", "Classic"]], "paper", (v) => { pal = v; draw(); });
  st.cv.addEventListener("click", () => { zoom *= G; if (zoom > G ** (gen - 3) && gen < 9) { gen++; build(); } draw(); });
  build(); ready = true; draw();
}
