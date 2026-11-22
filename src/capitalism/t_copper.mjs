import { simulate } from "../../economics/capitalism-4-resources/copper.js";
import { CU } from "../../economics/capitalism-4-resources/copper_data.js";
const r = simulate({ g: 0.025 }); let worst = 0;
for (const [t, m] of Object.entries(CU.check)) { const x = r.find((z) => z.t === +t); worst = Math.max(worst, Math.abs(x.mined / m - 1)); console.log(t, m, x.mined.toFixed(4)); }
console.log("max relative difference vs deSolve", (100 * worst).toFixed(3) + "%");
