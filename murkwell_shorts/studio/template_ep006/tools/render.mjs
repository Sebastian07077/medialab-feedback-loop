// usage: node render.mjs story.json workdir hud.json [--stills t1,t2] [--fps 30] [--label "text"]
// Serves this folder + node_modules (NODE_MODULES env or ./node_modules), renders 1080x1920 frames in headless Chromium.
import { createRequire } from 'module'; const { chromium } = createRequire(import.meta.url)('playwright');
import http from 'http'; import fs from 'fs'; import path from 'path'; import { spawn } from 'child_process';
const [,, storyP, work, hudP, ...rest] = process.argv;
const arg = k => { const i = rest.indexOf(k); return i >= 0 ? rest[i + 1] : null; };
const here = path.dirname(new URL(import.meta.url).pathname);
const nm = process.env.NODE_MODULES || path.join(here, 'node_modules');
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]);
  const f = u === '/' ? path.join(here, process.env.PAGE || 'page.html') : u.startsWith('/node_modules/') ? path.join(nm, u.slice(14)) : null;
  if (!f) { r.writeHead(404); return r.end(); }
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, {'content-type': f.endsWith('.js') ? 'text/javascript' : 'text/html'}); r.end(d); }); }).listen(0);
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
p.on('console', m => m.type() === 'error' && console.error('page:', m.text()));
p.on('pageerror', e => console.error('pageerror:', e.message));
if (arg('--scale')) await p.addInitScript(s => { window.PREVIEW_SCALE = s; }, +arg('--scale'));   // preview: 3D at a fraction of full size (storyboard / animatic)
const camCacheP = path.join(work, 'camcache.json'); if (fs.existsSync(camCacheP)) await p.addInitScript(c => { window.CINE_CACHE = c; }, JSON.parse(fs.readFileSync(camCacheP)));   // solved cameras from earlier runs
if (process.env.INIT) await p.addInitScript(process.env.INIT);
await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction('window.ready === true', null, {timeout: 60000});
const tl = JSON.parse(fs.readFileSync(path.join(work, 'timeline.json')));
await p.evaluate(pl => window.setPlan(pl), { story: JSON.parse(fs.readFileSync(storyP)), timeline: tl, hud: JSON.parse(fs.readFileSync(hudP)), label: arg('--label') });
{ const nw = await p.evaluate(() => window.CINE && CINE.cacheNew ? CINE.cacheNew() : {}); if (Object.keys(nw).length) { const old = fs.existsSync(camCacheP) ? JSON.parse(fs.readFileSync(camCacheP)) : {}; fs.writeFileSync(camCacheP, JSON.stringify(Object.assign(old, nw))); console.error('camcache: +' + Object.keys(nw).length + ' solved cameras'); } }
if (arg('--pre')) await p.evaluate(c => eval(c), arg('--pre'));
const toBuf = d => Buffer.from(d.split(',')[1], 'base64');
if (arg('--stills')) {
  for (const t of arg('--stills').split(',').map(Number)) { const t0 = Date.now(); fs.writeFileSync(path.join(work, `still_${t.toFixed(2)}.jpg`), toBuf(await p.evaluate(t => window.renderAt(t, .85), t))); console.log('still', t, Date.now() - t0, 'ms'); }
} else {
  const fps = +(arg('--fps') || 30), n = Math.ceil((+(arg('--to') || tl.duration)) * fps), f0 = Math.floor(+(arg('--from') || 0) * fps);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', path.join(work, arg('--out') || 'video_noaudio.mp4')], { stdio: ['pipe', 'inherit', 'inherit'] });
  // --warm T: pose every frame from T (a scene start) up to --from without drawing it, so gaze/turn smoothing has its history (E6-21) and a scene can be split across jobs
  if (arg('--warm')) for (let f = Math.floor(+arg('--warm') * fps); f < f0; f++) await p.evaluate(t => { const sh = SHOTS.find(s => t >= s.a && t < s.b); if (sh && sh.f && sh.ui !== 'logo') sh.f(t); }, f / fps);
  const t0 = Date.now();
  for (let f = f0; f < n; f++) {
    const buf = toBuf(await p.evaluate(t => window.renderAt(t, .9), f / fps));
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 150 === 0) console.log(`frame ${f}/${n} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  console.log('render_seconds', ((Date.now() - t0) / 1000).toFixed(1), 'frames', n);
}
await b.close(); srv.close();
