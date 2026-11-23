// Reiter's (2005) hexagonal cellular automaton for snow crystals.
// Each cell holds an amount of water s. A cell is "receptive" if it is frozen (s >= 1) or touches a frozen cell.
// Receptive cells keep their water and gain gamma from the air; the rest share theirs with their neighbours (diffusion).
import { C, el, shell, stage, bar, button, scrub, loop, out, hint } from "../toylib.js";
const PRESETS = [["Branched star", 0.5, 0.0005], ["Stellar dendrite", 0.4, 0.001], ["Sectored plate", 0.65, 0.0001], ["Hexagonal plate", 0.95, 0], ["Broad arms", 0.8, 0.002]];
export function mount(host) {
  let ready = false; const w = shell(host), st = stage(w, 0.75, () => ready && draw()), b = bar(w), p = el("p"), o = out(w);
  w.insertBefore(p, b.nextSibling);
  hint(w, "Drag the blue numbers to change the weather while the crystal grows: raising β is like the crystal falling into more humid air, and the background brightens to show it. A preset, or a click on the picture, starts a new crystal.");
  const N = 161, R0 = 78, idx = (q, r) => q * N + r, cx = 80, cy = 80; // axial coordinates (q, r) in an N x N array
  let s, nb, inside, steps = 0, frozenCount = 0, maxR = 0;
  const P = { beta: 0.5, gamma: 0.0005 };
  p.innerHTML = `Background vapour <span id="b"></span>, vapour added to the growing crystal each step <span id="g"></span>. Diffusion α = 1.`;
  // Changing β means the crystal has drifted into air of different humidity: shift the vapour in all the open air at once,
  // rather than only at the edge of the box, where the change would take thousands of steps to diffuse in.
  const sb = scrub(p.querySelector("#b"), { value: P.beta, min: 0.3, max: 0.95, step: 0.01, fmt: (v) => "β = " + v.toFixed(2), onchange: (v) => {
    const d = v - P.beta; P.beta = v; if (s) for (let i = 0; i < N * N; i++) if (s[i] < 1) s[i] = Math.max(0, s[i] + d); draw(); } });
  const sg = scrub(p.querySelector("#g"), { value: P.gamma, min: 0, max: 0.01, step: 0.0001, px: 4, fmt: (v) => "γ = " + v.toFixed(4), onchange: (v) => { P.gamma = v; } });
  PRESETS.forEach(([t, be, ga]) => button(b, t, () => { P.beta = be; P.gamma = ga; sb.set(be); sg.set(ga); reset(); }));
  const pause = button(b, "Pause", () => { run = !run; pause.textContent = run ? "Pause" : "Grow"; });
  let run = true;
  // neighbours of each cell in the hexagonal lattice (6 directions in axial coordinates)
  const D = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, -1], [-1, 1]];
  nb = new Int32Array(N * N * 6); inside = new Uint8Array(N * N);
  for (let q = 0; q < N; q++) for (let r = 0; r < N; r++) { const i = idx(q, r), dq = q - cx, dr = r - cy, ds = -dq - dr;
    inside[i] = Math.max(Math.abs(dq), Math.abs(dr), Math.abs(ds)) < R0 ? 1 : 0;
    D.forEach(([a, c], k) => { const qq = q + a, rr = r + c; nb[i * 6 + k] = qq >= 0 && rr >= 0 && qq < N && rr < N ? idx(qq, rr) : -1; }); }
  let u = new Float64Array(N * N), v = new Float64Array(N * N), rec = new Uint8Array(N * N), un = new Float64Array(N * N);
  function reset() { s = new Float64Array(N * N).fill(P.beta); s[idx(cx, cy)] = 1; steps = 0; frozenCount = 1; maxR = 0; }
  function step() {
    for (let i = 0; i < N * N; i++) { if (!inside[i]) { rec[i] = 0; continue; } let r = s[i] >= 1; if (!r) for (let k = 0; k < 6; k++) { const j = nb[i * 6 + k]; if (j >= 0 && s[j] >= 1) { r = true; break; } } rec[i] = r ? 1 : 0; }
    for (let i = 0; i < N * N; i++) { if (rec[i]) { v[i] = s[i] + P.gamma; u[i] = 0; } else { v[i] = 0; u[i] = inside[i] ? s[i] : P.beta; } }
    for (let i = 0; i < N * N; i++) { if (!inside[i]) { un[i] = P.beta; continue; } let sum = 0; for (let k = 0; k < 6; k++) { const j = nb[i * 6 + k]; sum += j >= 0 ? u[j] : P.beta; } un[i] = u[i] + (sum / 6 - u[i]) / 2; }
    let f = 0, mr = 0; for (let i = 0; i < N * N; i++) { s[i] = inside[i] ? un[i] + v[i] : P.beta; if (s[i] >= 1) { f++; const q = (i / N) | 0, r = i % N, dq = q - cx, dr = r - cy; mr = Math.max(mr, Math.max(Math.abs(dq), Math.abs(dr), Math.abs(dq + dr))); } }
    frozenCount = f; maxR = mr; steps++;
  }
  // pixel -> cell lookup, rebuilt when the canvas size changes
  let map = null, img = null, mw = 0, mh = 0;
  function build() { mw = Math.min(520, Math.round(st.H * 0.98)); mh = mw; map = new Int32Array(mw * mh).fill(-1); img = new ImageData(mw, mh);
    const sc = (R0 * 1.75) / (mw / 2); for (let y = 0; y < mh; y++) for (let x = 0; x < mw; x++) { const X = (x - mw / 2) * sc, Y = (y - mh / 2) * sc;
      // pixel to axial (pointy-top hexagons of unit size), then round to the nearest hexagon
      let q = (Math.sqrt(3) / 3 * X - Y / 3), r = (2 / 3) * Y, ss = -q - r; let rq = Math.round(q), rr = Math.round(r), rs = Math.round(ss);
      const dq = Math.abs(rq - q), dr = Math.abs(rr - r), ds = Math.abs(rs - ss); if (dq > dr && dq > ds) rq = -rr - rs; else if (dr > ds) rr = -rq - rs;
      const Q = rq + cx, Rr = rr + cy; if (Q >= 0 && Rr >= 0 && Q < N && Rr < N && inside[idx(Q, Rr)]) map[y * mw + x] = idx(Q, Rr); } }
  const off = document.createElement("canvas");
  function draw() {
    if (!s) return; if (!map || mw !== Math.min(520, Math.round(st.H * 0.98))) { build(); off.width = mw; off.height = mh; }
    const d = img.data;
    for (let k = 0; k < mw * mh; k++) { const i = map[k], o4 = k * 4; if (i < 0) { d[o4] = 11; d[o4 + 1] = 29; d[o4 + 2] = 58; d[o4 + 3] = 255; continue; }
      const x = s[i]; if (x >= 1) { const t = Math.min(1, (x - 1) * 1.6); d[o4] = 150 + 105 * t; d[o4 + 1] = 200 + 55 * t; d[o4 + 2] = 255; } else { const t = Math.max(0, Math.min(1, (x - 0.15) / 0.85)); /* fixed scale: more humid air looks brighter */ d[o4] = 11 + 25 * t; d[o4 + 1] = 29 + 40 * t; d[o4 + 2] = 58 + 70 * t; } d[o4 + 3] = 255; }
    off.getContext("2d").putImageData(img, 0, 0);
    const c = st.ctx; c.fillStyle = C.night; c.fillRect(0, 0, st.W, st.H); c.imageSmoothingEnabled = true; c.drawImage(off, (st.W - mw) / 2, (st.H - mh) / 2);
    st.hud.textContent = `step ${steps} · ${frozenCount.toLocaleString()} frozen cells`;
  }
  st.cv.addEventListener("click", reset);
  reset(); ready = true;
  loop(st.box, () => { if (run && maxR < R0 - 3) for (let k = 0; k < 12; k++) step(); draw();
    o.innerHTML = maxR >= R0 - 3 ? "The crystal has reached the edge of the box. Click the picture or pick a preset to grow another." : ""; });
}
