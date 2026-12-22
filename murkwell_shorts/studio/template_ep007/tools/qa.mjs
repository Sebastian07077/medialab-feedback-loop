// usage: PAGE=x.html node qa.mjs workdir [--fps 30] [--from a --to b] > report.json
import { createRequire } from 'module'; const { chromium } = createRequire((process.env.NODE_MODULES || '__DIR__/engine/node_modules') + '/')('playwright');
import http from 'http'; import fs from 'fs'; import path from 'path';
const [,, work, ...rest] = process.argv; const arg = k => { const i = rest.indexOf(k); return i >= 0 ? rest[i + 1] : null; };
const here = path.dirname(new URL(import.meta.url).pathname); const nm = process.env.NODE_MODULES || path.join(here, 'node_modules');
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]);
  const f = u === '/' ? path.join(here, process.env.PAGE) : u.startsWith('/node_modules/') ? path.join(nm, u.slice(14)) : null;
  if (!f) { r.writeHead(404); return r.end(); } fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, {'content-type': f.endsWith('.js') ? 'text/javascript' : 'text/html'}); r.end(d); }); }).listen(0);
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); const p = await b.newPage({ viewport: { width: 400, height: 400 } });
p.on('pageerror', e => console.error('pageerror:', e.message));
{ const cp = path.join(work, 'camcache.json'); if (fs.existsSync(cp)) await p.addInitScript(c => { window.CINE_CACHE = c; }, JSON.parse(fs.readFileSync(cp))); }
await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction('window.ready === true', null, {timeout: 60000});
const tl = JSON.parse(fs.readFileSync(path.join(work, 'timeline.json')));
await p.evaluate(pl => window.setPlan(pl), { story: {}, timeline: tl, hud: {}, label: null });
const fps = +(arg('--fps') || 30), a = +(arg('--from') || 0), bb = +(arg('--to') || tl.duration);
const res = await p.evaluate(([a, bb, fps]) => { for (let f = Math.round(a * fps); f < Math.round(bb * fps); f++) window.qaStep(f / fps); return window.QA.report(); }, [a, bb, fps]);
console.log(JSON.stringify(res, null, 1)); await b.close(); srv.close();
