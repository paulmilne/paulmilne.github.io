// Gray–Scott reaction–diffusion. Chemical U is fed in at rate F; V converts U to more V (U + 2V -> 3V) and decays at rate F + k.
// U spreads twice as fast as V. Depending on F and k the result is spots, stripes, mazes or coral. Paint V with the pointer.
import { C, el, shell, stage, bar, button, choice, loop, out, hint, scrub } from "../toylib.js";
// Each preset: id, label, feed F, kill k, and how to seed it. Stripes grow outwards from a single line; from scattered
// drops the same parameters give a labyrinth instead.
const PRE = [["spots", "Spots", 0.0367, 0.0649, "dots"], ["stripes", "Stripes", 0.042, 0.059, "line"], ["maze", "Maze", 0.029, 0.057, "dots"], ["coral", "Coral", 0.0545, 0.062, "dots"], ["worms", "Worms", 0.058, 0.065, "dots"]];
const PAL = { fur: [[60, 38, 22], [214, 186, 140]], frost: [[11, 29, 58], [220, 236, 255]], festive: [[120, 18, 30], [250, 232, 200]] };
export function mount(host) {
  let ready = false;
  const w = shell(host), p = el("p"); const st = stage(w, 0.6, () => ready && draw()), b1 = bar(w), b2 = bar(w); w.append(p); const o = out(w);
  hint(w, "Draw on the picture to add chemical V. Each preset is a different pair of feed and kill rates. Stripes start from a single line across the middle and spread outwards; the others start from scattered drops.");
  const GW = 200, GH = 120, N = GW * GH; let U = new Float32Array(N).fill(1), V = new Float32Array(N), U2 = new Float32Array(N), V2 = new Float32Array(N);
  const P = { F: 0.0367, k: 0.0649 }; let pal = "fur", run = true;
  p.innerHTML = `Feed rate <span id="f"></span>, kill rate <span id="k"></span>.`;
  const sf = scrub(p.querySelector("#f"), { value: P.F, min: 0.01, max: 0.1, step: 0.0005, px: 4, fmt: (v) => "F = " + v.toFixed(4), onchange: (v) => (P.F = v) });
  const sk = scrub(p.querySelector("#k"), { value: P.k, min: 0.04, max: 0.075, step: 0.0005, px: 4, fmt: (v) => "k = " + v.toFixed(4), onchange: (v) => (P.k = v) });
  let how = "dots";
  choice(b1, PRE.map(([id, t]) => [id, t]), "spots", (v) => { const q = PRE.find((x) => x[0] === v); P.F = q[2]; P.k = q[3]; how = q[4]; sf.set(q[2]); sk.set(q[3]); seed(); });
  b2.append(el("span", null, "Coat:&nbsp;")); choice(b2, [["fur", "Reindeer"], ["frost", "Frost"], ["festive", "Festive"]], "fur", (v) => (pal = v));
  button(b2, "Reseed", () => seed()); button(b2, "Clear", () => { U.fill(1); V.fill(0); });
  function seed() { U.fill(1); V.fill(0);
    if (how === "line") { for (let x = 0; x < GW; x++) for (let y = (GH >> 1) - 2; y <= (GH >> 1) + 2; y++) { const i = y * GW + x; U[i] = 0.5; V[i] = 0.25 + 0.05 * Math.random(); } return; }
    for (let s = 0; s < 18; s++) { const cx = 10 + Math.random() * (GW - 20), cy = 10 + Math.random() * (GH - 20); dab(cx, cy, 4); } }
  function dab(cx, cy, r) { for (let y = -r; y <= r; y++) for (let x = -r; x <= r; x++) if (x * x + y * y <= r * r) { const X = Math.round(cx + x), Y = Math.round(cy + y); if (X >= 0 && Y >= 0 && X < GW && Y < GH) { const i = Y * GW + X; U[i] = 0.5; V[i] = 0.25 + 0.05 * Math.random(); } } }
  function step() {
    const F = P.F, K = P.k;
    for (let y = 0; y < GH; y++) { const ym = ((y - 1 + GH) % GH) * GW, yp = ((y + 1) % GH) * GW, y0 = y * GW;
      for (let x = 0; x < GW; x++) { const xm = (x - 1 + GW) % GW, xp = (x + 1) % GW, i = y0 + x, u = U[i], v = V[i];
        const lu = 0.2 * (U[y0 + xm] + U[y0 + xp] + U[ym + x] + U[yp + x]) + 0.05 * (U[ym + xm] + U[ym + xp] + U[yp + xm] + U[yp + xp]) - u;
        const lv = 0.2 * (V[y0 + xm] + V[y0 + xp] + V[ym + x] + V[yp + x]) + 0.05 * (V[ym + xm] + V[ym + xp] + V[yp + xm] + V[yp + xp]) - v;
        const uvv = u * v * v; U2[i] = u + (1.0 * lu - uvv + F * (1 - u)); V2[i] = v + (0.5 * lv + uvv - (F + K) * v); } }
    [U, U2] = [U2, U]; [V, V2] = [V2, V];
  }
  const off = document.createElement("canvas"); off.width = GW; off.height = GH; const oc = off.getContext("2d"), img = oc.createImageData(GW, GH);
  function draw() { const d = img.data, [a, bb] = PAL[pal];
    for (let i = 0; i < N; i++) { const t = Math.max(0, Math.min(1, (U[i] - V[i] - 0.1) / 0.8)); d[4 * i] = a[0] + (bb[0] - a[0]) * t; d[4 * i + 1] = a[1] + (bb[1] - a[1]) * t; d[4 * i + 2] = a[2] + (bb[2] - a[2]) * t; d[4 * i + 3] = 255; }
    oc.putImageData(img, 0, 0); const c = st.ctx; c.imageSmoothingEnabled = true; c.drawImage(off, 0, 0, st.W, st.H); }
  let down = false; const paint = (e) => { const [x, y] = st.pos(e); dab(x / st.W * GW, y / st.H * GH, 3); };
  st.cv.addEventListener("pointerdown", (e) => { down = true; st.cv.setPointerCapture(e.pointerId); paint(e); });
  st.cv.addEventListener("pointermove", (e) => down && paint(e)); st.cv.addEventListener("pointerup", () => (down = false));
  seed(); ready = true;
  loop(st.box, () => { for (let s = 0; s < 14; s++) step(); draw(); });
}
