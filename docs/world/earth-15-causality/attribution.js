// Modelling the Earth, Part 15: a fingerprint lab. Choose which forcings the two-box model may use, fit their sizes to the
// observed record (or take the model as it stands), and see how much warming each one explains and what is left over.
const DATA = {"years":[1850,1851,1852,1853,1854,1855,1856,1857,1858,1859,1860,1861,1862,1863,1864,1865,1866,1867,1868,1869,1870,1871,1872,1873,1874,1875,1876,1877,1878,1879,1880,1881,1882,1883,1884,1885,1886,1887,1888,1889,1890,1891,1892,1893,1894,1895,1896,1897,1898,1899,1900,1901,1902,1903,1904,1905,1906,1907,1908,1909,1910,1911,1912,1913,1914,1915,1916,1917,1918,1919,1920,1921,1922,1923,1924,1925,1926,1927,1928,1929,1930,1931,1932,1933,1934,1935,1936,1937,1938,1939,1940,1941,1942,1943,1944,1945,1946,1947,1948,1949,1950,1951,1952,1953,1954,1955,1956,1957,1958,1959,1960,1961,1962,1963,1964,1965,1966,1967,1968,1969,1970,1971,1972,1973,1974,1975,1976,1977,1978,1979,1980,1981,1982,1983,1984,1985,1986,1987,1988,1989,1990,1991,1992,1993,1994,1995,1996,1997,1998,1999,2000,2001,2002,2003,2004,2005,2006,2007,2008,2009,2010,2011,2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024],"obs":[-0.069,0.094,0.133,0.095,0.064,0.066,0.029,-0.109,-0.039,0.065,-0.05,-0.106,-0.197,-0.025,-0.137,-0.035,-0.043,-0.042,-0.006,0.039,0.03,-0.016,0.048,0.036,-0.008,-0.009,-0.053,0.275,0.368,0.069,0.054,0.144,0.085,0.03,-0.117,-0.101,-0.051,-0.131,-0.015,0.107,-0.143,-0.04,-0.149,-0.138,-0.121,-0.084,0.079,0.103,-0.117,0.013,0.127,0.07,-0.08,-0.178,-0.24,-0.049,0.042,-0.142,-0.149,-0.176,-0.165,-0.182,-0.119,-0.106,0.098,0.167,-0.063,-0.187,-0.069,0.025,0.053,0.116,0.019,0.043,0.049,0.078,0.235,0.132,0.149,-0.033,0.187,0.252,0.207,0.029,0.18,0.144,0.186,0.341,0.344,0.316,0.431,0.392,0.357,0.364,0.502,0.4,0.235,0.261,0.228,0.203,0.118,0.285,0.368,0.434,0.24,0.159,0.092,0.322,0.341,0.311,0.244,0.343,0.299,0.326,0.055,0.155,0.212,0.242,0.193,0.33,0.273,0.153,0.267,0.41,0.189,0.251,0.147,0.462,0.363,0.445,0.549,0.604,0.388,0.578,0.403,0.403,0.45,0.596,0.635,0.532,0.712,0.691,0.477,0.518,0.585,0.728,0.628,0.772,0.929,0.675,0.683,0.841,0.895,0.896,0.82,0.96,0.924,0.943,0.817,0.947,1.031,0.89,0.929,0.976,1.025,1.175,1.282,1.194,1.111,1.245,1.274,1.125,1.159,1.467,1.526],"x":{"GHG":[-0.0591,-0.0579,-0.0566,-0.0551,-0.0536,-0.0521,-0.0506,-0.0489,-0.0471,-0.0451,-0.0429,-0.0407,-0.0383,-0.0359,-0.0333,-0.0308,-0.0281,-0.0254,-0.0227,-0.0201,-0.0177,-0.0153,-0.0129,-0.0105,-0.0081,-0.0055,-0.0029,-0.0002,0.0025,0.0053,0.0082,0.0113,0.0144,0.0175,0.0206,0.0239,0.0273,0.0308,0.0344,0.0383,0.0422,0.0462,0.0503,0.0544,0.0585,0.0624,0.0663,0.07,0.0737,0.0776,0.0816,0.0858,0.09,0.0943,0.0987,0.1033,0.1081,0.1131,0.1184,0.1238,0.1293,0.1349,0.1408,0.1467,0.1526,0.1585,0.1648,0.1711,0.1773,0.1834,0.1894,0.1953,0.2011,0.2067,0.2121,0.2169,0.2211,0.2251,0.2289,0.2327,0.2364,0.2402,0.2441,0.2482,0.2526,0.2574,0.2632,0.2695,0.276,0.2826,0.289,0.2953,0.3014,0.3072,0.3121,0.3164,0.3203,0.3241,0.3278,0.3314,0.3351,0.339,0.3434,0.3484,0.354,0.36,0.3664,0.3732,0.3802,0.3875,0.3956,0.4039,0.4131,0.4229,0.4334,0.4438,0.4554,0.4669,0.4794,0.4926,0.508,0.5232,0.5407,0.5611,0.5805,0.5978,0.6149,0.634,0.6542,0.6752,0.6975,0.7192,0.7397,0.7605,0.7815,0.8025,0.8237,0.8453,0.869,0.8927,0.9151,0.9368,0.9562,0.9734,0.9904,1.0078,1.0254,1.0418,1.0604,1.0795,1.0972,1.1142,1.1316,1.1503,1.1684,1.1865,1.2049,1.2231,1.2419,1.2598,1.2784,1.297,1.3157,1.3357,1.3556,1.376,1.3983,1.4202,1.4421,1.464,1.486,1.5081,1.5304,1.5524,1.5757],"OTH":[0.0477,0.0473,0.047,0.0463,0.0442,0.043,0.0416,0.0401,0.0385,0.0368,0.0349,0.0334,0.0321,0.0313,0.0303,0.0284,0.0271,0.0251,0.0227,0.0209,0.0187,0.017,0.015,0.012,0.0092,0.007,0.0045,0.0021,-0.0002,-0.0034,-0.0071,-0.0104,-0.0136,-0.0163,-0.0191,-0.0218,-0.0238,-0.0264,-0.0307,-0.0338,-0.0379,-0.0412,-0.0437,-0.0459,-0.0494,-0.0528,-0.0559,-0.0599,-0.0642,-0.0704,-0.0763,-0.0815,-0.0861,-0.0915,-0.0972,-0.1035,-0.1101,-0.1194,-0.1252,-0.131,-0.1379,-0.1424,-0.1466,-0.152,-0.1535,-0.1537,-0.157,-0.1615,-0.1646,-0.1605,-0.1616,-0.1555,-0.152,-0.1546,-0.1558,-0.1571,-0.1593,-0.1636,-0.1672,-0.1734,-0.1757,-0.1707,-0.1633,-0.1598,-0.1621,-0.1667,-0.174,-0.1823,-0.1843,-0.19,-0.198,-0.2056,-0.2134,-0.2193,-0.2224,-0.2169,-0.2112,-0.2111,-0.2136,-0.2151,-0.2211,-0.2258,-0.2314,-0.2378,-0.2438,-0.2525,-0.2644,-0.2762,-0.2836,-0.2915,-0.301,-0.3114,-0.3198,-0.332,-0.3407,-0.3493,-0.357,-0.3646,-0.3723,-0.3797,-0.3913,-0.4001,-0.4123,-0.4221,-0.4287,-0.4319,-0.4403,-0.447,-0.4532,-0.46,-0.4649,-0.4651,-0.468,-0.4633,-0.4621,-0.4624,-0.4622,-0.4658,-0.4686,-0.4688,-0.4704,-0.4781,-0.4701,-0.4642,-0.4637,-0.4563,-0.4472,-0.4509,-0.4523,-0.4408,-0.4281,-0.4186,-0.4191,-0.4235,-0.4257,-0.4314,-0.4377,-0.4384,-0.4337,-0.423,-0.415,-0.4079,-0.4042,-0.3941,-0.3865,-0.3782,-0.3632,-0.3492,-0.3371,-0.3324,-0.3176,-0.3133,-0.2977,-0.3041,-0.301],"SOL":[0.0013,0.0028,0.0038,0.0033,0.0015,-0.0009,-0.0029,-0.0037,-0.0024,0.0001,0.0032,0.0051,0.0052,0.0045,0.0032,0.0015,0.0,-0.0016,-0.0017,0.0002,0.0017,0.0041,0.0052,0.0049,0.0038,0.0012,-0.0016,-0.0041,-0.0066,-0.0083,-0.008,-0.0057,-0.0044,-0.0038,-0.0008,-0.0002,-0.0016,-0.0038,-0.0059,-0.0076,-0.0084,-0.0063,-0.0023,0.0024,0.0081,0.0102,0.0089,0.0061,0.0032,0.0,-0.0029,-0.0061,-0.0082,-0.0078,-0.0037,-0.0024,0.0013,0.0025,0.0044,0.0038,0.002,-0.0013,-0.0045,-0.0068,-0.0069,-0.0025,0.0043,0.0116,0.0175,0.0181,0.0152,0.0109,0.0057,0.0015,-0.0007,-0.0,0.0037,0.009,0.0113,0.012,0.0126,0.0106,0.0072,0.004,0.0024,0.0043,0.0121,0.0182,0.0216,0.0238,0.0232,0.0211,0.0175,0.0127,0.0098,0.0116,0.0149,0.0224,0.0297,0.0334,0.0324,0.0267,0.0223,0.0176,0.0142,0.0148,0.0219,0.0335,0.0428,0.0462,0.0463,0.0411,0.0335,0.0266,0.021,0.0172,0.0173,0.0209,0.0255,0.0292,0.0321,0.0311,0.0302,0.0264,0.022,0.0188,0.0159,0.0171,0.0232,0.0321,0.0378,0.0423,0.0408,0.0395,0.0329,0.0261,0.0214,0.0191,0.0225,0.0319,0.0376,0.0416,0.0423,0.0373,0.0304,0.0247,0.0191,0.0169,0.0205,0.027,0.0346,0.0391,0.043,0.039,0.0331,0.0258,0.0198,0.0141,0.0096,0.0063,0.0063,0.0101,0.0146,0.0188,0.023,0.0227,0.0184,0.0142,0.0106,0.0079,0.0064,0.0094,0.0161,0.0235,0.03],"VOL":[0.0905,0.1073,0.1198,0.1016,0.0569,0.0639,0.0783,-0.0159,-0.0421,-0.0086,0.0275,0.0591,-0.0548,-0.1692,-0.1364,-0.0701,-0.0127,0.0311,0.063,0.0602,0.0762,0.0954,0.1048,-0.0312,-0.0681,-0.047,-0.0092,0.0204,0.0524,0.0791,0.0862,0.0777,0.0903,0.069,-0.1819,-0.2789,-0.29,-0.2868,-0.2161,-0.134,-0.0847,-0.033,0.0126,0.0286,0.0513,0.0406,0.0529,0.0718,0.0883,0.1038,0.1103,0.1194,0.1169,0.0782,0.0744,0.0862,0.0985,0.0682,0.0541,0.0727,0.0932,0.1038,0.0412,-0.0269,-0.003,0.0349,0.0664,0.0856,0.0902,0.0721,0.0813,0.0989,0.1142,0.1259,0.0902,0.0791,0.0334,0.0306,0.0589,0.0817,0.1,0.1079,0.0705,0.0128,0.0221,0.0535,0.081,0.098,0.1113,0.124,0.134,0.1415,0.1473,0.0836,0.0474,0.0621,0.0851,0.0797,0.0829,0.1003,0.1164,0.1156,0.1147,0.1208,0.1296,0.1362,0.1133,0.0936,0.1031,0.118,0.1308,0.1406,0.148,0.0215,-0.0855,-0.0603,-0.0195,0.0196,0.0431,0.0525,0.076,0.0988,0.1167,0.1273,0.1346,0.135,0.1355,0.1428,0.1497,0.1549,0.1513,0.1431,0.0987,0.0108,-0.0036,0.0188,0.0353,0.0564,0.0783,0.0988,0.1136,0.0366,-0.1618,-0.1894,-0.1269,-0.06,-0.003,0.0415,0.0745,0.0994,0.1179,0.131,0.1415,0.1475,0.1533,0.1547,0.1538,0.1519,0.1525,0.1497,0.1518,0.1488,0.1511,0.1555,0.1568,0.1545,0.155,0.1583,0.1589,0.1514,0.1421,0.1419,0.1463,0.16,0.1672]},"names":{"GHG":"greenhouse gases","OTH":"other human (mostly aerosols)","SOL":"solar","VOL":"volcanic"},"late":[2015,2024],"obs_late":1.26};

export function mount(host) {
  const KEYS = ['GHG', 'OTH', 'SOL', 'VOL'], COL = { GHG: '#b03a2e', OTH: '#1f5fa8', SOL: '#c9a227', VOL: '#7b4fa8' };
  const css = `
  .fl{font:14px/1.4 system-ui,sans-serif;max-width:760px;user-select:none;-webkit-user-select:none}
  .fl .bar{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0;align-items:center}
  .fl button{font:13px system-ui,sans-serif;padding:5px 10px;border:1px solid #bbb;border-radius:6px;background:#f7f7f7;cursor:pointer}
  .fl button.on{background:#1f5f8b;color:#fff;border-color:#1f5f8b}
  .fl button.chip.on{color:#fff}
  .fl .lab{color:#555;font-size:12px}
  .fl canvas{display:block;width:100%;border:1px solid #ddd;border-radius:6px;background:#fff;margin-top:4px}
  .fl table{border-collapse:collapse;font-size:13px;margin-top:6px}
  .fl td,.fl th{padding:2px 10px 2px 0;text-align:right;font-variant-numeric:tabular-nums}
  .fl td:first-child,.fl th:first-child{text-align:left}
  .fl .read{font-size:13px;margin-top:4px}`;
  host.innerHTML = `<style>${css}</style><div class="fl">
   <div class="bar"><span class="lab">forcings the model may use:</span>${KEYS.map(k => `<button class="chip on" data-k="${k}">${DATA.names[k]}</button>`).join('')}</div>
   <div class="bar"><span class="lab">sizes:</span><button data-m="fit" class="on">Fit to the observations</button><button data-m="raw">Take the model as it stands</button></div>
   <canvas class="main" width="760" height="300"></canvas>
   <canvas class="res" width="760" height="110"></canvas>
   <table></table><div class="read"></div></div>`;
  const root = host.querySelector('.fl'), cm = root.querySelector('.main'), cr = root.querySelector('.res'), tb = root.querySelector('table'), rd = root.querySelector('.read');
  const gm = cm.getContext('2d'), gr = cr.getContext('2d');
  const on = { GHG: true, OTH: true, SOL: true, VOL: true }; let mode = 'fit';
  const yrs = DATA.years, y = DATA.obs, n = yrs.length;
  const i0 = yrs.indexOf(DATA.late[0]), i1 = yrs.indexOf(DATA.late[1]);
  const mean = (a, s, e) => { let t = 0; for (let i = s; i <= e; i++) t += a[i]; return t / (e - s + 1); };

  function solve(M, b) {   // Gaussian elimination with partial pivoting; returns x, or null if singular
    const m = M.length, A = M.map((r, i) => [...r, b[i]]);
    for (let c = 0; c < m; c++) {
      let p = c; for (let r = c + 1; r < m; r++) if (Math.abs(A[r][c]) > Math.abs(A[p][c])) p = r;
      if (Math.abs(A[p][c]) < 1e-12) return null; [A[c], A[p]] = [A[p], A[c]];
      for (let r = 0; r < m; r++) if (r !== c) { const f = A[r][c] / A[c][c]; for (let k = c; k <= m; k++) A[r][k] -= f * A[c][k]; }
    }
    return A.map((r, i) => r[m] / r[i]);
  }
  function ls(cols, yy) {   // least squares of yy on the columns; returns coefficients and (X'X)^-1
    const p = cols.length, XtX = [], Xty = [];
    for (let a = 0; a < p; a++) { XtX.push([]); let s = 0; for (let i = 0; i < yy.length; i++) s += cols[a][i] * yy[i]; Xty.push(s);
      for (let b = 0; b < p; b++) { let t = 0; for (let i = 0; i < yy.length; i++) t += cols[a][i] * cols[b][i]; XtX[a].push(t); } }
    const beta = solve(XtX, Xty), inv = [];
    for (let a = 0; a < p; a++) { const e = Array(p).fill(0); e[a] = 1; inv.push(solve(XtX, e)); }
    return { beta, inv };
  }
  function fitGLS(keys) {   // least squares with AR(1) residuals (Prais-Winsten), as in part15.py
    const cols = keys.map(k => DATA.x[k]).concat([Array(n).fill(1)]);
    const resid = b => y.map((v, i) => v - cols.reduce((s, c, j) => s + b[j] * c[i], 0));
    const ac = e => { const m = e.reduce((s, v) => s + v, 0) / n; let a = 0, b = 0, c = 0; for (let i = 0; i < n - 1; i++) { a += (e[i] - m) * (e[i + 1] - m); b += (e[i] - m) ** 2; c += (e[i + 1] - m) ** 2; } return a / Math.sqrt(b * c); };
    let { beta } = ls(cols, y), e = resid(beta), phi = ac(e), out = null;
    for (let it = 0; it < 20; it++) {
      const s = Math.sqrt(1 - phi * phi), tc = cols.map(c => c.map((v, i) => i ? v - phi * c[i - 1] : s * v)), ty = y.map((v, i) => i ? v - phi * y[i - 1] : s * v);
      out = ls(tc, ty); beta = out.beta; e = resid(beta);
      const et = ty.map((v, i) => v - tc.reduce((t, c, j) => t + beta[j] * c[i], 0)); out.s2 = et.reduce((t, v) => t + v * v, 0) / (n - cols.length);
      const p2 = ac(e); if (Math.abs(p2 - phi) < 1e-6) break; phi = p2;
    }
    return { beta, hw: beta.map((_, j) => 1.645 * Math.sqrt(out.s2 * out.inv[j][j])), e, phi };
  }

  function compute() {
    const keys = KEYS.filter(k => on[k]); let beta, hw = null, c0;
    if (mode === 'fit') { const f = fitGLS(keys); beta = f.beta.slice(0, keys.length); hw = f.hw.slice(0, keys.length); c0 = f.beta[keys.length]; }
    else { beta = keys.map(() => 1); c0 = 0; }
    const contrib = {}; keys.forEach((k, j) => contrib[k] = DATA.x[k].map(v => beta[j] * v));
    const fit = yrs.map((_, i) => c0 + keys.reduce((s, k) => s + contrib[k][i], 0));
    const res = y.map((v, i) => v - fit[i]);
    const ym = y.reduce((s, v) => s + v, 0) / n, rm = res.reduce((s, v) => s + v, 0) / n;
    const r2 = 1 - res.reduce((s, v) => s + (v - rm) ** 2, 0) / y.reduce((s, v) => s + (v - ym) ** 2, 0);
    const k75 = yrs.indexOf(1975); let sx = 0, sy = 0, sxx = 0, sxy = 0, m = 0;
    for (let i = k75; i < n; i++) { sx += yrs[i]; sy += res[i]; sxx += yrs[i] ** 2; sxy += yrs[i] * res[i]; m++; }
    const slope = (m * sxy - sx * sy) / (m * sxx - sx * sx);
    return { keys, beta, hw, c0, contrib, fit, res, r2, slope, sd: Math.sqrt(res.reduce((s, v) => s + (v - rm) ** 2, 0) / n) };
  }

  function draw() {
    const S = compute(), W = cm.width, H = cm.height, L = 46, Rr = W - 12, T = 14, B = H - 26;
    const xs = yr => L + (Rr - L) * (yr - 1850) / (2024 - 1850), ys = v => B - (B - T) * (v + 0.6) / 2.4;
    gm.clearRect(0, 0, W, H); gm.font = '11px system-ui'; gm.fillStyle = '#666'; gm.strokeStyle = '#eee';
    for (let v = -0.5; v <= 1.75; v += 0.25) { gm.beginPath(); gm.moveTo(L, ys(v)); gm.lineTo(Rr, ys(v)); gm.stroke(); if (Math.abs(v * 2 - Math.round(v * 2)) < 1e-9) gm.fillText(v.toFixed(1), 8, ys(v) + 4); }
    for (let yr = 1860; yr <= 2020; yr += 20) gm.fillText(yr, xs(yr) - 12, H - 8);
    gm.fillText('K above 1850–1900', L + 4, T + 8);
    const line = (a, c, w, dash) => { gm.strokeStyle = c; gm.lineWidth = w; gm.setLineDash(dash || []); gm.beginPath(); a.forEach((v, i) => i ? gm.lineTo(xs(yrs[i]), ys(v)) : gm.moveTo(xs(yrs[i]), ys(v))); gm.stroke(); gm.setLineDash([]); gm.lineWidth = 1; };
    S.keys.forEach(k => line(S.contrib[k], COL[k], 1.2, [4, 3]));
    line(y, '#222', 1.2); line(S.fit, '#d9622b', 2.2);
    gm.fillStyle = '#222'; gm.fillText('observed', Rr - 140, T + 8); gm.fillStyle = '#d9622b'; gm.fillText('model', Rr - 80, T + 8);
    // residual panel
    const w2 = cr.width, h2 = cr.height, B2 = h2 - 18, T2 = 14, yr2 = v => B2 - (B2 - T2) * (v + 1.0) / 2.0;
    gr.clearRect(0, 0, w2, h2); gr.font = '11px system-ui'; gr.fillStyle = '#666';
    gr.fillText('left over: observed minus model', L + 4, 11);
    gr.strokeStyle = '#ccc'; gr.beginPath(); gr.moveTo(L, yr2(0)); gr.lineTo(Rr, yr2(0)); gr.stroke();
    gr.fillText('+0.5', 10, yr2(0.5) + 4); gr.fillText('−0.5', 10, yr2(-0.5) + 4); gr.fillText('0', 22, yr2(0) + 4);
    gr.strokeStyle = '#555'; gr.beginPath(); S.res.forEach((v, i) => { const p = [xs(yrs[i]), yr2(Math.max(-1, Math.min(1, v)))]; i ? gr.lineTo(...p) : gr.moveTo(...p); }); gr.stroke();
    // table
    const rows = S.keys.map((k, j) => {
      const w = S.beta[j] * mean(DATA.x[k], i0, i1), h = S.hw ? ` ± ${(S.hw[j] * Math.abs(mean(DATA.x[k], i0, i1))).toFixed(2)}` : '';
      return `<tr><td><span style="color:${COL[k]}">■</span> ${DATA.names[k]}</td><td>${S.beta[j].toFixed(2)}${S.hw ? ' ± ' + S.hw[j].toFixed(2) : ''}</td><td>${w >= 0 ? '+' : ''}${w.toFixed(2)}${h}</td></tr>`;
    });
    tb.innerHTML = `<tr><th>forcing</th><th>scaling</th><th>warming 2015–2024 (K)</th></tr>${rows.join('') || '<tr><td colspan=3>no forcings: the model is a flat line</td></tr>'}`;
    rd.innerHTML = `Observed warming 2015–2024: <b>${DATA.obs_late.toFixed(2)} K</b>. The model explains <b>${(100 * Math.max(0, S.r2)).toFixed(0)}%</b> of the year-to-year variance; ` +
      `what is left has a spread of ${S.sd.toFixed(2)} K and a trend since 1975 of <b>${(Math.abs(10 * S.slope) < 0.005 ? 0 : 10 * S.slope).toFixed(2)} K per decade</b>.` + (S.hw ? ' Ranges are 90%.' : '');
  }
  root.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.k) { on[b.dataset.k] = !on[b.dataset.k]; b.classList.toggle('on', on[b.dataset.k]); b.style.background = on[b.dataset.k] ? COL[b.dataset.k] : ''; b.style.borderColor = on[b.dataset.k] ? COL[b.dataset.k] : ''; }
    if (b.dataset.m) { mode = b.dataset.m; root.querySelectorAll('[data-m]').forEach(x => x.classList.toggle('on', x.dataset.m === mode)); }
    draw();
  });
  root.querySelectorAll('.chip').forEach(b => { b.style.background = COL[b.dataset.k]; b.style.borderColor = COL[b.dataset.k]; });
  draw();
}
