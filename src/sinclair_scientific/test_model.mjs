// Compares sinclair.js with the emulator results in ref_cases.json (from gen_ref.py).
// Copy sinclair.js from either post folder next to this file first.
import {run, T_INSTR} from './sinclair.js';
import fs from 'fs';
const cases = JSON.parse(fs.readFileSync('ref_cases.json'));
const map = {'^':'up','v':'down','*':'x'};
const disp = a => (a[0]?'-':' ')+`${a[4]}.${a[5]}${a[6]}${a[7]}${a[8]}`+(a[1]?' -':'  ')+`${a[2]}${a[3]}`;
const kinds = {}; let bad = [];
for (const c of cases) {
  const keys = c.keys.split(' ').map(k => map[k] ?? k).join(' ');
  const r = run(keys);
  const want = disp(c.a);
  const k = kinds[c.kind] ??= {n:0, ok:0, dsteps: new Map()};
  k.n++;
  const mine = r.calc.display();
  const norm = s => s.replace(/\s+/g,' ').trim();
  if (norm(mine) === norm(want)) k.ok++; else if (bad.length < 25) bad.push([c.keys, norm(mine), norm(want)]);
  const d = c.steps - r.steps; k.dsteps.set(d, (k.dsteps.get(d)||0)+1);
}
for (const [n,k] of Object.entries(kinds)) console.log(n.padEnd(8), `${k.ok}/${k.n}`, 'step offsets:', [...k.dsteps].slice(0,6).map(([d,c])=>`${d}:${c}`).join(' '));
console.log(bad);
