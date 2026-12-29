// Regression tests for the recorded-motion fight engine (mocap.js, impact.js timing, cine.js, props.js). node regress3.mjs   Exit code 1 if anything fails.
import { open } from './lab.mjs';
const T = [], ok = (n, c, d = '') => { T.push(!!c); console.log((c ? 'pass ' : 'FAIL ') + n + (d !== '' ? '  (' + d + ')' : '')); };
const { p, close } = await open('duel3.js', 'window.SCALE=.1');
const r = await p.evaluate(async () => {
  const { F, C3, K, N, BP, extra } = DBG, o = { check: CHECK, feet: AUDIT_FEET, dur: DUR };
  const sig = v => { F.pose(v, extra); return [K.w('hR'), K.w('fL'), N.head(), N.w('hL')].flatMap(q => q.toArray()).map(x => x.toFixed(6)).join(); };
  const a = sig(7.1); sig(2.2); sig(15); o.pure = a === sig(7.1); o.nan = 0; for (let v = 0; v < DUR; v += .05) if (/NaN/.test(sig(v))) o.nan++;
  o.mono = true; let last = -1e9; for (let v = 0; v < DUR; v += .01) { const t = F.story(v); if (t < last - 1e-9) o.mono = false; last = t; }
  // a strike must gather, cross the gap in a few frames and then hold: speed of the striking limb before, during and after contact
  o.snap = F.h.map(h => { const ch = F.f[h.by].ch, w = (h.limb.startsWith('hand') ? 'h' : 'f') + h.limb[4], at = t => { const s = F.state(h.by, t); s.face = null; ch.set(s); return ch.w(w); }, sp = (a, b) => at(a).distanceTo(at(b)) / (b - a); return { t: +h.v.toFixed(2), go: +sp(h.t - .07, h.t).toFixed(1), hold: +sp(h.t + .01, h.t + .05).toFixed(1) }; });
  // drawings: every contact is its own drawing, and a drawing never comes from the future
  o.contactDrawn = F.h.every(h => Math.abs(F.drawing(h.v, 15) - h.v) < 1e-6); o.past = true; for (let v = 0; v < DUR; v += 1 / 30) if (F.drawing(v, 15) > v + 1e-6 || v - F.drawing(v, 15) > .07) o.past = false;
  o.stops = F.h.every(h => { const e = h.v + h.P.stop; return F.story(e) - F.story(h.v) < h.P.stop * .12; });
  o.cam = AUDIT_CAM(); BP.set(3); o.pillar = BP.parts.every(q => q.g.position.y < 1.2); BP.set(-1); const uv = K.bones.head; o.lib = (await import('./mocap.js')).PERSONA; return o; });
await close();
for (const h of r.check.hits) ok(`blow at ${h.t}s lands and is answered`, h.ok, `gap ${h.gap_cm} cm, answer after ${h.reaction_s}s`); for (const m of r.check.misses) ok(`dodge at ${m.t}s is clear and close`, m.ok, `${m.clearance_cm} cm`);
for (const k in r.feet) ok(`planted feet of ${k} stay planted`, r.feet[k].worst_cm < 1.5, `worst ${r.feet[k].worst_cm} cm in a frame`);
for (const s of r.snap) ok(`strike at ${s.t}s is fast, then held`, s.go > 3 && s.hold < s.go * .6, `${s.go} m/s in, ${s.hold} m/s after`);
ok('no frame depends on the one before', r.pure); ok('no broken numbers', r.nan === 0); ok('time never runs backwards', r.mono); ok('time stops at contact', r.stops); ok('every contact gets its own drawing', r.contactDrawn); ok('held drawings are never older than two frames', r.past);
ok('both fighters fully in frame in shared shots', r.cam.bothPct > 95, r.cam.bothPct + '%'); ok('camera never crosses the line unprepared', r.cam.lineBreaks === 0); ok('pillar ends on the ground', r.pillar); ok('two fighting personalities exist', r.lib.instinct && r.lib.technique);
console.log(T.filter(Boolean).length + ' of ' + T.length + ' passed'); process.exit(T.every(Boolean) ? 0 : 1);
