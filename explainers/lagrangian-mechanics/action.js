// The action of trial paths. A path x(t) between fixed end points is the true one plus two wiggles,
//   x(t) = x_true(t) + a sin(π t / T) + b sin(2π t / T).
// The action S = ∫ (T − V) dt is computed numerically for each choice of a and b and shown as a contour map.
const SYS = {
  ball:  { name: "thrown ball (uniform gravity), T = 2", T: 2, V: (x) => 9.81 * x, xt: (t, T) => 9.81 / 2 * t * (T - t), lab: "height (m)" },
  osc2:  { name: "spring, T = 2 (under half a period)", T: 2, V: (x) => 0.5 * x * x, xt: (t) => Math.sin(t), lab: "position" },
  osc4:  { name: "spring, T = 4 (over half a period)", T: 4, V: (x) => 0.5 * x * x, xt: (t) => Math.sin(t), lab: "position" },
};
export function action(sys, a, b, n = 400) {
  const S = SYS[sys], T = S.T, h = T / n; let A = 0;
  const x = (t) => S.xt(t, T) + a * Math.sin(Math.PI * t / T) + b * Math.sin(2 * Math.PI * t / T);
  for (let i = 0; i < n; i++) { const t0 = i * h, t1 = t0 + h, v = (x(t1) - x(t0)) / h, xm = x(t0 + h / 2); A += (0.5 * v * v - S.V(xm)) * h; }
  return A;
}
export function mountAction(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "ac-wrap"), ctl = el("div", "ac-ctl"), row = el("div", "ac-row"), cA = el("canvas", "ac-canvas"), cB = el("canvas", "ac-canvas"), info = el("div", "ac-info");
  row.append(cA, cB); wrap.append(ctl, row, info); host.append(wrap);
  const sel = el("select", "ac-sel"); Object.entries(SYS).forEach(([k, v]) => { const o = el("option", null, v.name); o.value = k; sel.append(o); }); ctl.append(sel);
  const mk = (lab, val) => { const l = el("label", "ac-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min: -1.5, max: 1.5, step: 0.01, value: val }); l.append(s, i); ctl.append(l); i.lab = s; i.name_ = lab; return i; };
  const ia = mk("first wiggle a", 0.6), ib = mk("second wiggle b", 0.0); const b0 = el("button", "ac-btn", "True path"); ctl.append(b0);
  b0.onclick = () => { ia.value = 0; ib.value = 0; draw(); };
  const d = window.devicePixelRatio || 1;
  const size = (cv, W, H) => { cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d; const c = cv.getContext("2d"); c.setTransform(d, 0, 0, d, 0, 0); return c; };
  let grid = null, gridSys = null;
  function draw() {
    const sys = sel.value, S = SYS[sys], a = +ia.value, b = +ib.value; ia.lab.textContent = `${ia.name_} = ${a.toFixed(2)}`; ib.lab.textContent = `${ib.name_} = ${b.toFixed(2)}`;
    const W = Math.min(340, Math.max(250, ((host.clientWidth || 700) - 20) / 2)), H = 260, S0 = action(sys, 0, 0), Sab = action(sys, a, b);
    // left: the path
    let c = size(cA, W, H); c.clearRect(0, 0, W, H); const L = 34, X = (t) => L + (W - L - 10) * t / S.T;
    const xs = (aa, bb) => { const p = []; for (let i = 0; i <= 120; i++) { const t = S.T * i / 120; p.push([t, S.xt(t, S.T) + aa * Math.sin(Math.PI * t / S.T) + bb * Math.sin(2 * Math.PI * t / S.T)]); } return p; };
    const P0 = xs(0, 0), P1 = xs(a, b), all = P0.concat(P1).map(p => p[1]), lo = Math.min(...all, -0.2), hi = Math.max(...all, 0.2), Y = (y) => 14 + (H - 40) * (1 - (y - lo) / (hi - lo));
    c.strokeStyle = "#eee"; c.beginPath(); c.moveTo(L, Y(0)); c.lineTo(W - 10, Y(0)); c.stroke();
    const line = (P, col, w) => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); P.forEach(([t, y], i) => i ? c.lineTo(X(t), Y(y)) : c.moveTo(X(t), Y(y))); c.stroke(); c.lineWidth = 1; };
    line(P0, "#2a9d6f", 2.5); line(P1, "#d9622b", 2);
    c.fillStyle = "#555"; c.font = "11px sans-serif"; c.fillText(S.lab, 4, 12); c.fillText("time →", W - 50, H - 8);
    c.fillStyle = "#2a9d6f"; c.fillText("true path", L + 6, H - 22); c.fillStyle = "#d9622b"; c.fillText("trial path", L + 70, H - 22);
    // right: contour map of S(a, b)
    c = size(cB, W, H); c.clearRect(0, 0, W, H);
    const N = 41, R = 1.5;
    if (gridSys !== sys) { grid = []; for (let i = 0; i < N; i++) { const row = []; for (let j = 0; j < N; j++) row.push(action(sys, -R + 2 * R * j / (N - 1), R - 2 * R * i / (N - 1), 200)); grid.push(row); } gridSys = sys; }
    const flat = grid.flat(), mn = Math.min(...flat), mx = Math.max(...flat), cw = (W - 20) / N, ch = (H - 36) / N;
    for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) { const v = (grid[i][j] - S0) / (Math.max(Math.abs(mx - S0), Math.abs(mn - S0)) + 1e-9);
      const col = v >= 0 ? `rgba(31,95,168,${Math.min(1, v * 1.2)})` : `rgba(217,98,43,${Math.min(1, -v * 1.2)})`; c.fillStyle = col; c.fillRect(Math.floor(10 + j * cw), Math.floor(10 + i * ch), Math.ceil(cw) + 1, Math.ceil(ch) + 1); }
    const PX = (aa) => 10 + (aa + R) / (2 * R) * (W - 20), PY = (bb) => 10 + (R - bb) / (2 * R) * (H - 36);
    c.strokeStyle = "#111"; c.beginPath(); c.moveTo(PX(0) - 6, PY(0)); c.lineTo(PX(0) + 6, PY(0)); c.moveTo(PX(0), PY(0) - 6); c.lineTo(PX(0), PY(0) + 6); c.stroke();
    c.fillStyle = "#111"; c.beginPath(); c.arc(PX(a), PY(b), 5, 0, 2 * Math.PI); c.fill();
    c.fillStyle = "#555"; c.fillText("a →", W - 34, H - 6); c.fillText("b ↑", 12, H - 6); 
    const dS = Sab - S0;
    info.innerHTML = `In the map, blue means a larger action than the true path's (the cross) and orange a smaller one. Action of the true path S₀ = <b>${S0.toFixed(4)}</b>; of the trial path <b>${Sab.toFixed(4)}</b>, a change of <b>${dS >= 0 ? "+" : ""}${dS.toFixed(4)}</b>. ` +
      (sys === "osc4" ? "With T longer than half a period, the first wiggle <i>lowers</i> the action while the second raises it: the true path is a saddle point, stationary but not least." : "Every wiggle raises the action: here the true path is a minimum.");
  }
  sel.onchange = draw; ia.oninput = draw; ib.oninput = draw; draw();
}
