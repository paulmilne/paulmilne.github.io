// A deep-space link budget calculator, set up for Voyager. Every term in decibels, then the data rate the link
// supports for the chosen coding, and a plot of rate against distance with Voyager's actual rates.
const C = 299792458, K = 1.380649e-23, AU = 1.495978707e11;
const BANDS = { S: 2.295e9, X: 8.4205e9, Ka: 32.0e9 };
const GROUND = { "34 m": { D: 34, eff: 0.62, T: 25 }, "64 m (1980s)": { D: 64, eff: 0.58, T: 25 }, "64 m + 34 m + Parkes (Uranus)": { D: 64, eff: 0.58, T: 25, extra: 3.0 }, "70 m": { D: 70, eff: 0.6, T: 22 }, "70 m + two 34 m + VLA": { D: 70, eff: 0.6, T: 22, extra: 5.6 } };
const CODES = { "uncoded (BER 10⁻⁶)": 10.5, "Golay + convolutional (Jupiter, Saturn)": 5.3, "Reed–Solomon + convolutional (Uranus on)": 2.6, "modern turbo / LDPC": 1.0, "Shannon limit (any code)": -1.59 };
const PRESETS = { "Jupiter 1979": [4.53, "64 m (1980s)", "Golay + convolutional (Jupiter, Saturn)"], "Saturn 1981": [10.39, "64 m (1980s)", "Golay + convolutional (Jupiter, Saturn)"],
  "Uranus 1986": [19.82, "64 m + 34 m + Parkes (Uranus)", "Reed–Solomon + convolutional (Uranus on)"], "Neptune 1989": [29.58, "70 m + two 34 m + VLA", "Reed–Solomon + convolutional (Uranus on)"], "One light-day 2026": [173.1, "70 m", "Reed–Solomon + convolutional (Uranus on)"] };
const ACTUAL = [[4.53, 115200], [10.39, 44800], [19.82, 29900], [29.58, 21600], [173.1, 160]];
const dB = (x) => 10 * Math.log10(x);
export function budget(p) {
  const f = BANDS[p.band], lam = C / f, Gt = p.effS * (Math.PI * p.Dsc / lam) ** 2, g = GROUND[p.ground], Gr = g.eff * (Math.PI * g.D / lam) ** 2 * 10 ** ((g.extra || 0) / 10);
  const d = p.au * AU, Ls = (lam / (4 * Math.PI * d)) ** 2, Pr = p.Pt * Gt * Gr * Ls * 10 ** (-p.loss / 10), N0 = K * p.T, prn0 = Pr / N0;
  const rate = prn0 / 10 ** ((CODES[p.code] + p.margin) / 10);
  return { lam, Gt: dB(Gt), Gr: dB(Gr), EIRP: dB(p.Pt * Gt), Ls: dB(Ls), Pr: dB(Pr), N0: dB(N0), prn0: dB(prn0), rate, owlt: d / C };
}
export function mountLink(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "lb-wrap"), pre = el("div", "lb-pre"), grid = el("div", "lb-grid"), ctl = el("div", "lb-ctl"), tbl = el("div", "lb-tbl"), cv = el("canvas", "lb-canvas");
  grid.append(ctl, tbl); wrap.append(pre, grid, cv); host.append(wrap);
  const slider = (label, min, max, step, val, fmt) => { const l = el("label", "lb-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); l.append(s, i); ctl.append(l); i.fmt = () => (s.textContent = `${label}: ${fmt(+i.value)}`); return i; };
  const select = (label, opts, val) => { const l = el("label", "lb-lab"), s = el("span", null, label), i = el("select", "lb-sel"); opts.forEach(o => { const op = el("option", null, o); op.value = o; i.append(op); }); i.value = val; l.append(s, i); ctl.append(l); return i; };
  const sD = slider("Distance", -1, 2.5, 0.001, Math.log10(173.1), v => { const au = 10 ** v; return `${au < 10 ? au.toFixed(2) : au.toFixed(1)} AU (${(au * AU / 1e9).toFixed(au < 10 ? 2 : 1)} billion km)`; });
  const sP = slider("Transmitter power", 1, 100, 0.5, 18, v => `${v.toFixed(1)} W`);
  const sA = slider("Spacecraft dish diameter", 0.3, 6, 0.01, 3.66, v => `${v.toFixed(2)} m`);
  const sT = slider("Ground system noise temperature", 10, 300, 1, 22, v => `${v.toFixed(0)} K`);
  const sL = slider("Other losses (pointing, polarisation, atmosphere)", 0, 10, 0.1, 3, v => `${v.toFixed(1)} dB`);
  const sM = slider("Safety margin", 0, 10, 0.1, 3, v => `${v.toFixed(1)} dB`);
  const iB = select("Frequency band", Object.keys(BANDS), "X"), iG = select("Ground antenna", Object.keys(GROUND), "70 m"), iC = select("Coding", Object.keys(CODES), "Reed–Solomon + convolutional (Uranus on)");
  Object.entries(PRESETS).forEach(([n, [au, g, c]]) => { const b = el("button", "lb-btn", n); b.onclick = () => { sD.value = Math.log10(au); iG.value = g; iC.value = c; sT.value = GROUND[g].T; draw(); }; pre.append(b); });
  const fmtRate = (r) => r >= 1e6 ? `${(r / 1e6).toFixed(2)} Mbit/s` : r >= 1e3 ? `${(r / 1e3).toFixed(1)} kbit/s` : `${r.toFixed(r < 10 ? 2 : 0)} bit/s`;
  function params(au) { return { au: au ?? 10 ** +sD.value, Pt: +sP.value, Dsc: +sA.value, effS: 0.63, band: iB.value, ground: iG.value, T: +sT.value, loss: +sL.value, margin: +sM.value, code: iC.value }; }
  function draw() {
    [sD, sP, sA, sT, sL, sM].forEach(i => i.fmt()); const p = params(), b = budget(p), h = b.owlt / 3600;
    const row = (k, v, cls = "") => `<tr class="${cls}"><td>${k}</td><td>${v}</td></tr>`;
    tbl.innerHTML = `<table>${row("Transmitter power", `${dB(p.Pt).toFixed(1)} dBW`)}${row("Spacecraft antenna gain", `${b.Gt.toFixed(1)} dBi`)}${row("EIRP", `${b.EIRP.toFixed(1)} dBW`)}` +
      `${row("Free-space loss", `${b.Ls.toFixed(1)} dB`)}${row("Ground antenna gain", `${b.Gr.toFixed(1)} dBi`)}${row("Other losses", `−${p.loss.toFixed(1)} dB`)}` +
      `${row("Received power", `${b.Pr.toFixed(1)} dBW = ${(10 ** (b.Pr / 10)).toExponential(1)} W`, "hi")}${row("Noise density kT", `${b.N0.toFixed(1)} dBW/Hz`)}${row("Received power ÷ noise density", `${b.prn0.toFixed(1)} dB·Hz`)}` +
      `${row("Required Eb/N0 + margin", `${(CODES[p.code] + p.margin).toFixed(1)} dB`)}${row("Data rate the link supports", fmtRate(b.rate), "hi")}${row("One-way light time", h >= 1 ? `${h.toFixed(2)} hours` : `${(h * 60).toFixed(1)} minutes`)}</table>`;
    const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth || 700, 740), H = 240; cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d;
    const ctx = cv.getContext("2d"); ctx.setTransform(d, 0, 0, d, 0, 0); ctx.clearRect(0, 0, W, H);
    const L = 54, R = 12, T = 12, Bt = 34, x0 = -1, x1 = 2.5, y0 = 0, y1 = 7, X = (v) => L + (W - L - R) * (v - x0) / (x1 - x0), Y = (v) => T + (H - T - Bt) * (1 - (v - y0) / (y1 - y0));
    ctx.font = "10px sans-serif"; ctx.strokeStyle = "#eee"; ctx.fillStyle = "#888";
    for (let e = y0; e <= y1; e++) { ctx.beginPath(); ctx.moveTo(L, Y(e)); ctx.lineTo(W - R, Y(e)); ctx.stroke(); ctx.fillText(e === 0 ? "1" : e < 3 ? String(10 ** e) : e < 6 ? `${10 ** (e - 3)}k` : `${10 ** (e - 6)}M`, 6, Y(e) + 3); }
    [0.1, 1, 10, 100].forEach(a => { const x = X(Math.log10(a)); ctx.beginPath(); ctx.moveTo(x, T); ctx.lineTo(x, H - Bt); ctx.stroke(); ctx.fillText(`${a} AU`, x - 10, H - Bt + 13); });
    ctx.fillText("bit/s", L + 4, T + 10); ctx.fillText("distance from Earth (log scale)", W / 2 - 70, H - 4);
    ctx.strokeStyle = "#1f5fa8"; ctx.lineWidth = 2; ctx.beginPath(); for (let i = 0; i <= 100; i++) { const v = x0 + (x1 - x0) * i / 100, r = budget(params(10 ** v)).rate, y = Math.log10(Math.max(r, 1e-3)); const yy = Y(Math.min(Math.max(y, y0 - 0.5), y1 + 0.5)); i ? ctx.lineTo(X(v), yy) : ctx.moveTo(X(v), yy); } ctx.stroke(); ctx.lineWidth = 1;
    ACTUAL.forEach(([au, r]) => { ctx.fillStyle = "#d9622b"; ctx.beginPath(); ctx.arc(X(Math.log10(au)), Y(Math.log10(r)), 4, 0, 2 * Math.PI); ctx.fill(); });
    ctx.fillStyle = "#111"; ctx.beginPath(); ctx.arc(X(+sD.value), Y(Math.log10(Math.max(b.rate, 1))), 5, 0, 2 * Math.PI); ctx.fill();
    ctx.fillStyle = "#d9622b"; ctx.fillText("● Voyager's actual rates", W - 150, T + 10); ctx.fillStyle = "#1f5fa8"; ctx.fillText("— this link", W - 150, T + 24);
  }
  [sD, sP, sA, sT, sL, sM].forEach(i => i.oninput = draw); [iB, iG, iC].forEach(i => i.onchange = () => { if (i === iG) sT.value = GROUND[iG.value].T; draw(); });
  draw();
}
