// Headless check of an advent module: node advent_t.js <path under blog> <fn> <png> <port> [query] [actions file] [wait ms]
const { chromium } = require('playwright'); const http = require('http'), fs = require('fs'), path = require('path');
const [js, fn, shot, port, query = '', act, wait = '1500'] = process.argv.slice(2); const B = '/home/claude/blog';
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]).slice(1);
  if (u === 'page') { r.setHeader('Content-Type', 'text/html'); return r.end(`<!doctype html><html><head><meta charset=utf-8><style>body{font-family:sans-serif;width:800px;margin:10px}</style></head><body><div id=h></div><script type=module>import {${fn}} from "/${js}"; ${fn}(document.getElementById('h'));</script></body></html>`); }
  const f = path.join(B, u); if (!fs.existsSync(f)) { r.statusCode = 404; return r.end(); } r.setHeader('Content-Type', 'text/javascript'); r.end(fs.readFileSync(f)); }).listen(+port);
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 840, height: 1000 } }); const errs = [];
  p.on('pageerror', e => errs.push(e.message + ' @ ' + (e.stack||'').split('\n').slice(0,3).join(' <- '))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); else console.log('LOG', m.text()); });
  await p.goto(`http://localhost:${port}/page${query}`); await p.waitForTimeout(+wait);
  if (act) { await eval(fs.readFileSync(act, 'utf8')); await p.waitForTimeout(800); }
  await p.screenshot({ path: shot, timeout: 15000 }); console.log(errs.length ? 'ERRORS ' + errs.join(' | ') : 'ok'); await b.close(); srv.close(); })();
