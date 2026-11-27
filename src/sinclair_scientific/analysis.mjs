// Checks for Part 2: the value 229.15, logarithm errors with the computed and exact
// constants, instructions per step, the closed form of the rotation, and step
// counts for decimal pseudo-division and CORDIC. Needs sinclair.js alongside.
import {evaluate, Sinclair} from './sinclair.js';
// L(m): the count with the remainder correction, as the ROM computes it (integer arithmetic, units 1e-5)
function L(m){ let C=Math.round(m*1e5), N=0, B; do { B=Math.floor(C/100); C-=B; N++; } while (Math.floor(C/1e5)%10>=1); const Cp=C+B; return (N-1)+(Cp-1e5)/1e3; }
function Lreal(m){ const n = Math.log(m)/-Math.log(0.99); return n; }
const L10=L(10), Lx=-1/Math.log10(0.99);
console.log('L(10)', L10, 'exact', Lx.toFixed(4));
let worstSelf=0, worstExact=0, sumS=0, sumE=0, k=0;
for (let m=1.001; m<10; m+=0.0173){ const l=L(m); const t=Math.log10(m); const es=l/L10 - t, ee=l/Lx - t; worstSelf=Math.max(worstSelf,Math.abs(es)); worstExact=Math.max(worstExact,Math.abs(ee)); sumS+=es; sumE+=ee; k++; }
console.log('log err: self-constant max', worstSelf.toExponential(2), 'mean', (sumS/k).toExponential(2), ' exact-constant max', worstExact.toExponential(2), 'mean', (sumE/k).toExponential(2));
// per-iteration instruction cost
for (const fn of ['sin','asin','acos','atan']) { const a=evaluate(fn,0.5,{trace:true}), b=evaluate(fn,0.8,{trace:true}); console.log(fn, 'instr/step', ((b.steps-a.steps)/(b.trace.length-a.trace.length)).toFixed(2), 'overhead', (a.steps - a.trace.length*((b.steps-a.steps)/(b.trace.length-a.trace.length))).toFixed(0)); }
const l2=evaluate('log',2,{trace:true}), l9=evaluate('log',9,{trace:true}); console.log('log steps', l2.steps, l2.trace.length, l9.steps, l9.trace.length, 'instr/mult', ((l9.steps-l2.steps)/(l9.trace.length-l2.trace.length)).toFixed(2));
// Minsky closed form check
const eps=0.001, th=2*Math.asin(eps/2); let x=1,y=0; for(let n=1;n<=1000;n++){ x-=eps*y; y+=eps*x; } console.log('x', x, Math.cos((1000-0.5)*th)/Math.cos(th/2), 'y', y, Math.sin(1000*th)/Math.cos(th/2));
// pseudo-division log10 for comparison: decimal, constants log10(1+10^-k)
function pseudoLog(m, digits){ let y=m, s=0, steps=0; // reduce y in [1,10) to 1 by dividing by (1+10^-k)
  for (let k=0;k<=digits;k++){ const f=1+10**-k; while (y/f >= 1){ y/=f; s+=Math.log10(f); steps++; } } return {v:s+ Math.log10(y), steps}; }
for (const m of [2,5,9.9]) { const p=pseudoLog(m,6); console.log('pseudo', m, p.v.toFixed(7), Math.log10(m).toFixed(7), p.steps, ' sinclair mults', Math.ceil(Lreal(m))+Math.ceil(Lreal(10))); }
// CORDIC-ish decimal rotation steps for angle 1 rad
function decCordic(theta, digits){ let steps=0; for(let k=0;k<=digits;k++){ const a=Math.atan(10**-k); while(theta>=a){theta-=a;steps++;} } return steps; }
console.log('decimal CORDIC steps for 1.0 rad, 6 digits:', decCordic(1,6), ' 1.5:', decCordic(1.5,6));
