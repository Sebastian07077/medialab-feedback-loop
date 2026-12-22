// Camera validator: samples every shot, evaluates framing (CINE.check) and camera motion, writes camqa.json + camqa.md
// usage: PAGE=ep4.html node camqa.mjs WORKDIR [--fps 10] [--from a] [--to b] [--out prefix]
import { createRequire } from 'module'; const { chromium } = createRequire((process.env.NODE_MODULES || '__DIR__/engine/node_modules') + '/')('playwright');
import http from 'http'; import fs from 'fs'; import path from 'path';
const [,, work, ...rest] = process.argv; const arg = k => { const i = rest.indexOf(k); return i >= 0 ? rest[i + 1] : null; };
const here = path.dirname(new URL(import.meta.url).pathname), nm = process.env.NODE_MODULES || '__DIR__/engine/node_modules';
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); const f = u === '/' ? path.join(here, process.env.PAGE || 'ep4.html') : u.startsWith('/node_modules/') ? path.join(nm, u.slice(14)) : null; if (!f) { console.error('404', u); r.writeHead(404); return r.end(); } fs.readFile(f, (e, d) => { if (e) { console.error('404f', f); r.writeHead(404); return r.end(); } r.writeHead(200, {'content-type': f.endsWith('.js') ? 'text/javascript' : 'text/html'}); r.end(d); }); }).listen(0);
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); const p = await b.newPage({ viewport: { width: 300, height: 300 } });
p.on('pageerror', e => console.error('pageerror:', e.message)); p.on('console', m => { if (m.type() === 'error') console.error('console:', m.text()); });
const camCacheP = path.join(work, 'camcache.json'); if (fs.existsSync(camCacheP)) await p.addInitScript(c => { window.CINE_CACHE = c; }, JSON.parse(fs.readFileSync(camCacheP)));   // solved cameras from earlier runs
await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction('window.ready === true', null, {timeout: 60000});
const tl = JSON.parse(fs.readFileSync(path.join(work, 'timeline.json')));
await p.evaluate(pl => window.setPlan(pl), { story: {}, timeline: tl, hud: {}, label: '' });
{ const nw = await p.evaluate(() => window.CINE && CINE.cacheNew ? CINE.cacheNew() : {}); if (Object.keys(nw).length) { const old = fs.existsSync(camCacheP) ? JSON.parse(fs.readFileSync(camCacheP)) : {}; fs.writeFileSync(camCacheP, JSON.stringify(Object.assign(old, nw))); console.error('camcache: +' + Object.keys(nw).length + ' solved cameras'); } }
const fps = +(arg('--fps') || 10), a = +(arg('--from') || 0), bb = +(arg('--to') || tl.duration), out = arg('--out') || path.join(work, 'camqa');
const shots = await p.evaluate(() => SHOTS.map((s, i) => ({i, a: s.a, b: s.b, scene: s.scene, set: s.set})));
const capOn = t => (tl.words || []).some(w => t >= w[1] - .1 && t <= w[2] + .4);
const rows = []; for (let f = Math.ceil(a * fps); f / fps < bb; f++) { const r = await p.evaluate(t => window.camStep(t), f / fps); if (r) { if (!capOn(r.t)) r.issues = r.issues.filter(i => i[0] !== 'face_in_caption_band'); rows.push(r); } }
await b.close(); srv.close();
// ---- per-shot aggregation + camera motion ----
const sev = {critical: 3, high: 2, info: 1}, report = [];
for (const sh of shots) { const R = rows.filter(r => r.shot === sh.i); if (!R.length) continue; const n = R.length, dur = sh.b - sh.a, cnt = {}, worst = {};
  R.forEach(r => r.issues.forEach(([c, s, d]) => { cnt[c] = (cnt[c] || 0) + 1; if (!worst[c] || sev[s] > sev[worst[c].s]) worst[c] = {s, d, t: r.t}; }));
  // motion: linear speed, angular speed of the view direction, acceleration (jerky moves), jumps inside a shot
  const mv = []; for (let k = 1; k < n; k++) { const dt = R[k].t - R[k - 1].t, d = Math.hypot(...R[k].cam.map((v, j) => v - R[k - 1].cam[j])), ang = Math.acos(Math.min(1, R[k].dir.reduce((s2, v, j) => s2 + v * R[k - 1].dir[j], 0))); mv.push({t: R[k].t, v: d / dt, w: ang / dt}); }
  const vmax = Math.max(0, ...mv.map(m => m.v)), wmax = Math.max(0, ...mv.map(m => m.w)); let amax = 0; for (let k = 1; k < mv.length; k++) amax = Math.max(amax, Math.abs(mv[k].v - mv[k - 1].v) / (mv[k].t - mv[k - 1].t));
  const issues = []; const frac = c => cnt[c] / n;
  // a framing problem counts when it lasts: >= 25% of the shot or >= 0.4 s
  Object.keys(cnt).forEach(c => { const w = worst[c], last = cnt[c] / fps; if (w.s === 'info') return; if (frac(c) >= .25 || last >= .4) issues.push({code: c, severity: w.s, share: +frac(c).toFixed(2), at: +w.t.toFixed(2), detail: w.d}); });
  if (wmax > 2.2) issues.push({code: 'camera_whip', severity: 'high', detail: `${wmax.toFixed(1)} rad/s`, at: +mv.find(m => m.w === wmax).t.toFixed(2)});
  if (vmax > 60 && dur > .5) issues.push({code: 'camera_jump', severity: 'critical', detail: `${vmax.toFixed(0)} m/s`, at: +mv.find(m => m.v === vmax).t.toFixed(2)});
  const subj = {}; R.forEach(r => { subj[r.subject || (r.wide ? '(wide)' : '(none)')] = (subj[r.subject || (r.wide ? '(wide)' : '(none)')] || 0) + 1; });
  report.push({shot: sh.i, scene: sh.scene, a: +sh.a.toFixed(2), b: +sh.b.toFixed(2), subject: Object.entries(subj).sort((x, y) => y[1] - x[1])[0][0], motion: {vmax: +vmax.toFixed(2), wmax: +wmax.toFixed(2), amax: +amax.toFixed(1)}, issues}); }
fs.writeFileSync(out + '.json', JSON.stringify({fps, from: a, to: bb, shots: report}, null, 1));
const md = ['| shot | time | scene | subject | issues |', '|---|---|---|---|---|', ...report.map(r => `| ${r.shot} | ${r.a}-${r.b} | ${r.scene} | ${r.subject} | ${r.issues.map(i => `**${i.severity}** ${i.code}${i.detail ? ' (' + i.detail + ')' : ''} @${i.at}`).join('<br>') || 'ok'} |`)];
fs.writeFileSync(out + '.md', md.join('\n') + '\n');
const tot = {critical: 0, high: 0}; report.forEach(r => r.issues.forEach(i => tot[i.severity] = (tot[i.severity] || 0) + 1));
console.log(JSON.stringify({shots: report.length, critical: tot.critical, high: tot.high, flagged: report.filter(r => r.issues.length).map(r => r.shot)}));
