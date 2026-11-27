// Builds sinclair_data.json for Part 2: sweeps of every function through the model.
import {run, T_INSTR} from './sinclair.js';
// usage: node build_data.mjs [output.json]
import fs from 'fs';
const KEY = {sin:'up +', cos:'up -', tan:'up /', asin:'down +', acos:'down -', atan:'down /', log:'up x', alog:'down x'};
const TRUE = {sin:Math.sin, cos:Math.cos, tan:Math.tan, asin:Math.asin, acos:Math.acos, atan:Math.atan, log:Math.log10, alog:x=>10**x};
const keysFor = x => x.toFixed(5).replace('.', '').split('').join(' ');
const RANGE = {sin:[0,1.57], cos:[0,1.57], tan:[0,1.55], asin:[0,0.999], acos:[0.001,1], atan:[0,9.99], log:[1,9.999], alog:[0,1.999]};
const N = 400, out = {T_INSTR, sweeps:{}};
for (const [fn, [a,b]] of Object.entries(RANGE)) {
  const pts = [];
  for (let i = 0; i <= N; i++) {
    // 5-decimal inputs with a pseudo-random last digit, so truncation to 0.001 shows
    let x = a + (b-a)*i/N; x = Math.round(x*1e5)/1e5;
    if (fn === 'atan' && x >= 9.99) x = 9.99;
    const r = run(keysFor(x) + ' ' + KEY[fn]);
    const shown = r.calc.shown(), exact = TRUE[fn](x);
    pts.push({x, shown: +shown.toPrecision(6), full: +r.calc.value().toPrecision(7), steps: r.steps});
  }
  out.sweeps[fn] = pts;
}
fs.writeFileSync(process.argv[2] || 'sinclair_data.json', JSON.stringify(out));
const s = out.sweeps;
for (const fn of Object.keys(s)) { const e = s[fn].map(p=>Math.abs(p.shown-TRUE[fn](p.x))), t=s[fn].map(p=>p.steps*T_INSTR);
  console.log(fn.padEnd(5), 'max|err|', Math.max(...e).toExponential(2), 'time', Math.min(...t).toFixed(2), '-', Math.max(...t).toFixed(2)); }
