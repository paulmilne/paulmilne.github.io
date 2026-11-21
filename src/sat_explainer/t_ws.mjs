import { randomFormula, solve } from "../../explainers/sat-solvers/walksat.js";
let s = 3; const r = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
for (const a of [3.5, 4.0, 4.2]) { const res = []; for (let k = 0; k < 10; k++) res.push(solve(300, randomFormula(300, Math.round(a * 300), r), 0.5, 2e6, k)); console.log(a, res.join(" ")); }
