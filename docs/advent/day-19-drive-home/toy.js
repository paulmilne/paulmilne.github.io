// The Nagel–Schreckenberg traffic model on a ring road of 200 cells. Each second every car:
// speeds up by 1 (to a limit of 5), slows to avoid the car ahead, randomly slows by 1 with probability p, then moves.
// Click the road to make the nearest driver tap the brakes. The space–time diagram on the right shows jams moving backwards.
import { C, el, shell, stage, bar, choice, scrub, loop, out, hint } from "../toylib.js";
export function mount(host) {
  let ready = false;
  const w = shell(host), p = el("p"), st = stage(w, 0.55, () => ready && draw()), b = bar(w); w.append(p); const o = out(w);
  hint(w, "Click the road to make a driver brake hard. Then watch where the jam goes.");
  const L = 200, VMAX = 5; let cars = [], hist = [], pr = 0.15, density = 0.18, acc = 0, flow = [], look = false;
  p.innerHTML = `Chance that a driver dawdles (slows for no reason) each second: <span id="p"></span>.`;
  scrub(p.querySelector("#p"), { value: pr, min: 0, max: 0.5, step: 0.01, px: 5, fmt: (v) => (100 * v).toFixed(0) + "%", onchange: (v) => (pr = v) });
  choice(b, [[0.08, "Quiet road"], [0.18, "Busy"], [0.3, "Rush hour"], [0.5, "Gridlock"]], 0.18, (v) => { density = v; reset(); });
  const b2 = bar(w); b2.append(el("span", null, "Drivers watch:&nbsp;"));
  choice(b2, [[false, "Only the car in front"], [true, "Two cars ahead (anticipation)"]], false, (v) => (look = v));
  w.insertBefore(b2, o);
  function reset() { const n = Math.round(L * density); cars = []; const used = new Set(); while (cars.length < n) { const x = (Math.random() * L) | 0; if (!used.has(x)) { used.add(x); cars.push({ x, v: 0, brake: 0 }); } } cars.sort((a, b2) => a.x - b2.x); hist = []; flow = []; }
  function step() {
    const n = cars.length; let moved = 0;
    for (let i = 0; i < n; i++) { const c = cars[i], nx = cars[(i + 1) % n], gap = (nx.x - c.x - 1 + L) % L;
      // with anticipation a driver also counts the distance the car in front is sure to cover this second
      // anticipation: the car ahead is sure to move at least min(its speed + 1, the limit, its own gap) − 1 this second
      // (it can dawdle by one at most), unless its driver is braking hard
      let eff = gap; if (look && !nx.brake) { const nn = cars[(i + 2) % n], gap2 = (nn.x - nx.x - 1 + L) % L; eff += Math.max(0, Math.min(gap2, nx.v + 1, VMAX) - 1); }
      c.v = Math.min(c.v + 1, VMAX); c.v = Math.min(c.v, eff); if (c.brake > 0) { c.v = 0; c.brake--; } else if (Math.random() < pr && c.v > 0) c.v--; }
    for (const c of cars) { c.x = (c.x + c.v) % L; moved += c.v; }
    cars.sort((a, b2) => a.x - b2.x);
    const row = new Int8Array(L).fill(-1); for (const c of cars) row[c.x] = c.v; hist.push(row); if (hist.length > 160) hist.shift();
    flow.push(moved / L); if (flow.length > 100) flow.shift();
  }
  function draw() {
    const c = st.ctx, W = st.W, H = st.H; c.fillStyle = C.night; c.fillRect(0, 0, W, H);
    const cx = W * 0.25, cy = H * 0.52, R = Math.min(W * 0.2, H * 0.4);
    c.strokeStyle = "#2b3d5c"; c.lineWidth = 22; c.beginPath(); c.arc(cx, cy, R, 0, 7); c.stroke(); c.strokeStyle = "rgba(255,255,255,.25)"; c.lineWidth = 1; c.setLineDash([6, 8]); c.beginPath(); c.arc(cx, cy, R, 0, 7); c.stroke(); c.setLineDash([]);
    for (const car of cars) { const a = 2 * Math.PI * car.x / L - Math.PI / 2, x = cx + R * Math.cos(a), y = cy + R * Math.sin(a), sp = car.v / VMAX;
      c.save(); c.translate(x, y); c.rotate(a + Math.PI / 2); c.fillStyle = car.brake ? "#ff2d2d" : `hsl(${10 + 110 * sp},80%,${50 + 10 * sp}%)`; c.fillRect(-4, -6, 8, 12);
      if (car.v === 0) { c.fillStyle = "#ff4d4d"; c.fillRect(-4, 5, 8, 2); } c.restore(); }
    c.fillStyle = C.ice; c.font = "11px system-ui,sans-serif"; c.textAlign = "center"; c.fillText("traffic flows clockwise", cx, cy + 4); c.textAlign = "left";
    // space-time diagram: position across, time down (newest at the bottom)
    const gx = W * 0.52, gy = 48, gw = W * 0.45, gh = H - 60, cw = gw / L, ch = gh / 160;
    c.fillStyle = "#06122a"; c.fillRect(gx, gy, gw, gh);
    hist.forEach((row, t) => { for (let x = 0; x < L; x++) if (row[x] >= 0) { const sp = row[x] / VMAX; c.fillStyle = `hsl(${10 + 110 * sp},80%,${45 + 15 * sp}%)`; c.fillRect(gx + x * cw, gy + t * ch, Math.max(1, cw), Math.max(1, ch)); } });
    c.fillStyle = C.ice; c.fillText("road position →", gx, gy - 6); c.fillText("time ↓", gx + gw - 40, gy - 6);
    const q = flow.length ? flow.reduce((a, b2) => a + b2, 0) / flow.length : 0, vbar = cars.length ? cars.reduce((a, b2) => a + b2.v, 0) / cars.length : 0;
    st.hud.textContent = `${cars.length} cars · average speed ${(vbar / VMAX * 100).toFixed(0)}% of the limit · ${q.toFixed(2)} cars pass each point per second`;
  }
  st.cv.addEventListener("click", (e) => { const [px, py] = st.pos(e), cx = st.W * 0.25, cy = st.H * 0.52; let a = Math.atan2(py - cy, px - cx) + Math.PI / 2; if (a < 0) a += 2 * Math.PI; const x = a / (2 * Math.PI) * L;
    let best = null, bd = 1e9; for (const c of cars) { const d = Math.min(Math.abs(c.x - x), L - Math.abs(c.x - x)); if (d < bd) { bd = d; best = c; } } if (best) best.brake = 3; });
  reset(); ready = true;
  loop(st.box, (dt) => { acc += dt * 6; while (acc >= 1) { step(); acc -= 1; } draw(); });
}
