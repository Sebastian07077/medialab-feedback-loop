// Per-shot framing measurements for any episode page that exposes camStep (Ep003 v2 onward).
// usage: PAGE=ep6.html node framing_stats.mjs WORKDIR --out stats.json [--fps 3] [--from a] [--to b]
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const here = path.dirname(new URL(import.meta.url).pathname), nm = process.env.NODE_MODULES || path.join(here, 'node_modules');
const { chromium } = createRequire(path.join(nm, '/'))('playwright');
const [,, work, ...rest] = process.argv, arg = k => { const i = rest.indexOf(k); return i >= 0 ? rest[i + 1] : null; };
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = u === '/' ? path.join(here, process.env.PAGE || 'ep6.html') : u.startsWith('/node_modules/') ? path.join(nm, u.slice(14)) : null;
  if (!f || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, {'content-type': f.endsWith('.js') ? 'text/javascript' : 'text/html'}); r.end(fs.readFileSync(f)); }).listen(0);
const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader']}), p = await b.newPage({viewport: {width: 300, height: 300}});
p.on('pageerror', e => console.error('pageerror:', e.message));
const cache = path.join(work, 'camcache.json'); if (fs.existsSync(cache)) await p.addInitScript(c => { window.CINE_CACHE = c; }, JSON.parse(fs.readFileSync(cache)));
await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction('window.ready === true', null, {timeout: 60000});
const tl = JSON.parse(fs.readFileSync(path.join(work, 'timeline.json')));
await p.evaluate(pl => window.setPlan(pl), {story: {}, timeline: tl, hud: {}, label: ''});
const shots = await p.evaluate(() => SHOTS.map((s, i) => ({i, a: s.a, b: s.b, scene: s.scene, ui: s.ui || null, insert: !!(s.qa && s.qa.insert)})));
const fps = +(arg('--fps') || 3), from = +(arg('--from') || 0), to = +(arg('--to') || tl.duration), rows = [];
for (let f = Math.ceil(from * fps); f / fps < to; f++) { const r = await p.evaluate(t => window.camStep(t), f / fps); if (r) rows.push({t: r.t, shot: r.shot, scene: r.scene, ui: r.ui || null, subject: r.subject, wide: r.wide, m: r.m, issues: r.issues, cam: r.cam, dir: r.dir}); }
// on-screen numbers, sampled finer so a number that flashes by is told apart from the running digits of a counter
const tagFps = 15, tags = [];
for (let f = Math.ceil(from * tagFps); f / tagFps < to; f++) { const r = await p.evaluate(t => window.tagStep ? window.tagStep(t).filter(x => x.a && x.a.x > 40 && x.a.x < 1040 && x.a.y > 0 && x.a.y < 1600).map(x => [x.name, String(x.text)]) : [], f / tagFps); tags.push({t: f / tagFps, on: r}); }
fs.writeFileSync(arg('--out'), JSON.stringify({fps, tagFps, duration: tl.duration, words: tl.words, shots, rows, tags})); console.log(rows.length, 'samples', shots.length, 'shots');
await b.close(); srv.close();
