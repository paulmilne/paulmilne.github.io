// Kardashev calculator. Sagan's K = (log10 P − 6)/10. Choose today's power and a growth rate; see the years to each
// milestone, and the surface warming from waste heat if all that power were used on Earth.
const YEAR0 = 2025, PABS = 240 * 5.1e14, T0 = 288;
export const K = (P) => (Math.log10(P) - 6) / 10;
export const yearsTo = (P0, P, g) => Math.log(P / P0) / Math.log(1 + g);
export const warming = (P) => T0 * Math.pow(1 + P / PABS, 0.25) - T0;
const MILESTONES = [["Sagan Type I (10¹⁶ W)", 1e16], ["all sunlight reaching Earth (1.74 × 10¹⁷ W)", 1.74e17], ["oceans boil from waste heat (≈2.2 × 10¹⁷ W)", 2.2e17],
  ["Sagan Type II (10²⁶ W)", 1e26], ["the Sun's output (3.8 × 10²⁶ W)", 3.83e26], ["the Milky Way's output (≈4 × 10³⁷ W)", 4e37]];
export function mountKardashev(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "kd-wrap"), ctl = el("div", "kd-ctl"), out = el("div", "kd-out"), cv = el("canvas", "kd-canvas"); wrap.append(ctl, out, cv); host.append(wrap);
  const mk = (min, max, step, val) => { const l = el("label", "kd-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); l.append(s, i); ctl.append(l); return [i, s]; };
  const [sp, lp] = mk(11, 16, 0.01, Math.log10(1.908e13)), [sg, lg] = mk(0.1, 5, 0.1, 2.3);
  function draw() {
    const P0 = 10 ** +sp.value, g = +sg.value / 100; lp.textContent = `Power today: ${P0 >= 1e15 ? (P0 / 1e15).toFixed(2) + " PW" : (P0 / 1e12).toFixed(P0 < 1e13 ? 2 : 1) + " TW"} (K = ${K(P0).toFixed(3)})`;
    lg.textContent = `Growth: ${(+sg.value).toFixed(1)}% a year (doubling every ${(Math.log(2) / Math.log(1 + g)).toFixed(0)} years)`;
    const rows = MILESTONES.map(([n, P]) => { const y = yearsTo(P0, P, g); return `<tr><td>${n}</td><td>${y <= 0 ? "already" : "year " + Math.round(YEAR0 + y)}</td><td>${y > 0 ? Math.round(y).toLocaleString() + " years" : ""}</td></tr>`; }).join("");
    const yGal = yearsTo(P0, 4e37, g);
    out.innerHTML = `<table>${rows}</table><p>Waste heat today raises Earth's mean surface temperature by ${warming(P0).toFixed(3)} K; at Type I it would be ${warming(1e16).toFixed(1)} K, on top of any greenhouse warming. ` +
      `Reaching a galaxy's output in ${Math.round(yGal).toLocaleString()} years is impossible: light takes about 100,000 years to cross the Milky Way.</p>`;
    const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth || 700, 720), H = 210; cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d;
    const c = cv.getContext("2d"); c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H);
    const span = Math.max(500, Math.min(6000, yGal * 1.05)), L = 40, X = (y) => L + (W - L - 10) * y / span, Y = (k) => 10 + (H - 40) * (1 - (k - 0.5) / 3.3);
    c.strokeStyle = "#eee"; c.fillStyle = "#888"; c.font = "10px sans-serif";
    [1, 2, 3].forEach(k => { c.beginPath(); c.moveTo(L, Y(k)); c.lineTo(W - 10, Y(k)); c.stroke(); c.fillText(`K = ${k}`, 2, Y(k) + 3); });
    for (let y = 0; y <= span; y += span > 3000 ? 1000 : 500) { c.fillText(String(YEAR0 + y), X(y) - 12, H - 14); }
    c.strokeStyle = "#1f5fa8"; c.lineWidth = 2; c.beginPath(); for (let i = 0; i <= 200; i++) { const y = span * i / 200, k = K(P0) + y * Math.log10(1 + g) / 10; const yy = Y(Math.min(k, 3.8)); i ? c.lineTo(X(y), yy) : c.moveTo(X(y), yy); } c.stroke();
    c.fillStyle = "#555"; c.fillText("Kardashev number over time at this growth rate", L + 6, 18);
  }
  sp.oninput = draw; sg.oninput = draw; draw();
}
