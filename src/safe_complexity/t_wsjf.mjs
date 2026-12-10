import { backlog, byRule, bestForCost } from "../../complexity/safe-3-scheduling/wsjf.js";
const drop = E => E.filter(([u, v]) => !(u === "4" && (v === "5" || v === "6")));
const cases = { base: [false, "", 3, x => x], team4: [false, "", 4, x => x], shorter: [true, "", 3, x => x], drop: [false, "", 3, drop], splitT9: [false, "9", 3, x => x] };
for (const [name, [sh, sp, m, f]] of Object.entries(cases)) {
  const { F, E } = backlog(sh, sp), E2 = f(E);
  const out = ["wsjf", "cp", "chain"].map(r => { const x = byRule(F, E2, m, r); return `${r} ${x.makespan}/${x.cost}`; });
  const t = Date.now(), b = name === "splitT9" ? { cost: "-", tried: 0 } : bestForCost(F, E2, m);
  console.log(name.padEnd(8), out.join("  "), "| best", b.cost, b.makespan, b.tried, Date.now() - t, "ms");
}
