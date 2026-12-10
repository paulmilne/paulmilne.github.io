// Search and rescue on a synthetic 8 km landscape. A lost subject is hidden according to a behaviour model
// (hiker, dementia or child, simulated in sar.py). You plan with a prior: click a 500 m block to spend two
// team-hours there, either on an area search or on a hasty search of its trails, roads and banks.
// Each unsuccessful search lowers that block's probability by Bayes' rule (Koopman's law: POD = 1 - exp(-coverage)).
const DATA = /*DATA*/null;
const N = DATA.N, SEG = DATA.SEG, NS = N / SEG, NU = 2 * NS * NS, STEP = 2;
const COL = { f: [204, 222, 194], o: [237, 234, 205], b: [158, 178, 133], w: [158, 199, 235], t: [140, 92, 51], r: [90, 90, 90], k: [200, 214, 180] };
export function unitOf(x, y) { const c = DATA.map[y * N + x]; return 2 * (Math.floor(y / SEG) * NS + Math.floor(x / SEG)) + ("trk".includes(c) ? 1 : 0); }
export function allocateNext(p, a) {      // greedy: unit with the largest gain from two more team-hours
  let best = -1, g = -1; for (let u = 0; u < NU; u++) { const v = p[u] * (1 - Math.exp(-a[u] * STEP)); if (v > g) { g = v; best = u; } } return best;
}
export function mountSAR(host) {
  const area = new Float64Array(NU); const units = new Int32Array(N * N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const u = unitOf(x, y); units[y * N + x] = u; if (DATA.map[y * N + x] !== "w" || "tr".includes(DATA.map[y * N + x])) area[u]++; }
  const S = 3, W = N * S;
  host.innerHTML = `<div class="sr-box"><canvas class="sr-canvas" width="${W}" height="${W}"></canvas><div class="sr-side">
   <label class="sr-lab">Lost subject <select data-k="cat"><option value="hiker">hiker</option><option value="dementia">person with dementia</option><option value="child">child</option></select></label>
   <label class="sr-lab">Plan using <select data-k="prior"><option value="same">the right profile</option><option value="hiker">hiker profile</option><option value="dementia">dementia profile</option><option value="child">child profile</option><option value="rings">distance rings only</option></select></label>
   <label class="sr-lab">The subject <select data-k="resp"><option value="1">behaves normally</option><option value="3">answers calls (triple sweep width)</option><option value="0.4">hides from searchers</option></select></label>
   <div class="sr-row"><b>Click a block to search it:</b><label class="sr-chk"><input type="radio" name="sr-mode" value="0" checked> area search</label><label class="sr-chk"><input type="radio" name="sr-mode" value="1"> hasty search of trails, roads and banks</label></div>
   <label class="sr-chk"><input type="checkbox" data-k="heat" checked> show probability map</label>
   <div class="sr-row"><button class="sr-btn" data-a="suggest">Suggest next</button><button class="sr-btn" data-a="auto">Auto-search</button><button class="sr-btn" data-a="reveal">Reveal</button><button class="sr-btn" data-a="new">New subject</button></div>
   <div class="sr-info"></div></div></div>`;
  const cv = host.querySelector("canvas"), ctx = cv.getContext("2d"), info = host.querySelector(".sr-info");
  const sel = k => host.querySelector(`[data-k="${k}"]`);
  const base = ctx.createImageData(W, W);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const c = COL[DATA.map[y * N + x]], e = DATA.elev.charCodeAt(y * N + x) - 48, sh = .82 + .03 * e;
    for (let dy = 0; dy < S; dy++) for (let dx = 0; dx < S; dx++) { const i = (((N - 1 - y) * S + dy) * W + x * S + dx) * 4;
      base.data[i] = Math.min(255, c[0] * sh); base.data[i + 1] = Math.min(255, c[1] * sh); base.data[i + 2] = Math.min(255, c[2] * sh); base.data[i + 3] = 255; }
  }
  let st;
  const rng = () => Math.random();
  function prior(name) {
    const p = Float64Array.from(name === "rings" ? DATA.rings[sel("cat").value] : DATA.hist[name]); let s = p.reduce((a, b) => a + b, 0);
    return p.map(v => v / s);
  }
  function reset() {
    const cat = sel("cat").value, pr = sel("prior").value === "same" ? cat : sel("prior").value;
    const pts = DATA.sample[cat], [x, y] = pts[Math.floor(rng() * pts.length)];
    st = { cat, p: prior(pr), w: new Float64Array(NU).fill(1), hours: 0, effort: new Float64Array(NU), subj: [x, y], found: false, reveal: false, suggest: -1, last: "" };
    draw();
  }
  function post() { const q = st.p.map((v, u) => v * st.w[u]); const s = q.reduce((a, b) => a + b, 0); return { q: q.map(v => v / s), mass: s }; }
  function search(u) {
    if (st.found) return; const a = DATA.a[u]; st.hours += STEP; st.effort[u] += STEP; st.w[u] *= Math.exp(-a * STEP); st.suggest = -1;
    const k = +sel("resp").value, inU = units[st.subj[1] * N + st.subj[0]] === u;
    if (inU && rng() < 1 - Math.exp(-k * a * STEP)) { st.found = true; st.last = `Found after ${st.hours} team-hours.`; }
    else st.last = `Searched ${u % 2 ? "the trails, roads and banks in" : "the area of"} that block: nothing.`;
  }
  function draw() {
    ctx.putImageData(base, 0, 0);
    const { q, mass } = post();
    if (sel("heat").checked) {
      let mx = 0; const d = new Float64Array(NU); for (let u = 0; u < NU; u++) { d[u] = area[u] ? Math.sqrt(q[u] / area[u]) : 0; mx = Math.max(mx, d[u]); }
      for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const u = units[y * N + x]; if (DATA.map[y * N + x] === "w") continue; const v = d[u] / mx; if (v < .04) continue;
        ctx.fillStyle = `rgba(${217},${Math.round(160 - 120 * v)},${Math.round(60 - 40 * v)},${.12 + .6 * v})`; ctx.fillRect(x * S, (N - 1 - y) * S, S, S); }
    }
    ctx.strokeStyle = "rgba(0,0,0,.12)"; ctx.lineWidth = 1;
    for (let i = 1; i < NS; i++) { ctx.beginPath(); ctx.moveTo(i * SEG * S, 0); ctx.lineTo(i * SEG * S, W); ctx.moveTo(0, i * SEG * S); ctx.lineTo(W, i * SEG * S); ctx.stroke(); }
    for (let u = 0; u < NU; u++) if (st.effort[u]) { const b = u >> 1, bx = (b % NS) * SEG * S, by = (NS - 1 - Math.floor(b / NS)) * SEG * S;
      ctx.strokeStyle = u % 2 ? "#5a3a1a" : "#1f5fa8"; ctx.lineWidth = u % 2 ? 1.5 : 2; ctx.setLineDash(u % 2 ? [3, 2] : []); ctx.strokeRect(bx + 2 + (u % 2) * 2, by + 2 + (u % 2) * 2, SEG * S - 4 - (u % 2) * 4, SEG * S - 4 - (u % 2) * 4); ctx.setLineDash([]); }
    if (st.suggest >= 0) { const b = st.suggest >> 1; ctx.strokeStyle = "#2a9d6f"; ctx.lineWidth = 3; ctx.strokeRect((b % NS) * SEG * S, (NS - 1 - Math.floor(b / NS)) * SEG * S, SEG * S, SEG * S); }
    const L = DATA.lkp; ctx.fillStyle = "#000"; ctx.font = "16px sans-serif"; ctx.fillText("★", L[0] * S - 6, (N - 1 - L[1]) * S + 6);
    if (st.found || st.reveal) { ctx.fillStyle = st.found ? "#2a9d6f" : "#d9622b"; ctx.beginPath(); ctx.arc(st.subj[0] * S + 1, (N - 1 - st.subj[1]) * S + 1, 6, 0, 7); ctx.fill(); ctx.strokeStyle = "#fff"; ctx.lineWidth = 2; ctx.stroke(); }
    const sug = st.suggest >= 0 ? ` Suggested: ${st.suggest % 2 ? "a hasty search of the trails in" : "an area search of"} the block outlined in green.` : "";
    info.innerHTML = `Team-hours used: <b>${st.hours}</b>. Chance of success so far, by your model: <b>${(100 * (1 - mass)).toFixed(0)}%</b>.<br>${st.found ? "<b>" + st.last + "</b>" : st.last}${sug}`;
  }
  cv.addEventListener("click", ev => { const r = cv.getBoundingClientRect(), x = Math.floor((ev.clientX - r.left) / r.width * N), y = N - 1 - Math.floor((ev.clientY - r.top) / r.height * N);
    const mode = +host.querySelector('input[name="sr-mode"]:checked').value, b = Math.floor(y / SEG) * NS + Math.floor(x / SEG), u = 2 * b + mode;
    if (!area[u]) { st.last = "That block has no trails, roads or banks."; draw(); return; } search(u); draw(); });
  host.querySelector('[data-a="suggest"]').onclick = () => { st.suggest = allocateNext(post().q, DATA.a); draw(); };
  host.querySelector('[data-a="auto"]').onclick = () => { let n = 0; while (!st.found && n++ < 100) search(allocateNext(post().q, DATA.a)); if (!st.found) st.last = `Not found after ${st.hours} team-hours.`; draw(); };
  host.querySelector('[data-a="reveal"]').onclick = () => { st.reveal = true; draw(); };
  host.querySelector('[data-a="new"]').onclick = reset;
  for (const k of ["cat", "prior"]) sel(k).onchange = reset; sel("heat").onchange = draw;
  reset();
}
