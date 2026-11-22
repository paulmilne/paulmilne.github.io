import { simulate, BASE } from "../../economics/capitalism-3-concentration-of-power/conc.js";
import fs from "fs";
const rows = fs.readFileSync("r/concentration_check.csv", "utf8").trim().split("\n").slice(1).map((l) => l.split(",").map(Number));
const r = simulate(BASE, 0.35, 0.8, 60, 0.01); let worst = 0;
for (const [t, S, M] of rows) { const p = r.reduce((a, b) => (Math.abs(b[0] - t) < Math.abs(a[0] - t) ? b : a)); worst = Math.max(worst, Math.abs(p[1] - S), Math.abs(p[2] - M)); console.log(t, S.toFixed(5), p[1].toFixed(5), M.toFixed(5), p[2].toFixed(5)); }
console.log("max abs difference vs deSolve", worst.toExponential(2));
