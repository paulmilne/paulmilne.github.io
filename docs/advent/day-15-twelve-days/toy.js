// The Twelve Days of Christmas as a stack of presents. Day n's gifts (1 + 2 + ... + n) form a triangle; stacking the twelve
// triangles makes a tetrahedron of 12 x 13 x 14 / 6 = 364 gifts. Drag to turn it.
import { C, el, shell, stage, bar, button, loop, out, hint } from "../toylib.js";
const GIFTS = ["partridge", "turtle doves", "French hens", "calling birds", "gold rings", "geese a-laying", "swans a-swimming", "maids a-milking", "ladies dancing", "lords a-leaping", "pipers piping", "drummers drumming"];
const COL = ["#d64045", "#e8e2d0", "#c87f3a", "#4f8fe8", "#ffcf5a", "#f4f8ff", "#9fd8ff", "#f2a6b8", "#c58cff", "#2a9d6f", "#7a5c3a", "#ff8f3a"];
export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.7, () => ready && draw()), b = bar(w), o = out(w);
  hint(w, "Add the days one at a time, then drag to turn the pile.");
  let days = 12, yaw = 0.6, pitch = 0.45, x0 = null, spin = true;
  button(b, "Next day", () => { days = Math.min(12, days + 1); draw(); }, "go"); button(b, "Back a day", () => { days = Math.max(1, days - 1); draw(); });
  button(b, "Start again", () => { days = 1; draw(); }); button(b, "All twelve", () => { days = 12; draw(); });
  const balls = []; // [x, y, z, day, gift]
  for (let m = 1; m <= 12; m++) for (let r = 0; r < m; r++) for (let j = 0; j <= r; j++) balls.push([j - r / 2, r * Math.sqrt(3) / 2 - (m - 1) / Math.sqrt(3), -(m - 1) * Math.sqrt(2 / 3), m, r]);
  function draw() {
    const c = st.ctx, W = st.W, H = st.H, s = Math.min(W, H) / 13.5; c.fillStyle = C.night; c.fillRect(0, 0, W, H);
    const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch), zc = -11 * Math.sqrt(2 / 3) / 2;
    const P = balls.filter((q) => q[3] <= days).map(([x, y, z, m, g]) => { const X = x * cy - y * sy, Y = x * sy + y * cy, Z = z - zc; const Y2 = Y * cp - Z * sp, Z2 = Y * sp + Z * cp; return [W / 2 + X * s, H / 2 - Z2 * s, Y2, g, m]; });
    P.sort((a, b2) => b2[2] - a[2]);
    for (const [px, py, d, g] of P) { const r = s * 0.5, grad = c.createRadialGradient(px - r * 0.35, py - r * 0.35, r * 0.1, px, py, r); grad.addColorStop(0, "#fff"); grad.addColorStop(0.25, COL[g]); grad.addColorStop(1, "rgba(0,0,0,0.85)");
      c.fillStyle = grad; c.beginPath(); c.arc(px, py, r * 0.96, 0, 7); c.fill(); }
    const today = days * (days + 1) / 2, total = days * (days + 1) * (days + 2) / 6;
    st.hud.textContent = `after ${days} day${days > 1 ? "s" : ""}: ${total} gifts`;
    o.innerHTML = `On day ${days} the true love sends <b>${today}</b> gifts (the ${days}${["st", "nd", "rd"][days - 1] || "th"} triangular number), making <b>${total}</b> in all: the ${days}${["st", "nd", "rd"][days - 1] || "th"} tetrahedral number.` +
      (days === 12 ? ` Most numerous: <b>42 geese</b> and <b>42 swans</b> (6 on each of 7 days, and 7 on each of 6).` : "") + `<br><span style="font-size:12.5px">` + GIFTS.slice(0, days).map((g, k) => `<span style="color:${COL[k]};text-shadow:0 0 1px #000">●</span> ${k + 1} ${g}`).join(" · ") + `</span>`;
  }
  st.cv.addEventListener("pointerdown", (e) => { x0 = [e.clientX, e.clientY, yaw, pitch]; spin = false; st.cv.setPointerCapture(e.pointerId); });
  st.cv.addEventListener("pointermove", (e) => { if (!x0) return; yaw = x0[2] + (e.clientX - x0[0]) * 0.01; pitch = Math.max(-0.2, Math.min(1.4, x0[3] + (e.clientY - x0[1]) * 0.01)); draw(); });
  st.cv.addEventListener("pointerup", () => (x0 = null));
  ready = true; draw();
  loop(st.box, (dt) => { if (spin) { yaw += dt * 0.25; draw(); } });
}
