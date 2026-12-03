// Drag two Gaussians N(mu, sigma^2) around the (mu, sigma) half-plane. The orange curve is the Fisher–Rao geodesic between
// them; the panel compares the Fisher–Rao distance with KL divergence (both directions) and the naive Euclidean distance.
export function frDistance(m1, s1, m2, s2) {
  // ds^2 = (dmu^2 + 2 dsigma^2) / sigma^2 = 2 (dx^2 + dsigma^2)/sigma^2 with x = mu/sqrt2: sqrt2 times hyperbolic distance
  const x1 = m1 / Math.SQRT2, x2 = m2 / Math.SQRT2;
  const arg = 1 + ((x1 - x2) ** 2 + (s1 - s2) ** 2) / (2 * s1 * s2);
  return Math.SQRT2 * Math.acosh(Math.max(1, arg));
}
export function klGauss(m1, s1, m2, s2) { // KL(N1 || N2) in nats
  return Math.log(s2 / s1) + (s1 * s1 + (m1 - m2) ** 2) / (2 * s2 * s2) - 0.5;
}
export function mountFisher(host) {
  host.innerHTML = `<div class="fr-wrap"><canvas class="fr-cv" width="620" height="380"></canvas><div class="fr-side"></div></div>`;
  const cv = host.querySelector(".fr-cv"), side = host.querySelector(".fr-side"), ctx = cv.getContext("2d");
  const W = cv.width, H = cv.height, pad = 36, MU = [-4, 4], SG = [0, 3.5];
  const X = (m) => pad + (W - pad - 10) * (m - MU[0]) / (MU[1] - MU[0]);
  const Y = (s) => H - pad - (H - pad - 10) * (s - SG[0]) / (SG[1] - SG[0]);
  const iX = (px) => MU[0] + (px - pad) * (MU[1] - MU[0]) / (W - pad - 10);
  const iY = (py) => SG[0] + (H - pad - py) * (SG[1] - SG[0]) / (H - pad - 10);
  const P = [{ m: -2, s: 0.5 }, { m: 2, s: 0.5 }];
  let drag = -1;
  function geodesic(a, b) {
    const x1 = a.m / Math.SQRT2, x2 = b.m / Math.SQRT2, pts = [];
    if (Math.abs(x1 - x2) < 1e-6) { for (let i = 0; i <= 50; i++) pts.push([a.m, a.s + (b.s - a.s) * i / 50]); return pts; }
    const c = ((x2 * x2 + b.s * b.s) - (x1 * x1 + a.s * a.s)) / (2 * (x2 - x1)), R = Math.hypot(x1 - c, a.s);
    const t1 = Math.atan2(a.s, x1 - c), t2 = Math.atan2(b.s, x2 - c);
    for (let i = 0; i <= 120; i++) { const t = t1 + (t2 - t1) * i / 120; pts.push([Math.SQRT2 * (c + R * Math.cos(t)), R * Math.sin(t)]); }
    return pts;
  }
  function draw() {
    ctx.clearRect(0, 0, W, H);
    ctx.strokeStyle = "#eee"; ctx.fillStyle = "#666"; ctx.font = "11px sans-serif";
    for (let m = -4; m <= 4; m++) { ctx.beginPath(); ctx.moveTo(X(m), Y(0)); ctx.lineTo(X(m), Y(3.5)); ctx.stroke(); ctx.fillText(m, X(m) - 3, H - pad + 14); }
    for (let s = 0; s <= 3.5; s += 0.5) { ctx.beginPath(); ctx.moveTo(X(-4), Y(s)); ctx.lineTo(X(4), Y(s)); ctx.stroke(); ctx.fillText(s.toFixed(1), 6, Y(s) + 4); }
    ctx.fillText("mean μ", W / 2, H - 6); ctx.fillText("σ", pad + 6, 18);
    // unit Fisher–Rao circles around each point
    P.forEach((p) => {
      const rH = 1 / Math.SQRT2, cx = p.m / Math.SQRT2, cy = p.s * Math.cosh(rH), R = p.s * Math.sinh(rH);
      ctx.strokeStyle = "rgba(31,95,168,.35)"; ctx.beginPath();
      for (let i = 0; i <= 80; i++) { const t = 2 * Math.PI * i / 80, m = Math.SQRT2 * (cx + R * Math.cos(t)), s = cy + R * Math.sin(t);
        i ? ctx.lineTo(X(m), Y(s)) : ctx.moveTo(X(m), Y(s)); }
      ctx.stroke();
    });
    ctx.setLineDash([4, 4]); ctx.strokeStyle = "#aaa"; ctx.beginPath(); ctx.moveTo(X(P[0].m), Y(P[0].s)); ctx.lineTo(X(P[1].m), Y(P[1].s)); ctx.stroke(); ctx.setLineDash([]);
    ctx.strokeStyle = "#d9622b"; ctx.lineWidth = 2.2; ctx.beginPath();
    geodesic(P[0], P[1]).forEach(([m, s], i) => i ? ctx.lineTo(X(m), Y(s)) : ctx.moveTo(X(m), Y(s))); ctx.stroke(); ctx.lineWidth = 1;
    P.forEach((p, i) => { ctx.fillStyle = i ? "#7b4fa3" : "#1f5fa8"; ctx.beginPath(); ctx.arc(X(p.m), Y(p.s), 7, 0, 2 * Math.PI); ctx.fill(); });
    const [a, b] = P, d = frDistance(a.m, a.s, b.m, b.s), k12 = klGauss(a.m, a.s, b.m, b.s), k21 = klGauss(b.m, b.s, a.m, a.s);
    side.innerHTML = `
      <div><span style="color:#1f5fa8">●</span> N(${a.m.toFixed(2)}, ${a.s.toFixed(2)}²)</div>
      <div><span style="color:#7b4fa3">●</span> N(${b.m.toFixed(2)}, ${b.s.toFixed(2)}²)</div>
      <hr>
      <div>Fisher–Rao distance: <b>${d.toFixed(3)}</b></div>
      <div>KL(blue ‖ purple): ${k12.toFixed(3)} nats</div>
      <div>KL(purple ‖ blue): ${k21.toFixed(3)} nats</div>
      <div>½ d²: ${(d * d / 2).toFixed(3)} (≈ KL when close)</div>
      <div>Wasserstein-2 (= Euclidean in (μ, σ)): ${Math.hypot(a.m - b.m, a.s - b.s).toFixed(3)}</div>
      <hr>
      <div class="fr-dim">Faint circles: all Gaussians at Fisher–Rao distance 1. Drag the points. Narrow Gaussians are far apart even when their means are close, because they are easy to tell apart; wide ones are close. The geodesic bows upwards: the cheapest way between two narrow Gaussians passes through wider ones.</div>`;
  }
  const pos = (ev) => { const r = cv.getBoundingClientRect(); const e = ev.touches ? ev.touches[0] : ev;
    return [(e.clientX - r.left) * W / r.width, (e.clientY - r.top) * H / r.height]; };
  const down = (ev) => { const [x, y] = pos(ev); drag = P.findIndex(p => Math.hypot(X(p.m) - x, Y(p.s) - y) < 14); if (drag >= 0) ev.preventDefault(); };
  const move = (ev) => { if (drag < 0) return; ev.preventDefault(); const [x, y] = pos(ev);
    P[drag].m = Math.min(4, Math.max(-4, iX(x))); P[drag].s = Math.min(3.5, Math.max(0.08, iY(y))); draw(); };
  const up = () => { drag = -1; };
  cv.addEventListener("mousedown", down); cv.addEventListener("mousemove", move); window.addEventListener("mouseup", up);
  cv.addEventListener("touchstart", down, { passive: false }); cv.addEventListener("touchmove", move, { passive: false }); cv.addEventListener("touchend", up);
  draw();
}
