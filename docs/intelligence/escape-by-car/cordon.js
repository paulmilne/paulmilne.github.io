// Containment on a road network. A fugitive leaves the centre at time 0; after time t he could be at any junction he can
// reach by then (orange). Click junctions to place roadblocks and see whether the orange set is sealed off from the edge
// of the map, or ask for the minimum cordon (Menger's theorem, computed as a maximum flow).
const N = 25;
function lcg(seed) { let s = seed >>> 0; return () => ((s = (1664525 * s + 1013904223) >>> 0) / 4294967296); }
export function buildNetwork(seed = 7) {
  const r = lcg(seed), adj = Array.from({ length: N * N }, () => []);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const v = y * N + x;
    for (const [dx, dy] of [[1, 0], [0, 1]]) { const x2 = x + dx, y2 = y + dy;
      if (x2 < N && y2 < N && r() > 0.15) { const u = y2 * N + x2, c = 1 + 2 * r(); adj[v].push([u, c]); adj[u].push([v, c]); } }
  }
  return adj;
}
export function dijkstra(adj, s) {
  const D = new Array(adj.length).fill(Infinity); D[s] = 0; const done = new Uint8Array(adj.length);
  for (let k = 0; k < adj.length; k++) { let v = -1, b = Infinity; for (let i = 0; i < adj.length; i++) if (!done[i] && D[i] < b) { b = D[i]; v = i; }
    if (v < 0) break; done[v] = 1; for (const [u, c] of adj[v]) if (D[v] + c < D[u]) D[u] = D[v] + c; }
  return D;
}
const onEdge = v => { const x = v % N, y = Math.floor(v / N); return x === 0 || y === 0 || x === N - 1 || y === N - 1; };
export function sealed(adj, S, blocks) {           // can anyone in S reach the edge without passing a roadblock?
  const seen = new Uint8Array(adj.length), q = [];
  for (const v of S) { seen[v] = 1; q.push(v); }
  while (q.length) { const v = q.pop(); if (onEdge(v)) return false;
    for (const [u] of adj[v]) if (!seen[u] && !blocks.has(u)) { seen[u] = 1; q.push(u); } }
  return true;
}
export function minCordon(adj, S) {               // node-split maximum flow from S to the edge; returns the cut vertices
  const n = adj.length, INF = 1e9, src = 2 * n, snk = 2 * n + 1, g = Array.from({ length: 2 * n + 2 }, () => []), cap = new Map();
  const key = (a, b) => a * (2 * n + 2) + b;
  const add = (a, b, c) => { if (!cap.has(key(a, b))) { g[a].push(b); g[b].push(a); if (!cap.has(key(b, a))) cap.set(key(b, a), 0); cap.set(key(a, b), 0); } cap.set(key(a, b), cap.get(key(a, b)) + c); };
  for (let v = 0; v < n; v++) add(2 * v, 2 * v + 1, S.has(v) ? INF : 1);
  for (let v = 0; v < n; v++) for (const [u] of adj[v]) add(2 * v + 1, 2 * u, INF);
  for (const v of S) add(src, 2 * v, INF);
  for (let v = 0; v < n; v++) if (onEdge(v) && !S.has(v)) add(2 * v + 1, snk, INF);
  for (;;) {
    const par = new Map([[src, -1]]), q = [src];
    for (let i = 0; i < q.length && !par.has(snk); i++) { const a = q[i]; for (const b of g[a]) if (!par.has(b) && cap.get(key(a, b)) > 0) { par.set(b, a); q.push(b); } }
    if (!par.has(snk)) { const cut = []; for (let v = 0; v < n; v++) if (par.has(2 * v) && !par.has(2 * v + 1)) cut.push(v); return cut; }
    let f = INF; for (let b = snk; par.get(b) !== -1; b = par.get(b)) f = Math.min(f, cap.get(key(par.get(b), b)));
    for (let b = snk; par.get(b) !== -1; b = par.get(b)) { const a = par.get(b); cap.set(key(a, b), cap.get(key(a, b)) - f); cap.set(key(b, a), cap.get(key(b, a)) + f); }
  }
}
export function mountCordon(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const box = el("div", "cd-box"), cv = el("canvas", "cd-canvas"), side = el("div", "cd-side"); box.append(cv, side); host.append(box);
  const lab = el("label", "cd-lab"), ls = el("span"), ti = el("input"); ti.type = "range"; Object.assign(ti, { min: 1, max: 16, step: 0.5, value: 6 }); lab.append(ls, ti); side.append(lab);
  const btns = el("div", "cd-btns"), bMin = el("button", "cd-btn", "Show the minimum cordon"), bClr = el("button", "cd-btn", "Clear roadblocks"); btns.append(bMin, bClr); side.append(btns);
  const info = el("div", "cd-info"); side.append(info);
  const adj = buildNetwork(), centre = Math.floor(N / 2) * N + Math.floor(N / 2), D = dijkstra(adj, centre);
  let blocks = new Set(), shownMin = null;
  const reach = () => { const S = new Set(); for (let v = 0; v < adj.length; v++) if (D[v] <= +ti.value) S.add(v); return S; };
  function draw() {
    const S = reach(); ls.textContent = `Time since the escape: ${(+ti.value).toFixed(1)}`;
    const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth ? host.clientWidth - 260 : 420, 420), cs = W / N;
    cv.style.width = W + "px"; cv.style.height = W + "px"; cv.width = W * d; cv.height = W * d;
    const ctx = cv.getContext("2d"); ctx.scale(d, d); ctx.fillStyle = "#fff"; ctx.fillRect(0, 0, W, W);
    const P = v => [(v % N + 0.5) * cs, (Math.floor(v / N) + 0.5) * cs];
    ctx.strokeStyle = "#d4d4d4"; ctx.lineWidth = 1;
    for (let v = 0; v < adj.length; v++) for (const [u] of adj[v]) if (u > v) { const [x1, y1] = P(v), [x2, y2] = P(u); ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke(); }
    for (const v of S) { const [x, y] = P(v); ctx.fillStyle = "#d9622b"; ctx.beginPath(); ctx.arc(x, y, cs * 0.18, 0, 2 * Math.PI); ctx.fill(); }
    const drawBlock = (v, col) => { const [x, y] = P(v); ctx.fillStyle = col; ctx.fillRect(x - cs * 0.3, y - cs * 0.3, cs * 0.6, cs * 0.6); };
    if (shownMin) for (const v of shownMin) drawBlock(v, "rgba(42,157,111,.55)");
    for (const v of blocks) drawBlock(v, "#1f5fa8");
    const ok = sealed(adj, S, blocks);
    info.innerHTML = `The fugitive could be at <b>${S.size}</b> junctions. Roadblocks placed: <b>${blocks.size}</b>. ` +
      (ok ? `<b style="color:#2a9d6f">Sealed.</b>` : `<b style="color:#d9622b">Not sealed:</b> a route to the edge is still open.`) +
      (shownMin ? `<br>The minimum cordon (green) needs <b>${shownMin.length}</b> roadblocks.` : "") +
      `<br>Click a junction outside the orange set to place or remove a roadblock.`;
  }
  cv.onclick = (e) => { const r = cv.getBoundingClientRect(), cs = r.width / N, x = Math.floor((e.clientX - r.left) / cs), y = Math.floor((e.clientY - r.top) / cs);
    if (x < 0 || y < 0 || x >= N || y >= N) return; const v = y * N + x; if (reach().has(v)) return; blocks.has(v) ? blocks.delete(v) : blocks.add(v); draw(); };
  ti.oninput = () => { shownMin = null; draw(); };
  bMin.onclick = () => { shownMin = minCordon(adj, reach()); draw(); };
  bClr.onclick = () => { blocks = new Set(); shownMin = null; draw(); };
  draw();
}
