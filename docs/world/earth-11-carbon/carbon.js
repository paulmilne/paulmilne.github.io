// Modelling the Earth, Part 11: a four-box carbon cycle with a two-box climate.
// Choose a future for emissions, then click the emissions panel to add pulses (or removals) of carbon.
const DATA = {"A0":590.472,"U0":900.0,"D0":37000.0,"L0":2300.0,"NPP0":60.0,"XI":10.0,"ka":0.12,"kd":0.07515,"beta":0.15,"PPM":2.124,"C0":278.0,"F2X":3.93,"lam":1.31,"gam":1.045,"C":7.7,"CD":106.0,"y0":1850,"yE":2025,"efos":[0.054,0.054,0.057,0.059,0.07,0.071,0.076,0.077,0.078,0.083,0.091,0.095,0.097,0.104,0.112,0.119,0.123,0.131,0.135,0.143,0.146,0.156,0.172,0.183,0.172,0.186,0.189,0.192,0.194,0.207,0.234,0.242,0.256,0.272,0.276,0.278,0.282,0.296,0.328,0.328,0.357,0.374,0.377,0.372,0.386,0.409,0.423,0.443,0.467,0.51,0.537,0.554,0.568,0.619,0.626,0.667,0.697,0.794,0.763,0.795,0.834,0.847,0.89,0.964,0.874,0.86,0.929,0.971,0.958,0.831,0.969,0.852,0.893,1.014,1.018,1.025,1.008,1.101,1.092,1.172,1.082,0.967,0.872,0.919,0.999,1.048,1.15,1.229,1.157,1.224,1.337,1.366,1.361,1.386,1.411,1.172,1.261,1.413,1.491,1.423,1.617,1.741,1.763,1.812,1.849,2.028,2.16,2.23,2.294,2.414,2.561,2.572,2.664,2.815,2.97,3.101,3.253,3.356,3.542,3.779,4.01,4.171,4.364,4.601,4.576,4.565,4.835,4.97,5.153,5.286,5.248,5.112,5.072,5.127,5.284,5.472,5.553,5.758,5.985,6.069,6.217,6.342,6.154,6.217,6.281,6.43,6.625,6.668,6.644,6.783,6.962,7.009,7.165,7.544,7.808,8.088,8.344,8.602,8.747,8.599,9.095,9.419,9.532,9.625,9.695,9.685,9.686,9.846,10.061,10.115,9.578,10.068,10.227,10.409,10.548,10.643],"eluc":[0.707,0.747,0.742,0.786,0.787,0.779,0.78,0.794,0.806,0.84,0.76,0.719,0.707,0.707,0.685,0.683,0.668,0.663,0.664,0.675,0.765,0.793,0.833,0.827,0.864,0.874,0.891,0.923,0.919,0.953,0.956,0.932,0.958,0.97,0.991,0.97,0.999,1.005,1.002,1.005,1.067,1.096,1.112,1.121,1.125,1.141,1.126,1.132,1.163,1.178,1.173,1.186,1.213,1.214,1.263,1.26,1.251,1.288,1.295,1.296,1.265,1.233,1.241,1.237,1.223,1.191,1.192,1.202,1.187,1.184,1.274,1.317,1.336,1.35,1.363,1.381,1.394,1.393,1.412,1.399,1.424,1.435,1.441,1.427,1.462,1.466,1.461,1.481,1.472,1.457,1.535,1.595,1.629,1.639,1.632,1.62,1.647,1.629,1.614,1.636,1.885,2.033,2.038,2.062,2.179,2.218,2.251,2.303,2.284,2.389,2.071,2.024,1.953,1.889,1.84,1.736,1.625,1.718,1.746,1.892,1.773,1.674,1.795,1.737,1.69,1.695,1.643,1.687,1.593,1.566,1.554,1.57,1.486,1.569,1.716,1.723,1.802,1.724,1.669,1.611,1.649,1.716,1.689,1.592,1.797,1.708,1.828,2.231,1.948,1.837,1.719,1.534,1.565,1.961,1.746,1.588,1.693,1.512,1.605,1.694,1.705,1.741,1.744,1.621,1.728,1.772,1.484,1.418,1.66,1.507,1.234,1.278,1.182,1.206,1.169,1.188],"obs_y":[1959,1960,1961,1962,1963,1964,1965,1966,1967,1968,1969,1970,1971,1972,1973,1974,1975,1976,1977,1978,1979,1980,1981,1982,1983,1984,1985,1986,1987,1988,1989,1990,1991,1992,1993,1994,1995,1996,1997,1998,1999,2000,2001,2002,2003,2004,2005,2006,2007,2008,2009,2010,2011,2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],"obs_c":[315.98,316.91,317.64,318.45,318.99,319.62,320.04,321.37,322.18,323.05,324.62,325.68,326.32,327.46,329.68,330.19,331.13,332.03,333.84,335.42,336.83,338.76,340.12,341.48,343.15,344.87,346.35,347.61,349.31,351.69,353.2,354.45,355.7,356.55,357.21,358.96,360.97,362.74,363.88,366.84,368.54,369.71,371.32,373.45,375.98,377.7,379.98,382.09,384.03,385.83,387.64,390.1,391.85,394.06,396.74,398.81,401.01,404.41,406.76,408.71,411.65,414.21,416.41,418.53,421.08,424.6,427.35]};

export function mount(host) {
  const css = `
  .cc{font:14px/1.4 system-ui,sans-serif;max-width:760px;user-select:none;-webkit-user-select:none}
  .cc .bar{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
  .cc button{font:13px system-ui,sans-serif;padding:5px 10px;border:1px solid #bbb;border-radius:6px;background:#f7f7f7;cursor:pointer}
  .cc button.on{background:#1f5f8b;color:#fff;border-color:#1f5f8b}
  .cc .lab{align-self:center;color:#555;font-size:12px;margin-left:4px}
  .cc canvas{display:block;width:100%;border:1px solid #ddd;border-radius:6px;background:#fff;touch-action:manipulation}
  .cc .read{font-size:13px;margin:6px 0;color:#222;min-height:2.8em}
  .cc .read b{font-variant-numeric:tabular-nums}`;
  host.innerHTML = `<style>${css}</style><div class="cc">
   <div class="bar"><span class="lab">after ${DATA.yE}:</span>
    <button data-s="zero">stop now</button><button data-s="nz" class="on">to zero by 2070</button><button data-s="hold">hold at today</button><button data-s="grow">+1% a year to 2100</button></div>
   <div class="bar"><span class="lab">click the top panel to add:</span>
    <button data-p="100" class="on">+100 PgC</button><button data-p="1000">+1000 PgC</button><button data-p="-100">remove 100 PgC</button><button data-a="clear">Clear</button></div>
   <canvas class="tl" width="760" height="458"></canvas>
   <div class="read"></div>
  </div>`;
  const root = host.querySelector('.cc'), cv = root.querySelector('.tl'), rd = root.querySelector('.read'), g = cv.getContext('2d');
  const D = DATA, Y0 = D.y0, YE = D.yE, Y1 = 2300, N = Y1 - Y0 + 1;
  let scen = 'nz', psize = 100, pulses = [];

  function emissions() {
    const ef = new Float64Array(N), el = new Float64Array(N), e0 = D.efos[D.efos.length - 1], l0 = D.eluc[D.eluc.length - 1];
    for (let i = 0; i < N; i++) {
      const y = Y0 + i;
      if (y <= YE) { ef[i] = D.efos[i]; el[i] = D.eluc[i]; continue; }
      let f = 0;
      if (scen === 'hold') f = 1;
      if (scen === 'nz') f = Math.max(0, 1 - (y - YE) / (2070 - YE));
      if (scen === 'grow') f = y <= 2100 ? Math.pow(1.01, y - YE) : 0;
      ef[i] = e0 * f; el[i] = (scen === 'grow' ? (y <= 2100 ? 1 : 0) : f) * l0;
    }
    for (const [y, p] of pulses) ef[y - Y0] += p;
    return [ef, el];
  }
  function run() {
    const [ef, el] = emissions(), A0 = D.A0, U0 = D.U0, D0 = D.D0, L0 = D.L0;
    let A = A0, U = U0, Dp = D0, L = L0; const out = [];
    // spin-up years 1750-1849 are small; start in equilibrium at 1850 (as the figures do from 1750, the difference is under 1 ppm)
    for (let i = 0; i < N; i++) {
      for (let k = 0; k < 10; k++) {
        const dt = 0.1, Aeq = A0 * Math.pow(U / U0, D.XI), Fao = D.ka * (A - Aeq), Fud = D.kd * (U - U0 / D0 * Dp);
        const npp = D.NPP0 * (1 + D.beta * Math.log(A / A0)), Fl = npp - L * D.NPP0 / L0;
        A += dt * (ef[i] + el[i] - Fao - Fl); U += dt * (Fao - Fud); Dp += dt * Fud; L += dt * (Fl - el[i]);
      }
      out.push([A, U + Dp, L]);
    }
    // CO2-only warming, two-box climate (Part 8, AR6 calibration)
    let T = 0, TD = 0; const temp = [];
    for (const [a] of out) {
      const F = D.F2X / Math.LN2 * Math.log(a / D.PPM / D.C0);
      for (let k = 0; k < 12; k++) { const dT = (F - D.lam * T - D.gam * (T - TD)) / D.C, dD = D.gam * (T - TD) / D.CD; T += dT / 12; TD += dD / 12; }
      temp.push(T);
    }
    return { ef, el, out, temp };
  }

  const L = 56, R = 700, panels = [[16, 130], [156, 280], [306, 410]];
  const xs = y => L + (R - L) * (y - Y0) / (Y1 - Y0), ixs = x => Math.round(Y0 + (x - L) / (R - L) * (Y1 - Y0));
  function draw() {
    const { ef, el, out, temp } = run();
    g.clearRect(0, 0, cv.width, cv.height); g.font = '11px system-ui';
    // panel 1: emissions
    const [t1, b1] = panels[0], emax = Math.max(14, ...Array.from(ef, (v, i) => v + el[i]).map(v => Math.min(v, 40)));
    const ye = v => b1 - (b1 - t1) * Math.max(-10, Math.min(v, emax)) / emax;
    g.fillStyle = 'rgba(31,95,139,0.08)'; g.fillRect(xs(YE + 1), t1, R - xs(YE + 1), b1 - t1);
    for (let i = 0; i < N; i++) { const v = ef[i] + el[i]; g.fillStyle = v >= 0 ? (Y0 + i <= YE ? '#555' : '#1f5f8b') : '#2e8b57'; g.fillRect(xs(Y0 + i), Math.min(ye(v), ye(0)), Math.max(1, (R - L) / N), Math.abs(ye(v) - ye(0))); }
    g.fillStyle = '#666'; g.fillText('emissions, PgC per year (pulses are spread over one year); click the shaded future to add', L, 11);
    g.fillText(emax.toFixed(0), 26, t1 + 8); g.fillText('0', 40, ye(0) + 4);
    // panel 2: CO2
    const [t2, b2] = panels[1], cmax = Math.max(450, ...out.map(o => o[0] / D.PPM)) * 1.03, cy = c => b2 - (b2 - t2) * (c - 270) / (cmax - 270);
    g.strokeStyle = '#eee'; for (const c of [300, 400, 500, 600, 800, 1000]) if (c < cmax) { g.beginPath(); g.moveTo(L, cy(c)); g.lineTo(R, cy(c)); g.stroke(); g.fillStyle = '#666'; g.fillText(c, 24, cy(c) + 4); }
    g.strokeStyle = '#c0392b'; g.lineWidth = 2; g.beginPath(); out.forEach((o, i) => { const x = xs(Y0 + i), y = cy(o[0] / D.PPM); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.stroke(); g.lineWidth = 1;
    g.fillStyle = '#222'; D.obs_y.forEach((y, i) => { g.beginPath(); g.arc(xs(y), cy(D.obs_c[i]), 1.6, 0, 7); g.fill(); });
    g.fillStyle = '#666'; g.fillText('CO₂ (ppm): model (red), Mauna Loa (dots)', L, t2 - 4);
    // panel 3: warming
    const [t3, b3] = panels[2], tmax = Math.max(1.5, ...temp) * 1.1, ty = v => b3 - (b3 - t3) * v / tmax;
    g.strokeStyle = '#eee'; for (let v = 0.5; v < tmax; v += 0.5) { g.beginPath(); g.moveTo(L, ty(v)); g.lineTo(R, ty(v)); g.stroke(); g.fillStyle = '#666'; g.fillText(v.toFixed(1), 30, ty(v) + 4); }
    g.strokeStyle = '#d98c1f'; g.lineWidth = 2; g.beginPath(); temp.forEach((v, i) => { const x = xs(Y0 + i), y = ty(v); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.stroke(); g.lineWidth = 1;
    g.fillStyle = '#666'; g.fillText('warming from CO₂ alone (K)', L, t3 - 4);
    for (let y = 1850; y <= 2300; y += 50) g.fillText(y, xs(y) - 12, b3 + 16);
    g.strokeStyle = '#aaa'; g.setLineDash([3, 3]); g.beginPath(); g.moveTo(xs(YE), t1); g.lineTo(xs(YE), b3); g.stroke(); g.setLineDash([]);
    // partition bar at 2300 and today
    const part = i => { let cum = 0; for (let k = 0; k <= i; k++) cum += ef[k] + el[k]; const a = out[i][0] - D.A0, o = out[i][1] - D.U0 - D.D0; return [cum, a, o, cum - a - o]; };
    const bar = (i, x0) => {
      const [cum, a, o, l] = part(i), H = b3 - t1, h = v => H * v / Math.max(cum, 1);
      let y = b3; for (const [v, c] of [[a, '#c0392b'], [o, '#1f5f8b'], [l, '#5a9e4b']]) { g.fillStyle = c; g.fillRect(x0, y - h(Math.max(v, 0)), 22, h(Math.max(v, 0))); y -= h(Math.max(v, 0)); }
      g.fillStyle = '#666'; g.fillText(Y0 + i, x0 - 4, cv.height - 2);
      return [cum, a, o, l];
    };
    const now = bar(YE - Y0, R + 12), end = bar(N - 1, R + 36);
    g.fillStyle = '#666'; g.save(); g.translate(R + 8, t1 + 120); g.rotate(-Math.PI / 2); g.fillText('where the carbon is', 0, 0); g.restore();
    const i2100 = 2100 - Y0;
    rd.innerHTML = `CO₂ in 2100: <b>${(out[i2100][0] / D.PPM).toFixed(0)} ppm</b>, warming from CO₂ <b>${temp[i2100].toFixed(2)} K</b>; in 2300: ${(out[N - 1][0] / D.PPM).toFixed(0)} ppm, ${temp[N - 1].toFixed(2)} K. ` +
      `Of all carbon emitted by 2300 (${end[0].toFixed(0)} PgC), <b>${(100 * end[1] / end[0]).toFixed(0)}%</b> is still in the air, ${(100 * end[2] / end[0]).toFixed(0)}% in the ocean and ${(100 * end[3] / end[0]).toFixed(0)}% on land.`;
  }
  cv.addEventListener('pointerdown', e => {
    const r = cv.getBoundingClientRect(), x = (e.clientX - r.left) * cv.width / r.width, y = (e.clientY - r.top) * cv.height / r.height;
    if (y > panels[0][1] + 6) return; const yr = ixs(x); if (yr <= YE || yr > Y1) return;
    pulses.push([yr, psize]); draw();
  });
  root.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.s) scen = b.dataset.s; if (b.dataset.p) psize = +b.dataset.p; if (b.dataset.a === 'clear') pulses = [];
    root.querySelectorAll('[data-s]').forEach(x => x.classList.toggle('on', x.dataset.s === scen));
    root.querySelectorAll('[data-p]').forEach(x => x.classList.toggle('on', +x.dataset.p === psize));
    draw();
  });
  draw();
}
