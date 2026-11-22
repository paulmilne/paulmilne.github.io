// A map of the calendar's lessons for agentic AI: eight principles on the right, the doors that teach them on the left.
// Hover or tap a principle to light up its doors (and the reverse); click a door's name to open it.
import { C, el, shell, stage, hint } from "../toylib.js";
import { DAYS } from "../days.js";
const P = [
  ["Feedback needs fresh information", "A controller acting on stale observations overshoots and oscillates; past the system's own response time no controller copes.", [21, 16, 19]],
  ["Regulators need requisite variety", "Whatever oversees an agent needs at least as many responses as the agent has ways to go wrong.", [21, 8]],
  ["Leave slack in capacity", "Waiting time grows as ρ/(1 − ρ); near full utilisation small surges cause long delays and cascades.", [20, 12]],
  ["Tune the coupling", "Too tight and agents synchronise into groupthink or cascade together; too loose and they cannot coordinate.", [7, 12, 4]],
  ["Local rules, emergent behaviour", "Simple agent rules produce collective behaviour nobody designed, and some of it can only be found by running the system.", [4, 8, 11, 17]],
  ["Damp, don't overreact", "Backoff with jitter, anticipation and gaps dissolve waves that instant reactions amplify.", [19, 16, 21]],
  ["Generate expensively, verify cheaply", "When checking an answer is easy and finding one hard, let agents propose and cheap checkers decide; estimate costs before building.", [5, 6]],
  ["Fair protocols for shared resources", "Agents competing for budgets, reviews or capacity need rules that stay fair when each pushes for itself.", [13, 14, 20]],
];
export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.72, () => ready && draw()); hint(w, "Hover over or tap a principle to see which doors teach it, or a door to see its principles. Click a door's name to open it.");
  const doors = [...new Set(P.flatMap((p) => p[2]))].sort((a, b) => a - b);
  let hp = -1, hd = -1, boxes = [];
  function draw() {
    const c = st.ctx, W = st.W, H = st.H; c.fillStyle = C.night; c.fillRect(0, 0, W, H); boxes = [];
    const lx = 16, lw = W * 0.34, rx = W * 0.5, rw = W * 0.48, dy = (H - 40) / doors.length, py = (H - 40) / P.length;
    const DY = (i) => 26 + dy * (i + 0.5), PY = (j) => 26 + py * (j + 0.5);
    c.font = "11px system-ui"; c.fillStyle = C.ice; c.fillText("DOORS", lx, 16); c.fillText("LESSONS FOR AGENTIC AI", rx, 16);
    P.forEach(([, , ds], j) => ds.forEach((d) => { const i = doors.indexOf(d), on = hp === j || hd === d; c.strokeStyle = on ? C.gold : "rgba(127,180,255,0.18)"; c.lineWidth = on ? 2.2 : 1;
      c.beginPath(); c.moveTo(lx + lw, DY(i)); c.bezierCurveTo(lx + lw + 60, DY(i), rx - 60, PY(j), rx, PY(j)); c.stroke(); }));
    doors.forEach((d, i) => { const on = hd === d || (hp >= 0 && P[hp][2].includes(d)), y = DY(i), t = DAYS[d - 1][2];
      c.fillStyle = on ? "rgba(255,207,90,0.18)" : "rgba(255,255,255,0.04)"; c.fillRect(lx, y - dy / 2 + 2, lw, dy - 4);
      c.fillStyle = on ? C.gold : C.snow; c.font = (on ? "600 " : "") + "12.5px system-ui"; c.fillText(`${d}  ${t}`, lx + 8, y + 4); boxes.push(["d", d, lx, y - dy / 2, lw, dy]); });
    P.forEach(([t, sub], j) => { const on = hp === j || (hd >= 0 && P[j][2].includes(hd)), y = PY(j);
      c.fillStyle = on ? "rgba(255,207,90,0.18)" : "rgba(255,255,255,0.05)"; c.fillRect(rx, y - py / 2 + 3, rw, py - 6);
      c.fillStyle = on ? C.gold : C.snow; c.font = "600 13px system-ui"; c.fillText(t, rx + 10, y - (on ? 4 : -4));
      if (on) { c.fillStyle = C.ice; c.font = "11px system-ui"; const words = sub.split(" "); let line = "", yy = y + 12; for (const wd of words) { if (c.measureText(line + wd).width > rw - 20) { c.fillText(line, rx + 10, yy); line = ""; yy += 13; } line += wd + " "; } c.fillText(line, rx + 10, yy); }
      boxes.push(["p", j, rx, y - py / 2, rw, py]); });
  }
  const hit = (e) => { const [x, y] = st.pos(e); return boxes.find(([, , bx, by, bw, bh]) => x >= bx && x <= bx + bw && y >= by && y <= by + bh); };
  st.cv.addEventListener("pointermove", (e) => { const h = hit(e); hp = h && h[0] === "p" ? h[1] : -1; hd = h && h[0] === "d" ? h[1] : -1; st.cv.style.cursor = h && h[0] === "d" ? "pointer" : "default"; draw(); });
  st.cv.addEventListener("pointerleave", () => { hp = -1; hd = -1; draw(); });
  st.cv.addEventListener("click", (e) => { const h = hit(e); if (h && h[0] === "d") location.href = `../${DAYS[h[1] - 1][1]}/index.html${location.search.includes("preview") ? "?preview" : ""}`; else if (h) { hp = h[1]; draw(); } });
  ready = true; draw();
}
