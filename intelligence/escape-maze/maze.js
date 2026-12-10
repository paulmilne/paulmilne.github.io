// Escape in a maze. Steer the evader (blue) with the arrow keys or the buttons; the pursuers follow the arcade-style
// targeting rules: chaser (C) heads for you, ambusher (A) for 4 cells ahead of you, pincer (P) for the point that doubles
// the vector from C to 2 cells ahead of you, shy (S) chases until close and then heads for its corner. Pursuers never
// reverse except when the mode changes, and choose at each junction the cell nearest their target in a straight line.
export const MAZE = {"W":13,"H":13,"edges":[[[0,0],[1,0]],[[0,0],[0,1]],[[0,1],[1,1]],[[0,1],[0,2]],[[0,2],[1,2]],[[0,2],[0,3]],[[0,3],[0,4]],[[0,4],[0,5]],[[0,5],[0,6]],[[0,6],[0,7]],[[0,6],[1,6]],[[0,6],[12,6]],[[0,7],[0,8]],[[0,8],[0,9]],[[0,9],[0,10]],[[0,9],[1,9]],[[0,10],[0,11]],[[0,11],[0,12]],[[0,11],[1,11]],[[0,12],[1,12]],[[1,0],[1,1]],[[1,0],[2,0]],[[1,2],[1,3]],[[1,3],[2,3]],[[1,3],[1,4]],[[1,4],[1,5]],[[1,5],[1,6]],[[1,6],[1,7]],[[1,7],[2,7]],[[1,8],[1,9]],[[1,8],[2,8]],[[1,10],[1,11]],[[1,10],[2,10]],[[1,12],[2,12]],[[2,0],[2,1]],[[2,0],[3,0]],[[2,1],[2,2]],[[2,2],[3,2]],[[2,3],[2,4]],[[2,3],[3,3]],[[2,4],[2,5]],[[2,5],[2,6]],[[2,5],[3,5]],[[2,6],[3,6]],[[2,7],[2,8]],[[2,9],[2,10]],[[2,9],[3,9]],[[2,10],[2,11]],[[2,11],[3,11]],[[2,12],[3,12]],[[3,0],[3,1]],[[3,0],[4,0]],[[3,1],[3,2]],[[3,2],[4,2]],[[3,3],[3,4]],[[3,4],[4,4]],[[3,5],[4,5]],[[3,6],[3,7]],[[3,6],[4,6]],[[3,7],[3,8]],[[3,8],[3,9]],[[3,9],[3,10]],[[3,10],[4,10]],[[3,11],[4,11]],[[3,12],[4,12]],[[4,0],[4,1]],[[4,1],[4,2]],[[4,2],[4,3]],[[4,3],[4,4]],[[4,5],[5,5]],[[4,6],[4,7]],[[4,6],[5,6]],[[4,7],[4,8]],[[4,8],[5,8]],[[4,9],[4,10]],[[4,9],[5,9]],[[4,10],[5,10]],[[4,11],[4,12]],[[5,0],[5,1]],[[5,0],[6,0]],[[5,1],[5,2]],[[5,2],[5,3]],[[5,3],[5,4]],[[5,4],[5,5]],[[5,6],[5,7]],[[5,7],[6,7]],[[5,8],[6,8]],[[5,9],[6,9]],[[5,10],[5,11]],[[5,11],[5,12]],[[5,11],[6,11]],[[5,12],[6,12]],[[6,0],[6,1]],[[6,0],[7,0]],[[6,1],[6,2]],[[6,2],[7,2]],[[6,3],[6,4]],[[6,3],[7,3]],[[6,4],[6,5]],[[6,5],[6,6]],[[6,5],[7,5]],[[6,6],[7,6]],[[6,7],[7,7]],[[6,8],[6,9]],[[6,9],[7,9]],[[6,10],[7,10]],[[6,10],[6,11]],[[6,12],[7,12]],[[7,0],[7,1]],[[7,0],[8,0]],[[7,1],[8,1]],[[7,2],[7,3]],[[7,4],[7,5]],[[7,4],[8,4]],[[7,6],[8,6]],[[7,7],[7,8]],[[7,8],[8,8]],[[7,9],[8,9]],[[7,10],[7,11]],[[7,10],[8,10]],[[7,11],[7,12]],[[8,0],[9,0]],[[8,0],[8,1]],[[8,1],[9,1]],[[8,2],[8,3]],[[8,2],[9,2]],[[8,3],[8,4]],[[8,5],[9,5]],[[8,5],[8,6]],[[8,6],[8,7]],[[8,6],[9,6]],[[8,7],[9,7]],[[8,8],[8,9]],[[8,8],[9,8]],[[8,10],[9,10]],[[8,11],[9,11]],[[8,11],[8,12]],[[8,12],[9,12]],[[9,0],[10,0]],[[9,1],[10,1]],[[9,2],[9,3]],[[9,3],[9,4]],[[9,4],[10,4]],[[9,5],[10,5]],[[9,6],[9,7]],[[9,6],[10,6]],[[9,8],[9,9]],[[9,9],[10,9]],[[9,10],[9,11]],[[9,12],[10,12]],[[10,0],[11,0]],[[10,1],[11,1]],[[10,2],[11,2]],[[10,2],[10,3]],[[10,3],[11,3]],[[10,4],[10,5]],[[10,4],[11,4]],[[10,6],[10,7]],[[10,6],[11,6]],[[10,7],[10,8]],[[10,8],[10,9]],[[10,9],[10,10]],[[10,10],[10,11]],[[10,11],[10,12]],[[10,12],[11,12]],[[11,0],[11,1]],[[11,0],[12,0]],[[11,1],[11,2]],[[11,3],[12,3]],[[11,4],[12,4]],[[11,4],[11,5]],[[11,5],[12,5]],[[11,5],[11,6]],[[11,7],[11,8]],[[11,7],[12,7]],[[11,8],[11,9]],[[11,9],[11,10]],[[11,10],[12,10]],[[11,10],[11,11]],[[11,11],[11,12]],[[11,12],[12,12]],[[12,0],[12,1]],[[12,1],[12,2]],[[12,2],[12,3]],[[12,3],[12,4]],[[12,5],[12,6]],[[12,6],[12,7]],[[12,7],[12,8]],[[12,8],[12,9]],[[12,9],[12,10]],[[12,10],[12,11]],[[12,11],[12,12]]]}
;
const DIRS = [[0, -1], [-1, 0], [0, 1], [1, 0]];
export function buildGraph(M = MAZE) {
  const key = (x, y) => y * M.W + x, adj = Array.from({ length: M.W * M.H }, () => []);
  for (const [[ax, ay], [bx, by]] of M.edges) { adj[key(ax, ay)].push(key(bx, by)); adj[key(bx, by)].push(key(ax, ay)); }
  return { adj, key, xy: v => [v % M.W, Math.floor(v / M.W)] };
}
export function bfsAll(adj) { return adj.map((_, s) => { const D = new Array(adj.length).fill(1e9); D[s] = 0; const q = [s];
  for (let i = 0; i < q.length; i++) for (const u of adj[q[i]]) if (D[u] > D[q[i]] + 1) { D[u] = D[q[i]] + 1; q.push(u); } return D; }); }
const HOME = { C: [MAZE.W, -1], A: [-1, -1], P: [MAZE.W, MAZE.H], S: [-1, MAZE.H] };
export function stepDir(g, a, b) { const [ax, ay] = g.xy(a), [bx, by] = g.xy(b); let dx = bx - ax; if (Math.abs(dx) > 1) dx = -Math.sign(dx); return [dx, by - ay]; }
export function choose(g, pos, prev, target) {
  let opts = g.adj[pos].filter(u => u !== prev); if (!opts.length) opts = g.adj[pos];
  const order = d => DIRS.findIndex(e => e[0] === d[0] && e[1] === d[1]);
  return opts.reduce((best, u) => { const [x, y] = g.xy(u), d2 = (x - target[0]) ** 2 + (y - target[1]) ** 2;
    const k = [d2, order(stepDir(g, pos, u))]; return !best || k[0] < best.k[0] || (k[0] === best.k[0] && k[1] < best.k[1]) ? { u, k } : best; }, null).u;
}
export function targets(g, team, P, ev, head, mode) {
  const [ex, ey] = g.xy(ev);
  return team.map((n, i) => {
    if (mode === "scatter") return HOME[n];
    if (n === "C") return [ex, ey];
    if (n === "A") return [ex + 4 * head[0], ey + 4 * head[1]];
    if (n === "P") { const c = team.indexOf("C"), [cx, cy] = g.xy(P[c >= 0 ? c : i]); return [2 * (ex + 2 * head[0]) - cx, 2 * (ey + 2 * head[1]) - cy]; }
    const [px, py] = g.xy(P[i]); return Math.hypot(px - ex, py - ey) > 4 ? [ex, ey] : HOME.S;
  });
}
const SCHED = [["scatter", 35], ["chase", 100], ["scatter", 35], ["chase", 100], ["scatter", 25], ["chase", 100], ["scatter", 25], ["chase", 1e9]];
export function mountMaze(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const box = el("div", "mz-box"), cv = el("canvas", "mz-canvas"), side = el("div", "mz-side"); box.append(cv, side); host.append(box);
  const lab = el("label", "mz-lab"), sel = el("select"); for (const [k, v] of [["mix", "the arcade's four rules"], ["mixs", "the four rules with scatter phases"], ["four", "four plain chasers"]]) sel.append(new Option(v, k));
  lab.append(el("span", null, "Pursuers"), sel); side.append(lab);
  const auto = el("label", "mz-chk"), ai = el("input"); ai.type = "checkbox"; auto.append(ai, document.createTextNode(" autopilot (flees one step at a time)")); side.append(auto);
  const pad = el("div", "mz-pad"), mk = (t, d) => { const b = el("button", "mz-btn", t); b.onclick = () => { want = d; }; return b; };
  pad.append(el("span"), mk("↑", [0, -1]), el("span"), mk("←", [-1, 0]), mk("↓", [0, 1]), mk("→", [1, 0])); side.append(pad);
  const bGo = el("button", "mz-btn mz-go", "Start"); side.append(bGo);
  const info = el("div", "mz-info"); side.append(info);
  const g = buildGraph(), D = bfsAll(g.adj), cellOf = (x, y) => g.key((x + MAZE.W) % MAZE.W, y);
  let team, P, prevP, ev, head, want, t, mode, si, left, run = false, caught = false, timer = null, best = 0;
  const reset = () => {
    team = sel.value === "four" ? ["C", "C", "C", "C"] : ["C", "A", "P", "S"];
    P = [cellOf(6, 4), cellOf(6, 4), cellOf(5, 4), cellOf(7, 4)]; prevP = [null, null, null, null]; ev = cellOf(6, 10); head = [0, -1]; want = [0, -1];
    t = 0; si = 0; const sc = sel.value === "mixs" ? SCHED : [["chase", 1e9]]; mode = sc[0][0]; left = sc[0][1]; caught = false; draw();
  };
  const sched = () => sel.value === "mixs" ? SCHED : [["chase", 1e9]];
  function tick() {
    if (!run || caught) return;
    // evader: turn if the requested direction is open, else carry on, else stop
    let nxt = null;
    if (ai.checked) nxt = g.adj[ev].reduce((b, u) => { const m = Math.min(...P.map(p => D[u][p])); return !b || m > b.m ? { u, m } : b; }, null).u;
    else { const [x, y] = g.xy(ev); for (const d of [want, head]) { const c = cellOf(x + d[0], y + d[1]); if (y + d[1] >= 0 && y + d[1] < MAZE.H && g.adj[ev].includes(c)) { nxt = c; break; } } }
    const prevE = ev; if (nxt !== null) { head = stepDir(g, ev, nxt); ev = nxt; }
    if (P.includes(ev)) { caught = true; }
    else if (t % 16 !== 15) {
      const T = targets(g, team, P, ev, head, mode), nP = P.map((p, i) => choose(g, p, prevP[i], T[i]));
      const swap = nP.some((q, i) => q === prevE && P[i] === ev); prevP = P; P = nP; if (P.includes(ev) || swap) caught = true;
    }
    t++; left--; const sc = sched(); if (left <= 0 && si + 1 < sc.length) { si++; mode = sc[si][0]; left = sc[si][1]; prevP = [null, null, null, null]; }
    if (caught) { run = false; best = Math.max(best, t); bGo.textContent = "Play again"; }
    draw();
  }
  function draw() {
    const d = window.devicePixelRatio || 1, Wd = Math.min(host.clientWidth ? host.clientWidth - 240 : 400, 400), cs = Wd / MAZE.W;
    cv.style.width = Wd + "px"; cv.style.height = Wd + "px"; cv.width = Wd * d; cv.height = Wd * d;
    const ctx = cv.getContext("2d"); ctx.scale(d, d); ctx.fillStyle = "#fbfaf7"; ctx.fillRect(0, 0, Wd, Wd);
    ctx.strokeStyle = "#1b2a4a"; ctx.lineWidth = 3;
    const open = (a, b) => g.adj[a].includes(b);
    for (let y = 0; y < MAZE.H; y++) for (let x = 0; x < MAZE.W; x++) {
      const v = g.key(x, y);
      if (x + 1 < MAZE.W && !open(v, g.key(x + 1, y))) { ctx.beginPath(); ctx.moveTo((x + 1) * cs, y * cs); ctx.lineTo((x + 1) * cs, (y + 1) * cs); ctx.stroke(); }
      if (y + 1 < MAZE.H && !open(v, g.key(x, y + 1))) { ctx.beginPath(); ctx.moveTo(x * cs, (y + 1) * cs); ctx.lineTo((x + 1) * cs, (y + 1) * cs); ctx.stroke(); }
      if (x === 0 && !open(v, g.key(MAZE.W - 1, y))) { ctx.beginPath(); ctx.moveTo(0, y * cs); ctx.lineTo(0, (y + 1) * cs); ctx.moveTo(Wd, y * cs); ctx.lineTo(Wd, (y + 1) * cs); ctx.stroke(); }
    }
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Wd, 0); ctx.moveTo(0, Wd); ctx.lineTo(Wd, Wd); ctx.stroke();
    const cols = { C: "#d9622b", A: "#b0457a", P: "#2a9d6f", S: "#b08d3c" };
    P.forEach((p, i) => { const [x, y] = g.xy(p); ctx.fillStyle = cols[team[i]]; ctx.fillRect(x * cs + cs * .18, y * cs + cs * .18, cs * .64, cs * .64);
      ctx.fillStyle = "#fff"; ctx.font = `bold ${Math.round(cs * .42)}px sans-serif`; ctx.fillText(team[i], x * cs + cs * .36, y * cs + cs * .65); });
    const [ex, ey] = g.xy(ev); ctx.fillStyle = caught ? "#888" : "#1f5fa8"; ctx.beginPath(); ctx.arc((ex + .5) * cs, (ey + .5) * cs, cs * .32, 0, 2 * Math.PI); ctx.fill();
    info.innerHTML = `Steps survived: <b>${t}</b>${caught ? ` <b style="color:#d9622b">Caught.</b>` : ""} Best this visit: <b>${best}</b>. Mode: <b>${mode}</b>.` +
      `<br>C chaser, A ambusher, P pincer, S shy. The tunnel on the left and right of the middle row wraps round.`;
  }
  const keys = { ArrowUp: [0, -1], ArrowLeft: [-1, 0], ArrowDown: [0, 1], ArrowRight: [1, 0] };
  cv.tabIndex = 0; cv.onkeydown = e => { if (keys[e.key]) { want = keys[e.key]; e.preventDefault(); } };
  bGo.onclick = () => { if (caught || !run) { if (caught) reset(); run = true; bGo.textContent = "Pause"; cv.focus && cv.focus();
      if (timer) clearInterval(timer); timer = setInterval(tick, 160); } else { run = false; bGo.textContent = "Start"; } };
  sel.onchange = () => { run = false; bGo.textContent = "Start"; reset(); };
  reset();
}
