// Dyson swarm designer. A star of luminosity L; collectors at radius R intercept a fraction f of its light, use a
// fraction eta of that as work, and radiate the rest as heat from their outer faces. Outputs: collector temperature,
// peak wavelength, mass at a given areal density, the civilisation's Kardashev number, and the system's spectrum as a
// distant astronomer would see it, with the WISE infrared bands.
const SIG = 5.670374e-8, AU = 1.496e11, H = 6.626e-34, C = 2.998e8, KB = 1.381e-23, LSUN = 3.828e26, RSUN = 6.957e8, MMERC = 3.30e23, GM = 1.32712440018e20;
export const STARS = { "Sun-like (G2, 5,772 K)": { T: 5772, R: 1.0, M: 1.0 }, "M dwarf (3,200 K)": { T: 3200, R: 0.35, M: 0.35 }, "A star (8,500 K)": { T: 8500, R: 1.8, M: 2.0 } };
export function design(starKey, Rau, f, sigma, eta) {
  const s = STARS[starKey], Rs = s.R * RSUN, L = 4 * Math.PI * Rs ** 2 * SIG * s.T ** 4, R = Rau * AU;
  const T = Math.pow((1 - eta) * L / (4 * Math.PI * R * R * SIG), 0.25);   // waste heat radiated outward from the full sphere area
  const mass = f * 4 * Math.PI * R * R * sigma, Pw = eta * f * L, carnot = 1 - T / s.T, statite = L / (4 * Math.PI * C * GM * s.M);
  return { L, T, peak: 2898 / T, mass, Pw, K: (Math.log10(Pw) - 6) / 10, carnot, statite, Rs, Ts: s.T };
}
const B = (l, T) => 2 * H * C * C / l ** 5 / Math.expm1(H * C / (l * KB * T));
export function mountDyson(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "dy-wrap"), ctl = el("div", "dy-ctl"), out = el("div", "dy-out"), cv = el("canvas", "dy-canvas"); wrap.append(ctl, out, cv); host.append(wrap);
  const sel = el("select", "dy-sel"); Object.keys(STARS).forEach(k => { const o = el("option", null, k); o.value = k; sel.append(o); }); ctl.append(sel);
  const mk = (min, max, step, val) => { const l = el("label", "dy-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); l.append(s, i); ctl.append(l); return [i, s]; };
  const [sr, lr] = mk(-1, 1.5, 0.01, 0), [sf, lf] = mk(0, 0.99, 0.01, 0.5), [ss, ls] = mk(-3.5, 1.5, 0.05, 0), [se, le] = mk(0, 0.8, 0.01, 0.2);
  function draw() {
    const Rau = 10 ** +sr.value, f = +sf.value, sigma = 10 ** +ss.value, eta = +se.value, D = design(sel.value, Rau, f, sigma, eta);
    lr.textContent = `Orbital radius: ${Rau.toFixed(Rau < 1 ? 2 : 1)} AU`; lf.textContent = `Starlight captured: ${(f * 100).toFixed(0)}%`;
    ls.textContent = `Areal density: ${sigma >= 1 ? sigma.toFixed(1) + " kg/m²" : (sigma * 1000).toFixed(sigma < 0.01 ? 2 : 0) + " g/m²"}`; le.textContent = `Fraction turned into work: ${(eta * 100).toFixed(0)}%`;
    const fmtM = (m) => m / MMERC >= 0.01 ? `${(m / MMERC).toFixed(m / MMERC < 1 ? 2 : 1)} Mercury masses` : `${(m / 1e18).toExponential(1)} × 10¹⁸ kg`;
    out.innerHTML = `Collector temperature <b>${D.T.toFixed(0)} K</b> (glow peaks at <b>${D.peak.toFixed(1)} μm</b>, mid-infrared). Mass needed: <b>${fmtM(D.mass)}</b>. ` +
      `Useful power ${D.Pw.toExponential(2)} W, so <b>K = ${D.K.toFixed(2)}</b>. Carnot limit for heat from the star rejected at this temperature: ${(D.carnot * 100).toFixed(0)}%. ` +
      `${sigma < D.statite ? `At ${(sigma * 1000).toFixed(2)} g/m², below the ${(D.statite * 1000).toFixed(2)} g/m² statite limit, the collectors could hover on light pressure alone.` : `Statites (hovering on light pressure) would need less than ${(D.statite * 1000).toFixed(2)} g/m²; these must orbit.`}`;
    const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth || 700, 720), Hh = 260; cv.style.width = W + "px"; cv.style.height = Hh + "px"; cv.width = W * d; cv.height = Hh * d;
    const c = cv.getContext("2d"); c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, Hh);
    const L0 = 46, X = (lu) => L0 + (W - L0 - 10) * (Math.log10(lu) + 1) / 3.2, Y = (v) => 12 + (Hh - 44) * (1 - (Math.log10(v) + 4) / 4.3);
    const spec = (frac) => { const p = []; for (let i = 0; i <= 300; i++) { const lu = 10 ** (-1 + 3.2 * i / 300), l = lu * 1e-6; const star = (1 - frac) * B(l, D.Ts) * D.Rs ** 2;
      const Rds2 = frac > 0 ? frac * (1 - eta) * D.Rs ** 2 * D.Ts ** 4 / D.T ** 4 : 0; p.push([lu, l * (star + B(l, D.T) * Rds2)]); } return p; };
    const base = spec(0), mx = Math.max(...base.map(p => p[1])), now = spec(f);
    c.strokeStyle = "#eee"; c.fillStyle = "#888"; c.font = "10px sans-serif";
    [0.1, 1, 10, 100].forEach(lu => { c.beginPath(); c.moveTo(X(lu), 12); c.lineTo(X(lu), Hh - 32); c.stroke(); c.fillText(`${lu} μm`, X(lu) - 12, Hh - 20); });
    [[3.4, "W1"], [4.6, "W2"], [12, "W3"], [22, "W4"]].forEach(([w, n]) => { c.strokeStyle = "#bbb"; c.setLineDash([3, 3]); c.beginPath(); c.moveTo(X(w), 12); c.lineTo(X(w), Hh - 32); c.stroke(); c.setLineDash([]); c.fillStyle = "#777"; c.fillText(n, X(w) + 2, 22); });
    const line = (p, col, w) => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); let first = true; p.forEach(([lu, v]) => { const y = Y(Math.max(v / mx, 1e-4)); if (first) { c.moveTo(X(lu), y); first = false; } else c.lineTo(X(lu), y); }); c.stroke(); c.lineWidth = 1; };
    line(base, "#bbb", 1.5); line(now, "#d9622b", 2.2);
    c.fillStyle = "#555"; c.fillText("spectrum seen from afar (λF_λ, log scale): grey = the bare star, orange = with this swarm", L0, Hh - 4);
  }
  sel.onchange = draw; [sr, sf, ss, se].forEach(i => i.oninput = draw); draw();
}
