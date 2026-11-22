// Kuramoto oscillators as tree lights. Each light has its own natural rhythm and is nudged towards the others:
//   dθ_i/dt = ω_i + K r sin(ψ − θ_i)   (everyone sees everyone), or K Σ_neighbours sin(θ_j − θ_i)/n_i (neighbours only).
// A light flashes as its phase passes zero. Above a critical coupling the lights fall into step.
import { C, el, shell, stage, bar, choice, button, scrub, loop, out, hint, rng } from "../toylib.js";
export function mount(host) {
  let ready = false;
  const w = shell(host), p = el("p"); w.append(p);
  const st = stage(w, 0.72, () => ready && place()), b = bar(w), o = out(w);
  hint(w, "Drag the coupling. Click the tree to scramble the lights.");
  const N = 160, R = rng(11), SIG = 0.6, BASE = 2 * Math.PI * 0.8;
  const om = [], th = [], pos = [], nbr = []; let mode = "all", hist = [];
  p.innerHTML = `Each light's own rhythm differs from the average by about 12% (spread σ = ${SIG} rad/s). Coupling strength <span id="k"></span>. Theory says they synchronise when K is above about <b>${(SIG * Math.sqrt(8 / Math.PI)).toFixed(2)}</b>.`;
  const K = scrub(p.querySelector("#k"), { value: 1.6, min: 0, max: 4, step: 0.05, px: 6, fmt: (v) => "K = " + v.toFixed(2) });
  const gauss = () => { let u = 0, v = 0; while (!u) u = R(); v = R(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
  for (let i = 0; i < N; i++) { om.push(BASE + SIG * gauss()); th.push(R() * 2 * Math.PI); }
  function place() { pos.length = 0; const W = st.W, H = st.H, top = 30, bot = H - 70; let i = 0;
    const r2 = rng(3); while (pos.length < N) { const y = top + (bot - top) * Math.sqrt(r2()), half = (y - top) / (bot - top) * W * 0.3, x = W / 2 + (r2() * 2 - 1) * half; pos.push([x, y]); }
    pos.sort((a, b) => a[1] - b[1]); nbr.length = 0; for (let i = 0; i < N; i++) { const d = pos.map(([x, y], j) => [(x - pos[i][0]) ** 2 + (y - pos[i][1]) ** 2, j]).sort((a, b) => a[0] - b[0]).slice(1, 7).map((q) => q[1]); nbr.push(d); } }
  choice(b, [["all", "Everyone sees everyone"], ["local", "Neighbours only"]], "all", (v) => (mode = v));
  button(b, "Scramble", () => scramble());
  function scramble() { for (let i = 0; i < N; i++) th[i] = R() * 2 * Math.PI; hist = []; }
  st.cv.addEventListener("click", scramble);
  let rr = 0;
  function step(dt) {
    const sub = 4, h = dt / sub;
    for (let s = 0; s < sub; s++) {
      let cx = 0, cy = 0; for (let i = 0; i < N; i++) { cx += Math.cos(th[i]); cy += Math.sin(th[i]); } cx /= N; cy /= N; rr = Math.hypot(cx, cy); const psi = Math.atan2(cy, cx);
      const d = new Float64Array(N);
      for (let i = 0; i < N; i++) { let f = 0; if (mode === "all") f = K.value * rr * Math.sin(psi - th[i]); else { for (const j of nbr[i]) f += Math.sin(th[j] - th[i]); f *= K.value / nbr[i].length * 1.5; } d[i] = om[i] + f; }
      for (let i = 0; i < N; i++) th[i] = (th[i] + d[i] * h) % (2 * Math.PI);
    }
    hist.push(rr); if (hist.length > 400) hist.shift();
  }
  function draw() {
    const c = st.ctx, W = st.W, H = st.H; c.fillStyle = C.deep; c.fillRect(0, 0, W, H);
    c.fillStyle = "#0e3b2c"; c.beginPath(); c.moveTo(W / 2, 18); c.lineTo(W / 2 + W * 0.31, H - 62); c.lineTo(W / 2 - W * 0.31, H - 62); c.closePath(); c.fill();
    c.fillStyle = "#4a2d1a"; c.fillRect(W / 2 - 14, H - 62, 28, 18);
    const cols = ["#ffcf5a", "#ff6b6b", "#7fd3ff", "#b6ff8a", "#ff9ff3"];
    pos.forEach(([x, y], i) => { const ph = ((th[i] % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI), br = Math.exp(-(((ph < Math.PI ? ph : 2 * Math.PI - ph) / 0.5) ** 2)), col = cols[i % 5];
      if (br > 0.05) { const g = c.createRadialGradient(x, y, 0, x, y, 12); g.addColorStop(0, col); g.addColorStop(1, "rgba(0,0,0,0)"); c.globalAlpha = br; c.fillStyle = g; c.beginPath(); c.arc(x, y, 12, 0, 7); c.fill(); }
      c.globalAlpha = 0.25 + 0.75 * br; c.fillStyle = col; c.beginPath(); c.arc(x, y, 2.6, 0, 7); c.fill(); c.globalAlpha = 1; });
    const gx = 14, gy = H - 40, gw = W - 28, gh = 30; c.strokeStyle = "rgba(255,255,255,.2)"; c.strokeRect(gx, gy, gw, gh); c.strokeStyle = C.gold; c.beginPath();
    hist.forEach((v, k) => { const x = gx + gw * k / 400, y = gy + gh * (1 - v); k ? c.lineTo(x, y) : c.moveTo(x, y); }); c.stroke();
    c.fillStyle = C.ice; c.font = "11px system-ui,sans-serif"; c.fillText("synchrony r", gx + 4, gy - 4);
    st.hud.textContent = `r = ${rr.toFixed(2)} (0 = random, 1 = all in step)`;
  }
  place(); ready = true;
  loop(st.box, (dt) => { step(dt); draw(); });
}
