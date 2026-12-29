// Regression tests for the choreography planner, shared holds, cloth, impact profiles and the scene that uses them (choreo.js, duet.js, cloth.js, impactart.js, duel5.js). node regress5.mjs
import { open } from './lab.mjs';
const T = [], ok = (n, c, d = '') => { T.push(!!c); console.log((c ? 'pass ' : 'FAIL ') + n + (d !== '' ? '  (' + d + ')' : '')); };
const { p, close } = await open('duel5.js', 'window.SCALE=.1');
const r = await p.evaluate(async () => {
  const { F, C3, K, N, BP, extra, cam } = DBG, o = { check: CHECK, feet: AUDIT_FEET, dur: DUR }, V3 = K.head().constructor;
  const sig = v => { F.pose(v, extra); return [K.w('hR'), K.w('fL'), N.head(), N.w('hL')].flatMap(q => q.toArray()).map(x => x.toFixed(6)).join(); };
  const a = sig(7.1); sig(2.2); sig(15); o.pure = a === sig(7.1); o.nan = 0; for (let v = 0; v < DUR; v += .05) if (/NaN/.test(sig(v))) o.nan++;
  o.mono = true; let last = -1e9; for (let v = 0; v < DUR; v += .01) { const t = F.story(v); if (t < last - 1e-9) o.mono = false; last = t; }
  o.stops = F.h.filter(h => h.P.stop).every(h => F.story(h.v + h.P.stop) - F.story(h.v) < h.P.stop * .12);
  o.snap = F.h.map(h => { const ch = F.f[h.by].ch, w = (h.limb.startsWith('hand') ? 'h' : 'f') + h.limb[4], at = t => { const s = F.state(h.by, t); s.face = null; ch.set(s); return ch.w(w); }, sp = (a, b) => at(a).distanceTo(at(b)) / (b - a); return { t: +h.v.toFixed(2), go: +sp(h.t - .07, h.t).toFixed(1), hold: +sp(h.t + .01, h.t + .05).toFixed(1) }; });
  // same picture twice, whatever was drawn in between
  const pic = v => renderAt(v, .6); const p1 = pic(8.36), p2 = pic(14.6); pic(3); o.same = p1 === pic(8.36) && p2 === pic(14.6);
  // lens shots: never inside a head, never jumping inside a shot, subject in frame
  o.lens = []; for (const s of C3.shots) if (s.lensPath) { let near = 9, jump = 0, out = 0, n = 0, pr = null; for (let v = s.va + .001; v < s.vb - .001; v += 1 / 30) { F.pose(v, extra); C3.apply(cam, v, null); for (const [c, k] of [[K, 'k'], [N, 'n']]) if (s.hide !== k) near = Math.min(near, c.head(.05).distanceTo(cam.position)); if (pr) jump = Math.max(jump, pr.distanceTo(cam.position)); pr = cam.position.clone(); const q = (s.on === 'k' ? K : N).head(.05).project(cam); n++; if (s.hide !== s.on && !s.focusAt && !s.hands && (Math.abs(q.x) > 1.05 || Math.abs(q.y) > 1.05)) out++; } o.lens.push({ name: s.name, near: +near.toFixed(2), jump: +jump.toFixed(2), out: +(out / n).toFixed(2) }); }
  // impact frames: only on the blows that earned them, and never more than a fifth of a second
  o.frames = 0; for (let v = 0; v < DUR; v += 1 / 30) if (F.frame(v)) o.frames++; o.framed = F.h.filter(h => h.P.frames).length;
  o.cadence = [0, 0, 0]; let pv = -1; for (let v = 0; v < DUR; v += 1 / 30) { const q = +sig(v).length; } BP.set(3); o.pillar = BP.parts.every(q => q.g.position.y < 1.2); BP.set(-1);
  const P = await import('./poses.js'); o.poses = Object.keys(P.K).length; o.timing = Object.keys(P.TIMING); o.touch = AUDIT_TOUCH(); o.flow = AUDIT_FLOW(); o.cloth = CLOTH; o.plan = PLAN; o.shots = C3.shots.length; const I = await import('./impactart.js'); o.kinds = Object.keys(I.KIND); return o; });
await close();
for (const h of r.check.hits) ok(`blow at ${h.t}s lands and is answered`, h.ok, `gap ${h.gap_cm} cm, answer after ${h.reaction_s}s`); for (const m of r.check.misses) ok(`dodge at ${m.t}s is clear and close`, m.ok, `${m.clearance_cm} cm`);
ok('planted feet of Kael stay planted', r.feet.k.worst_cm < 1.5, r.feet.k.worst_cm + ' cm'); ok('Ren only slides where he vanishes', Math.abs(r.feet.n.at - 11.93) < .3 || r.feet.n.worst_cm < 1.5, `${r.feet.n.worst_cm} cm at story ${r.feet.n.at}`);
for (const s of r.snap) { ok(`strike at ${s.t}s is fast, then held`, s.go > 3 && s.hold < s.go * .6, `${s.go} m/s in, ${s.hold} m/s after`); }
ok('no frame depends on the one before', r.pure); ok('the same moment gives the same picture', r.same); ok('no broken numbers', r.nan === 0); ok('time never runs backwards', r.mono); ok('time stops at contact', r.stops); ok('impact frames are rare', r.framed <= 3 && r.frames <= 15, `${r.framed} blows, ${r.frames} frames of ${Math.round(r.dur * 30)}`); ok('the broken pillar stays down', r.pillar); ok('pose library and timing profiles load', r.poses > 45 && r.timing.length >= 6, `${r.poses} poses, ${r.timing.join(' ')}`);
for (const l of r.lens) ok(`lens: ${l.name}`, l.near > .3 && l.jump < .6 && l.out < .35, `nearest head ${l.near} m, largest step ${l.jump} m, subject out of frame ${Math.round(l.out * 100)}%`);
for (const h of r.touch) ok(`hold at ${h.t0}: ${h.by} takes ${h.on}`, h.worst_cm < 10, `worst gap ${h.worst_cm} cm`);
for (const [k, f] of Object.entries(r.flow)) ok(`${k} exchange never returns to neutral`, f.neutral_resets === 0 && f.longest_still < .2, `${f.beats} beats in ${f.seconds}s, longest stillness ${f.longest_still}s`);
ok('every beat has an intention, an expectation and a consequence', r.plan.every(b => b.intent && b.expects && b.answer && b.result && b.opens), r.plan.length + ' beats'); ok('cloth never tears or falls through the floor', r.cloth.ok, JSON.stringify(r.cloth));
ok('eight impact profiles or more', r.kinds.length >= 8, r.kinds.join(' ')); ok('the connected exchange uses no powers', r.check.hits[0].t > 7, `first blow with an effect at ${r.check.hits[0].t}s`);
console.log(`${T.filter(Boolean).length} of ${T.length} pass`); process.exit(T.every(Boolean) ? 0 : 1);
