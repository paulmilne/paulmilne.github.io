import { involution, cycles } from "../../explainers/group-theory/perm.js";
const ok = (p) => { const c = {}; cycles(p).forEach(x => c[x.length] = (c[x.length] || 0) + 1); return Object.values(c).every(v => v % 2 === 0); };
for (const fixed of [0, 2]) { let good = 0; for (let t = 0; t < 20000; t++) { const X = involution(12), Y = involution(12, fixed); if (ok(X.map((_, i) => X[Y[i]]))) good++; } console.log('Y fixes', fixed, 'paired fraction', good / 20000); }
