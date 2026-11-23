// Diffusion-limited aggregation: particles wander at random until they touch the crystal, then stick.
// Tips catch wanderers before they reach the hollows, so the growth branches into a fractal. Click to add seeds.
import { C, el, shell, stage, bar, button, choice, loop, out, hint, scrub } from "../toylib.js";
export function mount(host) {
  let ready = false;
  const w = shell(host), p = el("p"), st = stage(w, 0.62, () => {}), b = bar(w); w.append(p); const o = out(w);
  hint(w, "Click on the glass to plant a new seed of ice. Frost also creeps in from the bottom edge of the window. The brightest crystals are the newest.");
  const GW = 480, GH = 300, N = GW * GH, FRESH = 400;
  let colTop = new Int32Array(GW).fill(GH), grid = new Uint8Array(N), count = 0, stick = 1, maxY = GH, rmax = 0, seeds = 0, fresh = [];
  p.innerHTML = `Chance that a wandering particle sticks when it touches the frost: <span id="s"></span>.`;
  scrub(p.querySelector("#s"), { value: 1, min: 0.02, max: 1, step: 0.02, px: 5, fmt: (v) => (100 * v).toFixed(0) + "%", onchange: (v) => (stick = v) });
  let source = "edge";
  choice(b, [["edge", "Frost from the window edge"], ["point", "A single seed in the middle"]], "edge", (v) => { source = v; reset(); });
  button(b, "Melt", () => reset());

  // crisp layer at grid resolution, plus a quarter-size copy that is smoothed when scaled up to make a soft glow
  const off = document.createElement("canvas"); off.width = GW; off.height = GH; const oc = off.getContext("2d");
  const glow = document.createElement("canvas"); glow.width = GW >> 2; glow.height = GH >> 2; const gc = glow.getContext("2d");
  let img = oc.createImageData(GW, GH);
  const cx = GW >> 1, cy = GH >> 1;
  function paint(i, r, g, b) { const k = i * 4; img.data[k] = r; img.data[k + 1] = g; img.data[k + 2] = b; img.data[k + 3] = 255; }
  function settle(i) { // colour a particle once it is no longer fresh: older frost is bluer, later frost paler
    const t = Math.min(1, count / 25000); paint(i, 120 + 100 * t, 185 + 55 * t, 245); }
  function setCell(i) {
    count++; grid[i] = 1; const x = i % GW, y = (i / GW) | 0; if (y < maxY) maxY = y; if (y < colTop[x]) colTop[x] = y;
    const r = Math.hypot(x - cx, y - cy); if (source === "point" && r > rmax) rmax = r;
    paint(i, 255, 255, 255); fresh.push(i); if (fresh.length > FRESH) settle(fresh.shift());
  }
  function reset() {
    grid = new Uint8Array(N); colTop.fill(GH); count = 0; img = oc.createImageData(GW, GH); maxY = GH; rmax = 0; seeds = 0; fresh = []; misses = 0;
    if (source === "edge") { for (let x = 0; x < GW; x++) setCell((GH - 1) * GW + x); fresh.forEach(settle); fresh = []; }
    else setCell(cy * GW + cx);
  }
  const nb = (i, x, y) => (x > 0 && grid[i - 1]) || (x < GW - 1 && grid[i + 1]) || (y > 0 && grid[i - GW]) || (y < GH - 1 && grid[i + GW]);
  // Stop only when there is no sensible room left: the single crystal reaches the edge of the glass, or the frost is dense.
  let misses = 0;
  // Stop only when there is no room left: no clear glass to start from, or the single crystal reaches the edge of the glass.
  const crowded = () => misses > 20000 || count > N * 0.4;
  const full = () => crowded() || (source === "point" && !seeds && rmax > Math.min(cx, cy) - 6);
  const why = () => crowded() ? "frost reaches the top all the way across" : "the crystal has reached the edge of the glass";

  function walk() {
    let x, y, kill2 = Infinity, top = -1;
    if (seeds) { x = (Math.random() * GW) | 0; y = (Math.random() * GH) | 0; if (grid[y * GW + x]) return; }
    else if (source === "edge" && maxY > 8) { x = (Math.random() * GW) | 0; y = Math.max(0, maxY - 6); top = Math.max(0, maxY - 30); }
    else if (source === "edge") {
      // Once the tallest branch reaches the top, release each particle a little above the frost in its own part of
      // the window, so the gaps between the tall branches keep filling with branches of their own.
      x = (Math.random() * GW) | 0; let lt = GH; for (let d = -12; d <= 12; d++) lt = Math.min(lt, colTop[(x + d + GW) % GW]);
      if (lt < 10) { misses++; return; } misses = 0; y = lt - 8; top = Math.max(0, lt - 30); }
    else { // launch on a circle just outside the cluster; give up on walkers that stray far away
      const a = Math.random() * 2 * Math.PI, R = rmax + 6; x = Math.round(cx + R * Math.cos(a)); y = Math.round(cy + R * Math.sin(a));
      kill2 = (2 * rmax + 30) ** 2; }
    for (let s = 0; s < 40000; s++) {
      const r = (Math.random() * 4) | 0; if (r === 0) x++; else if (r === 1) x--; else if (r === 2) y++; else y--;
      if (x < 0) x = GW - 1; else if (x >= GW) x = 0;
      if (y < 0) y = 0; else if (y >= GH) y = GH - 1;
      if (y < top) return;                                            // wandered off upwards: relaunch near the frost
      if ((x - cx) ** 2 + (y - cy) ** 2 > kill2) return;               // wandered off outwards
      const i = y * GW + x; if (grid[i]) return;
      if (nb(i, x, y) && Math.random() < stick) { setCell(i); return; }
    }
  }
  st.cv.addEventListener("click", (e) => { const [px, py] = st.pos(e), x = Math.floor(px / st.W * GW), y = Math.floor(py / st.H * GH);
    if (x >= 0 && y >= 0 && x < GW && y < GH) { setCell(y * GW + x); seeds++; } });

  function draw() {
    oc.putImageData(img, 0, 0); gc.clearRect(0, 0, glow.width, glow.height); gc.imageSmoothingEnabled = true; gc.drawImage(off, 0, 0, glow.width, glow.height);
    const c = st.ctx; c.fillStyle = "#0a1a33"; c.fillRect(0, 0, st.W, st.H);
    const g = c.createRadialGradient(st.W * 0.7, st.H * 0.2, 10, st.W * 0.7, st.H * 0.2, st.W * 0.8);
    g.addColorStop(0, "rgba(255,200,120,0.18)"); g.addColorStop(1, "rgba(255,200,120,0)"); c.fillStyle = g; c.fillRect(0, 0, st.W, st.H);
    c.save(); c.globalCompositeOperation = "lighter"; c.globalAlpha = 0.55; c.imageSmoothingEnabled = true; c.imageSmoothingQuality = "high";
    c.drawImage(glow, 0, 0, st.W, st.H); c.restore();                  // soft halo
    c.imageSmoothingEnabled = true; c.drawImage(off, 0, 0, st.W, st.H); // the crystals themselves
    c.strokeStyle = "#5a3d24"; c.lineWidth = 10; c.strokeRect(0, 0, st.W, st.H);
    st.hud.textContent = `${count.toLocaleString()} ice particles${full() ? " · stopped: " + why() : ""}`;
  }
  reset(); ready = true;
  // spend a fixed slice of each frame on walkers, so growth is as fast as the machine allows without dropping frames
  loop(st.box, () => { const t0 = performance.now(); while (!full() && performance.now() - t0 < 9) walk(); draw(); });
}
