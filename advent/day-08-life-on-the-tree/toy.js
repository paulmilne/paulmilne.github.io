// Conway's Game of Life. A dead cell with exactly 3 live neighbours is born; a live cell with 2 or 3 survives; all others die.
// The tree starts decorated with oscillators (blinkers, pulsars, pentadecathlons). Draw cells or stamp patterns with the pointer.
import { C, el, shell, stage, bar, button, choice, loop, out, hint, rng } from "../toylib.js";
const PAT = {
  blinker: [[0, 0], [1, 0], [2, 0]],
  toad: [[1, 0], [2, 0], [3, 0], [0, 1], [1, 1], [2, 1]],
  glider: [[1, 0], [2, 1], [0, 2], [1, 2], [2, 2]],
  pulsar: (() => { const c = []; for (const r of [0, 5, 7, 12]) for (const k of [2, 3, 4, 8, 9, 10]) { c.push([k, r]); c.push([r, k]); } return c; })(),
  penta: [...Array(10).keys()].map((k) => [k, 0]), // ten cells in a row become a pentadecathlon (period 15)
  gun: [[0, 4], [0, 5], [1, 4], [1, 5], [10, 4], [10, 5], [10, 6], [11, 3], [11, 7], [12, 2], [12, 8], [13, 2], [13, 8], [14, 5], [15, 3], [15, 7], [16, 4], [16, 5], [16, 6], [17, 5],
    [20, 2], [20, 3], [20, 4], [21, 2], [21, 3], [21, 4], [22, 1], [22, 5], [24, 0], [24, 1], [24, 5], [24, 6], [34, 2], [34, 3], [35, 2], [35, 3]],
};
export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.68, () => ready && draw()), b1 = bar(w), b2 = bar(w), o = out(w);
  hint(w, "Choose a tool, then click or drag on the grid. Pulsars and pentadecathlons are oscillators: they twinkle forever unless something hits them.");
  const GW = 120, GH = 80; let g = new Uint8Array(GW * GH), age = new Uint16Array(GW * GH), gen = 0, run = true, tool = "draw", speed = 8, acc = 0;
  const id = (x, y) => ((y + GH) % GH) * GW + ((x + GW) % GW);
  const stamp = (pat, x0, y0) => pat.forEach(([x, y]) => { g[id(x0 + x, y0 + y)] = 1; });
  function tree() { g.fill(0); age.fill(0); gen = 0;
    stamp(PAT.pulsar, 54, 2); [[44, 19], [64, 19]].forEach(([x, y]) => stamp(PAT.pulsar, x, y)); [[34, 36], [54, 36], [74, 36]].forEach(([x, y]) => stamp(PAT.pulsar, x, y));
    [[33, 26], [86, 26], [24, 45], [95, 45]].forEach(([x, y]) => stamp(PAT.blinker, x, y)); [[42, 55], [58, 55], [74, 55]].forEach(([x, y]) => stamp(PAT.toad, x, y));
    [[22, 62], [88, 62]].forEach(([x, y]) => stamp(PAT.penta, x, y)); }
  choice(b1, [["draw", "Draw"], ["glider", "Glider"], ["pulsar", "Pulsar"], ["penta", "Pentadecathlon"], ["gun", "Glider gun"]], "draw", (v) => (tool = v));
  const pb = button(b2, "Pause", () => { run = !run; pb.textContent = run ? "Pause" : "Play"; });
  button(b2, "Step", () => { stepLife(); draw(); });
  button(b2, "Decorated tree", () => { tree(); draw(); });
  button(b2, "Random", () => { const r = rng(Date.now() & 0xffff); for (let i = 0; i < g.length; i++) g[i] = r() < 0.25 ? 1 : 0; age.fill(0); gen = 0; draw(); });
  button(b2, "Clear", () => { g.fill(0); age.fill(0); gen = 0; draw(); });
  // the tree as a wall: every cell outside the triangle is permanently dead, so patterns that hit it are absorbed or leave debris
  const inTree = new Uint8Array(GW * GH); for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) { const cy = y + 0.5, cx = x + 0.5, half = (cy / 70) * 47.5; inTree[y * GW + x] = cy < 70 && Math.abs(cx - 60.5) < half ? 1 : 0; }
  let walled = false; const b3 = bar(w); b3.append(el("span", null, "Edges:&nbsp;"));
  choice(b3, [[false, "Wrap around (the tree is decoration)"], [true, "The tree is a wall"]], false, (v) => { walled = v; if (v) for (let i = 0; i < g.length; i++) if (!inTree[i]) g[i] = 0; draw(); });
  w.insertBefore(b3, o);
  function stepLife() { const n = new Uint8Array(GW * GH), na = new Uint16Array(GW * GH);
    for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) { let s = 0; for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) if (dx || dy) s += g[id(x + dx, y + dy)];
      const i = y * GW + x; if (walled && !inTree[i]) continue; if (g[i] ? s === 2 || s === 3 : s === 3) { n[i] = 1; na[i] = g[i] ? Math.min(60000, age[i] + 1) : 0; } }
    g = n; age = na; gen++; }
  const cell = () => Math.min(st.W / GW, st.H / GH);
  let down = false;
  const at = (e) => { const [x, y] = st.pos(e), s = cell(), ox = (st.W - GW * s) / 2; return [Math.floor((x - ox) / s), Math.floor(y / s)]; };
  st.cv.addEventListener("pointerdown", (e) => { down = true; st.cv.setPointerCapture(e.pointerId); const [x, y] = at(e); if (tool === "draw") g[id(x, y)] = 1; else stamp(PAT[tool], x, y); draw(); });
  st.cv.addEventListener("pointermove", (e) => { if (down && tool === "draw") { const [x, y] = at(e); g[id(x, y)] = 1; age[id(x, y)] = 0; draw(); } });
  st.cv.addEventListener("pointerup", () => (down = false));
  const COLS = ["#fff6c8", "#ffcf5a", "#ff8f5a", "#ff6b6b", "#c58cff", "#7fd3ff"];
  function draw() {
    const c = st.ctx, s = cell(), ox = (st.W - GW * s) / 2; c.fillStyle = C.deep; c.fillRect(0, 0, st.W, st.H);
    c.fillStyle = walled ? "rgba(42,157,111,0.22)" : "rgba(42,157,111,0.12)"; c.beginPath(); c.moveTo(ox + 60.5 * s, 0); c.lineTo(ox + 108 * s, 70 * s); c.lineTo(ox + 13 * s, 70 * s); c.closePath(); c.fill(); if (walled) { c.strokeStyle = "rgba(255,207,90,0.7)"; c.lineWidth = 2; c.stroke(); } c.fillStyle = "rgba(120,80,40,0.25)"; c.fillRect(ox + 56 * s, 70 * s, 9 * s, 8 * s);
    let pop = 0;
    for (let i = 0; i < g.length; i++) if (g[i]) { pop++; const x = i % GW, y = (i / GW) | 0; c.fillStyle = COLS[Math.min(5, Math.floor(Math.log2(1 + age[i])))]; c.beginPath(); c.arc(ox + (x + 0.5) * s, (y + 0.5) * s, s * 0.42, 0, 7); c.fill(); }
    st.hud.textContent = `generation ${gen} · ${pop} live cells`;
  }
  tree(); ready = true; draw();
  loop(st.box, (dt) => { if (run) { acc += dt * speed; while (acc >= 1) { stepLife(); acc -= 1; } } draw(); });
}
