// The whole windscreen frosting over. Ice crystals nucleate at random on specks of dust, faster along the
// cold edges of the glass, and grow hexagonal, fern-like branches until they run into their neighbours.
// New crystals can only start on bare glass, so the frosted fraction follows the S-shaped Avrami law.
import { C, el, shell, stage, bar, button, choice, loop, out, hint, scrub } from "../toylib.js";

// ---------- simulation (no drawing), so it can be tested on its own ----------
export function makeSim(opts = {}) {
  const W = 600, H = 372, CS = 3, GX = W / CS, GY = Math.ceil(H / CS), NC = GX * GY;
  const S = { W, H, CS, GX, GY, t: 0, X: 0, dust: opts.dust ?? 1, v: 7, onSeg: null, onCell: null, onSeed: null, samples: [], done: false };
  let own = new Int32Array(NC), filled = 0, tips = [], nextId = 1, rnd = opts.rnd || Math.random, sampleT = 0;
  const RATE = 9e-6; // nuclei per square pixel of bare glass per second, at dust = 1
  const BR = [0.11, 0.16, 0.0], LIFE = [1e9, 34, 12], WID = [1.5, 1.0, 0.6], RAD = [2, 1, 1];
  function mark(x, y, id, r) {
    const cx = (x / CS) | 0, cy = (y / CS) | 0;
    for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) {
      if (i * i + j * j > r * r + 1) continue;
      const gx = cx + i, gy = cy + j; if (gx < 0 || gy < 0 || gx >= GX || gy >= GY) continue;
      const k = gy * GX + gx; if (!own[k]) { own[k] = id; filled++; S.onCell && S.onCell(gx * CS, gy * CS, CS); }
    }
  }
  function nucleate(x, y, edge) {
    const id = nextId++; S.onSeed && S.onSeed(x, y);
    if (edge) { // feathers creep inwards from the cold frame
      const a = Math.atan2(H / 2 - y, W / 2 - x) + (rnd() - 0.5) * 0.9;
      tips.push({ x, y, a, g: 0, life: LIFE[0], id, side: 1 });
      tips.push({ x, y, a: a + (rnd() < 0.5 ? 1 : -1) * Math.PI / 3, g: 0, life: LIFE[0], id, side: -1 });
    } else { // six-armed star, because ice is hexagonal
      const a0 = rnd() * Math.PI / 3;
      for (let k = 0; k < 6; k++) tips.push({ x, y, a: a0 + k * Math.PI / 3, g: 0, life: LIFE[0], id, side: k % 2 ? 1 : -1 });
    }
    mark(x, y, id, 2);
  }
  function tryNucleate(dt) {
    const bare = (1 - S.X) * W * H, expect = RATE * S.dust * bare * dt;
    let n = Math.floor(expect) + (rnd() < expect % 1 ? 1 : 0);
    while (n-- > 0) {
      let x, y, edge = rnd() < 0.3;
      if (edge) { const s = rnd() * 2 * (W + H); const d = 2 + rnd() * 10;
        if (s < W) { x = s; y = d; } else if (s < 2 * W) { x = s - W; y = H - d; } else if (s < 2 * W + H) { x = d; y = s - 2 * W; } else { x = W - d; y = s - 2 * W - H; } }
      else { x = rnd() * W; y = rnd() * H; }
      const k = ((y / CS) | 0) * GX + ((x / CS) | 0); if (k >= 0 && k < NC && !own[k]) nucleate(x, y, edge);
    }
  }
  // Behind the feathers each crystal thickens into a frosted sheet: bare cells next to frost join it at random.
  let fillAcc = 0; const FILL_DT = 0.1, Q = 0.13;
  function thicken() {
    const add = [];
    for (let gy = 0; gy < GY; gy++) for (let gx = 0; gx < GX; gx++) {
      const k = gy * GX + gx; if (own[k]) continue;
      const o = (gx > 0 && own[k - 1]) || (gx < GX - 1 && own[k + 1]) || (gy > 0 && own[k - GX]) || (gy < GY - 1 && own[k + GX]);
      if (o && rnd() < Q) add.push(k, o);
    }
    for (let i = 0; i < add.length; i += 2) { const k = add[i]; if (!own[k]) { own[k] = add[i + 1]; filled++; S.onCell && S.onCell((k % GX) * CS, ((k / GX) | 0) * CS, CS); } }
  }
  function step(dt) {
    if (S.done) return;
    S.t += dt; tryNucleate(dt);
    fillAcc += dt; while (fillAcc >= FILL_DT) { fillAcc -= FILL_DT; thicken(); }
    const born = [], ds = S.v * dt;
    for (const p of tips) {
      if (p.life <= 0) continue;
      const nx = p.x + Math.cos(p.a) * ds, ny = p.y + Math.sin(p.a) * ds;
      if (nx < 1 || ny < 1 || nx > W - 1 || ny > H - 1) { p.life = 0; continue; }
      const ax = nx + Math.cos(p.a) * 2 * CS, ay = ny + Math.sin(p.a) * 2 * CS; // look two cells ahead
      if (ax >= 0 && ay >= 0 && ax < W && ay < H) { const o = own[((ay / CS) | 0) * GX + ((ax / CS) | 0)]; if (o && o !== p.id) { p.life = 0; continue; } }
      S.onSeg && S.onSeg(p.x, p.y, nx, ny, WID[p.g]);
      p.x = nx; p.y = ny; p.life -= ds; p.a += (rnd() - 0.5) * 0.04;
      mark(nx, ny, p.id, RAD[p.g]);
      if (p.g < 2 && rnd() < BR[p.g] * ds) { p.side = -p.side; born.push({ x: nx, y: ny, a: p.a + p.side * Math.PI / 3, g: p.g + 1, life: LIFE[p.g + 1] * (0.6 + 0.8 * rnd()), id: p.id, side: p.side }); }
    }
    if (born.length || tips.length > 4000) tips = tips.filter((p) => p.life > 0).concat(born);
    S.X = filled / NC;
    if (S.t >= sampleT) { S.samples.push([S.t, S.X]); sampleT = S.t + 0.25; }
    if (S.X > 0.995) { S.done = true; S.samples.push([S.t, S.X]); }
  }
  // Fit ln(-ln(1 - X)) = ln k + n ln t over the middle of the curve.
  S.fit = () => {
    const pts = S.samples.filter(([t, x]) => t > 0 && x > 0.03 && x < 0.97).map(([t, x]) => [Math.log(t), Math.log(-Math.log(1 - x))]);
    if (pts.length < 6) return null;
    const m = pts.length, sx = pts.reduce((s, p) => s + p[0], 0), sy = pts.reduce((s, p) => s + p[1], 0), sxx = pts.reduce((s, p) => s + p[0] * p[0], 0), sxy = pts.reduce((s, p) => s + p[0] * p[1], 0);
    const n = (m * sxy - sx * sy) / (m * sxx - sx * sx), lk = (sy - n * sx) / m; return { n, k: Math.exp(lk) };
  };
  S.step = step;
  S.tipCount = () => tips.filter((p) => p.life > 0).length;
  return S;
}

// ---------- the toy ----------
export function mount(host) {
  const w = shell(host), p = el("p");
  let sim, segs = [], cells = [], seeds = [], redrawAll = null;
  const st = stage(w, 0.62, () => redrawAll && redrawAll());
  const chart = el("canvas"); chart.style.cssText = "width:100%;height:150px;display:block;margin-top:.5rem"; w.append(chart);
  const b = bar(w); w.append(p); const o = out(w);
  hint(w, "Each crystal starts on a speck of dust and grows six hexagonal arms, or a feather from the cold frame, until it meets its neighbours. New crystals can only start on bare glass.");
  p.innerHTML = `Dust on the glass: <span id="d"></span> &nbsp; Playback speed: <span id="v"></span>`;
  let dust = 1, warp = 1;
  scrub(p.querySelector("#d"), { value: 1, min: 0.25, max: 4, step: 0.25, px: 8, fmt: (v) => "×" + v.toFixed(2).replace(/\.?0+$/, ""), onchange: (v) => { dust = v; sim.dust = v; } });
  scrub(p.querySelector("#v"), { value: 1, min: 1, max: 6, step: 1, px: 12, fmt: (v) => "×" + v, onchange: (v) => (warp = v) });
  button(b, "Scrape the window", () => start());

  // persistent layers in world coordinates, scaled up when drawn
  const SC = 2, off = document.createElement("canvas"), oc = off.getContext("2d"), glow = document.createElement("canvas"), gc = glow.getContext("2d");
  function start() {
    sim = makeSim({ dust });
    off.width = sim.W * SC; off.height = sim.H * SC; glow.width = sim.W / 4; glow.height = sim.H / 4;
    oc.setTransform(SC, 0, 0, SC, 0, 0); oc.clearRect(0, 0, sim.W, sim.H); oc.lineCap = "round";
    sim.onSeg = (x0, y0, x1, y1, wd) => segs.push(x0, y0, x1, y1, wd);
    sim.onCell = (x, y, s) => cells.push(x, y, s);
    sim.onSeed = (x, y) => seeds.push(x, y);
  }
  function flush() {
    oc.fillStyle = "rgba(185,215,250,0.09)"; oc.beginPath();  // soft overlapping dots, so the frosted sheet has no stair-steps
    for (let i = 0; i < cells.length; i += 3) { const h = cells[i + 2] / 2, x = cells[i] + h + (Math.random() - 0.5) * h, y = cells[i + 1] + h + (Math.random() - 0.5) * h; oc.moveTo(x + 2.4 * h, y); oc.arc(x, y, 2.4 * h, 0, 6.2832); }
    oc.fill();
    oc.strokeStyle = "rgba(240,248,255,0.95)";
    for (const wd of [1.5, 1.0, 0.6]) { oc.lineWidth = wd; oc.beginPath();
      for (let i = 0; i < segs.length; i += 5) if (segs[i + 4] === wd) { oc.moveTo(segs[i], segs[i + 1]); oc.lineTo(segs[i + 2], segs[i + 3]); } oc.stroke(); }
    oc.fillStyle = "#ffffff"; for (let i = 0; i < seeds.length; i += 2) { oc.beginPath(); oc.arc(seeds[i], seeds[i + 1], 1.6, 0, 7); oc.fill(); }
    segs = []; cells = []; seeds = [];
  }
  function draw() {
    const c = st.ctx, Wd = st.W, Hd = st.H;
    c.fillStyle = "#0a1a33"; c.fillRect(0, 0, Wd, Hd);
    const g = c.createRadialGradient(Wd * 0.3, Hd * 0.25, 10, Wd * 0.3, Hd * 0.25, Wd * 0.8);
    g.addColorStop(0, "rgba(255,205,130,0.20)"); g.addColorStop(1, "rgba(255,205,130,0)"); c.fillStyle = g; c.fillRect(0, 0, Wd, Hd);
    gc.clearRect(0, 0, glow.width, glow.height); gc.drawImage(off, 0, 0, glow.width, glow.height);
    c.save(); c.globalCompositeOperation = "lighter"; c.globalAlpha = 0.5; c.imageSmoothingEnabled = true; c.drawImage(glow, 0, 0, Wd, Hd); c.restore();
    c.imageSmoothingEnabled = true; c.drawImage(off, 0, 0, Wd, Hd);
    c.fillStyle = `rgba(215,232,252,${0.22 * sim.X})`; c.fillRect(0, 0, Wd, Hd);  // the frosted sheen thickens as the glass whitens
    c.strokeStyle = "#5a3d24"; c.lineWidth = 10; c.strokeRect(0, 0, Wd, Hd);
    st.hud.textContent = `${(100 * sim.X).toFixed(1)}% frosted · ${sim.t.toFixed(1)} s` + (sim.done ? " · frosted over" : "");
    drawChart();
  }
  redrawAll = () => sim && draw();
  function drawChart() {
    const d = Math.min(2, window.devicePixelRatio || 1), Wc = chart.clientWidth || 600, Hc = 150;
    if (chart.width !== Wc * d) { chart.width = Wc * d; chart.height = Hc * d; }
    const c = chart.getContext("2d"); c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, Wc, Hc);
    const L = 44, R = 12, T = 10, B = 26, tmax = Math.max(20, Math.ceil((sim.t + 1) / 10) * 10);
    const X = (t) => L + (Wc - L - R) * t / tmax, Y = (x) => Hc - B - (Hc - B - T) * x;
    const ink = getComputedStyle(chart).color || "#888";
    c.strokeStyle = ink; c.globalAlpha = 0.35; c.lineWidth = 1; c.beginPath();
    for (const x of [0, 0.5, 1]) { c.moveTo(L, Y(x)); c.lineTo(Wc - R, Y(x)); } c.stroke(); c.globalAlpha = 1;
    c.fillStyle = ink; c.font = "11px system-ui"; c.textAlign = "right";
    for (const x of [0, 0.5, 1]) c.fillText((100 * x) + "%", L - 6, Y(x) + 4);
    c.textAlign = "center"; for (let t = 0; t <= tmax; t += 10) c.fillText(t + " s", X(t), Hc - 8);
    const f = sim.fit();
    if (f) { c.strokeStyle = C.gold; c.setLineDash([5, 4]); c.lineWidth = 1.6; c.beginPath();
      for (let i = 0; i <= 120; i++) { const t = tmax * i / 120, x = 1 - Math.exp(-f.k * Math.pow(t, f.n)); i ? c.lineTo(X(t), Y(x)) : c.moveTo(X(t), Y(x)); } c.stroke(); c.setLineDash([]); }
    c.strokeStyle = C.blue; c.lineWidth = 2.4; c.beginPath(); sim.samples.forEach(([t, x], i) => (i ? c.lineTo(X(t), Y(x)) : c.moveTo(X(t), Y(x)))); c.stroke();
    c.textAlign = "left"; c.fillStyle = C.blue; c.fillText("fraction of the window frosted", L + 8, T + 12);
    if (f) { c.fillStyle = C.gold; c.fillText(`Avrami fit 1 − exp(−k tⁿ), n = ${f.n.toFixed(2)}`, L + 8, T + 27); }
    o.innerHTML = f ? `Fitted Avrami exponent <b>n = ${f.n.toFixed(2)}</b>. For crystals that start at a steady rate and grow at a steady speed on a surface, the theory gives n = 3.` : "";
  }
  start();
  loop(st.box, (dt) => { const h = 1 / 60; let t = dt * warp; while (t > 1e-9) { const s = Math.min(h, t); sim.step(s); t -= s; } flush(); draw(); });
}
