import { elements, propagate } from "../../explainers/two-body-problem/orbit.js";
// check analytic propagation against RK4 for ellipse and hyperbola
function rk4(r, v, T, n = 20000) { const h = T / n, acc = (p) => { const d = Math.hypot(p[0], p[1]) ** 3; return [-p[0] / d, -p[1] / d]; };
  for (let k = 0; k < n; k++) { const a1 = acc(r), r2 = [r[0] + h / 2 * v[0], r[1] + h / 2 * v[1]], v2 = [v[0] + h / 2 * a1[0], v[1] + h / 2 * a1[1]], a2 = acc(r2),
    r3 = [r[0] + h / 2 * v2[0], r[1] + h / 2 * v2[1]], v3 = [v[0] + h / 2 * a2[0], v[1] + h / 2 * a2[1]], a3 = acc(r3), r4 = [r[0] + h * v3[0], r[1] + h * v3[1]], v4 = [v[0] + h * a3[0], v[1] + h * a3[1]], a4 = acc(r4);
    r = [r[0] + h / 6 * (v[0] + 2 * v2[0] + 2 * v3[0] + v4[0]), r[1] + h / 6 * (v[1] + 2 * v2[1] + 2 * v3[1] + v4[1])]; v = [v[0] + h / 6 * (a1[0] + 2 * a2[0] + 2 * a3[0] + a4[0]), v[1] + h / 6 * (a1[1] + 2 * a2[1] + 2 * a3[1] + a4[1])]; }
  return r; }
for (const v of [[0, 0.75], [0.3, 0.9], [0, 1.2], [0.3, 1.6], [-0.2, -0.8], [0, -1.6]]) { const E = elements([1, 0], v); for (const t of [0.7, 2.3]) { const a = propagate(E, [1, 0], t), b = rk4([1, 0], v, t); console.log(v, t, E.e.toFixed(3), Math.hypot(a[0] - b[0], a[1] - b[1]).toExponential(1)); } }
