// Headless check of a Part 6 widget: node t6.js <dir under economics> <js> <fn> <png> <port> [actions-js]
const { chromium } = require('playwright'); const http = require('http'), fs = require('fs'), path = require('path');
const [dir, js, fn, shot, port, act] = process.argv.slice(2); const B = '/home/claude/blog/economics';
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]).slice(1);
  if (u === 'page') { r.setHeader('Content-Type', 'text/html'); return r.end(`<!doctype html><html><head><meta charset=utf-8><style>body{font-family:sans-serif;width:780px;margin:10px}</style></head><body><div id=h></div><script type=module>import {${fn}} from "/${dir}/${js}"; ${fn}(document.getElementById('h'));</script></body></html>`); }
  r.setHeader('Content-Type', 'text/javascript'); r.end(fs.readFileSync(path.join(B, u))); }).listen(+port);
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 820, height: 1000 } }); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); else console.log('LOG', m.text()); });
  await p.goto(`http://localhost:${port}/page`); await p.waitForTimeout(1200);
  if (act) { await eval(fs.readFileSync(act, 'utf8')); await p.waitForTimeout(600); }
  await p.screenshot({ path: shot, fullPage: true }); console.log(errs.length ? 'ERRORS ' + errs.join(' | ') : 'ok'); await b.close(); srv.close(); })();
