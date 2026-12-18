// Budyko–Sellers energy balance model for "Modelling the Earth, Part 12". Built by src/earth/part12.py, which inserts
// DATA (the equilibrium curve and the parameters). Hand-written; no dependencies.
// Interaction: click anywhere on the equilibrium diagram to start a planet with that Sun and that ice edge;
// step the Sun up or down by 1% from wherever the planet is.
const DATA = {"curve":{"Q":[1.3425,1.3351,1.3279,1.3208,1.3139,1.3071,1.3005,1.294,1.2875,1.2813,1.2751,1.2691,1.2631,1.2573,1.2516,1.246,1.2405,1.2351,1.2298,1.2246,1.2195,1.2144,1.2095,1.2046,1.1999,1.1952,1.1906,1.186,1.1816,1.1772,1.1729,1.1686,1.1645,1.1604,1.1564,1.1525,1.1485,1.1447,1.141,1.1373,1.1336,1.13,1.1265,1.123,1.1196,1.1163,1.1129,1.1097,1.1065,1.1033,1.1002,1.0971,1.0941,1.0912,1.0883,1.0854,1.0826,1.0798,1.077,1.0743,1.0717,1.069,1.0665,1.0639,1.0614,1.0589,1.0565,1.0541,1.0518,1.0494,1.0472,1.0449,1.0427,1.0405,1.0383,1.0362,1.0341,1.0321,1.0301,1.028,1.0261,1.0241,1.0222,1.0203,1.0185,1.0166,1.0148,1.0131,1.0113,1.0096,1.0079,1.0062,1.0046,1.0029,1.0013,0.9998,0.9982,0.9967,0.9952,0.9937,0.9922,0.9908,0.9893,0.9879,0.9866,0.9852,0.9839,0.9825,0.9813,0.98,0.9787,0.9775,0.9763,0.9751,0.9739,0.9727,0.9716,0.9704,0.9693,0.9682,0.9672,0.9661,0.965,0.964,0.963,0.962,0.961,0.9601,0.9591,0.9582,0.9573,0.9564,0.9555,0.9546,0.9538,0.9529,0.9521,0.9513,0.9505,0.9497,0.9489,0.9481,0.9474,0.9467,0.9459,0.9452,0.9445,0.9439,0.9432,0.9425,0.9419,0.9413,0.9406,0.94,0.9394,0.9388,0.9383,0.9377,0.9372,0.9366,0.9361,0.9356,0.9351,0.9346,0.9341,0.9336,0.9332,0.9327,0.9323,0.9319,0.9314,0.931,0.9307,0.9302,0.9299,0.9295,0.9292,0.9288,0.9285,0.9281,0.9278,0.9275,0.9272,0.9269,0.9266,0.9264,0.9261,0.9259,0.9256,0.9254,0.9252,0.9249,0.9247,0.9245,0.9243,0.9242,0.924,0.9238,0.9237,0.9235,0.9234,0.9233,0.9231,0.923,0.9229,0.9228,0.9227,0.9226,0.9226,0.9225,0.9224,0.9224,0.9223,0.9223,0.9223,0.9223,0.9222,0.9222,0.9222,0.9223,0.9223,0.9223,0.9223,0.9224,0.9224,0.9225,0.9225,0.9226,0.9227,0.9228,0.9228,0.9229,0.9231,0.9232,0.9233,0.9234,0.9235,0.9237,0.9238,0.924,0.9241,0.9243,0.9245,0.9247,0.9248,0.925,0.9252,0.9255,0.9257,0.9259,0.9261,0.9263,0.9266,0.9268,0.9271,0.9273,0.9276,0.9279,0.9282,0.9284,0.9287,0.929,0.9293,0.9296,0.93,0.9303,0.9306,0.931,0.9313,0.9316,0.932,0.9324,0.9327,0.9331,0.9335,0.9339,0.9342,0.9346,0.935,0.9354,0.9359,0.9363,0.9367,0.9371,0.9376,0.938,0.9385,0.9389,0.9394,0.9398,0.9403,0.9408,0.9413,0.9417,0.9422,0.9427,0.9433,0.9437,0.9443,0.9448,0.9453,0.9458,0.9464,0.9469,0.9475,0.948,0.9486,0.9491,0.9497,0.9503,0.9509,0.9514,0.952,0.9526,0.9532,0.9538,0.9544,0.955,0.9556,0.9563,0.9569,0.9575,0.9581,0.9588,0.9594,0.9601,0.9607,0.9614,0.962,0.9627,0.9633,0.964,0.9647,0.9654,0.966,0.9667,0.9674,0.9681,0.9688,0.9695,0.9702,0.9709,0.9716,0.9723,0.973,0.9737,0.9744,0.9752,0.9759,0.9766,0.9773,0.978,0.9787,0.9795,0.9802,0.9809,0.9816,0.9824,0.9831,0.9838,0.9845,0.9852,0.9859,0.9866,0.9873,0.988,0.9887,0.9894,0.9901,0.9908,0.9915,0.9921,0.9928,0.9934,0.9941,0.9947,0.9953,0.9959,0.9965,0.9971,0.9972,0.9972,0.9973,0.9973,0.9974,0.9974,0.9975,0.9975,0.9976,0.9976,0.9977,0.9978,0.9978,0.9979,0.9979,0.998,0.998,0.9981,0.9981,0.9982,0.9982,0.9983,0.9983,0.9984,0.9984,0.9985,0.9985,0.9986,0.9986,0.9986,0.9987,0.9988,0.9988,0.9988,0.9989,0.9989,0.999,0.999,0.9991,0.9991,0.9992,0.9992,0.9993,0.9993,0.9994,0.9994,0.9994,0.9995,0.9995,0.9996,0.9996,0.9997,0.9997,0.9997,0.9998,0.9998,0.9998,0.9999,0.9999,1.0,1.0,1.0,1.0001,1.0001,1.0002,1.0002,1.0002,1.0003,1.0003,1.0003,1.0004,1.0004,1.0005,1.0005,1.0005,1.0005,1.0006,1.0006,1.0006,1.0007,1.0007,1.0007,1.0008,1.0008,1.0008,1.0009,1.0009,1.0009,1.0009,1.001,1.001,1.001,1.001,1.0011,1.0011,1.0011,1.0011,1.0012,1.0012,1.0012,1.0012,1.0012,1.0013,1.0013,1.0013,1.0013,1.0013,1.0013,1.0014,1.0014,1.0014,1.0014,1.0014,1.0014,1.0014,1.0014,1.0015,1.0015,1.0015,1.0015,1.0015,1.0015,1.0015,1.0015,1.0015,1.0015,1.0015,1.0015,1.0015,1.0015,1.0015,1.0015,1.0015,1.0015,1.0015,1.0015,1.0015,1.0015,1.0015,1.0015,1.0015,1.0014,1.0014,1.0014,1.0014,1.0014,1.0014,1.0013,1.0013,1.0013,1.0013,1.0013,1.0012,1.0012,1.0012,1.0011,1.0011,1.0011,1.001,1.001,1.0009,1.0009,1.0008,1.0008,1.0008,1.0007,1.0007,1.0006,1.0005,1.0005,1.0004,1.0004,1.0003,1.0002,1.0001,1.0001,1.0,0.9999,0.9998,0.9997,0.9996,0.9995,0.9994,0.9993,0.9992,0.9991,0.999,0.9988,0.9987,0.9986,0.9985,0.9983,0.9981,0.9979,0.9977,0.9975,0.9974,0.9971,0.9969,0.9965],"lat":[0.03,0.17,0.32,0.46,0.6,0.75,0.89,1.03,1.18,1.32,1.46,1.61,1.75,1.9,2.04,2.18,2.33,2.47,2.61,2.76,2.9,3.04,3.19,3.33,3.48,3.62,3.76,3.91,4.05,4.2,4.34,4.48,4.63,4.77,4.92,5.06,5.2,5.35,5.49,5.64,5.78,5.92,6.07,6.21,6.36,6.5,6.65,6.79,6.94,7.08,7.22,7.37,7.51,7.66,7.8,7.95,8.09,8.24,8.38,8.53,8.67,8.82,8.96,9.11,9.26,9.4,9.55,9.69,9.84,9.98,10.13,10.28,10.42,10.57,10.71,10.86,11.01,11.15,11.3,11.44,11.59,11.74,11.88,12.03,12.18,12.32,12.47,12.62,12.77,12.91,13.06,13.21,13.36,13.5,13.65,13.8,13.95,14.09,14.24,14.39,14.54,14.69,14.84,14.98,15.13,15.28,15.43,15.58,15.73,15.88,16.03,16.18,16.33,16.47,16.62,16.77,16.92,17.07,17.22,17.38,17.53,17.68,17.83,17.98,18.13,18.28,18.43,18.58,18.73,18.89,19.04,19.19,19.34,19.49,19.65,19.8,19.95,20.1,20.26,20.41,20.56,20.72,20.87,21.02,21.18,21.33,21.49,21.64,21.79,21.95,22.1,22.26,22.41,22.57,22.73,22.88,23.04,23.19,23.35,23.51,23.66,23.82,23.98,24.13,24.29,24.45,24.61,24.76,24.92,25.08,25.24,25.4,25.56,25.72,25.88,26.04,26.2,26.36,26.52,26.68,26.84,27.0,27.16,27.32,27.48,27.64,27.81,27.97,28.13,28.29,28.46,28.62,28.78,28.95,29.11,29.28,29.44,29.61,29.77,29.94,30.1,30.27,30.44,30.6,30.77,30.94,31.1,31.27,31.44,31.61,31.78,31.95,32.11,32.28,32.45,32.62,32.8,32.97,33.14,33.31,33.48,33.65,33.83,34.0,34.17,34.35,34.52,34.69,34.87,35.04,35.22,35.4,35.57,35.75,35.93,36.1,36.28,36.46,36.64,36.82,37.0,37.18,37.36,37.54,37.72,37.9,38.08,38.27,38.45,38.63,38.82,39.0,39.19,39.37,39.56,39.74,39.93,40.12,40.31,40.49,40.68,40.87,41.06,41.25,41.44,41.64,41.83,42.02,42.21,42.41,42.6,42.8,43.0,43.19,43.39,43.59,43.79,43.98,44.18,44.38,44.59,44.79,44.99,45.19,45.4,45.6,45.81,46.01,46.22,46.43,46.64,46.85,47.06,47.27,47.48,47.69,47.91,48.12,48.34,48.55,48.77,48.99,49.21,49.43,49.65,49.87,50.1,50.32,50.55,50.77,51.0,51.23,51.46,51.69,51.92,52.15,52.39,52.62,52.86,53.1,53.34,53.58,53.82,54.07,54.31,54.56,54.81,55.06,55.31,55.56,55.82,56.07,56.33,56.59,56.85,57.12,57.38,57.65,57.92,58.19,58.46,58.74,59.02,59.3,59.58,59.86,60.15,60.44,60.73,61.03,61.32,61.62,61.93,62.23,62.54,62.86,63.17,63.49,63.82,64.14,64.48,64.81,65.15,65.49,65.84,66.2,66.55,66.92,67.29,67.66,68.04,68.43,68.82,69.22,69.63,70.05,70.47,70.91,71.35,71.81,71.9,71.94,71.99,72.03,72.08,72.13,72.17,72.22,72.26,72.31,72.36,72.4,72.45,72.5,72.54,72.59,72.64,72.69,72.73,72.78,72.83,72.88,72.92,72.97,73.02,73.07,73.12,73.17,73.21,73.26,73.31,73.36,73.41,73.46,73.51,73.56,73.61,73.66,73.71,73.76,73.81,73.86,73.91,73.96,74.02,74.07,74.12,74.17,74.22,74.27,74.33,74.38,74.43,74.48,74.54,74.59,74.64,74.7,74.75,74.8,74.86,74.91,74.96,75.02,75.07,75.13,75.18,75.24,75.29,75.35,75.41,75.46,75.52,75.58,75.63,75.69,75.75,75.8,75.86,75.92,75.98,76.04,76.09,76.15,76.21,76.27,76.33,76.39,76.45,76.51,76.57,76.63,76.69,76.76,76.82,76.88,76.94,77.0,77.07,77.13,77.19,77.26,77.32,77.39,77.45,77.52,77.58,77.65,77.71,77.78,77.85,77.91,77.98,78.05,78.12,78.19,78.25,78.32,78.39,78.46,78.54,78.61,78.68,78.75,78.82,78.9,78.97,79.04,79.12,79.19,79.27,79.34,79.42,79.5,79.58,79.65,79.73,79.81,79.89,79.97,80.05,80.14,80.22,80.3,80.39,80.47,80.56,80.64,80.73,80.82,80.91,81.0,81.09,81.18,81.27,81.37,81.46,81.56,81.65,81.75,81.85,81.95,82.05,82.15,82.26,82.36,82.47,82.58,82.69,82.8,82.91,83.03,83.15,83.26,83.39,83.51,83.64,83.76,83.9,84.03,84.17,84.31,84.45,84.6,84.75,84.91,85.07,85.24,85.41,85.59,85.78,85.97,86.18,86.4,86.63,86.88,87.15,87.45,87.79,88.19],"stable":[false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,true,false,false,false,false,false,true,true,false,false,false,false,true,true,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false,false]},"Q_ice_free":0.9953,"Q_snow":1.344,"p":{"A":210.0,"B":2.0,"D":0.555,"S2":-0.48,"a0":0.3,"a2":0.078,"ai":0.62,"Tf":-10.0},"Q0":341.3,"C":1.3248789515045505};
const P = DATA.p, Q0 = DATA.Q0, C = DATA.C, N = 90, DT = 0.05, WIDTH = 0.5;
const x = Array.from({ length: N }, (_, i) => (i + 0.5) / N), xe = Array.from({ length: N + 1 }, (_, i) => i / N);
const P2 = v => (3 * v * v - 1) / 2, s = x.map(v => 1 + P.S2 * P2(v)), af = x.map(v => P.a0 + P.a2 * P2(v));
const deg = v => Math.asin(Math.min(1, Math.max(0, v))) * 180 / Math.PI;
// tridiagonal operator (L - B): D d/dx[(1 - x^2) dT/dx] - B T, no flux at both ends
const lo = new Float64Array(N), di = new Float64Array(N), up = new Float64Array(N);
for (let i = 0; i < N; i++) {
  const wl = 1 - xe[i] ** 2, wr = 1 - xe[i + 1] ** 2, k = P.D * N * N;
  if (i > 0) { lo[i] = k * wl; di[i] -= k * wl; }
  if (i < N - 1) { up[i] = k * wr; di[i] -= k * wr; }
  di[i] -= P.B;
}
function thomas(a, b, c, d) {   // solve a tridiagonal system (a below, b on, c above the diagonal)
  const n = b.length, cp = new Float64Array(n), dp = new Float64Array(n), out = new Float64Array(n);
  cp[0] = c[0] / b[0]; dp[0] = d[0] / b[0];
  for (let i = 1; i < n; i++) { const m = b[i] - a[i] * cp[i - 1]; cp[i] = c[i] / m; dp[i] = (d[i] - a[i] * dp[i - 1]) / m; }
  out[n - 1] = dp[n - 1]; for (let i = n - 2; i >= 0; i--) out[i] = dp[i] - cp[i] * out[i + 1];
  return Array.from(out);
}
const negL = [Array.from(lo, v => -v), Array.from(di, v => -v), Array.from(up, v => -v)];
export function fixedEdge(xs, Q) {   // steady state with the ice edge held at xs: (B - L) T = Q s (1 - alpha) - A
  const rhs = x.map((v, i) => Q * s[i] * (1 - (v < xs ? af[i] : P.ai)) - P.A);
  return thomas(negL[0], negL[1], negL[2], rhs);
}
const impl = [Array.from(lo, v => -v), Array.from(di, v => C / DT - v), Array.from(up, v => -v)];
const albedo = T => T.map((t, i) => { const f = 0.5 * (1 + Math.tanh((P.Tf - t) / WIDTH)); return af[i] * (1 - f) + P.ai * f; });
export function step(T, Q, n) {
  for (let k = 0; k < n; k++) { const al = albedo(T); T = thomas(impl[0], impl[1], impl[2], T.map((t, i) => C / DT * t + Q * s[i] * (1 - al[i]) - P.A)); }
  return T;
}
export function iceEdge(T) {
  const k = T.findIndex(t => t < P.Tf);
  if (k < 0) return 90; if (k === 0) return 0;
  return deg(x[k - 1] + (x[k] - x[k - 1]) * (T[k - 1] - P.Tf) / (T[k - 1] - T[k]));
}
export const gmean = T => T.reduce((a, b) => a + b, 0) / N;
export const Q_TODAY = Q0;

const NS = "http://www.w3.org/2000/svg";
const el = (tag, attrs = {}, parent) => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); if (parent) parent.append(e); return e; };
const fmt = (v, d = 1) => (+v).toLocaleString("en-GB", { minimumFractionDigits: d, maximumFractionDigits: d });
function tcol(t) {   // temperature colour, -50 to +30 C
  const stops = [[-50, [40, 50, 120]], [-25, [90, 130, 200]], [-10, [170, 210, 235]], [5, [150, 200, 140]], [18, [230, 200, 100]], [30, [210, 90, 50]]];
  if (t <= stops[0][0]) return `rgb(${stops[0][1]})`;
  for (let i = 1; i < stops.length; i++) if (t <= stops[i][0]) { const [t0, c0] = stops[i - 1], [t1, c1] = stops[i], f = (t - t0) / (t1 - t0); return `rgb(${c0.map((c, k) => Math.round(c + f * (c1[k] - c)))})`; }
  return `rgb(${stops[stops.length - 1][1]})`;
}

export function mount(host) {
  const today = () => step(fixedEdge(Math.sin(75 * Math.PI / 180), Q0), Q0, 2000);
  let Q = Q0, T = today(), anim = null, trail = [];
  host.innerHTML = "";
  const wrap = document.createElement("div");
  wrap.style.cssText = "user-select:none;-webkit-user-select:none;font-family:system-ui,sans-serif;font-size:14px;border:1px solid #ddd;border-radius:8px;padding:12px;max-width:820px;";
  const css = document.createElement("style");
  css.textContent = ".sb-b button{margin:0 6px 6px 0;padding:4px 9px;border:1px solid #bbb;border-radius:6px;background:#f6f6f6;cursor:pointer;font-size:13px}.sb-g{display:grid;grid-template-columns:1.5fr 1fr;gap:12px}.sb-g figure{margin:0}.sb-g figcaption{font-size:12px;color:#555;margin-top:2px}.sb-r{font-size:13px;line-height:1.5;margin-top:8px;padding:8px;background:#f8f8f8;border-radius:6px}@media(max-width:640px){.sb-g{grid-template-columns:1fr}}";
  wrap.append(css);
  const bar = document.createElement("div"); bar.className = "sb-b"; wrap.append(bar);
  const mk = (label, fn) => { const b = document.createElement("button"); b.textContent = label; b.onclick = fn; bar.append(b); };
  mk("Sun −1%", () => run(Q * 0.99, T)); mk("Sun +1%", () => run(Q * 1.01, T));
  mk("Today", () => { trail = []; run(Q0, today()); });
  mk("Snowball under today's Sun", () => { trail = []; run(Q0, fixedEdge(0, Q0)); });
  const grid = document.createElement("div"); grid.className = "sb-g"; wrap.append(grid);
  // ---- equilibrium diagram
  const W = 470, H = 330, M = { l: 48, r: 12, t: 12, b: 40 }, pw = W - M.l - M.r, ph = H - M.t - M.b, QX0 = 0.86, QX1 = 1.42;
  const xq = q => M.l + (q - QX0) / (QX1 - QX0) * pw, yl = l => M.t + (1 - l / 90) * ph;
  const fig1 = document.createElement("figure"); grid.append(fig1);
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, style: "width:100%;cursor:crosshair;touch-action:none" }); fig1.append(svg);
  const cap1 = document.createElement("figcaption"); fig1.append(cap1);
  cap1.textContent = "Equilibria of the model: solid blue is stable, dashed unstable. Click anywhere to start a planet with that Sun and that ice edge, and watch where it goes.";
  for (let q = 0.9; q <= 1.41; q += 0.1) { el("line", { x1: xq(q), x2: xq(q), y1: M.t, y2: M.t + ph, stroke: "#eee" }, svg); el("text", { x: xq(q), y: M.t + ph + 15, "text-anchor": "middle", "font-size": 11 }, svg).textContent = q.toFixed(1); }
  for (let l = 0; l <= 90; l += 15) { el("line", { x1: M.l, x2: M.l + pw, y1: yl(l), y2: yl(l), stroke: "#eee" }, svg); el("text", { x: M.l - 6, y: yl(l) + 4, "text-anchor": "end", "font-size": 11 }, svg).textContent = l + "°"; }
  el("text", { x: M.l + pw / 2, y: H - 6, "text-anchor": "middle", "font-size": 12 }, svg).textContent = "Sunlight relative to today";
  el("text", { x: 12, y: M.t + ph / 2, "text-anchor": "middle", "font-size": 12, transform: `rotate(-90 12 ${M.t + ph / 2})` }, svg).textContent = "Ice-edge latitude";
  el("line", { x1: xq(1), x2: xq(1), y1: M.t, y2: M.t + ph, stroke: "#333", "stroke-dasharray": "2 3" }, svg);
  const cq = DATA.curve.Q, cl = DATA.curve.lat, cs = DATA.curve.stable;
  let seg = "", segS = null;
  const flush = () => { if (seg) el("path", { d: seg, fill: "none", stroke: "#1f5fa8", "stroke-width": segS ? 2.6 : 1.8, "stroke-dasharray": segS ? "" : "5 4" }, svg); seg = ""; };
  cq.forEach((q, i) => { if (cs[i] !== segS) { flush(); segS = cs[i]; } if (q >= QX0 && q <= QX1) seg += (seg ? "L" : "M") + xq(q).toFixed(1) + "," + yl(cl[i]).toFixed(1); });
  flush();
  el("line", { x1: xq(DATA.Q_ice_free), x2: xq(QX1), y1: yl(90), y2: yl(90), stroke: "#d9622b", "stroke-width": 4 }, svg);
  el("line", { x1: xq(QX0), x2: xq(DATA.Q_snow), y1: yl(0), y2: yl(0), stroke: "#888", "stroke-width": 4 }, svg);
  el("text", { x: xq(1.25), y: yl(90) + 14, "font-size": 11, fill: "#d9622b" }, svg).textContent = "ice-free";
  el("text", { x: xq(1.1), y: yl(0) - 6, "font-size": 11, fill: "#666" }, svg).textContent = "Snowball";
  const trailP = el("path", { fill: "none", stroke: "#b03a2e", "stroke-width": 1.4, opacity: 0.8 }, svg);
  const dot = el("circle", { r: 7, fill: "#b03a2e", stroke: "#fff", "stroke-width": 2 }, svg);
  svg.addEventListener("pointerdown", ev => {
    const r = svg.getBoundingClientRect(), px = (ev.clientX - r.left) / r.width * W, py = (ev.clientY - r.top) / r.height * H;
    const q = QX0 + (px - M.l) / pw * (QX1 - QX0), l = Math.max(0, Math.min(90, (1 - (py - M.t) / ph) * 90));
    if (q < QX0 || q > QX1) return;
    trail = []; run(q * Q0, fixedEdge(Math.sin(l * Math.PI / 180), q * Q0));
  });
  // ---- the planet, seen from above the Equator
  const fig2 = document.createElement("figure"); grid.append(fig2);
  const S2W = 280, svg2 = el("svg", { viewBox: `0 0 ${S2W} ${S2W + 30}`, style: "width:100%" }); fig2.append(svg2);
  const cap2 = document.createElement("figcaption"); fig2.append(cap2);
  cap2.textContent = "The planet seen from 25° above the Equator: colours show the temperature at each latitude; white is ice.";
  const R0 = 120, cx = S2W / 2, cy = S2W / 2 + 4, TILT = 25 * Math.PI / 180, NPX = 240;
  const fo = el("foreignObject", { x: cx - R0, y: cy - R0, width: 2 * R0, height: 2 * R0 }, svg2);
  const cv = document.createElement("canvas"); cv.width = NPX; cv.height = NPX; cv.style.cssText = "width:100%;height:100%"; fo.append(cv);
  el("circle", { cx, cy, r: R0, fill: "none", stroke: "#333", "stroke-width": 1.2 }, svg2);
  const tLab = el("text", { x: cx, y: S2W + 24, "text-anchor": "middle", "font-size": 12 }, svg2);
  // orthographic view from 25 degrees above the Equator: each pixel's sin(latitude) is v cos(tilt) + z sin(tilt)
  const pixLat = new Float32Array(NPX * NPX).fill(-2), shade = new Float32Array(NPX * NPX);
  for (let j = 0; j < NPX; j++) for (let i = 0; i < NPX; i++) {
    const u = (i + 0.5) / NPX * 2 - 1, v = 1 - (j + 0.5) / NPX * 2, r2 = u * u + v * v; if (r2 > 1) continue;
    const zz = Math.sqrt(1 - r2); pixLat[j * NPX + i] = Math.abs(v * Math.cos(TILT) + zz * Math.sin(TILT)); shade[j * NPX + i] = 0.75 + 0.25 * zz;
  }
  const rgb = t => tcol(t).match(/\d+/g).map(Number);
  function paintPlanet() {
    const ctx = cv.getContext("2d"), img = ctx.createImageData(NPX, NPX), cols = T.map(t => t < P.Tf ? [244, 247, 251] : rgb(t));
    for (let k = 0; k < NPX * NPX; k++) {
      if (pixLat[k] < -1) continue; const c = cols[Math.min(N - 1, Math.floor(pixLat[k] * N))], sh = shade[k];
      img.data[4 * k] = c[0] * sh; img.data[4 * k + 1] = c[1] * sh; img.data[4 * k + 2] = c[2] * sh; img.data[4 * k + 3] = 255;
    }
    ctx.putImageData(img, 0, 0);
  }
  const readout = document.createElement("div"); readout.className = "sb-r"; wrap.append(readout);
  function draw(t, done) {
    const e = iceEdge(T);
    dot.setAttribute("cx", xq(Math.min(QX1, Math.max(QX0, Q / Q0)))); dot.setAttribute("cy", yl(e));
    trail.push([Q / Q0, e]); trailP.setAttribute("d", trail.map(([q, l], i) => (i ? "L" : "M") + xq(Math.min(QX1, Math.max(QX0, q))).toFixed(1) + "," + yl(l).toFixed(1)).join(""));
    paintPlanet();
    tLab.textContent = `global mean ${fmt(gmean(T))} °C`;
    readout.innerHTML = `Sun <b>${fmt(100 * Q / Q0, 1)}%</b> of today's · ice edge <b>${e >= 90 ? "none (ice-free)" : e <= 0 ? "at the Equator (Snowball)" : fmt(e, 1) + "°"}</b> · ` +
      `global mean <b>${fmt(gmean(T))} °C</b> · Equator ${fmt(T[0])} °C · pole ${fmt(T[N - 1])} °C<br>` +
      (t === 0 ? "Click on the diagram, or use the buttons." : done ? `Settled after about ${fmt(t, 0)} years.` : `<span style="color:#b03a2e">Year ${fmt(t, 0)}: still changing…</span>`);
  }
  function run(q, T0) {
    if (anim) cancelAnimationFrame(anim); Q = q; T = T0; let t = 0;
    const go = () => { const before = T; T = step(T, Q, 40); t += 40 * DT;
      const change = Math.max(...T.map((v, i) => Math.abs(v - before[i])));
      const done = change < 2e-4 || t > 600; draw(t, done); anim = done ? null : requestAnimationFrame(go); };
    anim = requestAnimationFrame(go);
  }
  draw(0, true);
  host.append(wrap);
  return host;
}
