// Storyboard / review sheet: renders preview frames for every shot (or a time range) and writes a labelled contact sheet.
// usage: PAGE=ep4.html node storyboard.mjs WORKDIR [--scale .33] [--per 1|3] [--from a --to b] [--shots 7,8,9] [--out board] [--camqa camqa.json]
// Frames come from the real renderer (same scenes, cameras, grade, captions are NOT burned in); camqa verdicts are printed under each frame.
import { createRequire } from 'module'; const { chromium } = createRequire((process.env.NODE_MODULES || '__DIR__/engine/node_modules') + '/')('playwright');
import http from 'http'; import fs from 'fs'; import path from 'path'; import { execFileSync } from 'child_process';
const [,, work, ...rest] = process.argv; const arg = k => { const i = rest.indexOf(k); return i >= 0 ? rest[i + 1] : null; };
const here = path.dirname(new URL(import.meta.url).pathname), nm = process.env.NODE_MODULES || '__DIR__/engine/node_modules';
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); const f = u === '/' ? path.join(here, process.env.PAGE || 'ep4.html') : u.startsWith('/node_modules/') ? path.join(nm, u.slice(14)) : null; if (!f) { r.writeHead(404); return r.end(); } fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, {'content-type': f.endsWith('.js') ? 'text/javascript' : 'text/html'}); r.end(d); }); }).listen(0);
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
p.on('pageerror', e => console.error('pageerror:', e.message));
await p.addInitScript(s => { window.PREVIEW_SCALE = s; }, +(arg('--scale') || .33));
const camCacheP = path.join(work, 'camcache.json'); if (fs.existsSync(camCacheP)) await p.addInitScript(c => { window.CINE_CACHE = c; }, JSON.parse(fs.readFileSync(camCacheP)));
await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction('window.ready === true', null, {timeout: 60000});
const tl = JSON.parse(fs.readFileSync(path.join(work, 'timeline.json')));
await p.evaluate(pl => window.setPlan(pl), { story: {}, timeline: tl, hud: {}, label: '' });
const shots = await p.evaluate(() => SHOTS.map((s, i) => ({i, a: s.a, b: s.b, scene: s.scene, intent: s.qa || {}})));
const qa = arg('--camqa') && fs.existsSync(arg('--camqa')) ? JSON.parse(fs.readFileSync(arg('--camqa'))).shots : [];
const from = +(arg('--from') ?? 0), to = +(arg('--to') ?? 1e9), only = arg('--shots') ? arg('--shots').split(',').map(Number) : null, per = +(arg('--per') || 1);
const out = path.join(work, arg('--out') || 'board'); fs.mkdirSync(out, {recursive: true}); const items = [];
for (const s of shots) { if (only ? !only.includes(s.i) : (s.b <= from || s.a >= to)) continue;
  const ts = per === 3 ? [s.a + .04, (s.a + s.b) / 2, s.b - .06] : [(s.a + s.b) / 2];
  for (const t of ts) { const f = path.join(out, `s${String(s.i).padStart(2, '0')}_${t.toFixed(2)}.jpg`); const d = await p.evaluate(t => window.renderAt(t, .8), t); fs.writeFileSync(f, Buffer.from(d.split(',')[1], 'base64'));
    const q = qa.find(r => r.shot === s.i); items.push({file: f, shot: s.i, t: +t.toFixed(2), scene: s.scene, type: s.intent.type || '', subj: (s.intent.subj || []).join('+'), issues: q ? q.issues.map(x => `${x.severity} ${x.code}${x.detail ? " (" + x.detail + ")" : ""}`) : []}); }
  process.stderr.write('.'); }
fs.writeFileSync(path.join(out, 'index.json'), JSON.stringify(items, null, 1));
execFileSync('python3', [path.join(here, 'sheet_board.py'), path.join(out, 'index.json'), path.join(work, (arg('--out') || 'board') + '.jpg')], {stdio: 'inherit'});
await b.close(); srv.close(); console.log('\nboard:', path.join(work, (arg('--out') || 'board') + '.jpg'), items.length, 'frames');
