// Two shops with four tills each and the same stream of customers. On the left, each customer joins the shortest queue
// and stays in it; on the right, everyone waits in one line for the next free till. Service times are random.
import { C, el, shell, stage, bar, button, choice, scrub, loop, out, hint, rng } from "../toylib.js";
export function mount(host) {
  let ready = false;
  const w = shell(host), p = el("p"); p.style.cssText = "font-size:15px;line-height:1.9"; w.append(p);
  const st = stage(w, 0.56, () => ready && draw()), b = bar(w), o = out(w); hint(w, "Drag the arrival rate. Changing any setting restarts all three shops, which always see exactly the same customers with exactly the same shopping.");
  const S = 4; let agents = false, left = 0, swCost = 0.25, lastSample = 0, lam = 3.4, mu = 1, cv2 = 1, t = 0, R = rng(9), shops, nextArr = 0, speed = 1;
  p.innerHTML = `Customers arrive at <span id="l"></span> a minute; each till serves one customer in 1 minute on average.`;
  scrub(p.querySelector("#l"), { value: lam, min: 1, max: 5, step: 0.05, px: 6, fmt: (v) => v.toFixed(2), onchange: (v) => { lam = v; reset(); } });
  const bv = bar(w); bv.append(el("span", null, "How much the time at the till varies:&nbsp;"));
  choice(bv, [[0.1, "A little"], [1, "A lot"], [3, "Wildly"]], 1, (v) => { cv2 = v; reset(); });
  const bs = bar(w); bs.append(el("span", null, "Time to switch queues (a walk, or a context handover between agents):&nbsp;"));
  choice(bs, [[0, "None"], [0.25, "15 s"], [0.5, "30 s"], [1, "1 min"]], 0.25, (v) => { swCost = v; reset(); });
  const bl = bar(w); bl.append(el("span", null, "Show as:&nbsp;")); choice(bl, [[false, "Shoppers and tills"], [true, "Tasks and AI agents"]], false, (v) => (agents = v));
  w.insertBefore(bv, o); w.insertBefore(bs, o); w.insertBefore(bl, o);
  choice(b, [[0, "Left shop: stay in your queue"], [1, "Left shop: switch to a shorter queue"]], 0, (v) => (left = v));
  button(b, "Restart", () => reset()); const fb = button(b, "Speed ×10", () => { speed = speed === 1 ? 10 : 1; fb.textContent = speed === 1 ? "Speed ×10" : "Normal speed"; });
  // service time: gamma distribution with mean 1 and squared coefficient of variation cv2
  const gamma = (k) => { if (k < 1) return gamma(1 + k) * Math.pow(R(), 1 / k); const d = k - 1 / 3, c = 1 / Math.sqrt(9 * d); for (;;) { let x, v; do { const u1 = R() || 1e-12, u2 = R(); x = Math.sqrt(-2 * Math.log(u1)) * Math.cos(2 * Math.PI * u2); v = 1 + c * x; } while (v <= 0); v = v * v * v; const u = R(); if (u < 1 - 0.0331 * x ** 4 || Math.log(u) < 0.5 * x * x + d * (1 - v + Math.log(v))) return d * v; } };
  const service = () => gamma(1 / cv2) * cv2;
  function reset() { t = 0; nextArr = 0; shops = [0, 1, 2].map(() => ({ tills: Array.from({ length: S }, () => ({ busy: null, q: [] })), line: [], waits: [], served: 0, trace: [], switches: 0, wSw: [], wStay: [] })); lastSample = 0; }
  function arrive() { const cust = { arr: t, s: service(), hue: (R() * 360) | 0 }; // the same customer goes to both shops
    for (const A of [shops[0], shops[1]]) { let k = 0; for (let i = 1; i < S; i++) if (load(A.tills[i]) < load(A.tills[k])) k = i; A.tills[k].q.push({ ...cust }); }
    shops[2].line.push({ ...cust }); }
  const load = (tl) => tl.q.length + (tl.busy ? 1 : 0); // walkers count towards the queue they are heading for
  // jockeying: the person at the back of a queue moves if another queue is at least two shorter; walking over takes swCost minutes,
  // during which they cannot be served (anyone already standing in that queue can be served first)
  function jockey() { const A = shops[1]; let moved = true, guard = 0; while (moved && guard++ < 20) { moved = false;
      for (const tl of A.tills) { if (!tl.q.length) continue; let best = null; for (const o of A.tills) if (o !== tl && load(o) <= load(tl) - 2 && (!best || load(o) < load(best))) best = o;
        if (best) { const c = tl.q.pop(); c.sw = true; c.ready = t + swCost; best.q.push(c); A.switches++; moved = true; } } } }
  function advance(dt) {
    // event-driven: step from one arrival, departure or end-of-walk to the next, so tills never sit idle between frames
    const end = t + dt;
    for (let guard = 0; guard < 100000; guard++) {
      let nx = nextArr; for (const sh of shops) for (const tl of sh.tills) { if (tl.busy && tl.busy.done < nx) nx = tl.busy.done; for (const cu of tl.q) if (cu.ready > t && cu.ready < nx) nx = cu.ready; }
      if (nx > end) break; t = nx; serve(); if (t >= nextArr) { arrive(); nextArr = t - Math.log(R() || 1e-12) / lam; } jockey(); serve(); }
    t = end; serve(); jockey();
    while (lastSample + 0.5 <= t) { lastSample += 0.5; shops.forEach((sh) => { const n = sh.line.length + sh.tills.reduce((a, tl) => a + tl.q.length, 0); sh.trace.push(n); if (sh.trace.length > 600) sh.trace.shift(); }); }
  }
  function serve() { for (const [si, sh] of shops.entries()) for (const till of sh.tills) {
      if (till.busy && till.busy.done <= t) { till.busy = null; sh.served++; }
      if (!till.busy) { const src = si < 2 ? till.q : sh.line, j = src.findIndex((cu) => !(cu.ready > t)); if (j >= 0) { const c = src.splice(j, 1)[0]; c.done = t + c.s; till.busy = c; sh.waits.push(t - c.arr); if (sh.waits.length > 3000) sh.waits.shift(); if (si === 1) { const L = c.sw ? sh.wSw : sh.wStay; L.push(t - c.arr); if (L.length > 3000) L.shift(); } } } } }
  function draw() {
    const c = st.ctx, W = st.W, H = st.H; c.fillStyle = C.night; c.fillRect(0, 0, W, H);
    [shops[left], shops[2]].forEach((sh, si) => { const x0 = si ? W * 0.53 : 20, ww = W * 0.45, tw = ww / S; c.fillStyle = C.ice; c.font = "600 13px system-ui,sans-serif"; c.fillText(si ? (agents ? "One shared task pool" : "One shared queue") : left ? `${agents ? "Queue per agent, work stealing" : "Queue per till, switching"} (${sh.switches} ${agents ? "handovers" : "switches"})` : agents ? "Queue per agent, no stealing" : "Queue per till, staying put", x0, 22);
      sh.tills.forEach((till, i) => { const tx = x0 + tw * i + tw / 2 - 16; c.fillStyle = "#2b3d5c"; c.fillRect(tx, 36, 32, 20); c.fillStyle = "#cfe6ff"; c.font = "10px system-ui"; c.fillText((agents ? "agent " : "till ") + (i + 1), tx + 3, 50);
        if (till.busy) { c.fillStyle = `hsl(${till.busy.hue},70%,60%)`; c.beginPath(); c.arc(tx + 16, 68, 6, 0, 7); c.fill(); }
        const maxQ = Math.max(1, Math.floor((H - 236) / 13)); if (!si) { till.q.slice(0, maxQ).forEach((cu, k) => { c.fillStyle = `hsl(${cu.hue},70%,60%)`; c.beginPath(); c.arc(tx + 16, 86 + k * 13, 5, 0, 7); c.fill(); });
          if (till.q.length > maxQ) { c.fillStyle = C.ice; c.font = "11px system-ui"; c.fillText(`+${till.q.length - maxQ}`, tx + 6, 86 + maxQ * 13 + 4); } } });
      const maxRows = Math.max(1, Math.floor((H - 236) / 14)); if (si) { sh.line.slice(0, maxRows * 12).forEach((cu, k) => { const col = k % 12, row = Math.floor(k / 12), xx = x0 + 12 + (row % 2 ? 11 - col : col) * (ww - 24) / 11; c.fillStyle = `hsl(${cu.hue},70%,60%)`; c.beginPath(); c.arc(xx, 92 + row * 14, 5, 0, 7); c.fill(); });
        if (sh.line.length > maxRows * 12) { c.fillStyle = C.ice; c.font = "11px system-ui"; c.fillText(`+${sh.line.length - maxRows * 12} more`, x0 + 12, 92 + maxRows * 14 + 4); } }
      // number waiting over the last five simulated hours
      const gy0 = H - 118, gh = 52, tr = sh.trace, top = Math.max(10, ...both()); c.strokeStyle = "rgba(255,255,255,.2)"; c.strokeRect(x0, gy0, ww, gh);
      c.strokeStyle = si ? "#7fd3ff" : "#ffa96b"; c.lineWidth = 1.6; c.beginPath(); tr.forEach((v, k) => { const x = x0 + ww * k / 599, y = gy0 + gh * (1 - v / top); k ? c.lineTo(x, y) : c.moveTo(x, y); }); c.stroke();
      c.fillStyle = C.ice; c.font = "10.5px system-ui"; c.fillText(`${agents ? "tasks" : "people"} waiting (scale 0–${top})`, x0 + 4, gy0 + 11);
      const ws = sh.waits, n = ws.length, mean = n ? ws.reduce((a, b2) => a + b2, 0) / n : 0, sd = n ? Math.sqrt(ws.reduce((a, b2) => a + (b2 - mean) ** 2, 0) / n) : 0, p95 = n ? [...ws].sort((a, b2) => a - b2)[Math.floor(0.95 * (n - 1))] : 0;
      c.fillStyle = C.gold; c.font = "13px system-ui,sans-serif"; c.fillText(`average wait ${mean.toFixed(1)} min`, x0, H - 44); c.fillStyle = C.ice; c.fillText(`spread ±${sd.toFixed(1)} min · 1 in 20 wait over ${p95.toFixed(1)} min`, x0, H - 24); });
    st.hud.textContent = ""; o.innerHTML = (lam < S ? `Each till is busy <b>${(100 * lam / S).toFixed(1)}%</b> of the time.` : `Customers arrive at <b>${(100 * lam / S).toFixed(0)}%</b> of what the tills can serve: the queues can only grow, without limit.`) + ` ${shops[2].served} customers served so far.<br>` + (() => { const m = (a) => a.length ? (a.reduce((x, y) => x + y, 0) / a.length).toFixed(1) : "–", sd = (a) => { if (!a.length) return "–"; const mu = a.reduce((x, y) => x + y, 0) / a.length; return Math.sqrt(a.reduce((x, y) => x + (y - mu) ** 2, 0) / a.length).toFixed(1); };
      return `Average wait, all three rules with the same customers: stay put <b>${m(shops[0].waits)}</b> min (±${sd(shops[0].waits)}), switch <b>${m(shops[1].waits)}</b> min (±${sd(shops[1].waits)}), shared queue <b>${m(shops[2].waits)}</b> min (±${sd(shops[2].waits)}). Switchers waited ${m(shops[1].wSw)} min including the walk; people who never switched, ${m(shops[1].wStay)} min.`; })();
  }
  const both = () => [shops[left], shops[2]].flatMap((sh) => sh.trace);
  reset(); ready = true;
  loop(st.box, (dt) => { advance(dt * 2 * speed); draw(); });
}
