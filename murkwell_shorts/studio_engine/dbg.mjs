import { createRequire } from 'module'; const { chromium } = createRequire('/tmp/nm/node_modules/')('playwright');
import http from 'http'; import fs from 'fs'; import path from 'path';
const here='/tmp/sn', nm='/tmp/nm/node_modules';
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); const f = u === '/' ? path.join(here, process.env.PAGE || 'ep4.html') : u.startsWith('/node_modules/') ? path.join(nm, u.slice(14)) : null; if (!f) { r.writeHead(404); return r.end(); } fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, {'content-type': f.endsWith('.js') ? 'text/javascript' : 'text/html'}); r.end(d); }); }).listen(0);
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); const p = await b.newPage({ viewport: { width: 300, height: 300 } });
p.on('pageerror', e => console.error('pageerror:', e.message)); p.on('console', m => console.log('>', m.text())); if (process.env.ONLY) await p.addInitScript(o => { window.CINE_ONLY = o; }, process.env.ONLY);
{ const cp = (process.env.WORK || '/tmp/e4/work') + '/camcache.json'; if (fs.existsSync(cp)) await p.addInitScript(c => { window.CINE_CACHE = c; }, JSON.parse(fs.readFileSync(cp))); }
await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction('window.ready === true', null, {timeout: 60000});
const tl = JSON.parse(fs.readFileSync('/tmp/e4/work/timeline.json'));
await p.evaluate(pl => window.setPlan(pl), { story: {}, timeline: tl, hud: {}, label: '' });
const js = fs.readFileSync(process.argv[2], 'utf8');
console.log(JSON.stringify(await p.evaluate(js), null, 1));
await b.close(); srv.close();
