import { createRequire } from 'module'; const { chromium } = createRequire('/tmp/nm/node_modules/')('playwright');
import http from 'http'; import fs from 'fs'; import path from 'path';
const [,, work, out, ...views] = process.argv; const here = '/tmp/sn'; const nm = '/tmp/nm/node_modules';
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); const f = u === '/' ? path.join(here, 'ep4.html') : u.startsWith('/node_modules/') ? path.join(nm, u.slice(14)) : null; if (!f) { r.writeHead(404); return r.end(); } fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, {'content-type': f.endsWith('.js') ? 'text/javascript' : 'text/html'}); r.end(d); }); }).listen(0);
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
p.on('pageerror', e => console.error('pageerror:', e.message));
await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction('window.ready === true', null, {timeout: 60000});
const tl = JSON.parse(fs.readFileSync(path.join(work, 'timeline.json')));
await p.evaluate(pl => window.setPlan(pl), { story: {}, timeline: tl, hud: {}, label: 'dbg' });
let i = 0; for (const v of views) { const [set, pos, look, fov] = JSON.parse(v); const url = await p.evaluate(([a, b2, c, d]) => window.peek(a, b2, c, d), [set, pos, look, fov]); fs.writeFileSync(`${out}_${i++}.jpg`, Buffer.from(url.split(',')[1], 'base64')); }
await b.close(); srv.close();
