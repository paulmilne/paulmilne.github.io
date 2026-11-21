// Cayley-graph explorer for small groups. Every group is realised as permutations of a few points; the graph has one
// node per element and one coloured arrow per generator (x -> x·g). Clicking a node highlights its conjugacy class and
// the cyclic subgroup it generates; the panel reports the order, whether the group is abelian, and whether it is simple.
const compose = (p, q) => p.map((_, i) => q[p[i]]);           // first p, then q
const key = (p) => p.join(",");
const idp = (n) => Array.from({ length: n }, (_, i) => i);
const cyc = (n, cycles) => { const p = idp(n); for (const c of cycles) for (let i = 0; i < c.length; i++) p[c[i]] = c[(i + 1) % c.length]; return p; };
const inv = (p) => { const r = new Array(p.length); p.forEach((v, i) => (r[v] = i)); return r; };
export const GROUPS = {
  "Z5 (cyclic, prime order)": () => ({ n: 5, gens: [["r", cyc(5, [[0, 1, 2, 3, 4]])]] }),
  "Z6 (cyclic)": () => ({ n: 6, gens: [["r", cyc(6, [[0, 1, 2, 3, 4, 5]])]] }),
  "Z12 (cyclic)": () => ({ n: 12, gens: [["r", cyc(12, [[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]])]] }),
  "Z2 × Z4": () => ({ n: 6, gens: [["a", cyc(6, [[0, 1]])], ["b", cyc(6, [[2, 3, 4, 5]])]] }),
  "D4 (square)": () => ({ n: 4, gens: [["r", cyc(4, [[0, 1, 2, 3]])], ["s", cyc(4, [[1, 3]])]] }),
  "D6 (hexagon)": () => ({ n: 6, gens: [["r", cyc(6, [[0, 1, 2, 3, 4, 5]])], ["s", cyc(6, [[1, 5], [2, 4]])]] }),
  "Q8 (quaternions)": () => {           // regular representation of Q8 = {±1, ±i, ±j, ±k}
    const els = ["1", "i", "j", "k", "-1", "-i", "-j", "-k"], T = { "1": { "1": "1", i: "i", j: "j", k: "k" }, i: { "1": "i", i: "-1", j: "k", k: "-j" }, j: { "1": "j", i: "-k", j: "-1", k: "i" }, k: { "1": "k", i: "j", j: "-i", k: "-1" } };
    const mul = (a, b) => { const sa = a[0] === "-", sb = b[0] === "-"; let r = T[sa ? a.slice(1) : a][sb ? b.slice(1) : b]; if (sa !== sb) r = r[0] === "-" ? r.slice(1) : "-" + r; return r; };
    const right = (g) => els.map((x) => els.indexOf(mul(x, g)));
    return { n: 8, gens: [["i", right("i")], ["j", right("j")]] };
  },
  "A4 (tetrahedron)": () => ({ n: 4, gens: [["a", cyc(4, [[0, 1], [2, 3]])], ["b", cyc(4, [[0, 1, 2]])]] }),
  "S4 (cube)": () => ({ n: 4, gens: [["a", cyc(4, [[0, 1, 2, 3]])], ["b", cyc(4, [[0, 1]])]] }),
  "A5 (icosahedron)": () => ({ n: 5, gens: [["a", cyc(5, [[0, 1], [2, 3]])], ["b", cyc(5, [[0, 2, 4]])]] }),
};
export function build(name) {
  const G = GROUPS[name](), e = idp(G.n), els = [e], idx = new Map([[key(e), 0]]), edges = [];
  for (let k = 0; k < els.length; k++) G.gens.forEach(([, g], gi) => { const y = compose(els[k], g), ky = key(y); if (!idx.has(ky)) { idx.set(ky, els.length); els.push(y); } edges.push([k, idx.get(ky), gi]); });
  const N = els.length, mulIdx = (a, b) => idx.get(key(compose(els[a], els[b])));
  const invIdx = els.map((p) => idx.get(key(inv(p))));
  const abelian = els.every((_, a) => els.every((_, b) => mulIdx(a, b) === mulIdx(b, a)));
  const conj = (x) => { const s = new Set(); for (let g = 0; g < N; g++) s.add(mulIdx(mulIdx(invIdx[g], x), g)); return [...s]; };
  const classes = []; const seen = new Set(); for (let x = 0; x < N; x++) if (!seen.has(x)) { const c = conj(x); c.forEach((y) => seen.add(y)); classes.push(c); }
  const order = (x) => { let k = 1, y = x; while (y !== 0) { y = mulIdx(y, x); k++; } return k; };
  const cyclicSub = (x) => { const s = [0]; let y = x; while (y !== 0) { s.push(y); y = mulIdx(y, x); } return s; };
  const normalClosure = (x) => { const S = new Set([0]); const q = [...conj(x)]; q.forEach((y) => S.add(y)); let changed = true;
    while (changed) { changed = false; for (const a of [...S]) for (const b of [...S]) { const c = mulIdx(a, b); if (!S.has(c)) { S.add(c); changed = true; } } } return S.size; };
  const simple = N > 1 && classes.every((c) => c[0] === 0 || normalClosure(c[0]) === N);
  const isPrime = (n) => n > 1 && [...Array(n).keys()].slice(2).every((d) => n % d);
  return { name, G, els, edges, N, abelian, classes, order, cyclicSub, simple: simple && (abelian ? isPrime(N) : true), gens: G.gens.map(([s]) => s) };
}
function layout(B) {                                   // deterministic spring layout
  const N = B.N, P = Array.from({ length: N }, (_, i) => [Math.cos(2 * Math.PI * i / N) * (1 + 0.15 * (i % 3)), Math.sin(2 * Math.PI * i / N) * (1 + 0.15 * (i % 3))]);
  const nb = B.edges.filter((e) => e[0] !== e[1]), L = 2.2 / Math.sqrt(N);
  for (let it = 0; it < 600; it++) {
    const F = P.map(() => [0, 0]), t = 0.08 * (1 - it / 600) + 0.004;
    for (let a = 0; a < N; a++) for (let b = a + 1; b < N; b++) { const dx = P[a][0] - P[b][0], dy = P[a][1] - P[b][1], d2 = dx * dx + dy * dy + 1e-4, f = L * L / d2; F[a][0] += dx * f; F[a][1] += dy * f; F[b][0] -= dx * f; F[b][1] -= dy * f; }
    for (const [a, b] of nb) { const dx = P[a][0] - P[b][0], dy = P[a][1] - P[b][1], d = Math.sqrt(dx * dx + dy * dy) + 1e-6, f = d / L; F[a][0] -= dx * f; F[a][1] -= dy * f; F[b][0] += dx * f; F[b][1] += dy * f; }
    for (let a = 0; a < N; a++) { const m = Math.hypot(F[a][0], F[a][1]) + 1e-9, s = Math.min(m, t) / m; P[a][0] += F[a][0] * s; P[a][1] += F[a][1] * s; }
  }
  return P;
}
const COLS = ["#1f5fa8", "#d9622b", "#2a9d6f"];
export function mountCayley(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "cy-wrap"), top = el("div", "cy-top"), sel = el("select", "cy-sel"), cv = el("canvas", "cy-canvas"), info = el("div", "cy-info");
  Object.keys(GROUPS).forEach((k) => { const o = el("option", null, k); o.value = k; sel.append(o); }); sel.value = "A5 (icosahedron)";
  top.append(sel); wrap.append(top, cv, info); host.append(wrap);
  let B, P, pick = null, box;
  function draw() {
    const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth || 640, 640), H = Math.min(W, 520); cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d;
    const c = cv.getContext("2d"); c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H);
    const xs = P.map((p) => p[0]), ys = P.map((p) => p[1]), mnx = Math.min(...xs), mxx = Math.max(...xs), mny = Math.min(...ys), mxy = Math.max(...ys), sc = Math.min((W - 50) / (mxx - mnx || 1), (H - 50) / (mxy - mny || 1));
    const X = (p) => [25 + (p[0] - mnx) * sc + ((W - 50) - (mxx - mnx) * sc) / 2, 25 + (p[1] - mny) * sc + ((H - 50) - (mxy - mny) * sc) / 2]; box = P.map(X);
    const cls = pick == null ? null : new Set(B.classes.find((k) => k.includes(pick))), sub = pick == null ? null : new Set(B.cyclicSub(pick));
    const r = B.N > 30 ? 6 : 9;
    for (const [a, b, gi] of B.edges) { if (a === b) continue; const [x1, y1] = box[a], [x2, y2] = box[b]; const ord = B.order(B.edges.find((e) => e[2] === gi && e[0] === 0)[1]);
      c.strokeStyle = COLS[gi]; c.globalAlpha = 0.75; c.lineWidth = 1.4; c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); c.stroke();
      if (ord > 2) { const ang = Math.atan2(y2 - y1, x2 - x1), mx = (x1 + x2) / 2, my = (y1 + y2) / 2; c.fillStyle = COLS[gi]; c.beginPath(); c.moveTo(mx + 6 * Math.cos(ang), my + 6 * Math.sin(ang)); c.lineTo(mx - 4 * Math.cos(ang) + 4 * Math.sin(ang), my - 4 * Math.sin(ang) - 4 * Math.cos(ang)); c.lineTo(mx - 4 * Math.cos(ang) - 4 * Math.sin(ang), my - 4 * Math.sin(ang) + 4 * Math.cos(ang)); c.fill(); } }
    c.globalAlpha = 1;
    box.forEach(([x, y], i) => { c.beginPath(); c.arc(x, y, r, 0, 2 * Math.PI); c.fillStyle = i === 0 ? "#111" : sub && sub.has(i) ? "#b03a2e" : cls && cls.has(i) ? "#f2c14e" : "#fff"; c.fill(); c.strokeStyle = "#555"; c.lineWidth = 1; c.stroke(); });
    const gl = B.gens.map((g, i) => `<span style="color:${COLS[i]};font-weight:600">${g}</span> (order ${B.order(B.edges.find((e) => e[2] === i && e[0] === 0)[1])})`).join(", ");
    info.innerHTML = `<b>${B.N}</b> elements; generators ${gl}. ${B.abelian ? "Abelian" : "Not abelian"}; ${B.classes.length} conjugacy classes of sizes ${B.classes.map((k) => k.length).sort((a, b) => a - b).join(", ")}. ` +
      `<b>${B.simple ? "Simple" : "Not simple"}</b>${B.simple ? (B.abelian ? " (cyclic of prime order)" : ": no normal subgroup other than {e} and the whole group") : ": it has a proper non-trivial normal subgroup"}.` +
      (pick == null ? " <i>Click a node.</i>" : ` Selected element has order <b>${B.order(pick)}</b>; its conjugacy class (yellow) has ${B.classes.find((k) => k.includes(pick)).length} elements, its cyclic subgroup (red, with the identity in black) has ${B.order(pick)}.`);
  }
  function load() { B = build(sel.value); P = layout(B); pick = null; draw(); }
  cv.onclick = (ev) => { const rc = cv.getBoundingClientRect(), x = ev.clientX - rc.left, y = ev.clientY - rc.top; let best = null, bd = 400; box.forEach(([bx, by], i) => { const d2 = (bx - x) ** 2 + (by - y) ** 2; if (d2 < bd) { bd = d2; best = i; } }); pick = best; draw(); };
  sel.onchange = load; load();
}
