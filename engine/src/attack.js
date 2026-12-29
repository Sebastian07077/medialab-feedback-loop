// One punch, five intensities, any fighter. A level changes the whole performance, not the speed of the arm:
// how long the body loads, how low it sinks, how far hips and trunk wind, how much ground it covers, how long it hangs in the blow and how open it is afterwards.
//   attack({ t: moment of contact, level: 1..5 (fractions allowed), style: 'instinct' | 'technique', side: 'R' | 'L', kind: 'straight' | 'hook', x, z, yaw }) -> keys for Fighter
// The timing follows one curve: slow gathering load, sudden strike, near still hold, a smaller burst out of it, long settling.
import { V, clamp, lerp } from './core.js'; import { pose } from './rig.js';
//                      1     2     3     4     5
export const LEVEL = {
  ant:    [ .12,  .24,  .40,  .58,  .84],   // seconds of load before the strike starts
  strike: [ .10,  .10,  .11,  .11,  .12],   // seconds from the end of the load to contact: always short, so contrast grows with the load
  hold:   [ .03,  .05,  .09,  .14,  .22],   // near still at full extension
  rec:    [ .18,  .28,  .44,  .66,  .98],   // until the guard is closed again
  sink:   [ .10,  .15,  .22,  .30,  .37],   // how deep the hips drop in the load
  back:   [ .02,  .05,  .10,  .15,  .20],   // weight onto the rear leg
  stance: [ .00,  .04,  .09,  .14,  .20],   // extra length between the feet
  hipW:   [ .40,  .62,  .90, 1.10, 1.28],   // hip wind, radians away from the target
  trunkW: [ .15,  .32,  .50,  .68,  .85],
  hipH:   [ .12,  .34,  .58,  .76,  .92],   // hip turn through the target
  trunkH: [ .28,  .44,  .62,  .76,  .88],
  drive:  [ .06,  .20,  .40,  .62,  .88],   // metres gained on the opponent
  reach:  [ .84,  .92, 1.06, 1.16, 1.24],   // fist in front of the hips
  over:   [ .00,  .12,  .35,  .60,  .85],   // how far the body is carried past the blow
  open:   [ .05,  .25,  .55,  .85, 1.00] }; // what the other hand gives up
const at = (k, l) => { const a = LEVEL[k], q = clamp(l, 1, 5) - 1, i = Math.min(3, Math.floor(q)); return lerp(a[i], a[i + 1], q - i); };
// how a person throws the same blow
export const FIGHTERS = {
  instinct:  { ant: 1.10, sink: 1.12, wind: 1.12, drive: 1.18, over: 1.45, rec: 1.25, open: 1.15, lean: .10, wide: .10, snap: 2.4, guard: 'brawl',   faces: ['focus', 'effort', 'effort', 'fury', 'fury'] },     // Kael: everything he has, and then too much
  technique: { ant: .72,  sink: .72,  wind: .72,  drive: .92,  over: .18,  rec: .58,  open: .35, lean: -.02, wide: 0, snap: 2.3, guard: 'precise', faces: ['calm', 'calm', 'focus', 'focus', 'effort'] } };   // Ren: a short coil, a straight line, already back
export const mirror = p => { const n = a => a && [-a[0], ...a.slice(1)], r = a => a && [a[0], -(a[1] || 0), -(a[2] || 0)], f = a => a && [-a[0], a[1], a[2], -(a[3] || 0), a[4] || 0], q = pose(p); return { ...q, hp: n(q.hp), hr: r(q.hr), sr: r(q.sr), hd: r(q.hd), lh: n(q.rh), rh: n(q.lh), le: n(q.re), re: n(q.le), lw: r(q.rw), rw: r(q.lw), lg: q.rg, rg: q.lg, lf: f(q.rf), rf: f(q.lf), lk: n(q.rk), rk: n(q.lk) }; };
export const timing = (level, style = 'instinct') => { const S = FIGHTERS[style]; return { ant: at('ant', level) * S.ant, strike: at('strike', level), hold: at('hold', level), rec: at('rec', level) * S.rec }; };
export function attack(o) { const S = FIGHTERS[o.style || 'instinct'], L = o.level, q = (k, m = 1) => at(k, L) * m, T = timing(L, o.style), hook = o.kind === 'hook', st = q('stance'), sk = q('sink', S.sink), hw = Math.min(1.35, q('hipW', S.wind)), tw = q('trunkW', S.wind), hh = q('hipH'), th = q('trunkH'), ov = q('over', S.over), op = clamp(q('open', S.open)), y = o.height ?? 1.16;
  // lead: a blow from the front hand. the arms and trunk mirror, the feet stay where they are
  const side = o.side || 'R', flip = p => { if (side !== 'L') return pose(p); const m = mirror(p), a = pose(p); return o.lead ? { ...m, lf: [a.lf[0], a.lf[1], a.lf[2], a.lf[3] - .35 * (p === hit || p === past), a.lf[4]], rf: a.rf } : m; }, dir = V(Math.sin(o.yaw), 0, Math.cos(o.yaw)), go = d => ({ x: o.x - dir.x * d, z: o.z - dir.z * d, yaw: o.yaw }), D = o.drive ?? q('drive', S.drive);
  // written for the right hand, left foot in front. x, z are where the body stands at contact
  const feet = (a, h = .1) => ({ lf: [.13 + S.wide * .3, 0, .28 + st * .7 + a, .1, 0], rf: [-.16 - S.wide * .3, 0, -.28 - st, -.75, h] });
  const wind = { hp: [-.02, -sk, -q('back')], hr: [.03 + sk * .3, -hw, 0], sr: [.10 + sk * .55 + S.lean * .5, -tw, .06], hd: [-.03 - sk * .15, hw + tw * .8, 0], rh: hook ? [-.44 - .1 * op, 1.20, -.02 - .14 * op] : [-.30 - .16 * op, lerp(1.16, 1.02, op), lerp(.10, -.32, op)], lh: [.14 + .06 * op, lerp(1.28, 1.06, op), .40], lg: 1, rg: 1, le: [.6, -.9, -.1], re: [-1, -.2 - .3 * op, -.5], ...feet(0, .15 + sk) };
  const hit = { hp: [.02, -sk * .62 - .03, .12 + .26 * (D / .9) + S.lean], hr: [.05 + sk * .4, hh, .03], sr: [.10 + sk * .5 + S.lean, th, 0], hd: [-.06 - sk * .55 - S.lean * .5, -(hh + th) * .84, 0], rh: hook ? [.16, y + .06, q('reach') * .72] : [.0, y, q('reach')], lh: [lerp(.16, .28, op), lerp(1.26, .84, op), lerp(.26, -.02, op)], lg: 1, rg: 1, le: [.6, -.6, -.7], re: hook ? [-1, .15, 0] : [-1, -.35, 0], ...feet(.06 + st * .4, .45 + sk) };
  const still = { ...hit, hp: [hit.hp[0], hit.hp[1] - .012, hit.hp[2] + .022], hr: [hit.hr[0], hh + .04, .03], sr: [hit.sr[0] + .03, th + .04, 0] };
  const past = { ...hit, hp: [.02 + .06 * ov, -sk * .62 - .03 - .03 * ov, hit.hp[2] + .06 * ov], hr: [.05 + sk * .4 + .06 * ov, hh + .22 * ov, .05 * ov], sr: [hit.sr[0] + .16 * ov, th + .16 * ov, .08 * ov], hd: [hit.hd[0] - .08 * ov, -(hh + th) * .84 - .10 * ov, .06 * ov], rh: [lerp(-.06, .40, clamp(ov)), y - .06 - .20 * ov, lerp(.62, .66, clamp(ov))] };
  const k = []; if (!o.chain) k.push({ t: o.t - T.strike - T.ant, d: .12, p: o.from || flip(S.guard), ...go(D) });
  k.push({ t: o.t - T.strike - T.ant * .28, d: T.ant * .72, ez: 'load', p: flip({ ...wind }), ...go(D) }, { t: o.t - T.strike, d: T.ant * .28, ez: 'load', p: flip({ ...wind, hp: [-.02, -sk - .025, -q('back') + .05], hr: [wind.hr[0], -hw - .06, 0] }), ...go(D * .86) });
  k.push({ t: o.t, d: T.strike, ez: 'strike', p: flip(hit), ...go(0), snap: S.snap, grip: T.hold }, { t: o.t + T.hold, d: T.hold, p: flip(still), ...go(0) });
  if (!o.cut) { if (ov > .15) k.push({ t: o.t + T.hold + T.rec * .34, d: T.rec * .32, ez: 'react', p: flip(past), ...go(-.05 * ov) }); k.push({ t: o.t + T.hold + T.rec, d: T.rec * (ov > .15 ? .60 : .92), ez: 'settle', p: o.to || flip(S.guard), ...go(0) }); }
  k.face = S.faces[Math.round(clamp(L, 1, 5)) - 1]; k.T = T; k.D = D; return k; }
