// Noether's theorem in a bowl: a ball rolls in a two-dimensional potential. Break a symmetry and watch the
// matching conserved quantity stop being conserved. Leapfrog integration, so energy drift is not numerical.
const MODES = [
  {id: "round", name: "Round, steady bowl", rot: true, time: true, note: "Symmetric under rotation and under time shifts: both angular momentum and energy are conserved. The orbit is a rosette."},
  {id: "stretch", name: "Stretched bowl", rot: false, time: true, note: "Rotation symmetry broken (the bowl is oval), time symmetry kept: energy is conserved, angular momentum is not."},
  {id: "pulse", name: "Pulsing bowl", rot: true, time: false, note: "Rotation symmetry kept, time symmetry broken (the bowl breathes): angular momentum is conserved, energy is not."},
  {id: "both", name: "Stretched and pulsing", rot: false, time: false, note: "Both symmetries broken: neither quantity is conserved."}
];
export function mount(host, {htl}) {
  let mode = MODES[0], s, trail, hist, t, raf = null, ready = false;
  const root = htl.html`<div class="sp-panel"><div class="sp-btns"></div><canvas class="sp-cv"></canvas><div class="sp-note"></div></div>`;
  const btns = root.querySelector(".sp-btns"), cv = root.querySelector("canvas"), note = root.querySelector(".sp-note");
  const bs = MODES.map(m => { const b = htl.html`<button class="sp-b">${m.name}</button>`; b.onclick = () => { mode = m; reset(); }; btns.append(b); return b; });
  const k = (tt) => 1 + (mode.time ? 0 : 0.45 * Math.sin(1.7 * tt));
  const ay = () => mode.rot ? 1 : 2.2;
  const force = (x, y, tt) => { const r2 = x * x + y * y, kk = k(tt); return [-(kk * x + 0.25 * r2 * x), -(kk * ay() * y + 0.25 * r2 * y)]; };
  const energy = (x, y, vx, vy, tt) => 0.5 * (vx * vx + vy * vy) + 0.5 * k(tt) * (x * x + ay() * y * y) + 0.0625 * (x * x + y * y) ** 2;
  function reset() {
    bs.forEach((b, i) => b.classList.toggle("on", MODES[i] === mode)); note.innerHTML = `<b>${mode.name}.</b> ${mode.note}`;
    s = {x: 1.6, y: 0, vx: 0, vy: 1.05}; t = 0; trail = []; hist = [];
    const E0 = energy(s.x, s.y, s.vx, s.vy, 0), L0 = s.x * s.vy - s.y * s.vx; s.E0 = E0; s.L0 = L0;
  }
  function step(dt) {
    let [fx, fy] = force(s.x, s.y, t); s.vx += 0.5 * dt * fx; s.vy += 0.5 * dt * fy; s.x += dt * s.vx; s.y += dt * s.vy; t += dt;
    [fx, fy] = force(s.x, s.y, t); s.vx += 0.5 * dt * fx; s.vy += 0.5 * dt * fy;
  }
  function draw() {
    const W = cv.clientWidth || 600, H = Math.round(Math.min(360, W * 0.55)), dpr = window.devicePixelRatio || 1;
    if (cv.width !== W * dpr || cv.height !== H * dpr) { cv.width = W * dpr; cv.height = H * dpr; cv.style.height = H + "px"; }
    const c = cv.getContext("2d"); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, W, H);
    const dark = matchMedia("(prefers-color-scheme: dark)").matches && document.body.classList.contains("quarto-dark");
    const ink = dark ? "#ddd" : "#333", faint = dark ? "rgba(255,255,255,0.12)" : "rgba(0,0,0,0.08)";
    // left: the bowl
    const bw = Math.min(W * 0.45, H), cx = bw / 2 + 6, cy = H / 2, sc = bw / 5;
    for (let lev = 1; lev <= 5; lev++) { const r = Math.sqrt(lev) * 0.75 * sc * Math.sqrt(1 / k(t)); c.strokeStyle = faint; c.lineWidth = 1; c.beginPath(); c.ellipse(cx, cy, r, r / Math.sqrt(ay()), 0, 0, 7); c.stroke(); }
    c.strokeStyle = "#e76f51"; c.lineWidth = 1.2; c.globalAlpha = 0.8; c.beginPath(); trail.forEach(([x, y], i) => i ? c.lineTo(cx + x * sc, cy - y * sc) : c.moveTo(cx + x * sc, cy - y * sc)); c.stroke(); c.globalAlpha = 1;
    c.fillStyle = "#e76f51"; c.beginPath(); c.arc(cx + s.x * sc, cy - s.y * sc, 6, 0, 7); c.fill();
    // right: two strip charts
    const x0 = bw + 30, w = W - x0 - 10, h = (H - 40) / 2;
    const chart = (y0, key, label, col, sc) => {
      c.strokeStyle = faint; c.strokeRect(x0, y0, w, h); c.fillStyle = ink; c.font = "12px system-ui"; c.fillText(label, x0 + 6, y0 + 15);
      c.strokeStyle = "#999"; c.setLineDash([4, 3]); c.beginPath(); c.moveTo(x0, y0 + h / 2); c.lineTo(x0 + w, y0 + h / 2); c.stroke(); c.setLineDash([]);
      c.strokeStyle = col; c.lineWidth = 2; c.beginPath();
      hist.forEach((p, i) => { const X = x0 + (i / 600) * w, v = Math.max(-1, Math.min(1, p[key] / sc)), Y = y0 + h / 2 - v * h * 0.45; i ? c.lineTo(X, Y) : c.moveTo(X, Y); }); c.stroke();
      const last = hist.length ? hist[hist.length - 1][key] : 0; c.fillStyle = col; c.textAlign = "right"; c.fillText(`${last >= 0 ? "+" : ""}${(last * 100).toFixed(1)}%`, x0 + w - 6, y0 + h - 8); c.textAlign = "left";
    };
    chart(14, "e", "Energy, change from start (scale ±50%)", "#264653", 0.5);
    chart(26 + h, "l", "Angular momentum, change from start (scale ±250%)", "#2a9d8f", 2.5);
  }
  function frame() {
    if (!root.isConnected) return;
    if (root.getBoundingClientRect().bottom > 0 && root.getBoundingClientRect().top < innerHeight) {
      for (let i = 0; i < 8; i++) step(0.004);
      trail.push([s.x, s.y]); if (trail.length > 900) trail.shift();
      const E = energy(s.x, s.y, s.vx, s.vy, t), L = s.x * s.vy - s.y * s.vx;
      hist.push({e: (E - s.E0) / Math.abs(s.E0), l: (L - s.L0) / Math.abs(s.L0)}); if (hist.length > 600) hist.shift();
      draw();
    }
    raf = requestAnimationFrame(frame);
  }
  host.append(root); reset(); ready = true; raf = requestAnimationFrame(frame);
}
