// Sporadic-group explorer: the Happy Family as a clickable graph. Clicking a group shows its order (exact, from GAP's
// character table library), its prime factors, the number of conjugacy classes, the smallest non-trivial irreducible
// representation, who found it and when, and which other sporadic groups it contains or sits inside.
import { SPORADIC, EDGES } from "./sporadic_data.js";
const COL = { 1: "#2a9d6f", 2: "#1f5fa8", 3: "#d9622b", 0: "#7b4fa8" };
const GEN = { 1: "first generation (Mathieu groups)", 2: "second generation (Leech lattice)", 3: "third generation (inside the Monster)", 0: "pariah: not inside the Monster" };
export const commas = (s) => s.replace(/\B(?=(\d{3})+(?!\d))/g, ",");
export function factor(s) {                      // exact factorisation with BigInt over the known primes
  let n = BigInt(s); const out = [];
  for (const p of [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 59, 67, 71]) { let e = 0; const P = BigInt(p); while (n % P === 0n) { n /= P; e++; } if (e) out.push([p, e]); }
  return { out, rest: n };
}
const sup = (e) => String(e).split("").map((d) => "⁰¹²³⁴⁵⁶⁷⁸⁹"[d]).join("");
export function mountSporadic(host) {
  host.innerHTML = "";
  const NS = "http://www.w3.org/2000/svg", mk = (t, a) => { const e = document.createElementNS(NS, t); for (const k in a) e.setAttribute(k, a[k]); return e; };
  const wrap = document.createElement("div"); wrap.className = "sp-wrap";
  const svg = mk("svg", { viewBox: "-0.6 -0.9 11.4 7.8", class: "sp-svg" }), card = document.createElement("div"); card.className = "sp-card";
  wrap.append(svg, card); host.append(wrap);
  const byId = Object.fromEntries(SPORADIC.map((s) => [s.id, s])), Y = (y) => 6.4 - y;
  const lines = EDGES.map(([a, b]) => { const A = byId[a], B = byId[b]; const l = mk("line", { x1: A.x, y1: Y(A.y), x2: B.x, y2: Y(B.y), stroke: "#ccc", "stroke-width": 0.03 }); svg.append(l); return [a, b, l]; });
  const box = mk("rect", { x: -0.1, y: Y(1.6) - 0.05, width: 3.4, height: 1.95, rx: 0.08, fill: "none", stroke: "#7b4fa8", "stroke-dasharray": "0.08 0.06", "stroke-width": 0.025 }); svg.append(box);
  const t = mk("text", { x: 1.6, y: Y(1.6) - 0.12, "text-anchor": "middle", "font-size": 0.2, fill: "#7b4fa8" }); t.textContent = "pariahs"; svg.append(t);
  const nodes = {};
  for (const s of SPORADIC) {
    const g = mk("g", { style: "cursor:pointer" }), r = s.id === "M" ? 0.46 : 0.36;
    const c = mk("circle", { cx: s.x, cy: Y(s.y), r, fill: COL[s.gen], stroke: "#fff", "stroke-width": 0.04 });
    const tx = mk("text", { x: s.x, y: Y(s.y) + 0.08, "text-anchor": "middle", "font-size": s.name.length > 3 ? 0.2 : 0.25, fill: "#fff", "font-weight": 700 }); tx.textContent = s.name;
    g.append(c, tx); svg.append(g); nodes[s.id] = c; g.addEventListener("click", () => show(s.id));
  }
  function show(id) {
    const s = byId[id], f = factor(s.order);
    for (const k in nodes) nodes[k].setAttribute("stroke", k === id ? "#111" : "#fff");
    const near = new Set([id]); lines.forEach(([a, b, l]) => { const on = a === id || b === id; l.setAttribute("stroke", on ? "#111" : "#ddd"); l.setAttribute("stroke-width", on ? 0.05 : 0.03); if (on) { near.add(a); near.add(b); } });
    for (const k in nodes) nodes[k].setAttribute("opacity", near.has(k) ? 1 : 0.45);
    const digits = s.order.length;
    card.innerHTML = `<div class="sp-title" style="color:${COL[s.gen]}">${s.name}</div><div class="sp-sub">${s.who}, ${s.year} · ${GEN[s.gen]}</div>` +
      `<div class="sp-order">|${s.name}| = ${commas(s.order)}</div><div class="sp-fac">= ${f.out.map(([p, e]) => p + (e > 1 ? sup(e) : "")).join(" · ")}  (${digits} digits)</div>` +
      `<p>${s.blurb}</p><table><tr><td>conjugacy classes</td><td>${s.classes}</td></tr><tr><td>smallest non-trivial irreducible representation</td><td>${commas(s.mindeg)} dimensions</td></tr>` +
      `<tr><td>contains (in this diagram)</td><td>${s.contains.join(", ") || "none shown"}</td></tr><tr><td>sits inside</td><td>${s.inside.join(", ") || (s.gen === 0 ? "nothing sporadic: a pariah" : "nothing: top of the tree")}</td></tr></table>`;
  }
  show("M");
}
