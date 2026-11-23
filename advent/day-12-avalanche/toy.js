// The Bak–Tang–Wiesenfeld sandpile, with snow on a mountainside. Each cell holds 0–3 flakes; a cell with 4 or more
// topples, passing one flake to each neighbour (flakes pushed off the edge are lost). One added flake can set off an
// avalanche of any size. Small avalanches happen instantly; big ones are replayed wave by wave so you can watch them run.
import { C, el, shell, stage, bar, button, choice, loop, out, hint, rng } from "../toylib.js";
export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.6, () => ready && draw());
  const ts = el("canvas"); ts.style.cssText = "width:100%;height:170px;display:block;margin-top:.4rem;border-radius:6px"; w.append(ts);
  const b = bar(w), o = out(w);
  hint(w, "Snow falls on the slope. Most flakes do nothing; now and then one sets off a slide, and big avalanches are played out in slow motion. Pause, or stop the snow and click the slope to drop flakes one at a time. Every avalanche is added to the chart.");
  const GW = 90, GH = 60, N = GW * GH, R = rng(5), ANIM = 150, WPS = 18, COOL = 6; let wacc = 0, cool = 0;
  const g = new Uint8Array(N), flash = new Float32Array(N), stamp = new Int32Array(N);
  let mode = "random", rate = 15, hist = new Map(), total = 0, biggest = 0, last = 0, paused = false, fast = false;
  let lost = 0, winLost = 0, series = [], quake = [], hi = null, WIN = 100; const MAXS = 1200, QN = 600;  // cumulative in/out sampled every WIN flakes; one seismograph spike per flake
  let av = null, tickNo = 1, parts = [], falling = [], shake = 0;
  const flakes = Array.from({ length: 140 }, () => ({ x: Math.random(), y: Math.random(), v: 0.05 + Math.random() * 0.08, r: 0.6 + Math.random() * 1.3, ph: Math.random() * 6.28 }));
  choice(b, [["random", "Snow everywhere"], ["centre", "Snow in the middle"], ["off", "Stop the snow"]], "random", (v) => (mode = v));
  const pb = button(b, "⏸ Pause", () => { paused = !paused; pb.textContent = paused ? "▶ Play" : "⏸ Pause"; pb.classList.toggle("on", paused); });
  const fb = button(b, "Fast-forward", () => { fast = !fast; fb.classList.toggle("on", fast); });
  button(b, "Fill to the brink", () => { if (av) finish(); for (let i = 0; i < N; i++) g[i] = 3; });
  button(b, "Reset", () => { av = null; cool = 0; lost = 0; winLost = 0; series = []; quake = []; WIN = 100; hi = null; g.fill(0); hist.clear(); total = 0; biggest = 0; last = 0; parts = []; });

  // --- the model ---
  const NB = [[1, 0], [-1, 0], [0, 1], [0, -1]];
  function instant(grid, i, mark) { // run an avalanche to completion; returns the number of topplings
    grid[i]++; if (grid[i] < 4) return 0; const stack = [i]; let n = 0;
    while (stack.length) { const j = stack.pop(); if (grid[j] < 4) continue; grid[j] -= 4; n++; if (mark) flash[j] = 0.6;
      const x = j % GW, y = (j / GW) | 0;
      for (const [dx, dy] of NB) { const X = x + dx, Y = y + dy; if (X < 0 || Y < 0 || X >= GW || Y >= GH) { if (mark) { lost++; winLost++; } continue; } const k = Y * GW + X; grid[k]++; if (grid[k] >= 4) stack.push(k); }
      if (grid[j] >= 4) stack.push(j); }
    return n;
  }
  function record(n, slow = false) {
    last = n; quake.push(n); if (quake.length > QN) quake.shift(); if (n > 0) { const bin = Math.floor(Math.log2(n)); hist.set(bin, (hist.get(bin) || 0) + 1); biggest = Math.max(biggest, n);
      // highlight this avalanche on the chart: always for slow-motion ones, otherwise the biggest of the moment
      if (slow || n >= 16 && (!hi || hi.t < 0.6 || n > hi.n) && !(hi && hi.slow && hi.t > 0.8)) hi = { n, t: slow ? 2.5 : 1.2, slow }; }
  }
  function tick() { // one flake has been added: advance the time series
    total++;
    if (total % WIN === 0) { series.push({ t: total, out: lost }); if (series.length > MAXS) { series = series.filter((_, i) => i % 2); WIN *= 2; } }  // thin out a long history
  }
  function drop(i, show, mine = false) {
    if (show) falling.push({ i, y: -0.25 - Math.random() * 0.3 });
    if (fast) { record(instant(g, i, true)); tick(); return; }
    const n = instant(g.slice(), i, false);   // how big would it be?
    if (n < ANIM || (cool > 0 && !mine)) { record(instant(g, i, true)); tick(); return; }  // after a slow-motion avalanche, the next few seconds run at full speed
    g[i]++; tick(); av = { front: [i], size: 0, origin: i, waves: 0 };  // big one: play it out wave by wave
  }
  function wave() { // every unstable cell topples at once
    const nf = []; tickNo++;
    for (const j of av.front) {
      if (g[j] < 4) continue; g[j] -= 4; av.size++; flash[j] = 1; spray(j);
      const x = j % GW, y = (j / GW) | 0;
      for (const [dx, dy] of NB) { const X = x + dx, Y = y + dy; if (X < 0 || Y < 0 || X >= GW || Y >= GH) { lost++; winLost++; continue; } const k = Y * GW + X; g[k]++; if (g[k] >= 4 && stamp[k] !== tickNo) { stamp[k] = tickNo; nf.push(k); } }
      if (g[j] >= 4 && stamp[j] !== tickNo) { stamp[j] = tickNo; nf.push(j); }
    }
    av.waves++; shake = Math.min(7, 0.4 + nf.length / 25); av.front = nf;
    if (!nf.length) { record(av.size, true); av = null; cool = COOL; }
  }
  function finish() { while (av) wave(); }

  // --- drawing: an oblique view of the slope, back rows first ---
  let geo = null;
  // Perspective: the face narrows towards the summit at the back and widens towards the viewer.
  const S0 = 0.42, sc = (y) => S0 + (1 - S0) * y / GH;
  function layout() {
    const W = st.W, H = st.H, PW = W * 0.64, cw = PW * 0.94 / GW, ch = cw * 1.4, dz = cw * 0.7, cx = PW / 2;
    const rowY0 = (y) => ch * (S0 * y + (1 - S0) * y * y / (2 * GH));        // top edge of row y, from the summit
    const span = rowY0(GH), oy = Math.max(30, H - span - 10);
    geo = { PW, cw, ch, dz, cx, oy, rowY: (y) => oy + rowY0(y), W, H }; return geo;
  }
  const cellAt = (x, y) => { const s = sc(y + 0.5), { cw, ch, cx, rowY } = geo; return { X: cx + (x - GW / 2) * cw * s, Y: rowY(y), w: cw * s, h: ch * s }; };
  const SH = [[24, 40, 70], [92, 120, 165], [170, 195, 230], [242, 247, 255]];
  function spray(j) {
    if (parts.length > 2500 || !geo) return; const q = cellAt(j % GW, (j / GW) | 0);
    for (let k = 0; k < 2; k++) parts.push({ x: q.X + q.w / 2, y: q.Y, vx: (Math.random() - 0.5) * 50, vy: -25 - Math.random() * 40, vz: 15 + Math.random() * 35, life: 0.6 + Math.random() * 0.7 });
  }
  function draw(dt = 0) {
    const c = st.ctx, W = st.W, H = st.H, { PW, cw, ch, dz, cx, oy, rowY } = layout();
    c.save();
    const sx = shake * (Math.random() - 0.5), sy = shake * (Math.random() - 0.5); shake *= 0.85;
    // sky, distant peaks, and the rock either side of the snowfield
    const sk = c.createLinearGradient(0, 0, 0, H); sk.addColorStop(0, "#040b1c"); sk.addColorStop(1, "#16294d"); c.fillStyle = sk; c.fillRect(0, 0, PW, H);
    c.fillStyle = "#1a2c50"; c.beginPath(); c.moveTo(0, oy + 40);
    for (let x = 0; x <= PW; x += 8) c.lineTo(x, oy + 30 - 35 * Math.abs(Math.sin(x / 60)) - 20 * Math.abs(Math.sin(x / 21 + 1)));
    c.lineTo(PW, oy + 40); c.lineTo(PW, H); c.lineTo(0, H); c.fill();
    c.translate(sx, sy);
    const top = cellAt(0, 0), topR = cellAt(GW - 1, 0), bot = cellAt(0, GH - 1), botR = cellAt(GW - 1, GH - 1);
    c.fillStyle = "#2a2f3d"; c.beginPath(); c.moveTo(top.X - 10, oy - 14); c.lineTo(cx, oy - 34); c.lineTo(topR.X + topR.w + 10, oy - 14);
    c.lineTo(PW + 10, H); c.lineTo(-10, H); c.closePath(); c.fill();
    c.fillStyle = "#3a4152"; c.beginPath(); c.moveTo(cx, oy - 34); c.lineTo(top.X - 10, oy - 14); c.lineTo(-10, H); c.lineTo(bot.X - 4, H); c.closePath(); c.fill();
    // the slope: each cell a column of snow whose height is its depth
    for (let y = 0; y < GH; y++) {
      const s = sc(y + 0.5), Y = rowY(y), chs = ch * s + 0.7, cws = cw * s, X0 = cx - (GW / 2) * cws;
      for (let x = 0; x < GW; x++) {
        const i = y * GW + x, d = g[i], f = flash[i], X = X0 + x * cws, h = d * dz * 0.5 * s, col = SH[Math.min(3, d)];
        const mix = (a, t) => Math.round(a + (t - a) * f);
        if (h > 0) { c.fillStyle = `rgb(${mix(col[0] * 0.55, 255)},${mix(col[1] * 0.55, 190)},${mix(col[2] * 0.6, 80)})`; c.fillRect(X, Y + chs - h, cws + 0.6, h); }
        c.fillStyle = `rgb(${mix(col[0], 255)},${mix(col[1], 207)},${mix(col[2], 90)})`; c.fillRect(X, Y - h, cws + 0.6, chs);
        if (f > 0.01) flash[i] *= 0.82;
      }
    }
    // falling flakes and powder spray
    c.fillStyle = "#ffffff";
    falling = falling.filter((p) => { p.y += dt * 2.2; if (p.y >= 0) return false; const q = cellAt(p.i % GW, (p.i / GW) | 0);
      c.globalAlpha = 0.8; c.fillRect(q.X + q.w / 2 - 1, q.Y + p.y * H, 2, 2); return true; });
    parts = parts.filter((p) => { p.life -= dt; if (p.life <= 0) return false; p.x += p.vx * dt; p.y += (p.vy + p.vz) * dt; p.vy += 60 * dt; p.vx *= 0.97;
      c.globalAlpha = Math.min(0.85, p.life); c.beginPath(); c.arc(p.x, p.y, 1.4 + (1.2 - p.life) * 2.2, 0, 7); c.fill(); return true; });
    // steady snowfall over the whole scene, whatever the slope is doing
    if (mode !== "off") for (const f of flakes) { if (dt) { f.y += f.v * dt; f.ph += dt; if (f.y > 1) { f.y = -0.02; f.x = Math.random(); } }
      c.globalAlpha = 0.55; c.beginPath(); c.arc((f.x + 0.01 * Math.sin(f.ph)) * PW, f.y * H, f.r, 0, 7); c.fill(); }
    c.globalAlpha = 1; c.restore();
    if (av) { c.fillStyle = "rgba(10,20,40,0.75)"; c.fillRect(10, 10, 230, 26); c.fillStyle = C.gold; c.font = "700 14px system-ui,sans-serif"; c.fillText(`AVALANCHE  ${av.size.toLocaleString()} cells`, 18, 28); }
    if (paused) { c.fillStyle = "rgba(10,20,40,0.75)"; c.fillRect(PW / 2 - 40, 10, 80, 26); c.fillStyle = "#fff"; c.font = "700 13px system-ui,sans-serif"; c.textAlign = "center"; c.fillText("PAUSED", PW / 2, 28); c.textAlign = "left"; }
    // log-log histogram of avalanche sizes
    const x0 = PW + 40, x1 = W - 12, y0 = 26, y1 = H - 40; c.fillStyle = C.deep; c.fillRect(PW, 0, W - PW, H);
    c.strokeStyle = "rgba(255,255,255,.3)"; c.lineWidth = 1; c.strokeRect(x0, y0, x1 - x0, y1 - y0);
    const maxB = 16, ents = [...hist.entries()], ly = (v) => Math.log10(v);
    c.fillStyle = C.ice; c.font = "11px system-ui,sans-serif"; c.fillText("avalanches by size (log–log)", x0, y0 - 8);
    c.textAlign = "center"; for (let k = 0; k <= 15; k += 5) c.fillText((2 ** k).toLocaleString(), x0 + (x1 - x0) * (k + 0.5) / maxB, y1 + 14); c.textAlign = "left";
    c.fillText("size (cells toppled)", x0 + 10, y1 + 30);
    if (ents.length) { const dens = ents.map(([k, v]) => v / 2 ** k), top = ly(Math.max(...dens)) + 0.2, bot = ly(Math.min(...dens)) - 0.3;
      ents.forEach(([k, v]) => { const X = x0 + (x1 - x0) * (k + 0.5) / maxB, Y = y0 + (y1 - y0) * (top - ly(v / 2 ** k)) / (top - bot || 1);
        c.fillStyle = C.gold; c.beginPath(); c.arc(X, Y, 3.5, 0, 7); c.fill();
        if (hi && hi.t > 0 && Math.floor(Math.log2(hi.n)) === k) { const pulse = 6 + 5 * Math.abs(Math.sin(hi.t * 6));
          c.strokeStyle = "#ffffff"; c.lineWidth = 2; c.beginPath(); c.arc(X, Y, pulse, 0, 7); c.stroke();
          c.fillStyle = "#ffffff"; c.font = "600 11px system-ui,sans-serif"; c.textAlign = X > x1 - 70 ? "right" : "left";
          c.fillText(`this one: ${hi.n.toLocaleString()}`, X + (X > x1 - 70 ? -12 : 12), Y - 8); c.textAlign = "left"; } }); }
    if (hi) hi.t -= dt;
    if (av && av.size > 0) { // live marker sliding along the size axis as the avalanche grows
      const X = x0 + (x1 - x0) * (Math.log2(av.size) + 0.5) / maxB; c.strokeStyle = "rgba(255,207,90,0.8)"; c.setLineDash([4, 3]); c.lineWidth = 1.5;
      c.beginPath(); c.moveTo(X, y0); c.lineTo(X, y1); c.stroke(); c.setLineDash([]);
      c.fillStyle = C.gold; c.font = "700 11px system-ui,sans-serif"; c.textAlign = X > x1 - 60 ? "right" : "left"; c.fillText(av.size.toLocaleString(), X + (X > x1 - 60 ? -5 : 5), y0 + 14); c.textAlign = "left"; }
    drawSeries();
    const avg = g.reduce((a, b2) => a + b2, 0) / N;
    st.hud.textContent = "";
    o.innerHTML = `${total.toLocaleString()} flakes dropped · average depth <b>${avg.toFixed(2)}</b> · last avalanche ${last.toLocaleString()} · biggest <b>${biggest.toLocaleString()}</b>`;
  }
  function drawSeries() {
    const d = Math.min(2, window.devicePixelRatio || 1), Wc = ts.clientWidth || 600, Hc = 170;
    if (ts.width !== Math.round(Wc * d)) { ts.width = Math.round(Wc * d); ts.height = Hc * d; }
    const c = ts.getContext("2d"); c.setTransform(d, 0, 0, d, 0, 0); c.fillStyle = C.deep; c.fillRect(0, 0, Wc, Hc);
    const L = 52, R = 12, mid = Math.round(Wc * 0.5), A0 = 22, A1 = Hc - 26;
    c.font = "11px system-ui,sans-serif";
    // left: cumulative snow in and snow out; the gap is the snow stored on the slope
    const ax1 = mid - 14, tmax = Math.max(2000, total), ymax = Math.max(2000, total);
    const X = (t) => L + (ax1 - L) * t / tmax, Y = (v) => A1 - (A1 - A0) * v / ymax;
    c.strokeStyle = "rgba(255,255,255,0.18)"; c.lineWidth = 1; c.strokeRect(L, A0, ax1 - L, A1 - A0);
    c.fillStyle = C.ice; c.fillText("total snow in and snow out", L, A0 - 7);
    const pts = [{ t: 0, out: 0 }, ...series, { t: total, out: lost }];
    c.fillStyle = "rgba(207,230,255,0.13)"; c.beginPath(); c.moveTo(X(0), Y(0)); pts.forEach((p) => c.lineTo(X(p.t), Y(p.t)));
    for (let i = pts.length - 1; i >= 0; i--) c.lineTo(X(pts[i].t), Y(pts[i].out)); c.fill();
    c.strokeStyle = "#ffffff"; c.lineWidth = 1.8; c.beginPath(); c.moveTo(X(0), Y(0)); c.lineTo(X(total), Y(total)); c.stroke();
    c.strokeStyle = C.gold; c.beginPath(); pts.forEach((p, i) => (i ? c.lineTo(X(p.t), Y(p.out)) : c.moveTo(X(p.t), Y(p.out)))); c.stroke();
    const stored = total - lost;
    c.fillStyle = "#ffffff"; c.fillText("in", Math.min(ax1 - 16, X(total) - 14), Math.max(A0 + 10, Y(total) - 4));
    c.fillStyle = C.gold; c.fillText("out", Math.min(ax1 - 22, X(total) - 20), Math.min(A1 - 4, Y(lost) + 14));
    c.fillStyle = C.ice; c.textAlign = "right"; c.fillText(ymax >= 1e4 ? (ymax / 1000).toFixed(0) + "k" : ymax.toLocaleString(), L - 6, A0 + 8); c.fillText("0", L - 6, A1); c.textAlign = "left";
    c.fillText(`flakes dropped · on the slope: ${stored.toLocaleString()} (depth ${(stored / N).toFixed(2)})`, L, Hc - 8);
    // right: seismograph, one spike per flake, log scale
    const bx0 = mid + 30, bx1 = Wc - R, lg = (v) => Math.log10(1 + v), top = lg(GW * GH * 12), YB = (v) => A1 - (A1 - A0) * lg(v) / top;
    c.strokeStyle = "rgba(255,255,255,0.18)"; c.strokeRect(bx0, A0, bx1 - bx0, A1 - A0);
    c.fillStyle = C.ice; c.fillText("avalanche set off by each flake", bx0, A0 - 7);
    c.textAlign = "right"; for (const v of [1, 100, 10000]) { c.fillText(v.toLocaleString(), bx0 - 5, YB(v) + 4); } c.textAlign = "left";
    c.strokeStyle = "rgba(255,255,255,0.08)"; for (const v of [1, 100, 10000]) { c.beginPath(); c.moveTo(bx0, YB(v)); c.lineTo(bx1, YB(v)); c.stroke(); }
    const qs = av ? [...quake, av.size] : quake, step = (bx1 - bx0) / QN;
    qs.forEach((n, i) => { if (!n) return; const xq = bx1 - (qs.length - i) * step, live = av && i === qs.length - 1;
      c.fillStyle = live ? "#ffffff" : n >= 1000 ? C.gold : "rgba(255,207,90,0.55)"; c.fillRect(xq, YB(n), Math.max(1, step), A1 - YB(n)); });
    c.fillText(`last ${QN} flakes`, bx0, Hc - 8);
  }
  st.cv.addEventListener("pointerdown", (e) => { if (!geo || av) return; const [px, py] = st.pos(e);
    let Y = -1; for (let y = 0; y < GH; y++) if (py >= geo.rowY(y) && py < geo.rowY(y + 1)) Y = y; if (Y < 0) return;
    const q = cellAt(0, Y), X = Math.floor((px - q.X) / q.w);
    if (X >= 0 && X < GW) { drop(Y * GW + X, true, true); draw(); } });
  ready = true;
  loop(st.box, (dt) => {
    if (paused) { draw(0); return; }
    cool = Math.max(0, cool - dt);
    if (av) { wacc += dt * WPS; while (wacc >= 1 && av) { wave(); wacc -= 1; } if (!av) wacc = 0; }
    else if (mode !== "off") for (let k = 0, kmax = fast ? 400 : rate; k < kmax && !av; k++) drop(mode === "random" ? Math.floor(R() * N) : (GH >> 1) * GW + (GW >> 1), k < 2);
    draw(dt);
  });
}
