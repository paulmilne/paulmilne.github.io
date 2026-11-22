// The Bak–Tang–Wiesenfeld sandpile, with snow. Each cell holds 0–3 flakes; a cell with 4 or more topples,
// passing one flake to each neighbour (flakes falling off the edge are lost). One added flake can set off an avalanche of any size.
import { C, el, shell, stage, bar, button, choice, loop, out, hint, rng } from "../toylib.js";
export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.55, () => ready && draw()), b = bar(w), o = out(w);
  hint(w, "Snow falls at random. Stop it and click to drop single flakes where you like. Each avalanche is added to the chart on the right.");
  const GW = 90, GH = 70, N = GW * GH, R = rng(5); const g = new Uint8Array(N), flash = new Float32Array(N); let mode = "random", rate = 15, sizes = [], hist = new Map(), total = 0, biggest = 0, last = 0;
  choice(b, [["random", "Snow everywhere"], ["centre", "Snow in the middle"], ["off", "Stop the snow"]], "random", (v) => (mode = v));
  button(b, "Reset", () => { g.fill(0); hist.clear(); sizes = []; total = 0; biggest = 0; });
  button(b, "Fill to the brink", () => { for (let i = 0; i < N; i++) g[i] = 3; });
  function add(i) { g[i]++; if (g[i] < 4) return 0; const stack = [i]; let n = 0;
    while (stack.length) { const j = stack.pop(); if (g[j] < 4) continue; g[j] -= 4; n++; flash[j] = 0.45; const x = j % GW, y = (j / GW) | 0;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const X = x + dx, Y = y + dy; if (X < 0 || Y < 0 || X >= GW || Y >= GH) continue; const k = Y * GW + X; g[k]++; if (g[k] >= 4) stack.push(k); }
      if (g[j] >= 4) stack.push(j); }
    return n; }
  function drop(i) { const n = add(i); total++; last = n; if (n > 0) { const bin = Math.floor(Math.log2(n)); hist.set(bin, (hist.get(bin) || 0) + 1); biggest = Math.max(biggest, n); } }
  const SH = [[11, 29, 58], [70, 110, 170], [150, 190, 235], [240, 247, 255]];
  function draw() {
    const c = st.ctx, W = st.W, H = st.H, PW = W * 0.62, s = Math.min(PW / GW, H / GH);
    c.fillStyle = C.deep; c.fillRect(0, 0, W, H);
    for (let i = 0; i < N; i++) { const x = i % GW, y = (i / GW) | 0, f = flash[i], col = SH[Math.min(3, g[i])];
      c.fillStyle = f > 0.02 ? `rgb(${col[0] + (255 - col[0]) * f},${col[1] + (207 - col[1]) * f},${col[2] + (90 - col[2]) * f})` : `rgb(${col[0]},${col[1]},${col[2]})`; c.fillRect(x * s, y * s, s + 0.5, s + 0.5); flash[i] *= 0.6; }
    // log-log histogram of avalanche sizes
    const x0 = PW + 40, x1 = W - 12, y0 = 20, y1 = H - 34; c.strokeStyle = "rgba(255,255,255,.3)"; c.strokeRect(x0, y0, x1 - x0, y1 - y0);
    const bins = [...hist.keys()].sort((a, b) => a - b), maxB = 15, maxC = Math.max(1, ...hist.values()), ly = (v) => Math.log10(v);
    c.fillStyle = C.ice; c.font = "11px system-ui,sans-serif"; c.fillText("avalanches by size (log–log)", x0, y0 - 6);
    c.textAlign = "center"; for (let k = 0; k <= 12; k += 4) c.fillText((2 ** k).toLocaleString(), Math.min(x1 - 16, x0 + (x1 - x0) * k / maxB), y1 + 14); c.textAlign = "left";
    c.fillText("size (cells toppled)", x0 + 20, y1 + 28);
    bins.forEach((bk) => { const v = hist.get(bk) / (2 ** bk), top = ly(maxC), bot = ly(Math.min(...[...hist.entries()].map(([kk, vv]) => vv / 2 ** kk))) - 0.3;
      const X = x0 + (x1 - x0) * (bk + 0.5) / maxB, Y = y0 + (y1 - y0) * (top - ly(v)) / (top - bot || 1); c.fillStyle = C.gold; c.beginPath(); c.arc(X, Y, 3.5, 0, 7); c.fill(); });
    const avg = g.reduce((a, b2) => a + b2, 0) / N;
    st.hud.textContent = `${total.toLocaleString()} flakes dropped · average depth ${avg.toFixed(2)} · last avalanche ${last} · biggest ${biggest.toLocaleString()}`;
  }
  st.cv.addEventListener("pointerdown", (e) => { const [x, y] = st.pos(e), s = Math.min(st.W * 0.62 / GW, st.H / GH), X = Math.floor(x / s), Y = Math.floor(y / s); if (X >= 0 && Y >= 0 && X < GW && Y < GH) drop(Y * GW + X); });
  ready = true;
  loop(st.box, (dt) => { if (mode !== "off") for (let k = 0; k < rate; k++) drop(mode === "random" ? Math.floor(R() * N) : (GH >> 1) * GW + (GW >> 1)); draw(); });
}
