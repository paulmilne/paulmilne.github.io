import { simulate } from "../../complexity/cybernetics-3-internal-model/imp.js";
const rms = (ys) => { const t = ys.slice(-150); return Math.sqrt(t.reduce((s, v) => s + v[1] * v[1], 0) / t.length); };
for (const o of [{dist:'step'},{dist:'step',integ:true},{dist:'ramp',integ:true},{dist:'ramp',integ:true,dbl:true},{dist:'sine',integ:true},{dist:'sine',integ:true,res:true},{dist:'sine',integ:true,res:true,w:1.3},{dist:'sine',integ:true,res:true,w:1.3,w0:1.3},{dist:'sine',integ:true,res:true,k:0.6,a:1.4}])
  console.log(JSON.stringify(o), rms(simulate(o)).toFixed(4));
