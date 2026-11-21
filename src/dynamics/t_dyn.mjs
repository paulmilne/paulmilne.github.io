import { action } from "../../explainers/lagrangian-mechanics/action.js";
import { flowStep, polyArea } from "../../explainers/hamiltonian-mechanics/phase.js";
import { step } from "../../explainers/newtonian-mechanics/hoop.js";
for (const s of ["ball", "osc2", "osc4"]) console.log(s, action(s, 0, 0).toFixed(4), (action(s, 0.5, 0) - action(s, 0, 0)).toFixed(4), (action(s, 0, 0.5) - action(s, 0, 0)).toFixed(4));
for (const m of ["symplectic", "leapfrog", "euler"]) { let Q = [], P = []; for (let i = 0; i < 400; i++) { const a = 2 * Math.PI * i / 400; Q.push(1 + .35 * Math.cos(a)); P.push(.35 * Math.sin(a)); }
  const A0 = polyArea(Q, P); for (let k = 0; k < 240; k++) for (let i = 0; i < 400; i++) [Q[i], P[i]] = flowStep(Q[i], P[i], 0.05, m); console.log(m, A0.toFixed(4), polyArea(Q, P).toFixed(4)); }
// hoop: with friction, settle to equilibrium
for (const w of [0.8, 1.5, 2.5]) { let s = [0.1, 0]; for (let k = 0; k < 40000; k++) s = step(s, w, 0.1, 0.005); console.log(w, (s[0] * 180 / Math.PI).toFixed(2), w > 1 ? (Math.acos(1 / w / w) * 180 / Math.PI).toFixed(2) : 0); }
