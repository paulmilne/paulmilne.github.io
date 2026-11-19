// The internal model principle, simulated. Plant k/((a s + 1)(0.5 s + 1)) with a disturbance at its input; the controller
// sees only the error e = -y. It is P (gain 2) plus any of: an integrator (1/s), a double integrator (1/s^2), and a
// resonator s/(s^2 + w0^2). Which disturbances end with zero error, and for which plants? Same model as src/cybernetics/imp.py.
const KP = 2.0, KI = 1.0, KI2 = 0.3, KR = 1.5;
export function simulate(o) {
  const { dist, w = 1, w0 = 1, integ, dbl, res, k = 1, a = 1, T = 60, dt = 0.01 } = o;
  const dfun = dist === "step" ? () => 1 : dist === "ramp" ? (t) => 0.2 * t : (t) => Math.sin(w * t);
  const f = (t, X) => { const [x1, x2, zi, zii, q1, q2] = X, e = -x2;
    const u = KP * e + (integ ? KI * zi : 0) + (dbl ? KI2 * zii : 0) + (res ? KR * q2 : 0) + dfun(t);
    return [(-x1 + k * u) / a, (-x2 + x1) / 0.5, e, zi, q2, -w0 * w0 * q1 + e]; };
  let X = [0, 0, 0, 0, 0, 0]; const n = Math.round(T / dt), out = [];
  const add = (A, B, s) => A.map((v, i) => v + s * B[i]);
  for (let i = 0; i < n; i++) { const t = i * dt, k1 = f(t, X), k2 = f(t + dt / 2, add(X, k1, dt / 2)), k3 = f(t + dt / 2, add(X, k2, dt / 2)), k4 = f(t + dt, add(X, k3, dt));
    X = X.map((v, j) => v + dt / 6 * (k1[j] + 2 * k2[j] + 2 * k3[j] + k4[j]));
    if (i % 10 === 0) out.push([t + dt, -X[1]]); if (!isFinite(X[1]) || Math.abs(X[1]) > 1e4) break; }
  return out;
}
export function mountIMP(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "im-wrap"), ctl = el("div", "im-ctl"), cv = el("canvas", "im-canvas"), out = el("div", "im-out"); wrap.append(ctl, cv, out); host.append(wrap);
  const row1 = el("div", "im-row"), row2 = el("div", "im-row"), row3 = el("div", "im-row"); ctl.append(row1, row2, row3);
  const dsel = el("select"); [["step", "Step disturbance"], ["ramp", "Ramp disturbance"], ["sine", "Sinusoidal disturbance"]].forEach(([v, t]) => { const o = el("option", null, t); o.value = v; dsel.append(o); }); dsel.value = "sine";
  const slider = (min, max, step, val) => { const l = el("label", "im-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); l.append(s, i); return [l, i, s]; };
  const [lw, sw, tw] = slider(0.5, 2, 0.01, 1);
  row1.append(dsel, lw);
  const box = (txt, on) => { const l = el("label", "im-chk"), c = el("input"); c.type = "checkbox"; c.checked = on; l.append(c, document.createTextNode(" " + txt)); row2.append(l); return c; };
  row2.append(el("span", "im-dim", "Controller: P +"));
  const cI = box("integrator 1/s", true), cD = box("double integrator 1/s²", false), cR = box("resonator s/(s²+ω₀²)", true);
  const [lw0, sw0, tw0] = slider(0.5, 2, 0.01, 1), [lk, sk, tk] = slider(0.5, 1.5, 0.01, 1), [la, sa, ta] = slider(0.5, 1.5, 0.01, 1);
  row3.append(lw0, lk, la);
  function draw() {
    tw.textContent = `disturbance frequency ω = ${(+sw.value).toFixed(2)}`; tw0.textContent = `resonator tuned to ω₀ = ${(+sw0.value).toFixed(2)}`;
    tk.textContent = `plant gain × ${(+sk.value).toFixed(2)}`; ta.textContent = `plant time constant × ${(+sa.value).toFixed(2)}`;
    lw.style.opacity = dsel.value === "sine" ? 1 : 0.35; lw0.style.opacity = cR.checked ? 1 : 0.35;
    const o = { dist: dsel.value, w: +sw.value, w0: +sw0.value, integ: cI.checked, dbl: cD.checked, res: cR.checked, k: +sk.value, a: +sa.value }, ys = simulate(o);
    const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth || 640, 720), H = 230;
    cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d;
    const ctx = cv.getContext("2d"), X = (t) => 34 * d + (cv.width - 42 * d) * t / 60, Y = (v) => 10 * d + (cv.height - 36 * d) * (1 - (v + 1.2) / 2);
    ctx.font = `${9 * d}px sans-serif`; ctx.fillStyle = "#888"; ctx.strokeStyle = "#eee";
    [-1, -0.5, 0, 0.5].forEach(v => { ctx.beginPath(); ctx.moveTo(34 * d, Y(v)); ctx.lineTo(cv.width, Y(v)); ctx.stroke(); ctx.fillText(v.toFixed(1), 4 * d, Y(v) + 3 * d); });
    [0, 20, 40, 60].forEach(t => ctx.fillText(String(t), X(t) - 4 * d, cv.height - 12 * d)); ctx.fillText("time", cv.width / 2, cv.height - 2 * d);
    ctx.strokeStyle = "#222"; ctx.beginPath(); ctx.moveTo(34 * d, Y(0)); ctx.lineTo(cv.width, Y(0)); ctx.stroke();
    ctx.save(); ctx.beginPath(); ctx.rect(34 * d, 0, cv.width, cv.height - 26 * d); ctx.clip();
    ctx.strokeStyle = "#1f5fa8"; ctx.lineWidth = 2 * d; ctx.beginPath(); ys.forEach(([t, e], i) => i ? ctx.lineTo(X(t), Y(e)) : ctx.moveTo(X(t), Y(e))); ctx.stroke(); ctx.restore();
    const n = ys.length, unstable = n < 590 || Math.abs(ys[n - 1][1]) > 50, tail = ys.slice(-150), rms = Math.sqrt(tail.reduce((s, v) => s + v[1] * v[1], 0) / tail.length);
    const need = o.dist === "step" ? "an integrator" : o.dist === "ramp" ? "a double integrator" : `a resonator tuned to ω = ${o.w.toFixed(2)}`;
    out.innerHTML = unstable ? `<b style="color:#d9622b">The loop is unstable with these settings.</b>` :
      `<span>Steady-state error (rms over the last 15 time units): <b>${rms < 1e-3 ? "0" : rms.toFixed(3)}</b></span>
       <span class="im-dim">${rms < 1e-3 ? "The controller contains a model of this disturbance: the error goes to zero, whatever the plant gain and time constant." : `To remove this disturbance the controller needs ${need}.`}</span>`;
  }
  [dsel, sw, cI, cD, cR, sw0, sk, sa].forEach(e => e.oninput = draw); [dsel, cI, cD, cR].forEach(e => e.onchange = draw);
  draw(); window.addEventListener("resize", draw);
}
