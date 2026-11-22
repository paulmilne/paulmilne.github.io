// Fair division of a Yule log. Three elves value different parts of the log (chocolate, cream, berries).
// "I cut, you choose": drag the knife, an elf takes the piece it prefers. "Moving knife": a knife sweeps along the log and each
// elf shouts stop when the piece behind it is worth a third to them (Dubins–Spanier), which guarantees proportionality.
import { C, el, shell, stage, bar, button, choice, loop, out, hint } from "../toylib.js";
const EL = [{ n: "Holly", c: "#d64045", f: (x) => 0.4 + 2.2 * Math.exp(-(((x - 0.15) / 0.12) ** 2)) }, // loves the chocolate end
  { n: "Ivy", c: "#2a9d6f", f: (x) => 0.3 + 2.0 * Math.exp(-(((x - 0.55) / 0.16) ** 2)) }, // loves the cream middle
  { n: "Jack", c: "#4f8fe8", f: (x) => 0.5 + 1.8 * Math.exp(-(((x - 0.9) / 0.1) ** 2)) }]; // loves the berries
const M = 600, cum = EL.map((e) => { const a = [0]; for (let i = 0; i < M; i++) a.push(a[i] + e.f((i + 0.5) / M) / M); return a.map((v) => v / a[M]); });
const val = (p, a, b) => { const A = cum[p][Math.round(a * M)], B = cum[p][Math.round(b * M)]; return B - A; };
export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.56, () => ready && draw()), b = bar(w), o = out(w);
  const hn = hint(w, "");
  let mode = "two", cut = 0.5, pieces = null, knife = 0, running = false, done = [];
  choice(b, [["two", "I cut, Holly chooses"], ["three", "Moving knife, three elves"]], "two", (v) => { mode = v; reset(); });
  const go = button(b, "Start the knife", () => { if (mode === "three") { reset(); running = true; } }, "go");
  function reset() { pieces = null; knife = 0; running = false; done = []; go.style.display = mode === "three" ? "" : "none";
    hn.textContent = mode === "two" ? "Drag the knife along the log and let go. Holly takes whichever piece she values more; you get the other." : "Press the button: the knife sweeps from the left, and each elf shouts stop when the piece behind it is worth a third to them."; draw(); }
  const L = () => 40, R = () => st.W - 40, X = (x) => L() + (R() - L()) * x;
  function draw() {
    const c = st.ctx, W = st.W, H = st.H; c.fillStyle = C.night; c.fillRect(0, 0, W, H);
    const y0 = 34, lh = 70;
    // the log: chocolate, cream, berries
    for (let i = 0; i < 300; i++) { const x = i / 300, choc = Math.exp(-(((x - 0.15) / 0.16) ** 2)), cream = Math.exp(-(((x - 0.55) / 0.18) ** 2)), ber = Math.exp(-(((x - 0.9) / 0.12) ** 2));
      const r = 92 + 140 * cream + 60 * ber, g = 58 + 150 * cream - 10 * ber, bb = 32 + 120 * cream + 40 * ber; c.fillStyle = `rgb(${Math.min(255, r)},${Math.min(255, g)},${Math.min(255, bb)})`; c.fillRect(X(x), y0, (R() - L()) / 300 + 1, lh); }
    for (let k = 0; k < 9; k++) { const x = 0.82 + 0.16 * ((k * 0.37) % 1), y = y0 + 8 + ((k * 23) % (lh - 16)); c.fillStyle = "#b3122e"; c.beginPath(); c.arc(X(x), y, 4, 0, 7); c.fill(); }
    for (let k = 0; k < 7; k++) { c.strokeStyle = "rgba(60,30,10,0.5)"; c.beginPath(); c.moveTo(X(0.02 + 0.04 * k), y0 + 4); c.lineTo(X(0.02 + 0.04 * k + 0.02), y0 + lh - 4); c.stroke(); }
    // taste curves
    const gy = y0 + lh + 24, gh = H - gy - 34;
    EL.forEach((e, p) => { if (mode === "two" && p !== 0) return; c.strokeStyle = e.c; c.lineWidth = 2; c.beginPath(); for (let i = 0; i <= 200; i++) { const x = i / 200, v = e.f(x) / 2.7; const yy = gy + gh * (1 - v); i ? c.lineTo(X(x), yy) : c.moveTo(X(x), yy); } c.stroke();
      c.fillStyle = e.c; c.font = "12px system-ui,sans-serif"; c.fillText(e.n + (p === 0 ? " loves chocolate" : p === 1 ? " loves cream" : " loves berries"), X(0) + p * 150, H - 12); });
    if (mode === "two") { c.fillStyle = "#e8ecf5"; c.font = "12px system-ui,sans-serif"; c.fillText("You value every bit of the log equally", X(0) + 170, H - 12); c.strokeStyle = "#e8ecf5"; c.setLineDash([4, 4]); c.beginPath(); c.moveTo(X(0), gy + gh * (1 - 1 / 2.7)); c.lineTo(X(1), gy + gh * (1 - 1 / 2.7)); c.stroke(); c.setLineDash([]); }
    c.fillStyle = C.ice; c.font = "11px system-ui,sans-serif"; c.fillText("how much each elf values each part of the log", X(0), gy - 6);
    // knife and pieces
    const kx = mode === "two" ? cut : knife; c.strokeStyle = "#f4f8ff"; c.lineWidth = 3; c.beginPath(); c.moveTo(X(kx), y0 - 14); c.lineTo(X(kx), y0 + lh + 8); c.stroke();
    c.fillStyle = "#c9d3e6"; c.beginPath(); c.moveTo(X(kx) - 6, y0 - 26); c.lineTo(X(kx) + 6, y0 - 26); c.lineTo(X(kx) + 2, y0 - 14); c.lineTo(X(kx) - 2, y0 - 14); c.fill();
    done.forEach(([a, bq, p]) => { c.fillStyle = EL[p].c; c.globalAlpha = 0.35; c.fillRect(X(a), y0, X(bq) - X(a), lh); c.globalAlpha = 1; c.fillStyle = "#fff"; c.font = "600 12px system-ui,sans-serif"; c.fillText(EL[p].n, (X(a) + X(bq)) / 2 - 14, y0 + lh / 2 + 4); });
    st.hud.textContent = "";
    if (mode === "two") { const vl = val(0, 0, cut), hollyTakes = vl >= 0.5 ? "left" : "right", mine = hollyTakes === "left" ? 1 - cut : cut, hers = Math.max(vl, 1 - vl);
      o.innerHTML = `Holly values the left piece at <b>${(100 * vl).toFixed(0)}%</b> and takes the ${hollyTakes}. Your piece is <b>${(100 * mine).toFixed(0)}%</b> of the log by your measure; hers is <b>${(100 * hers).toFixed(0)}%</b> by hers. ` +
        (Math.abs(cut - 0.5) < 0.01 ? "Cutting exactly in half guarantees you 50%, whatever she picks." : mine < 0.5 ? "You got less than half: a cut at your own halfway point would have guaranteed 50%." : "You got more than half because her tastes differ from yours."); }
    else if (done.length) { const rows = done.map(([a, bq, p]) => `<b style="color:${EL[p].c}">${EL[p].n}</b> gets ${(100 * a).toFixed(0)}–${(100 * bq).toFixed(0)}% of the log: worth <b>${(100 * val(p, a, bq)).toFixed(0)}%</b> to ${EL[p].n}` + (done.length === 3 ? ` (and ${done.filter((d) => d[2] !== p).map((d) => `${(100 * val(p, d[0], d[1])).toFixed(0)}% for ${EL[d[2]].n}'s piece`).join(", ")})` : "")).join("<br>");
      const envy = done.length === 3 && done.some(([a, bq, p]) => done.some(([a2, b2, q]) => q !== p && val(p, a2, b2) > val(p, a, bq) + 1e-9));
      o.innerHTML = rows + (done.length === 3 ? `<br>Everyone got at least a third by their own measure. ${envy ? "<b>But someone envies another elf's piece</b>: proportional is not the same as envy-free." : "Nobody envies anybody this time."}` : ""); }
    else o.innerHTML = "";
  }
  let drag = false;
  st.cv.addEventListener("pointerdown", (e) => { if (mode !== "two") return; drag = true; st.cv.setPointerCapture(e.pointerId); cut = Math.max(0.02, Math.min(0.98, (st.pos(e)[0] - L()) / (R() - L()))); draw(); });
  st.cv.addEventListener("pointermove", (e) => { if (drag) { cut = Math.max(0.02, Math.min(0.98, (st.pos(e)[0] - L()) / (R() - L()))); draw(); } });
  st.cv.addEventListener("pointerup", () => (drag = false));
  ready = true; reset();
  loop(st.box, (dt) => { if (!running) return; let start = done.length ? done[done.length - 1][1] : 0; const left = [0, 1, 2].filter((p) => !done.some((d) => d[2] === p));
    if (left.length === 1) { done.push([start, 1, left[0]]); running = false; knife = 1; draw(); return; }
    knife = Math.min(1, knife + dt * 0.12); const ready2 = left.filter((p) => val(p, start, knife) >= 1 / 3);
    if (ready2.length) { const p = ready2[0]; done.push([start, knife, p]); }
    draw(); });
}
