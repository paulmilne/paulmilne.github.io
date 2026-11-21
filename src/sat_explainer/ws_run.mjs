import { solve } from "../../explainers/sat-solvers/walksat.js";
import fs from "fs";
const inst = JSON.parse(fs.readFileSync("ws_instances.json")), out = {};
for (const n of Object.keys(inst)) { const t0 = Date.now(); out[n] = inst[n].map((f, k) => solve(+n, f, 0.5, 5e6, k + 1)); const ok = out[n].filter(x => x !== null).sort((a, b) => a - b);
  console.log(n, 'solved', ok.length, 'median', ok[Math.floor(ok.length / 2)], (Date.now() - t0) / 1000); }
fs.writeFileSync("ws_runs.json", JSON.stringify(out));
