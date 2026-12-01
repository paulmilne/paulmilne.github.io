// Run an ngspice netlist with eecircuit-engine (ngspice compiled to WebAssembly)
// and write every output vector to a CSV.
// usage: node runspice.mjs deck.cir out.csv
import { Simulation } from "eecircuit-engine";
import fs from "fs";

const [deck, out] = process.argv.slice(2);
const sim = new Simulation();
await sim.start();
sim.setNetList(fs.readFileSync(deck, "utf8"));
const r = await sim.runSim();
const names = r.data.map(d => d.name);
const rows = [names.join(",")];
for (let i = 0; i < r.numPoints; i++) {
  rows.push(r.data.map(d =>
    r.dataType === "real" ? d.values[i] : Math.hypot(d.values[i].real, d.values[i].img)
  ).join(","));
}
fs.writeFileSync(out, rows.join("\n"));
console.error(`${deck}: ${r.numPoints} points, ${names.join(" ")}`);
process.exit(0);
