// Jupiter and Saturn seen from Earth in 7 BC (and, for comparison, in 2020). Positions were computed with Meeus's truncated
// VSOP87 theory (src/advent_star.py). Drag along the timeline to move through the months; the planets trace their loops
// against the stars of Pisces (or Capricornus in 2020) and pass each other three times in 7 BC.
import { C, el, shell, stage, bar, button, choice, loop, out, hint } from "../toylib.js";
import { STAR } from "./star_data.js";
const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
function cal(jd) { const Z = Math.floor(jd + 0.5); let A = Z; if (Z >= 2299161) { const a = Math.floor((Z - 1867216.25) / 36524.25); A = Z + 1 + a - Math.floor(a / 4); }
  const B = A + 1524, Cc = Math.floor((B - 122.1) / 365.25), D = Math.floor(365.25 * Cc), E = Math.floor((B - D) / 30.6001), day = B - D - Math.floor(30.6001 * E), m = E < 14 ? E - 1 : E - 13, y = m > 2 ? Cc - 4716 : Cc - 4715;
  return [y, m, day]; }
const fmt = (jd) => { const [y, m, d] = cal(jd); return `${d} ${MONTHS[m - 1]} ${y > 0 ? y : (1 - y) + " BC"}`; };
export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.62, () => ready && draw()), b = bar(w), o = out(w);
  hint(w, "Drag along the timeline at the bottom, or press Play. Gold marks are the dates when the two planets pass each other.");
  let era = "bc", k = 0, playing = false, acc = 0;
  choice(b, [["bc", "7 BC: the triple conjunction"], ["ad", "2020: the Great Conjunction"]], "bc", (v) => { era = v; k = 0; draw(); });
  const pb = button(b, "Play", () => { playing = !playing; pb.textContent = playing ? "Pause" : "Play"; }, "go");
  const conj = () => { const R = STAR[era].rows, res = []; for (let i = 1; i < R.length; i++) { const d1 = ((R[i - 1][0] - R[i - 1][2] + 540) % 360) - 180, d2 = ((R[i][0] - R[i][2] + 540) % 360) - 180; if (d1 * d2 < 0 && Math.abs(d1) < 10) res.push(Math.abs(d1) < Math.abs(d2) ? i - 1 : i); } return res; };
  const TL = () => [40, st.W - 40, st.H - 26];
  function draw() {
    const R = STAR[era].rows, c = st.ctx, W = st.W, H = st.H, [t0, t1, ty] = TL(); c.fillStyle = "#050c1d"; c.fillRect(0, 0, W, H);
    const cj = conj(), lonC = R[cj[Math.floor(cj.length / 2)] ?? 0][0], latC = R[cj[0] ?? 0][1], span = era === "bc" ? 11 : 26, ppd = W * 0.45 / span, X = (lon) => W / 2 - (((lon - lonC + 540) % 360) - 180) * ppd, Y = (lat) => H * 0.45 - (lat - latC) * ppd;
    for (let s = 0; s < 140; s++) { const x = (Math.sin(s * 12.9898) * 43758.5453 % 1 + 1) % 1 * W, y = (Math.sin(s * 78.233) * 12345.678 % 1 + 1) % 1 * (H - 60); c.fillStyle = `rgba(255,255,255,${0.2 + 0.5 * ((s * 7) % 10) / 10})`; c.fillRect(x, y, 1.4, 1.4); }
    c.strokeStyle = "rgba(255,207,90,.15)"; c.setLineDash([4, 6]); c.beginPath(); c.moveTo(0, Y(0)); c.lineTo(W, Y(0)); c.stroke(); c.setLineDash([]); c.fillStyle = "rgba(255,207,90,.5)"; c.font = "11px system-ui"; c.fillText("ecliptic", 8, Y(0) - 4);
    c.fillStyle = "rgba(207,230,255,.45)"; c.fillText(era === "bc" ? "PISCES" : "CAPRICORNUS / SAGITTARIUS", W / 2 - 40, H * 0.12);
    for (const [idx, col] of [[0, "rgba(255,200,140,.35)"], [2, "rgba(200,220,255,.35)"]]) { c.strokeStyle = col; c.lineWidth = 1.5; c.beginPath(); R.forEach((r, i) => { const x = X(r[idx]), y = Y(r[idx + 1]); i ? c.lineTo(x, y) : c.moveTo(x, y); }); c.stroke(); }
    const r = R[k], jd = STAR[era].jd0 + k;
    const glow = (x, y, rad, col) => { const g = c.createRadialGradient(x, y, 0, x, y, rad * 4); g.addColorStop(0, col); g.addColorStop(1, "rgba(0,0,0,0)"); c.fillStyle = g; c.beginPath(); c.arc(x, y, rad * 4, 0, 7); c.fill(); c.fillStyle = "#fff"; c.beginPath(); c.arc(x, y, rad, 0, 7); c.fill(); };
    glow(X(r[2]), Y(r[3]), 3, "rgba(230,220,170,.8)"); glow(X(r[0]), Y(r[1]), 4.2, "rgba(255,230,190,.9)");
    c.fillStyle = "#ffe2b5"; c.font = "12px system-ui"; c.fillText("Jupiter", X(r[0]) + 8, Y(r[1]) - 8); c.fillStyle = "#e3e8ff"; c.fillText("Saturn", X(r[2]) + 8, Y(r[3]) + 16);
    // timeline
    c.strokeStyle = "rgba(255,255,255,.4)"; c.lineWidth = 2; c.beginPath(); c.moveTo(t0, ty); c.lineTo(t1, ty); c.stroke();
    cj.forEach((i) => { const x = t0 + (t1 - t0) * i / (R.length - 1); c.fillStyle = C.gold; c.beginPath(); c.arc(x, ty, 5, 0, 7); c.fill(); });
    const kx = t0 + (t1 - t0) * k / (R.length - 1); c.fillStyle = "#fff"; c.beginPath(); c.arc(kx, ty, 7, 0, 7); c.fill();
    const sep = Math.hypot(((r[0] - r[2] + 540) % 360) - 180, r[1] - r[3]), el = ((r[0] - r[4] + 540) % 360) - 180;
    const vis = Math.abs(el) < 18 ? "lost in the Sun's glare" : Math.abs(el) > 150 ? "up all night, opposite the Sun" : el > 0 ? "in the evening sky" : "in the morning sky before dawn";
    st.hud.textContent = `${fmt(jd)} · separation ${sep < 1 ? (sep * 60).toFixed(0) + " arcminutes" : sep.toFixed(1) + "°"} · ${vis}`;
    o.innerHTML = `Passes in ${era === "bc" ? "7 BC (Julian calendar)" : "2020"}: ` + cj.map((i) => { const rr = R[i], s = Math.hypot(((rr[0] - rr[2] + 540) % 360) - 180, rr[1] - rr[3]); return `<b>${fmt(STAR[era].jd0 + i)}</b> (${s < 1 ? (s * 60).toFixed(0) + "′" : s.toFixed(1) + "°"} apart)`; }).join(", ") + ". The full Moon is about 30′ across.";
  }
  let drag = false; const seek = (e) => { const [x] = st.pos(e), [t0, t1] = TL(); k = Math.max(0, Math.min(STAR[era].rows.length - 1, Math.round((x - t0) / (t1 - t0) * (STAR[era].rows.length - 1)))); draw(); };
  st.cv.addEventListener("pointerdown", (e) => { const [, y] = st.pos(e); if (y > st.H - 60) { drag = true; playing = false; pb.textContent = "Play"; st.cv.setPointerCapture(e.pointerId); seek(e); } });
  st.cv.addEventListener("pointermove", (e) => drag && seek(e)); st.cv.addEventListener("pointerup", () => (drag = false));
  ready = true; draw();
  loop(st.box, (dt) => { if (playing) { acc += dt * 40; while (acc >= 1) { k = (k + 1) % STAR[era].rows.length; acc -= 1; } draw(); } });
}
