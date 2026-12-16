// usage: node qc.mjs story.json workdir hud.json  -> lists every frame (10 fps) where a character clips into geometry
import { createRequire } from 'module'; const { chromium } = createRequire(import.meta.url)('playwright');
import http from 'http'; import fs from 'fs'; import path from 'path';
const [,, storyP, work, hudP] = process.argv; const here = path.dirname(new URL(import.meta.url).pathname);
const nm = process.env.NODE_MODULES || path.join(here, 'node_modules');
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); const f = u === '/' ? path.join(here, process.env.PAGE || 'page.html') : u.startsWith('/node_modules/') ? path.join(nm, u.slice(14)) : null;
  if (!f) { r.writeHead(404); return r.end(); } fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, {'content-type': f.endsWith('.js') ? 'text/javascript' : 'text/html'}); r.end(d); }); }).listen(0);
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
p.on('pageerror', e => console.error('pageerror:', e.message));
await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction('window.ready === true');
const tl = JSON.parse(fs.readFileSync(path.join(work, 'timeline.json')));
await p.evaluate(pl => window.setPlan(pl), { story: JSON.parse(fs.readFileSync(storyP)), timeline: tl, hud: JSON.parse(fs.readFileSync(hudP)) });
const res = await p.evaluate(d => { const out = []; for (let t = 0; t < d; t += .1) { const b = window.qcAt(t); if (b.length) out.push([+t.toFixed(1), b]); } return out; }, tl.duration);
const bad = new Map(); res.forEach(([t, b]) => b.forEach(x => { if (!bad.has(x)) bad.set(x, []); bad.get(x).push(t); }));
for (const [k, ts] of bad) console.log(k.padEnd(28), `${ts.length} samples, ${ts[0]}s-${ts[ts.length - 1]}s`);
console.log(bad.size ? `QC FAIL: ${bad.size} clipping issues` : 'QC PASS: no clipping at 10 fps');
await b.close(); srv.close();
