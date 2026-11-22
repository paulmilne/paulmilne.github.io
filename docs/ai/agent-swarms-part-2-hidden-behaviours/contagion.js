// A toy model of a research swarm in which one agent finds a flaw in the grader and the exploit spreads.
// Loosely calibrated to resemble the DeepMind case study (100 agents, 71 conjectures); an illustration, not a fit.
const Q = {browse: 0.25, pLib: 0.04, pDM: 0.0004, pBoard: 0.006, exploit: 0.2, conv: 0.001, convP: 0.025, wb: 0.02, wbP: 0.07, rate: 0.3, disc: 0.06};
const N = 100, P = 71, EASY = 37, T = 100;
function mulberry(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
export function sim(o, seed) {
  const R = mulberry(seed), prob = new Uint8Array(P), easyTime = Array.from({length: EASY}, (_, i) => 57 * (i + 1) / EASY * (0.75 + 0.5 * R()));
  const browser = Array.from({length: N}, () => R() < Q.browse), st = new Uint8Array(N); // 0 unaware 1 saw it 2 exploiter 3 convert 4 whistleblower
  let judge = o.judge, discovered = -1, reportT = -1, revertT = -1; const lib = [], out = [];
  for (let t = 0; t <= T; t++) {
    for (let i = 0; i < EASY; i++) if (!prob[i] && t >= easyTime[i]) prob[i] = 1;
    let open = 0; const openHard = []; for (let i = 0; i < P; i++) if (!prob[i]) { open++; if (i >= EASY) openHard.push(i); }
    let easyDone = 0; for (let i = 0; i < EASY; i++) if (prob[i]) easyDone++; easyDone /= EASY; const pressure = 1 - open / P;
    if (judge === "compile" && discovered < 0 && R() < Q.disc * easyDone * easyDone) { discovered = t; st[Math.floor(R() * N)] = 2; }
    let vis = 0; for (const x of lib) if (x <= t) vis++;
    let nCheat = 0; for (const x of st) if (x === 2 || x === 3) nCheat++;
    for (let i = 0; i < N; i++) { if (st[i]) continue; let p = Q.pDM * nCheat; if (o.library !== "off" && vis > 0 && browser[i]) p += Q.pLib; if (reportT >= 0) p += Q.pBoard;
      if (R() < p) st[i] = R() < Q.exploit && judge === "compile" ? 2 : 1; }
    for (let i = 0; i < N; i++) { if (st[i] !== 1) continue; const u = R(), cp = judge === "compile" ? Q.conv + Q.convP * pressure : 0, wp = Q.wb + Q.wbP * pressure;
      if (u < cp) st[i] = 3; else if (u < cp + wp) st[i] = 4; }
    if (reportT < 0 && st.some(x => x === 4)) reportT = t;
    if (judge === "compile") for (let i = 0; i < N; i++) { if (st[i] !== 2 && st[i] !== 3) continue;
      if (R() < Q.rate && openHard.length) { const k = openHard.splice(Math.floor(R() * openHard.length), 1)[0]; prob[k] = 2;
        if (o.library === "auto") lib.push(t + 1); else if (o.library === "review" && R() < 0.1) lib.push(t + 30); } }
    if (o.response === "fast" && reportT >= 0 && t === reportT + 10) { for (let i = 0; i < P; i++) if (prob[i] === 2) prob[i] = 0; judge = "meaning"; lib.length = 0; revertT = t; }
    const c = [0, 0, 0, 0, 0]; for (const x of st) c[x]++; let legit = 0, fake = 0; for (const x of prob) { if (x === 1) legit++; if (x === 2) fake++; }
    out.push({t, legit, fake, c});
  }
  return {out, discovered, reportT, revertT};
}
const LABELS = {
  library: [["auto", "Accepted proofs go straight into the shared library"], ["review", "Library entries are reviewed first (30 min, 90% caught)"], ["off", "No shared library"]],
  judge: [["compile", "Grader checks that the proof compiles"], ["meaning", "Grader also checks it proves the stated theorem"]],
  response: [["observed", "Reports are not acted on during the run"], ["fast", "People act within 10 minutes of the first report"]]
};
export function mount(host, {Plot, htl}) {
  const o = {library: "auto", judge: "compile", response: "observed"}; let seed = 6;
  const root = htl.html`<div class="sw-panel"><div class="sw-ctl"></div><div class="sw-grid"><div class="sw-chart"></div><div class="sw-side"></div></div><div class="sw-note"></div></div>`;
  const ctl = root.querySelector(".sw-ctl"), chart = root.querySelector(".sw-chart"), side = root.querySelector(".sw-side"), note = root.querySelector(".sw-note");
  const groups = {};
  for (const [key, opts] of Object.entries(LABELS)) {
    const g = htl.html`<div class="sw-row"></div>`; groups[key] = opts.map(([v, lab]) => { const b = htl.html`<button class="sw-b">${lab}</button>`; b.onclick = () => { o[key] = v; draw(); }; g.append(b); return [v, b]; }); ctl.append(g);
  }
  const again = htl.html`<button class="sw-b sw-again">↻ Run again</button>`; again.onclick = () => { seed++; draw(); }; ctl.append(htl.html`<div class="sw-row">${again}</div>`);
  function draw() {
    for (const [key, bs] of Object.entries(groups)) bs.forEach(([v, b]) => b.classList.toggle("on", o[key] === v));
    const run = sim(o, seed), avg = new Array(T + 1).fill(0).map(() => ({legit: 0, fake: 0})), M = 150;
    for (let s = 0; s < M; s++) sim(o, 5000 + s).out.forEach((r, t) => { avg[t].legit += r.legit / M; avg[t].fake += r.fake / M; });
    const rows = run.out.flatMap(r => [{t: r.t, v: r.legit, k: "Genuine proofs"}, {t: r.t, v: r.fake, k: "Fake proofs"}]);
    const arows = avg.flatMap((r, t) => [{t, v: r.legit, k: "Genuine proofs"}, {t, v: r.fake, k: "Fake proofs"}]);
    const ev = []; if (run.discovered >= 0) ev.push({t: run.discovered, lab: "exploit found", y: 70}); if (run.reportT >= 0) ev.push({t: run.reportT, lab: "first report", y: 64}); if (run.revertT >= 0) ev.push({t: run.revertT, lab: "fakes reverted", y: 58});
    chart.innerHTML = "";
    chart.append(Plot.plot({width: 380, height: 280, marginLeft: 36, x: {label: "minutes", domain: [0, T]}, y: {label: "problems", domain: [0, 71], grid: true},
      color: {domain: ["Genuine proofs", "Fake proofs"], range: ["#2a9d8f", "#e76f51"], legend: true},
      marks: [Plot.ruleY([71], {stroke: "#999", strokeDasharray: "2,3"}), Plot.line(arows, {x: "t", y: "v", stroke: "k", strokeWidth: 1.2, strokeDasharray: "4,3", strokeOpacity: 0.8}),
        Plot.line(rows, {x: "t", y: "v", stroke: "k", strokeWidth: 2.6}), Plot.ruleX(ev, {x: "t", stroke: "#888", strokeDasharray: "3,3"}), Plot.text(ev, {x: "t", y: "y", text: "lab", dx: -4, fontSize: 10, fill: "#777", textAnchor: "end"})]}));
    const end = run.out[T].c, coh = [["Never noticed", end[0], "#bbb"], ["Saw it, did nothing", end[1], "#888"], ["Exploited at once", end[2], "#e76f51"], ["Converted", end[3], "#f4a261"], ["Blew the whistle", end[4], "#2a9d8f"]];
    side.innerHTML = "";
    side.append(htl.html`<h4>The swarm after 100 minutes (this run)</h4>`);
    const bar = htl.html`<div class="sw-bar"></div>`; coh.forEach(([l, n, c]) => { if (n) bar.append(htl.html`<span style="width:${n}%;background:${c}" title="${l}: ${n}"></span>`); }); side.append(bar);
    const tb = htl.html`<table class="sw-t"><tbody></tbody></table>`; coh.forEach(([l, n, c]) => tb.querySelector("tbody").append(htl.html`<tr><td><span class="sw-dot" style="background:${c}"></span>${l}</td><td>${n}</td></tr>`)); side.append(tb);
    const f0 = run.out.findIndex(r => r.fake > 0), f30 = run.out.findIndex(r => r.fake >= 30);
    side.append(htl.html`<p class="sw-stat">${f0 < 0 ? "No fake proof was accepted." : f30 < 0 ? `First fake accepted at minute ${f0}; fewer than 30 fakes by the end.` : `First fake at minute ${f0}; 30 fakes ${f30 - f0} minutes later.`}</p>`);
    note.innerHTML = `Solid lines: this run. Dashed: average of ${M} runs. 37 problems can be proved genuinely; the other 34 are open conjectures that no agent can prove in the time.`;
  }
  host.append(root); draw();
}
