import { programme, trueDurations, runAll } from "../../complexity/managing-complexity/replan.js";
let s=1; const r=()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296;};
const acc={fixed:0,dispatch:0,rolling:0}, N=1000;
for(let i=0;i<N;i++){const P=programme(r),T=trueDurations(P,r,0.35),R=runAll(P,T.dur,4); for(const k in acc) acc[k]+=R[k].makespan/R.oracle.makespan; if(R.fixed.fin.some(f=>f===Infinity)) {console.log('DEADLOCK');process.exit(1);}}
for(const k in acc) console.log(k,(acc[k]/N).toFixed(4));
