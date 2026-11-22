import { readFileSync } from 'fs';
const src = readFileSync('/home/claude/blog/economics/capitalism-6b-perception/wealthcalc.js', 'utf8').replace(/^import .*$/m, '');
const m = await import('data:text/javascript,' + encodeURIComponent(src));
const rows = readFileSync('r/wealth_check.csv', 'utf8').trim().split('\n').slice(1).map(l => l.split(',').map(Number));
let mx = 0; for (const [g, s, q, y, b] of rows) mx = Math.max(mx, Math.abs(m.beta(y, 3, g, s, q) / b - 1));
console.log('max rel diff JS vs R', mx);
