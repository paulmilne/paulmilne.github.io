// The heat equation in a spherical "turkey": ∂T/∂t = α (∂²T/∂r² + (2/r) ∂T/∂r), with heat flowing in from the oven air
// through the surface (−k ∂T/∂r = h (T − T_oven) at r = R). Explicit finite differences; the whole cook is simulated
// when a number changes, then played back.
import { C, el, shell, stage, bar, button, scrub, loop, out, hint } from "../toylib.js";
const ALPHA = 1.35e-7, K = 0.48, RHO = 1050, HCONV = 18, DONE = 74;
export function mount(host) {
  let ready = false;
  const w = shell(host), p = el("p"); p.style.cssText = "font-size:15px;line-height:1.9"; w.append(p);
  const st = stage(w, 0.5, () => ready && draw()), b = bar(w), o = out(w); hint(w, "Drag the blue numbers. The cooking replays from the start each time.");
  p.innerHTML = `A <span id="m"></span> bird, straight from a fridge at <span id="t0"></span>, goes into an oven at <span id="to"></span>.`;
  const S = { m: scrub(p.querySelector("#m"), { value: 5, min: 1, max: 12, step: 0.5, px: 8, fmt: (v) => v.toFixed(1) + " kg", onchange: () => sim() }),
    t0: scrub(p.querySelector("#t0"), { value: 4, min: -18, max: 20, step: 1, px: 8, fmt: (v) => v + " °C", onchange: () => sim() }),
    to: scrub(p.querySelector("#to"), { value: 180, min: 120, max: 240, step: 5, px: 6, fmt: (v) => v + " °C", onchange: () => sim() }) };
  let frames = [], tDone = null, play = 0, R = 0;
  function sim() {
    R = Math.cbrt(3 * S.m.value / (4 * Math.PI * RHO)); const n = 40, dr = R / n, dt = 0.2 * dr * dr / ALPHA, Bi = HCONV * dr / K;
    let T = new Float64Array(n + 1).fill(S.t0.value), Tn = new Float64Array(n + 1); frames = []; tDone = null; let t = 0;
    while (t < 12 * 3600) { for (let i = 1; i < n; i++) { const r = i * dr; Tn[i] = T[i] + ALPHA * dt / (dr * dr) * (T[i + 1] - 2 * T[i] + T[i - 1] + (dr / r) * (T[i + 1] - T[i - 1])); }
      Tn[0] = T[0] + ALPHA * dt / (dr * dr) * 6 * (T[1] - T[0]); Tn[n] = (Tn[n - 1] + Bi * S.to.value) / (1 + Bi); Tn[n] = Math.min(Tn[n], 100); // a moist surface stays at or below 100 °C while water evaporates
      [T, Tn] = [Tn, T]; t += dt; if (frames.length === 0 || t - frames[frames.length - 1][0] >= 60) frames.push([t, Float64Array.from(T)]); if (tDone === null && T[0] >= DONE) tDone = t; if (tDone !== null && t > tDone + 1800) break; }
    play = 0; draw();
  }
  const col = (T) => { const f = Math.max(0, Math.min(1, (T - 0) / 100)); const a = [230, 150, 160], m = [235, 205, 175], z = [170, 110, 60]; const c = f < 0.74 ? a.map((v, i) => v + (m[i] - v) * f / 0.74) : m.map((v, i) => v + (z[i] - v) * (f - 0.74) / 0.26); return `rgb(${c.map(Math.round).join(",")})`; };
  function draw() {
    if (!frames.length) return; const c = st.ctx, W = st.W, H = st.H; c.fillStyle = C.night; c.fillRect(0, 0, W, H);
    const k = Math.max(0, Math.min(frames.length - 1, Math.floor(play))), [t, T] = frames[k], n = T.length - 1, cx = W * 0.22, cy = H / 2, RR = Math.min(W * 0.18, H * 0.42);
    for (let i = n; i >= 0; i--) { c.fillStyle = col(T[i]); c.beginPath(); c.arc(cx, cy, RR * (i + 0.5) / n, 0, 7); c.fill(); }
    c.strokeStyle = "rgba(0,0,0,.35)"; c.beginPath(); c.arc(cx, cy, RR, 0, 7); c.stroke(); c.fillStyle = "#fff"; c.font = "12px system-ui,sans-serif"; c.textAlign = "center"; c.fillText(`centre ${T[0].toFixed(0)} °C`, cx, cy + 4); c.fillText(`surface ${T[n].toFixed(0)} °C`, cx, cy + RR + 16); c.textAlign = "left";
    // centre and surface temperature over time
    const gx = W * 0.46, gy = 24, gw = W * 0.5, gh = H - 56, tm = frames[frames.length - 1][0], X = (s) => gx + gw * s / tm, Y = (v) => gy + gh * (1 - (v - Math.min(-20, S.t0.value)) / (110 - Math.min(-20, S.t0.value)));
    c.strokeStyle = "rgba(255,255,255,.25)"; c.strokeRect(gx, gy, gw, gh);
    c.strokeStyle = "rgba(255,207,90,.7)"; c.setLineDash([4, 4]); c.beginPath(); c.moveTo(gx, Y(DONE)); c.lineTo(gx + gw, Y(DONE)); c.stroke(); c.setLineDash([]); c.fillStyle = C.gold; c.fillText("safe: 74 °C at the centre", gx + 6, Y(DONE) - 5);
    for (const [idx, cl, lab] of [[n, "#ffa96b", "surface"], [0, "#7fd3ff", "centre"]]) { c.strokeStyle = cl; c.lineWidth = 2; c.beginPath(); for (let j = 0; j <= k; j++) { const [tt, TT] = frames[j]; j ? c.lineTo(X(tt), Y(TT[idx])) : c.moveTo(X(tt), Y(TT[idx])); } c.stroke(); }
    c.fillStyle = C.ice; for (let h = 0; h * 3600 <= tm; h++) c.fillText(h + " h", X(h * 3600) - 6, gy + gh + 14);
    const hm = (s) => `${Math.floor(s / 3600)} h ${Math.round(s % 3600 / 60)} min`;
    st.hud.textContent = `time in the oven: ${hm(t)}`;
    o.innerHTML = tDone ? `The centre reaches 74 °C after <b>${hm(tDone)}</b>. The model bird is a sphere of radius ${(100 * R).toFixed(1)} cm, so real birds, which are flatter and hollow, cook faster; what the model gets right is how the time scales with size.` : "Still not cooked after 12 hours!";
  }
  button(b, "Replay", () => { play = 0; });
  sim(); ready = true;
  loop(st.box, (dt) => { if (play < frames.length - 1) { play += dt * 40; draw(); } });
}
