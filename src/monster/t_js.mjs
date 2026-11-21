import { check } from "../../maths/monster-3-moonshine/moonshine.js";
import { MOON } from "../../maths/monster-3-moonshine/moon_data.js";
import { factor, commas } from "../../maths/monster-1-periodic-table/sporadic.js";
for (const n of [1,2,3,4,5]) console.log(n, check(n, MOON.decomp[n]).every(x=>x.ok));
console.log('trap', check(4,[3,3,1,2,1,0,0]).map(x=>x.ok));
console.log(factor("808017424794512875886459904961710757005754368000000000"));
