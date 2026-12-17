// usage: node bench.mjs OUTDIR [--motion 1|2] [--label txt] [--stills 1.2,5,8] [--fps 30] [--from 0] [--to 10] [--out name.mp4]
// Serves bench.html + three (NODE_MODULES env or ../render/node_modules) and renders the 10 s benchmark headless.
import { createRequire } from 'module'; const { chromium } = createRequire(import.meta.url)('playwright');
import http from 'http'; import fs from 'fs'; import path from 'path'; import { spawn } from 'child_process';
const [,, outDir, ...rest] = process.argv; fs.mkdirSync(outDir, {recursive: true});
const arg = k => { const i = rest.indexOf(k); return i >= 0 ? rest[i + 1] : null; };
const here = path.dirname(new URL(import.meta.url).pathname);
const nm = process.env.NODE_MODULES || path.join(here, '../render/node_modules');
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]);
  const f = u === '/' ? path.join(here, arg('--page') || 'bench.html') : u.startsWith('/node_modules/') ? path.join(nm, u.slice(14)) : null;
  if (!f) { r.writeHead(404); return r.end(); }
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, {'content-type': f.endsWith('.js') ? 'text/javascript' : 'text/html'}); r.end(d); }); }).listen(0);
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
p.on('console', m => m.type() === 'error' && console.error('page:', m.text()));
p.on('pageerror', e => console.error('pageerror:', e.message));
await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction('window.ready === true', null, {timeout: 60000});
await p.evaluate(pl => window.setPlan(pl), { scene: arg('--scene') || 'ferry', motion: +(arg('--motion') || 1), look: +(arg('--look') || 1), label: arg('--label'), story: {scenes: []}, hud: {}, ...JSON.parse(arg('--plan') || '{}'), ...(arg('--planfile') ? JSON.parse(fs.readFileSync(arg('--planfile'))) : {}) });
const toBuf = d => Buffer.from(d.split(',')[1], 'base64');
if (arg('--stills')) {
  for (const t of arg('--stills').split(',').map(Number)) { const t0 = Date.now(); fs.writeFileSync(path.join(outDir, `still_${t.toFixed(2)}.jpg`), toBuf(await p.evaluate(t => window.renderAt(t, .9), t))); console.log('still', t, Date.now() - t0, 'ms'); }
  if (arg('--eval')) console.log('EVAL', await p.evaluate(arg('--eval')));
  if (arg('--dump-plan')) console.log('SHOT_PLAN', JSON.stringify(await p.evaluate(() => window.SHOT_PLAN)));
} else {
  const fps = +(arg('--fps') || 30), n = Math.round(+(arg('--to') || 10) * fps), f0 = Math.floor(+(arg('--from') || 0) * fps);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', path.join(outDir, arg('--out') || 'bench.mp4')], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let f = f0; f < n; f++) {
    const buf = toBuf(await p.evaluate(t => window.renderAt(t, .9), f / fps));
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 60 === 0) console.log(`frame ${f}/${n} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  console.log('render_seconds', ((Date.now() - t0) / 1000).toFixed(1), 'frames', n - f0, 'per_frame', ((Date.now() - t0) / 1000 / (n - f0)).toFixed(2));
}
await b.close(); srv.close();
