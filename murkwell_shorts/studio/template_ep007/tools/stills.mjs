// node stills.mjs OUT.jpg '[[t, "optional camHook js body (t,CAM)"],...]' [scale]
import { createRequire } from 'module'; const { chromium } = createRequire(import.meta.url)('playwright');
import http from 'http'; import fs from 'fs'; import path from 'path'; import { execFileSync } from 'child_process';
const [,, outp, items, sc] = process.argv; const here = '__DIR__/engine', nm = '__DIR__/engine/node_modules', work = process.env.WORK || '__DIR__/work';
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); const f = u === '/' ? path.join(here, process.env.PAGE || 'ep7.html') : u.startsWith('/node_modules/') ? path.join(nm, u.slice(14)) : null; if (!f) { r.writeHead(404); return r.end(); } fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, {'content-type': f.endsWith('.js') ? 'text/javascript' : 'text/html'}); r.end(d); }); }).listen(0);
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
p.on('pageerror', e => console.error('pageerror:', e.message));
await p.addInitScript(s => { window.PREVIEW_SCALE = s; }, +(sc || .5));
if (process.env.INIT) await p.addInitScript(process.env.INIT);
await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction('window.ready === true', null, {timeout: 90000});
await p.evaluate(pl => window.setPlan(pl), { story: JSON.parse(fs.readFileSync(work + '/story.json')), timeline: JSON.parse(fs.readFileSync(work + '/timeline.json')), hud: JSON.parse(fs.readFileSync(work + '/hud.json')), label: '' });
const L = (0, eval)(items), files = [];
for (const [i, it] of L.entries()) { const [t, hook] = Array.isArray(it) ? it : [it, null];
  const tt = typeof t === 'string' ? await p.evaluate(t) : t;
  const d = await p.evaluate(([t, h]) => { window.__camHook = h ? new Function('t', 'CAM', h) : null; return window.renderAt(t, .85); }, [tt, hook]);
  const f = `__DIR__/_s${i}.jpg`; fs.writeFileSync(f, Buffer.from(d.split(',')[1], 'base64')); files.push(f); console.log(i, tt); }
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', ...files.flatMap(f => ['-i', f]), '-filter_complex', files.map((_, i) => `[${i}]scale=360:-1[v${i}]`).join(';') + ';' + files.map((_, i) => `[v${i}]`).join('') + (files.length > 1 ? `hstack=${files.length}` : 'copy'), outp]);
await b.close(); srv.close();
