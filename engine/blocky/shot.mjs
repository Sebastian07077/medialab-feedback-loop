// node shot.mjs OUTDIR scale expr1 expr2 ...   or t=12.3
import { createRequire } from 'module'; const { chromium } = createRequire(import.meta.url)('playwright'); import http from 'http'; import fs from 'fs'; import path from 'path';
const [,, outd, sc, ...L] = process.argv, here = '/tmp/gb/eng'; fs.mkdirSync(outd, {recursive: true});
const srv = http.createServer((q, r) => { const u = q.url.split('?')[0], f = u === '/' ? here + '/gb.html' : here + u; fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, {'content-type': f.endsWith('.js') ? 'text/javascript' : 'text/html'}); r.end(d); }); }).listen(0);
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({viewport: {width: 1080, height: 1920}});
p.on('console', m => m.type() === 'error' && console.error('page:', m.text().slice(0, 600))); p.on('pageerror', e => console.error('pageerror:', e.message, (e.stack || '').split('\n').slice(0, 4).join('|')));
await p.addInitScript(s => { window.PREVIEW_SCALE = s; }, +sc); await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction('window.ready === true', null, {timeout: 40000});
for (const e of L) { const t0 = Date.now(), v = e.startsWith('t=') ? `renderAt(${e.slice(2)},.88)` : e; try { const d = await p.evaluate(v); if (!String(d).startsWith('data:')) { console.log(e.slice(0,80), JSON.stringify(d)); continue; } fs.writeFileSync(path.join(outd, e.replace(/[^\w.=-]/g, '_') + '.jpg'), Buffer.from(d.split(',')[1], 'base64')); if (process.env.V) console.log(e, Date.now() - t0); } catch (x) { console.log('FAIL', e, x.message.slice(0, 400)); } }
await b.close(); srv.close();
