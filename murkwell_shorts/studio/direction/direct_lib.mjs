// shared start-up for the direction tools: serves a built episode page, loads its timeline and injects direct.js
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
export const here = path.dirname(new URL(import.meta.url).pathname);
export async function open(page, work, {scale, size = 300} = {}) {
  const nm = process.env.NODE_MODULES || path.join(path.dirname(page), 'node_modules'), { chromium } = createRequire(path.join(nm, '/'))('playwright');
  const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = u === '/' ? page : u.startsWith('/node_modules/') ? path.join(nm, u.slice(14)) : null;
    if (!f || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, {'content-type': f.endsWith('.js') ? 'text/javascript' : 'text/html'}); r.end(fs.readFileSync(f)); }).listen(0);
  const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader']}), p = await b.newPage({viewport: {width: size, height: size}}); p.on('pageerror', e => console.error('pageerror:', e.message));
  if (scale) await p.addInitScript(s => { window.PREVIEW_SCALE = s; }, scale);
  const cache = path.join(work, 'camcache.json'); if (fs.existsSync(cache)) await p.addInitScript(c => { window.CINE_CACHE = c; }, JSON.parse(fs.readFileSync(cache)));
  await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction('window.ready === true', null, {timeout: 90000});
  const tl = JSON.parse(fs.readFileSync(path.join(work, 'timeline.json'))); await p.evaluate(pl => window.setPlan(pl), {story: {}, timeline: tl, hud: {}, label: ''});
  await p.addScriptTag({content: fs.readFileSync(path.join(here, 'direct.js'), 'utf8')});
  return {p, tl, close: async () => { await b.close(); srv.close(); }}; }
// who speaks when: the clip's line name starts with the speaker's key (max_right -> Max); speakers.json maps other keys to character names
export function talkOf(tl, map) { return tl.clips.filter(c => c.kind === 'dia' || c.kind === 'dialogue').map(c => ({who: map[c.line] || map[c.line.split('_')[0]] || c.line.split('_')[0].replace(/^./, x => x.toUpperCase()), line: c.line, a: c.speech[0], b: c.speech[1]})); }
