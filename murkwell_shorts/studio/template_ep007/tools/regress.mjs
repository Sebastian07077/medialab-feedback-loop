// Regression tests for the Murkwell engine + QC tools. Each test pins a defect that once shipped or nearly shipped.
// usage: PAGE=ep4.html NODE_MODULES=__DIR__/engine/node_modules node regress.mjs WORKDIR      (exit code 1 if any test fails)
// Uses WORKDIR/timeline.json and WORKDIR/camcache.json (solved cameras) so it runs in seconds.
import { createRequire } from 'module'; const { chromium } = createRequire((process.env.NODE_MODULES || '__DIR__/engine/node_modules') + '/')('playwright');
import http from 'http'; import fs from 'fs'; import path from 'path';
const [,, work] = process.argv;
const here = path.dirname(new URL(import.meta.url).pathname), nm = process.env.NODE_MODULES || '__DIR__/engine/node_modules';
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); const f = u === '/' ? path.join(here, process.env.PAGE || 'ep4.html') : u.startsWith('/node_modules/') ? path.join(nm, u.slice(14)) : null; if (!f) { r.writeHead(404); return r.end(); } fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, {'content-type': f.endsWith('.js') ? 'text/javascript' : 'text/html'}); r.end(d); }); }).listen(0);
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const open = async () => { const p = await b.newPage({ viewport: { width: 300, height: 300 } }); p.on('pageerror', e => console.error('pageerror:', e.message));
  const cp = path.join(work, 'camcache.json'); if (fs.existsSync(cp)) await p.addInitScript(c => { window.CINE_CACHE = c; }, JSON.parse(fs.readFileSync(cp)));
  await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction('window.ready === true', null, {timeout: 60000});
  await p.evaluate(pl => window.setPlan(pl), { story: {}, timeline: JSON.parse(fs.readFileSync(path.join(work, 'timeline.json'))), hud: {}, label: '' }); return p; };
const p = await open();
// helpers available to every test inside the page
await p.evaluate(() => { window.R = {
  rig: n => { let r; Object.values(SETS).forEach(S => S && S.traverse && S.traverse(x => { if (!r && x.name === n && x.userData.head) r = x; })); return r; },
  faceYaw: ch => { const f = CINE.info(ch).face; return Math.atan2(f.x, f.z); },
  wrap: a => Math.atan2(Math.sin(a), Math.cos(a)),
  qaRun: (a, bb, fps) => { QA.st.prev.clear(); QA.st.issues.length = 0; QA.st.frames = 0; for (const k in QA.st.counts) delete QA.st.counts[k]; for (let f = Math.round(a * fps); f < Math.round(bb * fps); f++) window.qaStep(f / fps); return QA.report(); },
  shotIndexAt: t => SHOTS.findIndex(s => t >= s.a && t < s.b) }; });
const tests = [
  // ---- validator ----
  ['D001 qa thresholds are rate-based: a standing performance at 6 fps raises no teleport/snap', `(() => { const r = R.qaRun(K.s3 + .2, K.crash - .1, 6); return {ok: !(r.counts.teleport || r.counts.snap_turn), got: r.counts}; })()`],
  ['D001 qa still catches a real snap at 30 fps (pre-fix young Mom snap would have shown here)', `(() => { const r = R.qaRun(17.9, 19.9, 30); return {ok: !(r.counts.snap_turn || r.counts.head_whip), got: r.counts}; })()`],
  // ---- camera validator catches the shipped v2 defects when given the old cameras ----
  ['D011 validator flags a close-up whose framing cuts through the face (the v2 Mom-TV crop)', `(() => { const t = 32.5, sh = SHOTS[R.shotIndexAt(t)]; sh.f(t); const s = SETS[sh.set]; s.updateMatrixWorld(true); const i = CINE.info(R.rig('Mom_mid')); const side = new THREE.Vector3(i.face.z, 0, -i.face.x);
     CAM.position.copy(i.eye.clone().addScaledVector(i.face, 1.4)); CAM.lookAt(i.eye.clone().addScaledVector(side, .42)); CAM.fov = 30; CAM.updateProjectionMatrix(); CAM.updateMatrixWorld(true);
     const r = CINE.check(s, CAM, {subj: ['Mom_mid']}); return {ok: r.issues.some(x => x[0] === 'face_cropped' || x[0] === 'head_cropped_side'), got: r.issues}; })()`],
  ['D002 validator flags a back-of-head close-up (camera placed behind Max5 at the denial)', `(() => { const t = 17.2, sh = SHOTS[R.shotIndexAt(t)]; sh.f(t); const s = SETS[sh.set]; s.updateMatrixWorld(true); const i = CINE.info(R.rig('Max5')); const pos = i.eye.clone().addScaledVector(i.face, -1.6); CAM.position.copy(pos); CAM.lookAt(i.eye); CAM.fov = 36; CAM.updateProjectionMatrix(); CAM.updateMatrixWorld(true);
     const r = CINE.check(s, CAM, {subj: ['Max5']}); return {ok: r.issues.some(x => x[0] === 'back_of_head'), got: r.issues}; })()`],
  ['D013 validator flags a face in the caption band', `(() => { const t = 51.5, sh = SHOTS[R.shotIndexAt(t)]; sh.f(t); const s = SETS[sh.set]; s.updateMatrixWorld(true); const i = CINE.info(R.rig('Ruler')); CAM.position.copy(i.eye.clone().addScaledVector(i.face, 2.2)); CAM.lookAt(i.eye.clone().add(new THREE.Vector3(0, .3, 0))); CAM.fov = 36; CAM.updateProjectionMatrix(); CAM.updateMatrixWorld(true);
     const r = CINE.check(s, CAM, {subj: ['Ruler'], captions: true}); return {ok: r.issues.some(x => x[0] === 'face_in_caption_band'), got: r.issues, eyeY: r.m.s0 && r.m.s0.eyeY}; })()`],
  ['D022 validator flags an over-the-shoulder where the shoulder fills the frame', `(() => { const t = 16.2, sh = SHOTS[R.shotIndexAt(t)]; sh.f(t); const s = SETS[sh.set]; s.updateMatrixWorld(true); const a = CINE.info(R.rig('Mom_young')), m = CINE.info(R.rig('Max5')); const d = m.eye.clone().sub(a.eye).setY(0).normalize(); CAM.position.copy(a.eye.clone().addScaledVector(d, -.35)); CAM.lookAt(m.eye); CAM.fov = 36; CAM.updateProjectionMatrix(); CAM.updateMatrixWorld(true);
     const r = CINE.check(s, CAM, {subj: ['Mom_young', 'Max5'], type: 'ots'}); return {ok: r.issues.some(x => x[0] === 'foreground_dominates' || x[0] === 'face_occluded'), got: r.issues}; })()`],
  // ---- cinematography library ----
  ['CINE close-up on a child and an adult: face readable, head 25-60% of frame height, no critical issue', `(() => { const out = []; for (const [t, n] of [[17.2, 'Max5'], [51.5, 'Ruler']]) { const sh = SHOTS[R.shotIndexAt(t)]; sh.f(t); const s = SETS[sh.set]; s.updateMatrixWorld(true); const b = CINE.shot(s, {type: 'cu', subj: R.rig(n)}); const h = b.ev.m.s0 ? b.ev.m.s0.head : 0; out.push({n, h, issues: b.ev.issues.map(i => i[0] + ':' + i[1])}); }
     return {ok: out.every(o => o.h > .25 && o.h < .6 && !o.issues.some(i => i.endsWith('critical'))), got: out}; })()`],
  ['D024 a child medium shot is never tighter than ~3.4 head heights', `(() => { const t = 14.5, sh = SHOTS[R.shotIndexAt(t)]; sh.f(t); const s = SETS[sh.set]; s.updateMatrixWorld(true); const b = CINE.shot(s, {type: 'ms', subj: R.rig('Max5')}); return {ok: b.ev.m.s0 && b.ev.m.s0.head < .34, got: b.ev.m.s0}; })()`],
  ['Solve cache: the same spec at the same time returns the same camera', `(() => { const sc = E3.SC.lie; const a = CINE.key(sc, 17.2, {type: 'cu', subj: R.rig('Max5')}), b2 = CINE.key(sc, 17.2, {type: 'cu', subj: R.rig('Max5')}); return {ok: JSON.stringify(a) === JSON.stringify(b2), got: [a, b2]}; })()`],
  // ---- performance systems ----
  ['D017 gaze: no 180-degree head flip when the look target passes behind (Max5, 17.9-19.9 s)', `(() => { let mx = 0, prev = null; const m = R.rig('Max5'); for (let t = 17.9; t < 19.85; t += 1 / 30) { camStep(t); const y = R.faceYaw(m); if (prev != null) mx = Math.max(mx, Math.abs(R.wrap(y - prev))); prev = y; } return {ok: mx < .35, got: +mx.toFixed(3)}; })()`],
  ['D025 departure: body yaw blends when a walk starts after a hold (young Mom, 18.1-18.6 s)', `(() => { let mx = 0, prev = null; const m = R.rig('Mom_young'); for (let t = 18.1; t < 18.6; t += 1 / 30) { camStep(t); const y = m.rotation.y; if (prev != null) mx = Math.max(mx, Math.abs(R.wrap(y - prev))); prev = y; } return {ok: mx < .2, got: +mx.toFixed(3)}; })()`],
  ['D018 prop hand-off: the returned wallet is visible while held (paradise)', `(() => { const w = E4.props.wallet, vis = o => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; }; const out = [K.s2 + 2.5, K.s2 + 3.0, K.s2 + 4.0].map(t => { camStep(t); return vis(w); }); return {ok: out.every(Boolean), got: out}; })()`],
  ['D040 pieta: Max across Mom\'s lap stays above the throne-room floor (torso, head and legs)', `(() => { let mn = 9; for (let t = K.pieta; t < K.end - .1; t += .5) { camStep(t); mn = Math.min(mn, E4.lowY(E4.maxL, E4.maxL.userData.arms || [])); } return {ok: mn > -.02, got: +mn.toFixed(3)}; })()`],
  ['D039 age card has its backing plate (legible over hair and white walls)', `(() => ({ok: [...document.scripts].some(x => x.textContent.includes('g.roundRect(W / 2 - 125')), got: 'plate'}))()`],
  ['D026 market: Max10 never walks through the boy before the cut', `(() => { const a = R.rig('Max10'), c = R.rig('ToyKid'); let mn = 9; for (let t = K.give; t < K.bed; t += 1 / 30) { camStep(t); mn = Math.min(mn, Math.hypot(a.position.x - c.position.x, a.position.z - c.position.z)); } return {ok: mn > .45, got: +mn.toFixed(2)}; })()`],
  ['Determinism: a frame posed directly equals the same frame reached by playing forward', `(() => { const t = 18.5, m = R.rig('Max5'), mo = R.rig('Mom_young'); camStep(t); const a = [R.faceYaw(m), mo.rotation.y, mo.userData.head.rotation.x]; for (let u = 16.5; u <= t + 1e-6; u += 1 / 30) camStep(u); camStep(t); const b2 = [R.faceYaw(m), mo.rotation.y, mo.userData.head.rotation.x]; return {ok: a.every((v, i) => Math.abs(v - b2[i]) < 1e-6), got: [a, b2]}; })()`],
  // ---- earlier shipped defects (v1 -> v2) ----
  ['D-v1 crowds are visible by default (crowd ts default was -50: hidden plaza)', `(() => { camStep(35.3); const s = SETS[SHOTS[R.shotIndexAt(35.3)].set]; let n = 0; s.traverse(x => { if (x.isInstancedMesh && x.visible && x.count > 100) n += x.count; }); return {ok: n > 1000, got: n}; })()`],
  ['D-v1 shared character state: the council-chair Ruler wears no crown (pose/state leak from the throne scene)', `(() => { camStep(40.0); const r = R.rig('Ruler'); return {ok: r.userData.crown && !r.userData.crown.visible, got: r.userData.crown && r.userData.crown.visible}; })()`],
];
let fail = 0; const rows = [];
for (const [name, code] of tests) { let r; try { r = await p.evaluate(code); } catch (e) { r = {ok: false, got: 'ERROR ' + e.message.split('\n')[0]}; }
  rows.push({name, ok: !!r.ok, got: r.got}); if (!r.ok) fail++; console.log(r.ok ? 'PASS' : 'FAIL', name, r.ok ? '' : JSON.stringify(r.got).slice(0, 300)); }
fs.writeFileSync(path.join(work, 'regress.json'), JSON.stringify({when: new Date().toISOString(), pass: rows.length - fail, fail, rows}, null, 1));
console.log(`\n${rows.length - fail}/${rows.length} passed`); await b.close(); srv.close(); process.exit(fail ? 1 : 0);
