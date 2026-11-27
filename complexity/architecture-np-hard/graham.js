// Graham's scheduling anomalies as a programme plan. Nine work packages, some dependencies, a number of teams. Greedy
// list scheduling: whenever a team is free it takes the first package in the priority list whose predecessors are done.
// Adding a team, shortening every package or removing a dependency can each make the programme finish LATER.
const BASE = [3, 2, 2, 2, 4, 4, 4, 4, 9];
const EDGES = [[1, 9], [4, 5], [4, 6], [4, 7], [4, 8]];
export function listSchedule(dur, edges, m, order) {
  const n = dur.length, pred = Array.from({ length: n + 1 }, () => []);
  for (const [a, b] of edges) pred[b].push(a);
  const start = new Array(n + 1).fill(-1), fin = new Array(n + 1).fill(Infinity), team = new Array(n + 1).fill(-1);
  const busy = new Array(m).fill(0); let t = 0, placed = 0;
  while (placed < n) {
    for (let k = 0; k < m; k++) {
      if (busy[k] > t + 1e-9) continue;
      let pick = -1;
      for (const j of order) if (start[j] < 0 && pred[j].every(p => fin[p] <= t + 1e-9)) { pick = j; break; }
      if (pick < 0) break;
      start[pick] = t; fin[pick] = t + dur[pick - 1]; team[pick] = k; busy[k] = fin[pick]; placed++;
    }
    let nt = Infinity; for (let k = 0; k < m; k++) if (busy[k] > t + 1e-9) nt = Math.min(nt, busy[k]);
    if (nt === Infinity) break; t = nt;
  }
  let ms = 0; for (let j = 1; j <= n; j++) ms = Math.max(ms, fin[j]);
  return { makespan: ms, start, team };
}
export function lowerBound(dur, edges, m) {
  const n = dur.length, pred = Array.from({ length: n + 1 }, () => []), ef = new Array(n + 1).fill(0);
  for (const [a, b] of edges) pred[b].push(a);
  const memo = (j) => ef[j] || (ef[j] = dur[j - 1] + Math.max(0, ...pred[j].map(memo)));
  let cp = 0; for (let j = 1; j <= n; j++) cp = Math.max(cp, memo(j));
  return Math.max(cp, Math.ceil(dur.reduce((a, b) => a + b, 0) / m));
}
export function bestOrder(dur, edges, m) {
  const n = dur.length, a = Array.from({ length: n }, (_, i) => i + 1), lb = lowerBound(dur, edges, m);
  let best = listSchedule(dur, edges, m, a).makespan, bestA = a.slice(), tried = 1;
  const c = new Array(n).fill(0); let i = 0;
  while (i < n && best > lb) {                                     // Heap's algorithm over all n! priority lists
    if (c[i] < i) { const k = i % 2 ? c[i] : 0; [a[k], a[i]] = [a[i], a[k]];
      const r = listSchedule(dur, edges, m, a).makespan; tried++; if (r < best) { best = r; bestA = a.slice(); }
      c[i]++; i = 0; } else { c[i] = 0; i++; }
  }
  return { makespan: best, order: bestA, tried, lb };
}
// Critical path first: rank each package by the longest chain of work from its start to the end of the programme.
export function criticalPathOrder(dur, edges) {
  const n = dur.length, succ = Array.from({ length: n + 1 }, () => []), tail = new Array(n + 1).fill(0);
  for (const [a, b] of edges) succ[a].push(b);
  const memo = (j) => tail[j] || (tail[j] = dur[j - 1] + Math.max(0, ...succ[j].map(memo)));
  return Array.from({ length: n }, (_, i) => i + 1).sort((a, b) => memo(b) - memo(a) || a - b);
}
export function mountGraham(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "gr-wrap"), ctl = el("div", "gr-ctl"), deps = el("div", "gr-deps"), info = el("div", "gr-info"), cv = el("canvas", "gr-canvas");
  wrap.append(ctl, deps, cv, info); host.append(wrap);
  const tl = el("label", "gr-lab"), ts = el("span"), ti = el("input"); ti.type = "range"; Object.assign(ti, { min: 1, max: 6, step: 1, value: 3 }); tl.append(ts, ti);
  const sh = el("label", "gr-chk"), shi = el("input"); shi.type = "checkbox"; sh.append(shi, document.createTextNode(" every package one week shorter"));
  const bBest = el("button", "gr-btn", "Find the best priority order"), bCP = el("button", "gr-btn", "Critical path first"), bReset = el("button", "gr-btn", "Reset");
  ctl.append(tl, sh, bCP, bBest, bReset);
  const on = EDGES.map(() => true), boxes = EDGES.map(([a, b], i) => { const l = el("label", "gr-chk"), c = el("input"); c.type = "checkbox"; c.checked = true;
    c.onchange = () => { on[i] = c.checked; order = [1, 2, 3, 4, 5, 6, 7, 8, 9]; draw(); }; l.append(c, document.createTextNode(` T${a} before T${b}`)); deps.append(l); return c; });
  deps.prepend(el("span", "gr-dl", "Dependencies:"));
  let order = [1, 2, 3, 4, 5, 6, 7, 8, 9], note = "";
  const cols = ["#4e79a7", "#f28e2b", "#59a14f", "#e15759", "#9c6ec9", "#9c755f", "#e57fc0", "#8f8f8f", "#b9b62c"];
  const state = () => ({ dur: BASE.map(d => d - (shi.checked ? 1 : 0)), edges: EDGES.filter((_, i) => on[i]), m: +ti.value });
  function draw() {
    const { dur, edges, m } = state(); ts.textContent = `Teams: ${m}`;
    const r = listSchedule(dur, edges, m, order), lb = lowerBound(dur, edges, m);
    const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth || 700, 720), row = 30, H = 34 + m * row + 26;
    cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d;
    const ctx = cv.getContext("2d"); ctx.scale(d, d); ctx.clearRect(0, 0, W, H);
    const T = Math.max(18, 2 * Math.ceil((r.makespan + 2) / 2)), L = 58, X = (t) => L + (W - L - 12) * t / T;
    ctx.font = "10px sans-serif"; ctx.fillStyle = "#888"; ctx.strokeStyle = "#eee";
    for (let t = 0; t <= T; t += (T > 24 ? 4 : 2)) { ctx.beginPath(); ctx.moveTo(X(t), 24); ctx.lineTo(X(t), 24 + m * row); ctx.stroke(); ctx.fillText(String(t), X(t) - 3, 36 + m * row); }
    ctx.fillText("weeks", X(T / 2) - 14, 50 + m * row);
    for (let k = 0; k < m; k++) { ctx.fillStyle = "#555"; ctx.fillText(`team ${k + 1}`, 4, 24 + k * row + 19); }
    for (let j = 1; j <= 9; j++) { const s = r.start[j], k = r.team[j];
      ctx.fillStyle = cols[j - 1]; ctx.fillRect(X(s), 24 + k * row + 3, X(s + dur[j - 1]) - X(s) - 1, row - 6);
      ctx.fillStyle = "#fff"; ctx.font = "bold 10px sans-serif"; ctx.fillText(`T${j}`, X(s + dur[j - 1] / 2) - 6, 24 + k * row + 19); ctx.font = "10px sans-serif"; }
    ctx.strokeStyle = "#111"; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(X(r.makespan), 18); ctx.lineTo(X(r.makespan), 26 + m * row); ctx.stroke(); ctx.lineWidth = 1;
    ctx.setLineDash([4, 3]); ctx.strokeStyle = "#2a9d6f"; ctx.beginPath(); ctx.moveTo(X(lb), 18); ctx.lineTo(X(lb), 26 + m * row); ctx.stroke(); ctx.setLineDash([]);
    ctx.fillStyle = "#111"; ctx.fillText(`finish ${r.makespan}`, X(r.makespan) + 4, 14); ctx.fillStyle = "#2a9d6f"; ctx.fillText(`bound ${lb}`, Math.max(L, X(lb) - 52), 14);
    info.innerHTML = `Priority order: <b>${order.map(j => "T" + j).join(" ")}</b>. Greedy plan finishes in week <b>${r.makespan}</b>; no plan can beat <b style="color:#2a9d6f">${lb}</b> (the longer of the critical path and total work ÷ teams).${note ? "<br>" + note : ""}`;
    note = "";
  }
  ti.oninput = () => { order = [1, 2, 3, 4, 5, 6, 7, 8, 9]; draw(); }; shi.onchange = ti.oninput;
  bReset.onclick = () => { ti.value = 3; shi.checked = false; boxes.forEach((c, i) => { c.checked = true; on[i] = true; }); order = [1, 2, 3, 4, 5, 6, 7, 8, 9]; draw(); };
  bCP.onclick = () => { const { dur, edges } = state(); order = criticalPathOrder(dur, edges);
    note = "Packages ranked by the longest chain of work from their start to the end of the programme."; draw(); };
  bBest.onclick = () => { const { dur, edges, m } = state(), t0 = performance.now(), b = bestOrder(dur, edges, m); order = b.order;
    note = `Searched ${b.tried.toLocaleString()} of the 362,880 priority orders in ${Math.round(performance.now() - t0)} ms${b.makespan === b.lb ? ", stopping when one reached the bound" : ""}.`; draw(); };
  draw();
}
