// Two-box ocean for "Modelling the Earth, Part 8". Built by src/earth/part8.py, which inserts DATA
// (IGCC 2024 forcing, NOAA temperatures and the two calibrations). Hand-written; no dependencies.
// Interaction: draw the future forcing with the pointer, or pick a preset; switch calibration; switch the deep ocean off.
const DATA = {"years":[1850,1851,1852,1853,1854,1855,1856,1857,1858,1859,1860,1861,1862,1863,1864,1865,1866,1867,1868,1869,1870,1871,1872,1873,1874,1875,1876,1877,1878,1879,1880,1881,1882,1883,1884,1885,1886,1887,1888,1889,1890,1891,1892,1893,1894,1895,1896,1897,1898,1899,1900,1901,1902,1903,1904,1905,1906,1907,1908,1909,1910,1911,1912,1913,1914,1915,1916,1917,1918,1919,1920,1921,1922,1923,1924,1925,1926,1927,1928,1929,1930,1931,1932,1933,1934,1935,1936,1937,1938,1939,1940,1941,1942,1943,1944,1945,1946,1947,1948,1949,1950,1951,1952,1953,1954,1955,1956,1957,1958,1959,1960,1961,1962,1963,1964,1965,1966,1967,1968,1969,1970,1971,1972,1973,1974,1975,1976,1977,1978,1979,1980,1981,1982,1983,1984,1985,1986,1987,1988,1989,1990,1991,1992,1993,1994,1995,1996,1997,1998,1999,2000,2001,2002,2003,2004,2005,2006,2007,2008,2009,2010,2011,2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024],"F":[0.365,0.369,0.372,0.115,-0.191,0.163,0.242,-0.69,-0.286,0.201,0.313,0.36,-0.874,-1.147,-0.103,0.264,0.346,0.352,0.355,0.142,0.301,0.381,0.331,-0.967,-0.409,0.014,0.204,0.216,0.303,0.324,0.221,0.118,0.283,0.009,-2.07,-1.295,-0.762,-0.669,-0.072,0.208,0.106,0.277,0.374,0.239,0.349,0.084,0.241,0.304,0.315,0.317,0.265,0.296,0.217,-0.102,0.146,0.254,0.304,-0.087,0.015,0.257,0.295,0.255,-0.376,-0.578,0.134,0.377,0.429,0.411,0.344,0.188,0.334,0.486,0.49,0.455,0.083,0.241,-0.072,0.209,0.469,0.453,0.495,0.489,0.128,-0.156,0.283,0.514,0.594,0.56,0.607,0.607,0.571,0.554,0.528,-0.09,0.028,0.506,0.652,0.467,0.531,0.659,0.618,0.466,0.453,0.496,0.536,0.542,0.321,0.341,0.591,0.624,0.609,0.554,0.54,-0.678,-0.778,0.161,0.408,0.529,0.516,0.466,0.611,0.662,0.676,0.681,0.704,0.7,0.679,0.822,0.922,0.995,0.979,1.007,0.632,0.248,0.673,0.989,1.043,1.151,1.317,1.486,1.499,0.697,-0.442,0.592,1.304,1.59,1.717,1.69,1.804,1.998,2.088,2.104,2.086,2.018,2.046,1.992,1.987,2.034,2.136,2.201,2.301,2.342,2.418,2.565,2.596,2.603,2.721,2.803,2.841,2.773,2.889,2.968,3.201,3.198,3.303],"obsYears":[1850,1851,1852,1853,1854,1855,1856,1857,1858,1859,1860,1861,1862,1863,1864,1865,1866,1867,1868,1869,1870,1871,1872,1873,1874,1875,1876,1877,1878,1879,1880,1881,1882,1883,1884,1885,1886,1887,1888,1889,1890,1891,1892,1893,1894,1895,1896,1897,1898,1899,1900,1901,1902,1903,1904,1905,1906,1907,1908,1909,1910,1911,1912,1913,1914,1915,1916,1917,1918,1919,1920,1921,1922,1923,1924,1925,1926,1927,1928,1929,1930,1931,1932,1933,1934,1935,1936,1937,1938,1939,1940,1941,1942,1943,1944,1945,1946,1947,1948,1949,1950,1951,1952,1953,1954,1955,1956,1957,1958,1959,1960,1961,1962,1963,1964,1965,1966,1967,1968,1969,1970,1971,1972,1973,1974,1975,1976,1977,1978,1979,1980,1981,1982,1983,1984,1985,1986,1987,1988,1989,1990,1991,1992,1993,1994,1995,1996,1997,1998,1999,2000,2001,2002,2003,2004,2005,2006,2007,2008,2009,2010,2011,2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"obs":[-0.069,0.094,0.133,0.095,0.064,0.066,0.029,-0.109,-0.039,0.065,-0.05,-0.106,-0.197,-0.025,-0.137,-0.035,-0.043,-0.042,-0.006,0.039,0.03,-0.016,0.048,0.036,-0.008,-0.009,-0.053,0.275,0.368,0.069,0.054,0.144,0.085,0.03,-0.117,-0.101,-0.051,-0.131,-0.015,0.107,-0.143,-0.04,-0.149,-0.138,-0.121,-0.084,0.079,0.103,-0.117,0.013,0.127,0.07,-0.08,-0.178,-0.24,-0.049,0.042,-0.142,-0.149,-0.176,-0.165,-0.182,-0.119,-0.106,0.098,0.167,-0.063,-0.187,-0.069,0.025,0.053,0.116,0.019,0.043,0.049,0.078,0.235,0.132,0.149,-0.033,0.187,0.252,0.207,0.029,0.18,0.144,0.186,0.341,0.344,0.316,0.431,0.392,0.357,0.364,0.502,0.4,0.235,0.261,0.228,0.203,0.118,0.285,0.368,0.434,0.24,0.159,0.092,0.322,0.341,0.311,0.244,0.343,0.299,0.326,0.055,0.155,0.212,0.242,0.193,0.33,0.273,0.153,0.267,0.41,0.189,0.251,0.147,0.462,0.363,0.445,0.549,0.604,0.388,0.578,0.403,0.403,0.45,0.596,0.635,0.532,0.712,0.691,0.477,0.518,0.585,0.728,0.628,0.772,0.929,0.675,0.683,0.841,0.895,0.896,0.82,0.96,0.924,0.943,0.817,0.947,1.031,0.89,0.929,0.976,1.025,1.175,1.282,1.194,1.111,1.245,1.274,1.125,1.159,1.467,1.526,1.405],"ar6":{"lam":1.31,"C":7.7,"CD":106.0,"gam":1.0448},"low":{"lam":1.965,"C":7.7,"CD":106.0,"gam":0.1515},"high":{"lam":0.8733,"C":7.7,"CD":106.0,"gam":2.4862},"F2x":3.93,"T1850":{"ar6":[0.0164,-0.0991],"low":[0.0587,-0.0179],"high":[-0.0629,-0.1582]}};
const Y0 = 1850, Y1 = 2300, YH = DATA.years[DATA.years.length - 1];          // history ends at YH
const NS = "http://www.w3.org/2000/svg";
const el = (tag, attrs = {}, parent) => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); if (parent) parent.append(e); return e; };
const fmt = (x, d = 1) => (+x).toLocaleString("en-GB", { minimumFractionDigits: d, maximumFractionDigits: d });

function integrate(F, p, deep, T0, TD0) {   // one value of forcing per year; RK2 with monthly sub-steps
  let T = T0, TD = TD0; const out = [], gam = deep ? p.gam : 0, h = 1 / 12;
  for (const f of F) {
    for (let s = 0; s < 12; s++) {
      const a1 = (f - p.lam * T - gam * (T - TD)) / p.C, b1 = gam * (T - TD) / p.CD;
      const T2 = T + h * a1, TD2 = TD + h * b1;
      const a2 = (f - p.lam * T2 - gam * (T2 - TD2)) / p.C, b2 = gam * (T2 - TD2) / p.CD;
      T += h * (a1 + a2) / 2; TD += h * (b1 + b2) / 2;
    }
    out.push([T, TD]);
  }
  return out;
}
const F24 = DATA.F[DATA.F.length - 1];
const PRESETS = {
  hold: { label: "Hold at the 2024 level", f: y => F24 },
  zero: { label: "Return to zero in 2025", f: y => 0 },
  rise: { label: "Keep rising as since 1975", f: y => F24 + 0.045 * (y - YH) },
  peak: { label: "Peak in 2050, then fall", f: y => y <= 2050 ? F24 + 0.03 * (y - YH) : Math.max(1.0, F24 + 0.03 * (2050 - YH) - 0.025 * (y - 2050)) },
};

export function mount(host) {
  const nFut = Y1 - YH;
  let fut = Array.from({ length: nFut }, (_, i) => PRESETS.hold.f(YH + 1 + i)), cal = "ar6", deep = true, preset = "hold";
  host.innerHTML = "";
  const wrap = document.createElement("div");
  wrap.style.cssText = "user-select:none;-webkit-user-select:none;font-family:system-ui,sans-serif;font-size:14px;border:1px solid #ddd;border-radius:8px;padding:12px;max-width:820px;";
  const css = document.createElement("style");
  css.textContent = ".oc-b button{margin:0 6px 6px 0;padding:4px 9px;border:1px solid #bbb;border-radius:6px;background:#f6f6f6;cursor:pointer;font-size:13px}.oc-b button.on{background:#1f5fa8;color:#fff;border-color:#1f5fa8}.oc-b span{font-size:12px;color:#555;margin-right:6px}.oc-r{font-size:13px;line-height:1.5;margin-top:8px;padding:8px;background:#f8f8f8;border-radius:6px}";
  wrap.append(css);
  const row = (label) => { const d = document.createElement("div"); d.className = "oc-b"; const s = document.createElement("span"); s.textContent = label; d.append(s); wrap.append(d); return d; };
  const r1 = row("Future forcing:"), r2 = row("Model:"), btn = {};
  for (const [k, p] of Object.entries(PRESETS)) { const b = document.createElement("button"); b.textContent = p.label; btn[k] = b; b.onclick = () => { preset = k; fut = fut.map((_, i) => p.f(YH + 1 + i)); draw(); }; r1.append(b); }
  const calBtn = {};
  for (const [k, lab] of [["low", "ECS 2.0 K"], ["ar6", "ECS 3.0 K (AR6)"], ["high", "ECS 4.5 K"]]) { const b = document.createElement("button"); b.textContent = lab; calBtn[k] = b; b.onclick = () => { cal = k; draw(); }; r2.append(b); }
  const deepBtn = document.createElement("button"); deepBtn.onclick = () => { deep = !deep; draw(); }; r2.append(deepBtn);
  // ---- chart geometry: forcing on top, temperature below, shared time axis
  const W = 780, H = 470, M = { l: 50, r: 14, t: 12, b: 34 }, gap = 34, hF = 150, hT = H - M.t - M.b - gap - hF, pw = W - M.l - M.r;
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, style: "width:100%;touch-action:none" }); wrap.append(svg);
  const x = y => M.l + (y - Y0) / (Y1 - Y0) * pw;
  const FMIN = -2, FMAX = 9, yF = f => M.t + (1 - (f - FMIN) / (FMAX - FMIN)) * hF;
  const TMIN = -0.6, TMAX = 8, top2 = M.t + hF + gap, yT = t => top2 + (1 - (t - TMIN) / (TMAX - TMIN)) * hT;
  const ax = el("g", {}, svg);
  for (let y = 1850; y <= 2300; y += 50) { el("line", { x1: x(y), x2: x(y), y1: M.t, y2: top2 + hT, stroke: "#eee" }, ax); el("text", { x: x(y), y: H - 14, "text-anchor": "middle", "font-size": 11 }, ax).textContent = y; }
  for (let f = -2; f <= 8; f += 2) { el("line", { x1: M.l, x2: M.l + pw, y1: yF(f), y2: yF(f), stroke: f === 0 ? "#999" : "#eee" }, ax); el("text", { x: M.l - 6, y: yF(f) + 4, "text-anchor": "end", "font-size": 11 }, ax).textContent = f; }
  for (let t = 0; t <= 8; t += 1) { el("line", { x1: M.l, x2: M.l + pw, y1: yT(t), y2: yT(t), stroke: t === 0 ? "#999" : "#eee" }, ax); el("text", { x: M.l - 6, y: yT(t) + 4, "text-anchor": "end", "font-size": 11 }, ax).textContent = t; }
  el("text", { x: 12, y: M.t + hF / 2, "text-anchor": "middle", "font-size": 11, transform: `rotate(-90 12 ${M.t + hF / 2})` }, ax).textContent = "Forcing (W m⁻²)";
  el("text", { x: 12, y: top2 + hT / 2, "text-anchor": "middle", "font-size": 11, transform: `rotate(-90 12 ${top2 + hT / 2})` }, ax).textContent = "Warming since 1850–1900 (K)";
  el("rect", { x: x(YH), y: M.t, width: x(Y1) - x(YH), height: hF, fill: "rgba(31,95,168,0.05)", stroke: "#c8d6ea" }, ax);
  el("text", { x: x(YH) + 6, y: M.t + 14, "font-size": 11, fill: "#1f5fa8" }, ax).textContent = "draw here: press and drag to set the future forcing";
  const pFhist = el("path", { fill: "none", stroke: "#333", "stroke-width": 1.3 }, svg), pFfut = el("path", { fill: "none", stroke: "#1f5fa8", "stroke-width": 2.2 }, svg);
  const obsG = el("g", {}, svg), pT = el("path", { fill: "none", stroke: "#d9622b", "stroke-width": 2.2 }, svg), pTD = el("path", { fill: "none", stroke: "#1f5fa8", "stroke-width": 1.6, "stroke-dasharray": "5 3" }, svg);
  const pEq = el("path", { fill: "none", stroke: "#999", "stroke-width": 0.9, "stroke-dasharray": "2 3", opacity: 0.8 }, svg);
  DATA.obsYears.forEach((yy, i) => el("circle", { cx: x(yy), cy: yT(DATA.obs[i]), r: 1.6, fill: "#111" }, obsG));
  const leg = el("g", { "font-size": 11 }, svg);
  [["#111", "observed (NOAA)", 0], ["#d9622b", "surface layer", 1], ["#1f5fa8", "deep ocean", 2], ["#888", "equilibrium for the forcing", 3]].forEach(([c, t, i]) => {
    el("line", { x1: M.l + 10, x2: M.l + 30, y1: top2 + 12 + 15 * i, y2: top2 + 12 + 15 * i, stroke: c, "stroke-width": 2, "stroke-dasharray": i === 2 ? "5 3" : i === 3 ? "2 3" : "" }, leg);
    el("text", { x: M.l + 36, y: top2 + 16 + 15 * i }, leg).textContent = t; });
  const readout = document.createElement("div"); readout.className = "oc-r"; wrap.append(readout);
  pFhist.setAttribute("d", DATA.years.map((yy, i) => (i ? "L" : "M") + x(yy).toFixed(1) + "," + yF(DATA.F[i]).toFixed(1)).join(""));
  // ---- drawing the future forcing
  let drawing = false, last = null;
  const toData = ev => { const r = svg.getBoundingClientRect(); const px = (ev.clientX - r.left) / r.width * W, py = (ev.clientY - r.top) / r.height * H;
    return [Y0 + (px - M.l) / pw * (Y1 - Y0), FMIN + (1 - (py - M.t) / hF) * (FMAX - FMIN)]; };
  const paint = ev => { let [yy, f] = toData(ev); f = Math.max(FMIN, Math.min(FMAX, f)); yy = Math.max(YH + 1, Math.min(Y1, Math.round(yy)));
    const from = last ? last[0] : yy, fFrom = last ? last[1] : f, n = Math.abs(yy - from);
    for (let k = 0; k <= n; k++) { const yk = from + Math.sign(yy - from) * k, fk = n ? fFrom + (f - fFrom) * k / n : f; if (yk > YH && yk <= Y1) fut[yk - YH - 1] = fk; }
    last = [yy, f]; preset = null; draw(); };
  svg.addEventListener("pointerdown", ev => { const [yy, f] = toData(ev); if (yy < YH || f > FMAX + 0.5 || f < FMIN - 0.5) return; drawing = true; last = null; svg.setPointerCapture(ev.pointerId); paint(ev); });
  svg.addEventListener("pointermove", ev => { if (drawing) paint(ev); });
  svg.addEventListener("pointerup", () => { drawing = false; last = null; });
  function draw() {
    const p = DATA[cal], F = [...DATA.F, ...fut], years = [...DATA.years, ...fut.map((_, i) => YH + 1 + i)];
    const out = integrate(F, p, deep, DATA.T1850[cal][0], deep ? DATA.T1850[cal][1] : 0);
    const i0 = years.indexOf(1850), i1 = years.indexOf(1900); let base = 0; for (let i = i0; i <= i1; i++) base += out[i][0]; base /= (i1 - i0 + 1);
    const path = (arr, fy) => arr.map((v, i) => (i ? "L" : "M") + x(years[i]).toFixed(1) + "," + fy(v).toFixed(1)).join("");
    { let d = "M" + x(YH) + "," + yF(F24); fut.forEach((f, i) => d += "L" + x(YH + 1 + i).toFixed(1) + "," + yF(f).toFixed(1)); pFfut.setAttribute("d", d); }
    pT.setAttribute("d", path(out.map(o => Math.min(TMAX, Math.max(TMIN, o[0] - base))), yT));
    pTD.setAttribute("d", path(out.map(o => Math.min(TMAX, Math.max(TMIN, o[1] - base))), yT)); pTD.style.display = deep ? "" : "none";
    pEq.setAttribute("d", path(F.map(f => Math.min(TMAX, Math.max(TMIN, f / p.lam - base))), yT));
    Object.entries(btn).forEach(([k, b]) => b.classList.toggle("on", k === preset));
    Object.entries(calBtn).forEach(([k, b]) => b.classList.toggle("on", k === cal));
    deepBtn.textContent = deep ? "Deep ocean: on" : "Deep ocean: off (one box)"; deepBtn.classList.toggle("on", !deep);
    const at = yy => out[years.indexOf(yy)][0] - base, ecs = DATA.F2x / p.lam;
    const fEnd = fut[fut.length - 1];
    readout.innerHTML = `Equilibrium sensitivity <b>${fmt(ecs)} K</b>${deep ? "" : ", with no deep ocean"} · heat exchange with the deep ocean γ = ${fmt(deep ? p.gam : 0, 2)} W m⁻² K⁻¹<br>` +
      `Warming in 2024 <b>${fmt(at(2024), 2)} K</b> · 2050 <b>${fmt(at(2050), 2)} K</b> · 2100 <b>${fmt(at(2100), 2)} K</b> · 2300 <b>${fmt(at(2300), 2)} K</b><br>` +
      `If forcing stayed at its 2300 value (${fmt(fEnd, 2)} W m⁻²), the surface would settle at <b>${fmt(fEnd / p.lam - base, 2)} K</b>`;
  }
  draw();
  host.append(wrap);
  return host;
}
