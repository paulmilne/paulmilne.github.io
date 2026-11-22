// Secret Santa: everyone draws a name from a hat. A draw "fails" if anyone draws themselves.
// The chance that nobody does (a derangement) tends to 1/e ≈ 0.368 as the group grows.
import { C, el, shell, stage, bar, button, choice, loop, out, hint } from "../toylib.js";
const NAMES = ["Ann", "Ben", "Cat", "Dev", "Eve", "Finn", "Gita", "Hal", "Isla", "Jon", "Kemi", "Leo", "Mia", "Nat", "Ola", "Pip", "Raj", "Sue", "Tom", "Uma"];
export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.6, () => ready && draw()), b1 = bar(w), b2 = bar(w), o = out(w);
  hint(w, "Draw once to see who gives to whom, or draw thousands of times to see the success rate settle.");
  let n = 8, perm = null, trials = 0, good = 0, hist = [], fast = 0;
  b1.append(el("span", null, "People:&nbsp;")); choice(b1, [3, 4, 5, 6, 8, 12, 20].map((k) => [k, String(k)]), 8, (v) => { n = v; perm = null; trials = 0; good = 0; hist = []; draw(); });
  button(b2, "Draw names", () => { perm = shuffle(n); count(perm); draw(); }, "go");
  button(b2, "Draw 10,000 times", () => { fast = 10000; });
  button(b2, "Reset count", () => { trials = 0; good = 0; hist = []; draw(); });
  function shuffle(k) { const a = [...Array(k).keys()]; for (let i = k - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  function count(p) { trials++; if (p.every((v, i) => v !== i)) good++; hist.push(good / trials); if (hist.length > 600) hist = hist.filter((_, i) => i % 2 === 0); }
  function cycles(p) { const seen = new Array(p.length).fill(false), cs = []; for (let i = 0; i < p.length; i++) if (!seen[i]) { const c = []; let j = i; while (!seen[j]) { seen[j] = true; c.push(j); j = p[j]; } cs.push(c); } return cs; }
  const exact = (k) => { let s = 0, f = 1; for (let j = 0; j <= k; j++) { if (j) f *= j; s += (j % 2 ? -1 : 1) / f; } return s; };
  function draw() {
    const c = st.ctx, W = st.W, H = st.H; c.fillStyle = C.night; c.fillRect(0, 0, W, H);
    const cx = W * 0.32, cy = H / 2, R = Math.min(W * 0.26, H * 0.4), P = (i) => [cx + R * Math.cos(2 * Math.PI * i / n - Math.PI / 2), cy + R * Math.sin(2 * Math.PI * i / n - Math.PI / 2)];
    if (perm) { const cs = cycles(perm), cols = ["#ffcf5a", "#7fd3ff", "#b6ff8a", "#ff9ff3", "#ffa96b", "#c3b1ff"];
      cs.forEach((cyc, ci) => cyc.forEach((i) => { const j = perm[i], [x1, y1] = P(i), [x2, y2] = P(j);
        if (i === j) { c.strokeStyle = C.red; c.lineWidth = 3; c.beginPath(); c.arc(x1 + (x1 - cx) * 0.12, y1 + (y1 - cy) * 0.12, 14, 0, 7); c.stroke(); return; }
        const col = cols[ci % cols.length], mx = (x1 + x2) / 2 + (cy - (y1 + y2) / 2) * 0.15, my = (y1 + y2) / 2 - (cx - (x1 + x2) / 2) * 0.15;
        c.strokeStyle = col; c.lineWidth = 1.8; c.beginPath(); c.moveTo(x1, y1); c.quadraticCurveTo(mx, my, x2, y2); c.stroke();
        const t = 0.85, ax = (1 - t) ** 2 * x1 + 2 * (1 - t) * t * mx + t * t * x2, ay = (1 - t) ** 2 * y1 + 2 * (1 - t) * t * my + t * t * y2, ang = Math.atan2(y2 - ay, x2 - ax);
        c.fillStyle = col; c.beginPath(); c.moveTo(ax + 7 * Math.cos(ang), ay + 7 * Math.sin(ang)); c.lineTo(ax + 7 * Math.cos(ang + 2.5), ay + 7 * Math.sin(ang + 2.5)); c.lineTo(ax + 7 * Math.cos(ang - 2.5), ay + 7 * Math.sin(ang - 2.5)); c.fill(); })); }
    c.font = "12px system-ui,sans-serif"; c.textAlign = "center";
    for (let i = 0; i < n; i++) { const [x, y] = P(i), self = perm && perm[i] === i; c.fillStyle = self ? C.red : "#1c3a6b"; c.beginPath(); c.arc(x, y, 15, 0, 7); c.fill(); c.fillStyle = "#fff"; c.fillText(NAMES[i], x, y + 4); }
    c.textAlign = "left";
    // running success rate
    const gx = W * 0.64, gy = 30, gw = W * 0.33, gh = H - 70; c.strokeStyle = "rgba(255,255,255,.25)"; c.strokeRect(gx, gy, gw, gh);
    const Y = (v) => gy + gh * (1 - v); c.strokeStyle = "rgba(255,207,90,.6)"; c.setLineDash([4, 4]); c.beginPath(); c.moveTo(gx, Y(1 / Math.E)); c.lineTo(gx + gw, Y(1 / Math.E)); c.stroke(); c.setLineDash([]);
    c.fillStyle = C.gold; c.fillText("1/e = 0.368", gx + gw - 74, Y(1 / Math.E) - 5);
    c.strokeStyle = "#7fd3ff"; c.lineWidth = 2; c.beginPath(); hist.forEach((v, k) => { const x = gx + gw * k / Math.max(1, hist.length - 1); k ? c.lineTo(x, Y(v)) : c.moveTo(x, Y(v)); }); c.stroke();
    c.fillStyle = C.ice; c.fillText("share of draws where nobody gets themselves", gx, gy - 8); c.fillText("0", gx - 12, gy + gh + 4); c.fillText("1", gx - 12, gy + 4);
    const cs = perm ? cycles(perm) : [], fixed = perm ? perm.filter((v, i) => v === i).length : 0;
    st.hud.textContent = `${trials.toLocaleString()} draws · ${trials ? (100 * good / trials).toFixed(1) : "–"}% worked`;
    o.innerHTML = (perm ? (fixed ? `<b style="color:${C.red}">${fixed} ${fixed === 1 ? "person drew themselves" : "people drew themselves"}</b>: start again! ` : `<b>It worked.</b> The gifts form <b>${cs.length}</b> ${cs.length === 1 ? "loop" : "separate loops"} (colours). `) : "") +
      `For ${n} people the exact chance that a draw works is <b>${(100 * exact(n)).toFixed(2)}%</b>.`;
  }
  ready = true; draw();
  loop(st.box, () => { if (fast > 0) { for (let k = 0; k < 250 && fast > 0; k++, fast--) count(shuffle(n)); perm = shuffle(n); draw(); } });
}
