// Diffusion-limited aggregation: particles wander at random until they touch the crystal, then stick.
// Tips catch wanderers before they reach the hollows, so the growth branches into a fractal. Click to add seeds.
import { C, el, shell, stage, bar, button, choice, loop, out, hint, scrub } from "../toylib.js";
export function mount(host) {
  let ready = false;
  const w = shell(host), p = el("p"), st = stage(w, 0.62, () => ready && (dirtyAll = true)), b = bar(w); w.append(p); const o = out(w);
  hint(w, "Click on the glass to plant a new seed of ice. Frost also creeps in from the bottom edge of the window.");
  const GW = 320, GH = 200, N = GW * GH; let grid = new Int32Array(N), count = 0, stick = 1, maxY = GH, dirtyAll = true;
  p.innerHTML = `Chance that a wandering particle sticks when it touches the frost: <span id="s"></span>.`;
  const ss = scrub(p.querySelector("#s"), { value: 1, min: 0.02, max: 1, step: 0.02, px: 5, fmt: (v) => (100 * v).toFixed(0) + "%", onchange: (v) => (stick = v) });
  let source = "edge";
  choice(b, [["edge", "Frost from the window edge"], ["point", "A single seed in the middle"]], "edge", (v) => { source = v; reset(); });
  button(b, "Melt", () => reset());
  const off = document.createElement("canvas"); off.width = GW; off.height = GH; const oc = off.getContext("2d"); let img = oc.createImageData(GW, GH);
  function setCell(i) { count++; grid[i] = count; const y = (i / GW) | 0; if (y < maxY) maxY = y; const t = Math.min(1, count / 9000), k = i * 4; img.data[k] = 160 + 95 * t; img.data[k + 1] = 205 + 50 * t; img.data[k + 2] = 255; img.data[k + 3] = 255; }
  function reset() { grid = new Int32Array(N); count = 0; img = oc.createImageData(GW, GH); maxY = GH;
    if (source === "edge") for (let x = 0; x < GW; x++) setCell((GH - 1) * GW + x); else setCell((GH >> 1) * GW + (GW >> 1)); dirtyAll = true; }
  const nb = (i) => { const x = i % GW, y = (i / GW) | 0; return (x > 0 && grid[i - 1]) || (x < GW - 1 && grid[i + 1]) || (y > 0 && grid[i - GW]) || (y < GH - 1 && grid[i + GW]); };
  let seeds = [];
  function walk() {
    // launch just above the highest frost (or round the bounding box of the seeds), then random-walk
    let x, y;
    if (source === "edge" && !seeds.length) { x = (Math.random() * GW) | 0; y = Math.max(0, maxY - 12); }
    else { x = (Math.random() * GW) | 0; y = (Math.random() * GH) | 0; if (grid[y * GW + x]) return; }
    for (let s = 0; s < 20000; s++) {
      const r = (Math.random() * 4) | 0; if (r === 0) x++; else if (r === 1) x--; else if (r === 2) y++; else y--;
      if (x < 0) x = GW - 1; if (x >= GW) x = 0; if (y < 0) y = 0; if (y >= GH) y = GH - 1;
      const i = y * GW + x; if (grid[i]) { return; }
      if (nb(i) && Math.random() < stick) { setCell(i); return; }
    }
  }
  st.cv.addEventListener("click", (e) => { const [px, py] = st.pos(e), x = Math.floor(px / st.W * GW), y = Math.floor(py / st.H * GH); if (x >= 0 && y >= 0 && x < GW && y < GH) { setCell(y * GW + x); seeds.push(1); } });
  function draw() { oc.putImageData(img, 0, 0); const c = st.ctx; c.fillStyle = "#0a1a33"; c.fillRect(0, 0, st.W, st.H);
    const g = c.createRadialGradient(st.W * 0.7, st.H * 0.2, 10, st.W * 0.7, st.H * 0.2, st.W * 0.8); g.addColorStop(0, "rgba(255,200,120,0.18)"); g.addColorStop(1, "rgba(255,200,120,0)"); c.fillStyle = g; c.fillRect(0, 0, st.W, st.H);
    c.imageSmoothingEnabled = false; c.drawImage(off, 0, 0, st.W, st.H); c.strokeStyle = "#5a3d24"; c.lineWidth = 10; c.strokeRect(0, 0, st.W, st.H);
    st.hud.textContent = `${count.toLocaleString()} ice particles`; }
  reset(); ready = true;
  loop(st.box, () => { const target = source === "edge" && !seeds.length ? 40 : 25; for (let k = 0; k < target; k++) { if (maxY < 3 || count > N * 0.35) break; walk(); } draw(); });
}
