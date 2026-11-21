// WalkSAT on random 3-SAT. Start from a random assignment; repeatedly pick an unsatisfied clause and flip one of its
// variables: with probability p a random one (noise), otherwise the one that breaks the fewest currently satisfied
// clauses (greed). Flips that break nothing are always taken.
function prng(seed) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
export function randomFormula(n, m, r) {
  const cl = []; for (let k = 0; k < m; k++) { const vs = new Set(); while (vs.size < 3) vs.add(1 + Math.floor(r() * n)); cl.push([...vs].map(v => (r() < 0.5 ? -v : v))); } return cl;
}
export function makeWalker(n, clauses, p, r) {
  const m = clauses.length, A = new Uint8Array(n + 1), ntrue = new Int32Array(m), occ = Array.from({ length: 2 * n + 1 }, () => []);
  clauses.forEach((c, j) => c.forEach(l => occ[l + n].push(j)));
  for (let v = 1; v <= n; v++) A[v] = r() < 0.5 ? 1 : 0;
  const isT = (l) => (l > 0 ? A[l] === 1 : A[-l] === 0);
  const unsat = [], pos = new Int32Array(m).fill(-1);
  const add = (j) => { if (pos[j] < 0) { pos[j] = unsat.length; unsat.push(j); } }, del = (j) => { const i = pos[j]; if (i >= 0) { const last = unsat.pop(); if (last !== j) { unsat[i] = last; pos[last] = i; } pos[j] = -1; } };
  clauses.forEach((c, j) => { ntrue[j] = c.reduce((a, l) => a + (isT(l) ? 1 : 0), 0); if (!ntrue[j]) add(j); });
  let flips = 0;
  const brk = (v) => { const l = A[v] ? v : -v; let b = 0; for (const k of occ[l + n]) if (ntrue[k] === 1) b++; return b; };
  function step() {
    if (!unsat.length) return true;
    const c = clauses[unsat[Math.floor(r() * unsat.length)]], bs = c.map(l => brk(Math.abs(l)));
    let v; const z = bs.indexOf(0);
    if (z >= 0) v = Math.abs(c[z]); else if (r() < p) v = Math.abs(c[Math.floor(r() * 3)]); else v = Math.abs(c[bs.indexOf(Math.min(...bs))]);
    const lt = A[v] ? v : -v; A[v] ^= 1; flips++;
    for (const k of occ[lt + n]) { if (--ntrue[k] === 0) add(k); }
    for (const k of occ[-lt + n]) { if (++ntrue[k] === 1) del(k); }
    return unsat.length === 0;
  }
  return { step, get unsat() { return unsat.length; }, get flips() { return flips; } };
}
export function solve(n, clauses, p, maxFlips, seed) { const w = makeWalker(n, clauses, p, prng(seed)); for (let i = 0; i < maxFlips; i++) if (w.step()) return w.flips; return null; }
export function mountWalk(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "ws-wrap"), ctl = el("div", "ws-ctl"), cv = el("canvas", "ws-canvas"), info = el("div", "ws-info"), cv2 = el("canvas", "ws-canvas"); wrap.append(ctl, cv, info, cv2); host.append(wrap); cv2.style.display = "none";
  const mk = (min, max, step, val) => { const l = el("label", "ws-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); l.append(s, i); ctl.append(l); return [i, s]; };
  const [sn, ln] = mk(50, 1000, 10, 300), [sa, la] = mk(2, 5, 0.05, 4.0), [sp, lp] = mk(0, 1, 0.05, 0.5);
  const bRun = el("button", "ws-btn", "Run"), bNew = el("button", "ws-btn", "New formula"), bSweep = el("button", "ws-btn", "Sweep noise (n = 100, α = 4)"); ctl.append(bRun, bNew, bSweep);
  let seed = 1, F = null, W = null, hist = [], running = false, n = 300;
  const d = window.devicePixelRatio || 1, Wd = Math.min(host.clientWidth || 700, 720);
  const size = (c, H) => { c.style.width = Wd + "px"; c.style.height = H + "px"; c.width = Wd * d; c.height = H * d; const x = c.getContext("2d"); x.setTransform(d, 0, 0, d, 0, 0); return x; };
  const label = () => { n = +sn.value; ln.textContent = `Variables n = ${n}`; la.textContent = `Clauses per variable α = ${(+sa.value).toFixed(2)} (m = ${Math.round(+sa.value * n)})`; lp.textContent = `Noise p = ${(+sp.value).toFixed(2)}`; };
  function fresh() { label(); const r = prng(seed); F = randomFormula(n, Math.round(+sa.value * n), r); W = makeWalker(n, F, +sp.value, prng(seed + 99)); hist = [[0, W.unsat]]; running = false; draw(); }
  function draw() {
    const c = size(cv, 220); c.clearRect(0, 0, Wd, 220); const L = 46, Rr = 10, T = 12, B = 28, maxF = Math.max(1000, hist[hist.length - 1][0]), maxU = Math.max(...hist.map(h => h[1]), 1);
    const X = (f) => L + (Wd - L - Rr) * Math.log10(1 + f) / Math.log10(1 + maxF), Y = (u) => T + (220 - T - B) * (1 - Math.log10(1 + u) / Math.log10(1 + maxU));
    c.strokeStyle = "#eee"; c.fillStyle = "#888"; c.font = "10px sans-serif";
    for (let e = 0; e <= Math.log10(maxF); e++) { const x = X(10 ** e); c.beginPath(); c.moveTo(x, T); c.lineTo(x, 220 - B); c.stroke(); c.fillText(e < 3 ? String(10 ** e) : e < 6 ? `${10 ** (e - 3)}k` : `${10 ** (e - 6)}M`, x - 6, 220 - B + 12); }
    [0, 1, 10, 100, 1000].filter(u => u <= maxU).forEach(u => { c.fillText(String(u), 6, Y(u) + 3); });
    c.fillText("flips (log scale)", Wd / 2 - 40, 216); c.fillText("unsatisfied", 4, T + 2);
    c.strokeStyle = "#1f5fa8"; c.lineWidth = 1.6; c.beginPath(); hist.forEach(([f, u], i) => i ? c.lineTo(X(f), Y(u)) : c.moveTo(X(f), Y(u))); c.stroke(); c.lineWidth = 1;
    info.innerHTML = W.unsat === 0 ? `<b style="color:#2a9d6f">Satisfied</b> after <b>${W.flips.toLocaleString()}</b> flips.` : `${W.unsat} clauses unsatisfied after ${W.flips.toLocaleString()} flips.${W.flips >= 2e6 ? " Giving up: WalkSAT cannot prove a formula unsatisfiable, only fail to find a solution." : ""}`;
  }
  function loop() { if (!running) return; const t0 = performance.now(); while (performance.now() - t0 < 25 && W.unsat && W.flips < 2e6) { for (let i = 0; i < 200; i++) if (W.step()) break; hist.push([W.flips, W.unsat]); }
    if (hist.length > 4000) hist = hist.filter((_, i) => i % 2 === 0 || i === hist.length - 1); draw(); if (W.unsat && W.flips < 2e6) requestAnimationFrame(loop); else running = false; }
  bRun.onclick = () => { if (!running) { if (!W.unsat || W.flips >= 2e6) fresh(); running = true; requestAnimationFrame(loop); } };
  bNew.onclick = () => { seed++; fresh(); }; [sn, sa, sp].forEach(i => i.oninput = fresh);
  bSweep.onclick = () => {
    const ps = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1], r = prng(7), inst = []; while (inst.length < 15) { const f = randomFormula(100, 400, r); if (solve(100, f, 0.5, 200000, 3) !== null) inst.push(f); }
    const med = ps.map(p => { const v = inst.map((f, k) => solve(100, f, p, 100000, k + 1) ?? 1e5).sort((a, b) => a - b); return v[7]; });
    cv2.style.display = "block"; const c = size(cv2, 180); c.clearRect(0, 0, Wd, 180); const L = 46, X = (p) => L + (Wd - L - 10) * p, mx = Math.log10(1e5), Y = (v) => 12 + 140 * (1 - Math.log10(v) / mx);
    c.strokeStyle = "#eee"; c.fillStyle = "#888"; c.font = "10px sans-serif"; [1e1, 1e2, 1e3, 1e4, 1e5].forEach(v => { c.beginPath(); c.moveTo(L, Y(v)); c.lineTo(Wd - 10, Y(v)); c.stroke(); c.fillText(v >= 1e3 ? `${v / 1e3}k` : String(v), 6, Y(v) + 3); });
    ps.forEach(p => c.fillText(p.toFixed(1), X(p) - 7, 170));
    c.strokeStyle = "#d9622b"; c.fillStyle = "#d9622b"; c.lineWidth = 2; c.beginPath(); med.forEach((v, i) => i ? c.lineTo(X(ps[i]), Y(v)) : c.moveTo(X(ps[i]), Y(v))); c.stroke(); med.forEach((v, i) => { c.beginPath(); c.arc(X(ps[i]), Y(v), 3, 0, 2 * Math.PI); c.fill(); });
    c.fillStyle = "#555"; c.fillText("median flips to solve (cap 100k) against noise p", L + 4, 10);
  };
  fresh();
}
