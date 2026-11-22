// Screenshots each advent toy's stage as thumb.png: node advent_thumbs.js <first day> <last day>
const { chromium } = require('playwright'); const http = require('http'), fs = require('fs'), path = require('path');
const B = '/home/claude/blog'; const [d0, d1] = process.argv.slice(2).map(Number);
const dirs = fs.readdirSync(path.join(B, 'advent')).filter(d => /^day-\d\d/.test(d)).filter(d => { const n = +d.slice(4, 6); return n >= d0 && n <= d1; });
const ACT = { 26: async (p) => { const c = await p.$('canvas'), bb = await c.boundingBox(); await p.mouse.move(bb.x + bb.width * 0.7, bb.y + 26 + (bb.height - 40) / 8 * 3.5); await p.waitForTimeout(300); }, 5: async (p) => { (await p.$$('.av-btn'))[0].click(); await p.waitForTimeout(7000); }, 12: async (p) => p.waitForTimeout(14000),
  14: async (p) => { const b = await p.$$('.av-btn'); await b[8].click(); await p.waitForTimeout(3000); await b[7].click(); }, 20: async (p) => { (await p.$$('.av-btn'))[1].click(); await p.waitForTimeout(9000); },
  21: async (p) => { (await p.$$('.av-btn'))[3].click(); await p.waitForTimeout(16000); }, 24: async (p) => { const c = await p.$('canvas'), bb = await c.boundingBox(); await p.mouse.click(bb.x + 40 + (bb.width - 80) * 487 / 899, bb.y + bb.height - 26); await p.waitForTimeout(500); } };
const WAIT = { 1: 9000, 4: 5000, 7: 6000, 8: 3000, 11: 8000, 12: 6000, 16: 5000, 17: 9000, 18: 8000, 19: 8000, 20: 8000, 21: 8000 };
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]).slice(1);
  if (u.startsWith('page/')) { const d = u.slice(5); r.setHeader('Content-Type', 'text/html'); return r.end(`<!doctype html><html><head><meta charset=utf-8><style>body{font-family:sans-serif;width:800px;margin:0}</style></head><body><div id=h></div><script type=module>import {mount} from "/advent/${d}/toy.js"; mount(document.getElementById('h'));</script></body></html>`); }
  const f = path.join(B, u); if (!fs.existsSync(f)) { r.statusCode = 404; return r.end(); } r.setHeader('Content-Type', 'text/javascript'); r.end(fs.readFileSync(f)); }).listen(8899);
(async () => { const b = await chromium.launch();
  for (const d of dirs) { const p = await b.newPage({ viewport: { width: 800, height: 900 } }); const errs = []; p.on('pageerror', e => errs.push(e.message + ' @ ' + (e.stack||'').split('\n').slice(0,4).join(' <- ')));
    await p.goto('http://localhost:8899/page/' + d); await p.waitForTimeout(WAIT[+d.slice(4, 6)] || 2500); if (ACT[+d.slice(4, 6)]) await ACT[+d.slice(4, 6)](p);
    const s = await p.$('.av-stage'); if (s) await s.screenshot({ path: path.join(B, 'advent', d, 'thumb.png'), timeout: 15000 }); console.log(d, s ? 'ok' : 'no stage', errs.join(' | ')); await p.close(); }
  await b.close(); srv.close(); })();
