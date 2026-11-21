// "Monster lottery". Each draw takes the next element from a stored sample of uniformly random Monster elements
// (generated with Martin Seysen's mmgroup package, which works with Conway's 196,884-dimensional representation) and
// adds its order to a running histogram, compared with the exact distribution computed from the character table:
// P(order = k) = sum over classes of order k of 1/|centraliser|.
import { ORD } from "./orders_data.js";
export function mountOrders(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "ol-wrap"), top = el("div", "ol-top"), cv = el("canvas", "ol-canvas"), out = el("div", "ol-out"); wrap.append(top, cv, out); host.append(wrap);
  const b1 = el("button", "ol-btn", "draw 1"), b10 = el("button", "ol-btn", "draw 10"), b100 = el("button", "ol-btn", "draw 100"), bAll = el("button", "ol-btn", `draw all ${ORD.sample.length.toLocaleString()}`), bR = el("button", "ol-btn", "reset");
  top.append(b1, b10, b100, bAll, bR);
  const orders = Object.keys(ORD.p).map(Number).sort((a, b) => a - b), P = ORD.p; let k = 0, cnt = {}, last = [];
  function draw() {
    const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth || 720, 760), H = 260; cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d;
    const c = cv.getContext("2d"); c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H);
    const L = 34, R = 8, top_ = 12, bot = 34, maxO = 120, X = (o) => L + (W - L - R) * (o - 0.5) / maxO, bw = (W - L - R) / maxO, ymax = 0.065, Y = (p) => H - bot - (H - bot - top_) * Math.min(p, ymax) / ymax;
    c.strokeStyle = "#eee"; c.fillStyle = "#888"; c.font = "10px sans-serif";
    for (let p = 0; p <= ymax + 1e-9; p += 0.02) { c.beginPath(); c.moveTo(L, Y(p)); c.lineTo(W - R, Y(p)); c.stroke(); c.fillText((p * 100).toFixed(0) + "%", 2, Y(p) + 3); }
    for (let o = 10; o <= 120; o += 10) c.fillText(String(o), X(o) - 6, H - bot + 14);
    c.fillText("order of the element", W / 2 - 40, H - 6);
    if (k) for (const o of orders) { const f = (cnt[o] || 0) / k; if (f) { c.fillStyle = "rgba(217,98,43,0.75)"; c.fillRect(X(o) - bw / 2 + 0.5, Y(f), Math.max(bw - 1, 1), H - bot - Y(f)); } }
    c.fillStyle = "#1f5fa8"; for (const o of orders) { const y = Y(P[o]); c.fillRect(X(o) - bw / 2, y - 1, bw, 2); }
    c.fillStyle = "#555"; c.fillText("blue ticks: exact probability from the character table · orange bars: your draws", L + 4, top_ + 4);
    const small = orders.filter((o) => o <= 12).reduce((a, o) => a + P[o], 0);
    out.innerHTML = k ? `Drawn <b>${k.toLocaleString()}</b> random elements. Last few orders: <b>${last.join(", ")}</b>. Most common so far: ${Object.entries(cnt).sort((a, b) => b[1] - a[1]).slice(0, 3).map(([o, n]) => `${o} (${(100 * n / k).toFixed(1)}%)`).join(", ")}. ` +
      `The exact distribution puts order 60 first at ${(100 * P[60]).toFixed(1)}%. Only ${(100 * small).toFixed(4)}% of the Monster has order 12 or less, so small orders such as 2 almost never turn up.` : "Press a button to draw uniformly random elements of the Monster.";
  }
  const take = (n) => { for (let i = 0; i < n && k < ORD.sample.length; i++, k++) { const o = ORD.sample[k]; cnt[o] = (cnt[o] || 0) + 1; last.push(o); } last = last.slice(-8); draw(); };
  b1.onclick = () => take(1); b10.onclick = () => take(10); b100.onclick = () => take(100); bAll.onclick = () => take(1e9); bR.onclick = () => { k = 0; cnt = {}; last = []; draw(); };
  draw();
}
