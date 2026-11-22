// Vogel's model of a sunflower head: seed n sits at radius c*sqrt(n) and angle n*alpha.
// Drag left and right on the picture to change alpha; colour the seeds by n mod k to reveal k spirals.
import { C, el, shell, stage, bar, button, choice, out, hint } from "../toylib.js";
const PHI = (1 + Math.sqrt(5)) / 2, GOLD = 1 - 1 / PHI; // golden angle as a fraction of a turn, 0.381966...
export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.7, () => ready && draw()), b1 = bar(w), b2 = bar(w), o = out(w);
  hint(w, "Drag left or right across the picture to turn the angle between seeds, slowly near the golden angle.");
  let alpha = GOLD, N = 900, mod = 0, x0 = null, a0 = 0;
  const PRE = [[GOLD, "Golden angle 137.51°"], [137 / 360, "137°"], [138 / 360, "138°"], [2 / 5, "2/5 turn"], [Math.SQRT2 - 1, "√2 − 1"], [1 / 3, "1/3 turn"]];
  PRE.forEach(([a, t]) => button(b1, t, () => { alpha = a; draw(); }));
  b2.append(el("span", null, "Colour by seed number modulo:&nbsp;"));
  choice(b2, [[0, "none"], [8, "8"], [13, "13"], [21, "21"], [34, "34"], [55, "55"]], 0, (v) => { mod = v; draw(); });
  function contfrac(x, n = 6) { const a = []; for (let i = 0; i < n; i++) { const k = Math.floor(x); a.push(k); x = x - k; if (x < 1e-9) break; x = 1 / x; } return a; }
  function draw() {
    const c = st.ctx, W = st.W, H = st.H, R = H * 0.47, s = R / Math.sqrt(N); c.fillStyle = C.night; c.fillRect(0, 0, W, H);
    const rank = {}; if (mod) [...Array(mod).keys()].sort((a, b) => ((a * alpha) % 1) - ((b * alpha) % 1)).forEach((j, k) => (rank[j] = k));
    for (let n = 1; n <= N; n++) { const r = s * Math.sqrt(n), th = 2 * Math.PI * n * alpha, x = W / 2 + r * Math.cos(th), y = H / 2 + r * Math.sin(th);
      const sz = 1.2 + 2.6 * Math.sqrt(n / N), hue = 40 + 20 * (n / N), k = mod ? rank[n % mod] : 0;
      c.fillStyle = mod ? (k === 0 ? C.red : k % 2 ? C.gold : "#5b8fd9") : `hsl(${hue},85%,${55 + 15 * (1 - n / N)}%)`; c.beginPath(); c.arc(x, y, sz, 0, 7); c.fill(); }
    const deg = (alpha * 360).toFixed(3), cf = contfrac(alpha);
    st.hud.textContent = `angle between seeds ${deg}° = ${alpha.toFixed(6)} turn`;
    const near = Math.abs(alpha - GOLD) < 2e-4;
    o.innerHTML = `Continued fraction of the angle: [${cf.join("; ")}${cf.length >= 6 ? "; …" : ""}]. ` + (near ? "<b>The golden angle</b>: all 1s after the first terms, the hardest number to approximate by fractions, so no seed ever lines up with another." : cf.some((k, i) => i > 0 && k > 8) ? "A large term means the angle is close to a simple fraction, so the seeds bunch into straight spokes." : "");
  }
  st.cv.addEventListener("pointerdown", (e) => { x0 = e.clientX; a0 = alpha; st.cv.setPointerCapture(e.pointerId); });
  st.cv.addEventListener("pointermove", (e) => { if (x0 == null) return; alpha = ((a0 + (e.clientX - x0) * 0.00004) % 1 + 1) % 1; draw(); });
  st.cv.addEventListener("pointerup", () => (x0 = null));
  ready = true; draw();
}
