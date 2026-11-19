// A 3-SAT playground. A random formula in n variables with m = alpha n clauses. Click a variable to flip it: checking
// an assignment is instant, and each clause turns green when one of its literals is true. Finding a satisfying
// assignment is the hard part: "Solve" runs DPLL (unit propagation and branching) and reports how many search nodes
// it needed; "Sweep" solves many random formulas at each alpha and plots the fraction that are satisfiable.
function prng(seed) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
export function randomFormula(n, m, r = Math.random) {
  const cl = [];
  for (let k = 0; k < m; k++) { const vs = new Set(); while (vs.size < 3) vs.add(1 + Math.floor(r() * n)); cl.push([...vs].map(v => (r() < 0.5 ? -v : v))); }
  return cl;
}
export function dpll(clauses) {
  let nodes = 0;
  const simplify = (cls, lit) => { const out = [];
    for (const c of cls) { if (c.includes(lit)) continue; if (c.includes(-lit)) { const c2 = c.filter(x => x !== -lit); if (!c2.length) return null; out.push(c2); } else out.push(c); }
    return out; };
  const solve = (cls, asg) => {
    nodes++;
    for (;;) { const u = cls.find(c => c.length === 1); if (!u) break; asg = { ...asg, [Math.abs(u[0])]: u[0] > 0 }; cls = simplify(cls, u[0]); if (cls === null) return null; }
    if (!cls.length) return asg;
    const k = Math.min(...cls.map(c => c.length)), cnt = new Map();
    for (const c of cls) if (c.length === k) for (const x of c) cnt.set(x, (cnt.get(x) || 0) + 1);
    let lit = 0, best = -1; for (const [x, v] of cnt) if (v > best) { best = v; lit = x; }
    for (const l of [lit, -lit]) { const c2 = simplify(cls, l); if (c2 !== null) { const r = solve(c2, { ...asg, [Math.abs(l)]: l > 0 }); if (r) return r; } }
    return null;
  };
  const a = solve(clauses.map(c => c.slice()), {});
  return { sat: !!a, assignment: a, nodes };
}
export function mountSAT(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "st-wrap"), ctl = el("div", "st-ctl"), vars = el("div", "st-vars"), stat = el("div", "st-stat"), clauses = el("div", "st-clauses");
  const sweepBox = el("div", "st-sweep"), cv = el("canvas", "st-canvas"); sweepBox.append(cv);
  wrap.append(ctl, vars, stat, clauses, sweepBox); host.append(wrap);
  const mk = (min, max, step, val) => { const l = el("label", "st-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); l.append(s, i); ctl.append(l); return [i, s]; };
  const [sn, ln] = mk(5, 20, 1, 12), [sa, la] = mk(1, 8, 0.1, 4.3);
  const btns = el("div", "st-btns"), bNew = el("button", "st-btn", "New formula"), bSolve = el("button", "st-btn", "Solve (DPLL)"), bSweep = el("button", "st-btn", "Sweep α (n = 30)");
  btns.append(bNew, bSolve, bSweep); ctl.append(btns);
  let F = [], A = [], n = 12;
  const litTrue = (l) => (l > 0 ? A[l] : !A[-l]), name = (l) => (l < 0 ? "¬" : "") + "x" + Math.abs(l);
  function render(msg) {
    vars.innerHTML = ""; for (let v = 1; v <= n; v++) { const b = el("button", "st-var" + (A[v] ? " on" : ""), `x${v}<br><b>${A[v] ? "T" : "F"}</b>`); b.onclick = () => { A[v] = !A[v]; render(); }; vars.append(b); }
    const okc = F.map(c => c.some(litTrue)), nOk = okc.filter(Boolean).length;
    clauses.innerHTML = F.map((c, i) => `<span class="st-cl ${okc[i] ? "ok" : "no"}">(${c.map(l => `<span class="${litTrue(l) ? "t" : ""}">${name(l)}</span>`).join(" ∨ ")})</span>`).join("");
    stat.innerHTML = `<span><b>${nOk}</b> of ${F.length} clauses satisfied${nOk === F.length ? ' <b style="color:#2a9d6f">— a satisfying assignment!</b>' : ""}</span>${msg ? `<span>${msg}</span>` : ""}`;
  }
  function fresh() { n = +sn.value; const m = Math.round(+sa.value * n); F = randomFormula(n, m); A = Array(n + 1).fill(false); ln.textContent = `Variables n = ${n}`; la.textContent = `Clauses per variable α = ${(+sa.value).toFixed(1)}  (m = ${m})`; render(); }
  bNew.onclick = fresh; sn.oninput = fresh; sa.oninput = fresh;
  bSolve.onclick = () => { const r = dpll(F);
    if (r.sat) { for (let v = 1; v <= n; v++) A[v] = r.assignment[v] ?? false; render(`DPLL found one in ${r.nodes} search nodes.`); }
    else render(`<b style="color:#d9622b">Unsatisfiable</b>: DPLL searched ${r.nodes} nodes and proved that no assignment works.`); };
  bSweep.onclick = () => {
    const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth || 640, 700), H = 200; cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d;
    const ctx = cv.getContext("2d"), r = prng(42), al = [], ps = [], nd = [];
    for (let a = 2; a <= 7.001; a += 0.25) { let s = 0, tot = 0; for (let k = 0; k < 50; k++) { const res = dpll(randomFormula(30, Math.round(a * 30), r)); s += res.sat; tot += res.nodes; } al.push(a); ps.push(s / 50); nd.push(tot / 50); }
    const X = (a) => 36 * d + (cv.width - 46 * d) * (a - 2) / 5, Y = (p) => 12 * d + (cv.height - 40 * d) * (1 - p), mx = Math.max(...nd), mn = Math.min(...nd);
    ctx.clearRect(0, 0, cv.width, cv.height); ctx.font = `${9 * d}px sans-serif`; ctx.fillStyle = "#888"; ctx.strokeStyle = "#eee";
    [0, 0.5, 1].forEach(p => { ctx.beginPath(); ctx.moveTo(36 * d, Y(p)); ctx.lineTo(cv.width, Y(p)); ctx.stroke(); ctx.fillText(p.toFixed(1), 8 * d, Y(p) + 3 * d); });
    [2, 3, 4, 5, 6, 7].forEach(a => ctx.fillText(String(a), X(a) - 3 * d, cv.height - 16 * d)); ctx.fillText("clauses per variable α", cv.width / 2 - 40 * d, cv.height - 3 * d);
    ctx.setLineDash([4 * d, 3 * d]); ctx.strokeStyle = "#222"; ctx.beginPath(); ctx.moveTo(X(4.27), 8 * d); ctx.lineTo(X(4.27), cv.height - 28 * d); ctx.stroke(); ctx.setLineDash([]);
    const line = (vals, col) => { ctx.strokeStyle = col; ctx.lineWidth = 2 * d; ctx.beginPath(); vals.forEach((v, i) => i ? ctx.lineTo(X(al[i]), Y(v)) : ctx.moveTo(X(al[i]), Y(v))); ctx.stroke(); };
    line(ps, "#1f5fa8"); line(nd.map(v => (v - mn) / (mx - mn)), "#d9622b");
    ctx.fillStyle = "#1f5fa8"; ctx.font = `${10 * d}px sans-serif`; ctx.fillText("fraction satisfiable", X(2.1), Y(0.78)); ctx.fillStyle = "#d9622b"; ctx.fillText("mean DPLL search nodes (scaled)", X(2.1), Y(0.66));
  };
  fresh();
}
