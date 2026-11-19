import { randomFormula, dpll } from "../../complexity/computational-complexity/sat.js";
let s = 0, n = 0; for (let i = 0; i < 200; i++) { const r = dpll(randomFormula(30, 128)); s += r.sat; n += r.nodes;
  if (r.sat) { const F = randomFormula; } }
console.log('n=30 alpha 4.27: P(sat)', s / 200, 'mean nodes', n / 200);
// verify assignments are correct
for (let i = 0; i < 200; i++) { const F = randomFormula(20, 60), r = dpll(F); if (r.sat) { const ok = F.every(c => c.some(l => (l > 0 ? (r.assignment[l] ?? false) : !(r.assignment[-l] ?? false)))); if (!ok) { console.log('BAD'); process.exit(1); } } }
console.log('assignments verified');
