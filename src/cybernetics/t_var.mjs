import { game } from "../../complexity/cybernetics-2-requisite-variety/variety.js";
for (const [N,K,e] of [[16,16,0],[16,4,0],[16,2,0],[16,16,0.3],[16,4,0.3],[8,3,0]]) { const g = game(N,K,e); console.log(N,K,e,g.HZ.toFixed(4), g.bound.toFixed(4)); }
