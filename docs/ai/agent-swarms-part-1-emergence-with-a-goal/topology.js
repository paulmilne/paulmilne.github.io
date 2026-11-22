// How the shape of a swarm's communication network sets how fast a finding spreads, and who carries the load.
// Four topologies of 60 agents; one agent finds something at step 0 and it spreads by messages.
const N = 60, STEPS = 30;
const KINDS = [
  {id: "board", name: "Shared board", note: "Everyone posts to and reads one shared board, like a message board or shared library."},
  {id: "tree", name: "Orchestrator and leads", note: "One orchestrator, seven leads, 52 workers. Messages go up and down the tree; a lead can pass on at most three per step."},
  {id: "small", name: "Small world", note: "Each agent talks to its four nearest colleagues plus one random contact elsewhere."},
  {id: "ring", name: "Neighbours only", note: "Each agent talks only to its four nearest colleagues."}
];
const COL = {board: "#e76f51", tree: "#6f7ddc", small: "#2a9d8f", ring: "#c9a227"};
function mulberry(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function build(kind, R) {
  const nb = Array.from({length: N}, () => new Set()), add = (a, b) => { if (a !== b) { nb[a].add(b); nb[b].add(a); } };
  if (kind === "board") for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) add(i, j);
  if (kind === "ring" || kind === "small") for (let i = 0; i < N; i++) { add(i, (i + 1) % N); add(i, (i + 2) % N); }
  if (kind === "small") for (let i = 0; i < N; i++) add(i, Math.floor(R() * N));
  if (kind === "tree") { for (let l = 1; l <= 7; l++) add(0, l); for (let w = 8; w < N; w++) add(w, 1 + ((w - 8) % 7)); }
  return nb.map(s => [...s]);
}
function run(kind, seed) {
  const R = mulberry(seed), nb = build(kind, R), src = kind === "tree" ? 8 + Math.floor(R() * (N - 8)) : Math.floor(R() * N);
  let inf = new Int16Array(N).fill(-1); inf[src] = 0; const frames = [inf.slice()];
  for (let t = 1; t <= STEPS; t++) {
    const nx = inf.slice();
    if (kind === "board") { for (let i = 0; i < N; i++) if (inf[i] < 0 && R() < 0.5) nx[i] = t; }
    else for (let i = 0; i < N; i++) if (inf[i] >= 0) {
      let cap = kind === "tree" ? 3 : 99; const order = nb[i].slice().sort(() => R() - 0.5);
      for (const j of order) { if (cap <= 0) break; if (inf[j] < 0) { if (R() < 0.5) nx[j] = t; cap--; } }
    }
    inf = nx; frames.push(inf.slice());
  }
  return {nb, frames, src};
}
function layout(kind, W, H) {
  const cx = W / 2, cy = H / 2, r = Math.min(W, H) * 0.4, P = [];
  if (kind === "tree") {
    P[0] = [cx, cy];
    for (let l = 1; l <= 7; l++) { const a = (l - 1) / 7 * 2 * Math.PI - Math.PI / 2; P[l] = [cx + r * 0.42 * Math.cos(a), cy + r * 0.42 * Math.sin(a)]; }
    for (let w = 8; w < N; w++) { const l = (w - 8) % 7, k = Math.floor((w - 8) / 7), a0 = l / 7 * 2 * Math.PI - Math.PI / 2, a = a0 + (k - 3.2) * 0.1; P[w] = [cx + r * Math.cos(a), cy + r * Math.sin(a)]; }
  } else for (let i = 0; i < N; i++) { const a = i / N * 2 * Math.PI - Math.PI / 2; P[i] = [cx + r * Math.cos(a), cy + r * Math.sin(a)]; }
  return P;
}
export function mount(host, {Plot, htl}) {
  const mean = {}, stats = {};
  for (const k of KINDS) {
    const m = new Array(STEPS + 1).fill(0), runs = 200; let deg = 0;
    for (let s = 0; s < runs; s++) { const r = run(k.id, 1000 + s); r.frames.forEach((f, t) => m[t] += f.filter(x => x >= 0).length / N / runs); deg = Math.max(...r.nb.map(x => x.length)); }
    mean[k.id] = m; stats[k.id] = {t50: m.findIndex(v => v >= 0.5), t90: m.findIndex(v => v >= 0.9), deg};
  }
  let kind = "board", seed = 1, cur = run(kind, seed), step = 0, timer = null;
  const root = htl.html`<div class="sw-panel"><div class="sw-btns"></div><div class="sw-grid"><div><canvas class="sw-net"></canvas><div class="sw-cap"></div></div><div class="sw-plot"></div></div><div class="sw-note"></div></div>`;
  const btns = root.querySelector(".sw-btns"), cv = root.querySelector("canvas"), cap = root.querySelector(".sw-cap"), plotDiv = root.querySelector(".sw-plot"), note = root.querySelector(".sw-note");
  const bs = KINDS.map(k => { const b = htl.html`<button class="sw-b">${k.name}</button>`; b.onclick = () => { kind = k.id; seed++; restart(); }; btns.append(b); return b; });
  const again = htl.html`<button class="sw-b sw-again">↻ Run again</button>`; again.onclick = () => { seed++; restart(); }; btns.append(again);
  function drawNet() {
    const W = cv.clientWidth || 320, H = W, dpr = window.devicePixelRatio || 1; cv.width = W * dpr; cv.height = H * dpr; cv.style.height = H + "px";
    const c = cv.getContext("2d"); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, W, H);
    const P = layout(kind, W, H), f = cur.frames[step];
    c.lineWidth = 1;
    if (kind === "board") {
      c.strokeStyle = "rgba(127,127,127,0.18)"; for (let i = 0; i < N; i++) { c.beginPath(); c.moveTo(W / 2, H / 2); c.lineTo(...P[i]); c.stroke(); }
      c.fillStyle = COL.board; c.beginPath(); c.arc(W / 2, H / 2, 14, 0, 7); c.fill(); c.fillStyle = "#fff"; c.font = "bold 9px system-ui"; c.textAlign = "center"; c.fillText("BOARD", W / 2, H / 2 + 3);
    } else {
      for (let i = 0; i < N; i++) for (const j of cur.nb[i]) if (j > i) { const on = f[i] >= 0 && f[j] >= 0; c.strokeStyle = on ? COL[kind] + "aa" : "rgba(127,127,127,0.22)"; c.beginPath(); c.moveTo(...P[i]); c.lineTo(...P[j]); c.stroke(); }
    }
    for (let i = 0; i < N; i++) { const on = f[i] >= 0; c.fillStyle = on ? COL[kind] : "rgba(150,150,150,0.55)"; c.beginPath(); c.arc(...P[i], i === cur.src ? 6.5 : (kind === "tree" && i < 8 ? 6 : 4.2), 0, 7); c.fill();
      if (i === cur.src) { c.strokeStyle = "#222"; c.lineWidth = 2; c.stroke(); c.lineWidth = 1; } }
    const n = f.filter(x => x >= 0).length; cap.textContent = `Step ${step}: ${n} of ${N} agents know`;
  }
  function drawPlot() {
    const rows = KINDS.flatMap(k => mean[k.id].map((v, t) => ({t, v, k: k.name, id: k.id})));
    const sel = KINDS.find(k => k.id === kind).name;
    plotDiv.innerHTML = "";
    plotDiv.append(Plot.plot({width: 330, height: 260, marginLeft: 40, x: {label: "steps", domain: [0, STEPS]}, y: {domain: [0, 1], tickFormat: "%", label: null, grid: true},
      color: {domain: KINDS.map(k => k.name), range: KINDS.map(k => COL[k.id]), legend: false},
      marks: [Plot.line(rows.filter(r => r.k !== sel), {x: "t", y: "v", stroke: "k", strokeWidth: 1.4, strokeOpacity: 0.45}), Plot.line(rows.filter(r => r.k === sel), {x: "t", y: "v", stroke: "k", strokeWidth: 3.2}), Plot.ruleX([step], {stroke: "#888", strokeDasharray: "3,3"})]}));
    const tb = htl.html`<table class="sw-t"><thead><tr><th>Network</th><th>Half</th><th>90%</th><th>Load</th></tr></thead><tbody></tbody></table>`;
    for (const k of KINDS) tb.querySelector("tbody").append(htl.html`<tr class="${k.id === kind ? "on" : ""}"><td><span class="sw-dot" style="background:${COL[k.id]}"></span>${k.name}</td><td>${stats[k.id].t50}</td><td>${stats[k.id].t90}</td><td>${stats[k.id].deg}</td></tr>`);
    plotDiv.append(tb);
  }
  function restart() {
    if (timer) clearInterval(timer); cur = run(kind, seed); step = 0; bs.forEach((b, i) => b.classList.toggle("on", KINDS[i].id === kind));
    note.innerHTML = `<b>${KINDS.find(k => k.id === kind).name}.</b> ${KINDS.find(k => k.id === kind).note} The ringed agent found something at step 0. Curves on the right are averages over 200 runs.`;
    drawNet(); drawPlot();
    timer = setInterval(() => { if (step >= STEPS || !root.isConnected) { clearInterval(timer); return; } step++; drawNet(); if (step % 3 === 0 || step === STEPS) drawPlot(); }, 260);
  }
  host.append(root); requestAnimationFrame(restart);
  window.addEventListener("resize", () => drawNet());
}
