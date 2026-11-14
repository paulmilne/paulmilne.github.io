// Rotate a quadratic form q(x) = x^T A x, A = [[a, b], [b, c]], into its principal axes.
// The canvas shows the curve q = 1 (solid) and q = -1 (dashed), with a pair of coordinate axes
// rotated by phi. The panel shows A written in those axes, R^T A R: its off-diagonal entry
// vanishes exactly when the axes line up with the eigenvectors. That single rotation is one
// step of Jacobi's eigenvalue method.
export function mountQuadform(host) {
  host.innerHTML = "";
  const el = (t, cls, txt) => { const e = document.createElement(t); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
  const wrap = el("div", "dg-wrap"), cv = el("canvas", "dg-canvas"), side = el("div", "dg-side"); wrap.append(cv, side); host.append(wrap);
  const mk = (label, min, max, step, val) => { const lab = el("label", "dg-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); lab.append(s, i); side.append(lab); return [i, s, label]; };
  const sa = mk("a", -3, 6, 0.1, 5), sb = mk("b", -3, 3, 0.1, 2), sc = mk("c", -3, 6, 0.1, 2), sphi = mk("phi", -90, 90, "any", 0);
  const btns = el("div", "dg-btns"), bGo = el("button", "dg-btn", "Rotate to principal axes"), bReset = el("button", "dg-btn", "Reset axes");
  btns.append(bGo, bReset); side.append(btns); const out = el("div", "dg-out"); side.append(out);
  side.append(el("div", "dg-dim", "Solid curve: xᵀAx = 1. Dashed: xᵀAx = −1. Black axes: the coordinate axes after turning by φ."));
  const ctx = cv.getContext("2d"); let anim = null;
  const val = () => ({ a: +sa[0].value, b: +sb[0].value, c: +sc[0].value, phi: +sphi[0].value * Math.PI / 180 });
  function eig(a, b, c) { const tr = (a + c) / 2, d = Math.sqrt(((a - c) / 2) ** 2 + b * b); return [tr + d, tr - d]; }
  const target = (a, b, c) => 0.5 * Math.atan2(2 * b, a - c);       // angle of the eigenvector of the larger eigenvalue
  function size() { const w = Math.min(cv.parentElement.clientWidth - 270, 440) || 380, d = window.devicePixelRatio || 1;
    cv.style.width = w + "px"; cv.style.height = w + "px"; cv.width = w * d; cv.height = w * d; draw(); }
  function draw() {
    const { a, b, c, phi } = val(), d = window.devicePixelRatio || 1, W = cv.width, R = 2.2, S = W / (2 * R);
    sa[1].textContent = `A = [a b; b c],  a = ${a.toFixed(1)}`; sb[1].textContent = `b = ${b.toFixed(1)}`; sc[1].textContent = `c = ${c.toFixed(1)}`;
    sphi[1].textContent = `Turn the axes by φ = ${(phi * 180 / Math.PI).toFixed(1)}°`;
    const P = (x, y) => [W / 2 + x * S, W / 2 - y * S];
    ctx.clearRect(0, 0, W, W); ctx.lineWidth = d;
    ctx.strokeStyle = "#eee"; for (let k = -2; k <= 2; k++) { ctx.beginPath(); ctx.moveTo(...P(k, -R)); ctx.lineTo(...P(k, R)); ctx.moveTo(...P(-R, k)); ctx.lineTo(...P(R, k)); ctx.stroke(); }
    const [l1, l2] = eig(a, b, c), th = target(a, b, c);
    // eigen-directions
    for (const [ang, col] of [[th, "#d9622b"], [th + Math.PI / 2, "#2a9d6f"]]) { ctx.strokeStyle = col; ctx.setLineDash([3, 4]); ctx.lineWidth = 1.2 * d;
      ctx.beginPath(); ctx.moveTo(...P(-3 * Math.cos(ang), -3 * Math.sin(ang))); ctx.lineTo(...P(3 * Math.cos(ang), 3 * Math.sin(ang))); ctx.stroke(); ctx.setLineDash([]); }
    // level curves q = +1 and q = -1, by radius along each direction
    for (const [lev, dash] of [[1, []], [-1, [6, 5]]]) {
      ctx.strokeStyle = "#1f5fa8"; ctx.lineWidth = 2 * d; ctx.setLineDash(dash); ctx.beginPath(); let pen = false;
      for (let i = 0; i <= 720; i++) { const t = i / 720 * 2 * Math.PI, ct = Math.cos(t), st = Math.sin(t), q = a * ct * ct + 2 * b * ct * st + c * st * st;
        if (q * lev <= 1e-6) { pen = false; continue; } const r = Math.sqrt(lev / q); if (r > 3 * R) { pen = false; continue; }
        const p = P(r * ct, r * st); pen ? ctx.lineTo(...p) : ctx.moveTo(...p); pen = true; }
      ctx.stroke(); ctx.setLineDash([]);
    }
    // rotated axes
    ctx.strokeStyle = "#111"; ctx.lineWidth = 1.6 * d; for (const ang of [phi, phi + Math.PI / 2]) { ctx.beginPath(); ctx.moveTo(...P(-R * Math.cos(ang), -R * Math.sin(ang))); ctx.lineTo(...P(R * Math.cos(ang), R * Math.sin(ang))); ctx.stroke(); }
    ctx.fillStyle = "#111"; ctx.font = `${12 * d}px sans-serif`; ctx.fillText("x′", ...P(1.9 * Math.cos(phi) + .05, 1.9 * Math.sin(phi) + .1)); ctx.fillText("y′", ...P(-1.9 * Math.sin(phi) + .08, 1.9 * Math.cos(phi)));
    // A in the rotated axes
    const cs = Math.cos(phi), sn = Math.sin(phi);
    const ap = a * cs * cs + 2 * b * cs * sn + c * sn * sn, cp = a * sn * sn - 2 * b * cs * sn + c * cs * cs, bp = (c - a) * cs * sn + b * (cs * cs - sn * sn);
    const f = (v) => (Math.abs(v) < 5e-4 ? 0 : v).toFixed(3);
    const kind = l2 > 1e-9 ? "an ellipse (both eigenvalues positive: q is positive definite)" : l1 < -1e-9 ? "an ellipse for q = −1 only (both negative: negative definite)"
      : (l1 > 1e-9 && l2 < -1e-9) ? "a pair of hyperbolas (eigenvalues of opposite sign: indefinite, a saddle)" : "a pair of parallel lines (an eigenvalue is zero: degenerate)";
    out.innerHTML = `<div class="dg-mat">In the turned axes: A′ = [ ${f(ap)}  <span class="${Math.abs(bp) < 5e-3 ? "dg-ok" : "dg-hot"}">${f(bp)}</span> ; <span class="${Math.abs(bp) < 5e-3 ? "dg-ok" : "dg-hot"}">${f(bp)}</span>  ${f(cp)} ]</div>` +
      `<div>q = ${f(ap)} x′² ${bp >= 0 ? "+" : "−"} ${f(2 * Math.abs(bp))} x′y′ + ${f(cp)} y′²</div>` +
      `<div><b>Eigenvalues</b> λ₁ = ${l1.toFixed(3)}, λ₂ = ${l2.toFixed(3)}; principal axes at ${(th * 180 / Math.PI).toFixed(1)}° and ${(th * 180 / Math.PI + 90).toFixed(1)}°.</div>` +
      `<div>The curve is ${kind}.</div>` + (Math.abs(bp) < 5e-3 ? `<div class="dg-ok">Diagonal: the cross term is gone, and q = λ₁x′² + λ₂y′².</div>` : "");
  }
  function animateTo(goal) { cancelAnimationFrame(anim); const start = +sphi[0].value, t0 = performance.now();
    const step = (now) => { const u = Math.min(1, (now - t0) / 900), e = u * u * (3 - 2 * u); sphi[0].value = start + (goal - start) * e; draw(); if (u < 1) anim = requestAnimationFrame(step); }; anim = requestAnimationFrame(step); }
  bGo.onclick = () => { const { a, b, c } = val(); let g = target(a, b, c) * 180 / Math.PI; if (g > 90) g -= 180; if (g < -90) g += 180; animateTo(g); };
  bReset.onclick = () => animateTo(0);
  for (const s of [sa, sb, sc, sphi]) s[0].oninput = draw;
  new ResizeObserver(size).observe(wrap); size(); return host;
}
