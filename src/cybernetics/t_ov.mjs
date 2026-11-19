import { caught } from "../../complexity/cybernetics-5-governing-agents/oversight.js";
for (const [l, dp, aH] of [[1000,0,0],[1000,2,0],[10000,3,0],[10000,2,0.6]]) console.log(l, dp, aH, (1 - caught(l, 60, 0.01, dp, aH, aH === 0.6 ? 0.2 : aH / 3).frac).toFixed(4));
