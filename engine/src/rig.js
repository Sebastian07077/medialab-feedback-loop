// Skeleton: poses are hands, feet and spine; elbows and knees are solved. Feet are pinned to world marks and step with a lift.
import { THREE, V, clamp, lerp, E, key, mats, Part, loft, sph, rbox, lock, toon, outline } from './core.js';
import { Face, ex, exTrack, N0, blink } from './face.js';
const Q = (a) => new THREE.Quaternion().setFromEuler(new THREE.Euler(a[0], a[1], a[2] || 0, 'YXZ'));
// ---------- poses. +x is the character's left, +z forward. hands and feet in metres for a 1.7 m body ----------
export const P0 = { hp: [0, .035, 0], hr: [0, 0, 0], sr: [0, 0, 0], hd: [0, 0, 0], lh: [.245, .80, .06], rh: [-.245, .80, .06], le: [.6, -.2, -1], re: [-.6, -.2, -1], lf: [.11, 0, .02, .16, 0], rf: [-.11, 0, -.02, -.16, 0], lk: [.12, 0, 1], rk: [-.12, 0, 1], lg: .35, rg: .35, lw: [0, -1.25, 0], rw: [0, 1.25, 0], sh: 0 };
export const PO = {
  stand: {}, proud: { sr: [-.06, 0, 0], hd: [-.05, 0, 0], lh: [.29, .82, .02], rh: [-.29, .82, .02], sh: -.02 },
  shy: { hp: [0, -.01, 0], sr: [.10, 0, 0], hd: [.18, 0, 0], sh: .025, lh: [.20, .84, .12], rh: [-.20, .86, .14], lf: [.08, 0, .02, .05, 0], rf: [-.08, 0, -.02, -.05, 0] },
  lookhand: { sr: [.12, .05, 0], hd: [.46, -.12, 0], lh: [.24, .84, .06], rh: [-.10, 1.10, .30], rg: 0, rw: [0, 1.5, 0], sh: .01 },
  touch: { hp: [0, -.01, .05], sr: [.06, .22, 0], hd: [-.08, -.12, 0], rh: [-.10, 1.36, .56], rg: 0, rw: [1.25, 0, 0], lh: [.27, .82, -.02], rf: [-.12, 0, .14, -.1, 0], lf: [.12, 0, -.14, .3, 0] },
  armsup: { hp: [0, .02, 0], sr: [-.14, 0, 0], hd: [-.22, 0, 0], lh: [.42, 1.98, .02], rh: [-.42, 1.98, .02], lg: 1, rg: 1, le: [1, 0, -.4], re: [-1, 0, -.4] },
  guard: { hp: [0, -.09, 0], hr: [0, -.55, 0], sr: [.12, -.12, 0], hd: [.02, .62, 0], lh: [.10, 1.33, .36], rh: [-.14, 1.24, .20], lg: 1, rg: 1, le: [.5, -1, -.1], re: [-.7, -1, -.2], lf: [.10, 0, .26, .15, 0], rf: [-.16, 0, -.26, -.9, .25], sh: .02 },
  rookie: { hp: [0, -.06, -.03], hr: [0, -.3, 0], sr: [.02, 0, .04], hd: [.02, .3, 0], lh: [.16, 1.22, .30], rh: [-.18, 1.12, .22], lg: 1, rg: 1, lf: [.14, 0, .14, .1, 0], rf: [-.14, 0, -.14, -.5, 0], sh: .035 },
  block: { hp: [0, -.14, -.04], hr: [0, -.4, 0], sr: [.2, 0, 0], hd: [.22, .3, 0], lh: [.02, 1.45, .30], rh: [-.10, 1.38, .26], lg: 1, rg: 1, le: [.6, -1, .1], re: [-.6, -1, .1], lf: [.14, 0, .22, .1, 0], rf: [-.16, 0, -.28, -.8, .2], sh: .05 },
  windR: { hp: [0, -.12, -.10], hr: [0, -1.0, 0], sr: [.06, -.5, .06], hd: [0, 1.4, 0], lh: [.16, 1.36, .34], rh: [-.36, 1.22, -.22], lg: 1, rg: 1, re: [-1, -.2, -.4], lf: [.10, 0, .24, .1, 0], rf: [-.16, 0, -.34, -1.0, .1] },
  hitR: { hp: [0, -.16, .20], hr: [.04, .55, 0], sr: [.18, .55, 0], hd: [-.08, -.95, 0], rh: [-.02, 1.34, .84], lh: [.26, 1.16, .0], lg: 1, rg: 1, re: [-1, -.4, 0], lf: [.12, 0, .38, .1, 0], rf: [-.14, 0, -.38, -.6, .75] },
  follR: { hp: [0, -.2, .26], hr: [.08, .9, .04], sr: [.26, .62, 0], hd: [-.12, -1.2, 0], rh: [.20, 1.16, .70], lh: [.32, 1.1, -.12], lg: 1, rg: 1, re: [-1, -.4, 0], lf: [.12, 0, .38, .1, 0], rf: [-.14, 0, -.34, -.5, .8] },
  kickwind: { hp: [0, -.05, 0], hr: [0, -.7, 0], sr: [.05, -.3, 0], hd: [0, .9, 0], lh: [.18, 1.30, .28], rh: [-.32, 1.2, .06], lg: 1, rg: 1, rf: [-.12, .55, .10, -.4, .6], rk: [-.3, .5, 1], lf: [.06, 0, .06, .7, 0] },
  kick: { hp: [.04, .02, .06], hr: [-.12, .7, -.30], sr: [-.16, .2, .22], hd: [.1, -.7, .1], lh: [.34, 1.24, .06], rh: [-.30, 1.02, -.16], lg: 1, rg: 1, rf: [-.02, 1.06, .86, 1.2, .3], rk: [-1, .5, .6], lf: [.06, 0, .06, 1.5, 0] },
  throwwind: { hp: [0, -.06, -.08], hr: [0, -.8, 0], sr: [-.05, -.45, .05], hd: [0, 1.15, 0], rh: [-.46, 1.42, -.26], lh: [.22, 1.36, .42], rg: .6, lg: 0, re: [-1, -.2, -.3], lf: [.1, 0, .24, .1, 0], rf: [-.16, 0, -.28, -.9, 0] },
  throw: { hp: [0, -.1, .14], hr: [0, .45, 0], sr: [.2, .5, 0], hd: [-.05, -.85, 0], rh: [-.10, 1.22, .72], lh: [.36, 1.05, -.10], rg: 0, lg: .6, re: [-1, -.3, 0], lf: [.12, 0, .36, .1, 0], rf: [-.14, 0, -.3, -.6, .5] },
  recoil: { hp: [0, -.06, -.12], hr: [-.10, .1, 0], sr: [-.26, .05, .05], hd: [-.12, 0, .06], lh: [.34, 1.24, .36], rh: [-.36, 1.30, .30], lg: 0, rg: 0, lf: [.13, 0, .10, .2, 0], rf: [-.12, 0, -.3, -.4, .2], sh: .04 },
  headhit: { hp: [0, -.10, -.16], hr: [-.18, .25, .08], sr: [-.34, .3, .12], hd: [-.5, .4, .2], lh: [.44, 1.12, .20], rh: [-.40, 1.20, .26], lg: .2, rg: .2, lf: [.12, 0, .18, .2, 0], rf: [-.12, 0, -.32, -.4, .4] },
  gut: { hp: [0, -.12, -.20], hr: [.22, 0, 0], sr: [.5, 0, 0], hd: [-.28, 0, 0], lh: [.14, 1.02, .38], rh: [-.16, 1.05, .36], lg: .8, rg: .8, lf: [.13, 0, .12, .2, 0], rf: [-.13, 0, -.24, -.3, .3], sh: .05 },
  air: { hp: [0, -.18, -.1], hr: [-.75, .1, 0], sr: [.34, 0, 0], hd: [.38, 0, 0], lh: [.42, 1.12, .62], rh: [-.42, 1.16, .58], lg: 0, rg: 0, lf: [.14, .30, .72, .2, -.7], rf: [-.14, .22, .64, -.2, -.6] },
  sit: { hp: [0, -.76, -.10], hr: [-.42, 0, 0], sr: [.16, 0, 0], hd: [.18, 0, 0], lh: [.36, .06, -.42], rh: [-.36, .06, -.42], lg: 0, rg: 0, lw: [1.2, 0, 0], rw: [1.2, 0, 0], le: [.8, .4, -1], re: [-.8, .4, -1], lf: [.20, 0, .58, .3, -.2], rf: [-.17, 0, .46, -.2, 0], sh: .06 },
  prone: { hp: [0, -.74, 0], hr: [1.40, 0, 0], sr: [-.30, 0, 0], hd: [-.7, 0, 0], lh: [.26, .05, .66], rh: [-.24, .05, .72], lg: 0, rg: .2, le: [1, .5, 0], re: [-1, .5, 0], lf: [.12, .05, -.86, .1, 1.3], rf: [-.12, .05, -.86, -.1, 1.3], lk: [.2, -1, 0], rk: [-.2, -1, 0] },
  knee: { hp: [0, -.46, -.02], hr: [.12, 0, 0], sr: [.34, 0, 0], hd: [.24, 0, 0], lh: [.20, .52, .30], rh: [-.26, .42, .34], lg: .5, rg: 1, lf: [.13, 0, .30, .1, 0], rf: [-.12, .07, -.36, -.1, 1.25], rk: [-.1, -1, .4], sh: .05 },
  kneegrip: { hp: [0, -.46, -.02], hr: [.18, -.1, 0], sr: [.48, 0, .05], hd: [.30, .1, 0], lh: [-.20, .74, .34], rh: [-.20, .46, .42], lg: .9, rg: 1, lf: [.13, 0, .30, .1, 0], rf: [-.12, .07, -.36, -.1, 1.25], rk: [-.1, -1, .4], sh: .07 },
  shield: { hp: [0, -.14, .02], hr: [0, -.15, 0], sr: [.05, 0, 0], hd: [.02, .12, 0], lh: [.46, 1.22, .40], rh: [-.50, 1.10, .20], lg: 0, rg: 1, le: [.8, -.6, 0], re: [-.9, -.4, -.3], lf: [.22, 0, .18, .3, 0], rf: [-.22, 0, -.22, -.6, 0] },
  behind: { sr: [-.04, 0, 0], hd: [.04, 0, 0], lh: [.07, .92, -.20], rh: [-.07, .92, -.20], le: [1, .2, -.5], re: [-1, .2, -.5], sh: -.01 },
  rail: { hp: [0, -.03, .10], hr: [.10, 0, 0], sr: [.28, 0, 0], hd: [.10, 0, 0], lh: [.30, 1.02, .46], rh: [-.30, 1.02, .46], lg: .8, rg: .8, le: [1, -.3, -.4], re: [-1, -.3, -.4] },
  ready: { hp: [0, -.10, .04], hr: [0, -.35, 0], sr: [.14, 0, 0], hd: [0, .35, 0], lh: [.36, .96, .16], rh: [-.38, .98, .12], lg: .1, rg: .1, le: [1, -.2, -.6], re: [-1, -.2, -.6], lf: [.18, 0, .22, .2, 0], rf: [-.2, 0, -.22, -.7, .1] },
  slashwind: { hp: [0, -.12, -.06], hr: [0, -.9, 0], sr: [-.05, -.5, 0], hd: [0, 1.25, 0], rh: [-.34, 1.62, -.24], lh: [-.12, 1.56, -.08], lg: 1, rg: 1, re: [-1, .3, 0], lf: [.12, 0, .30, .1, 0], rf: [-.18, 0, -.32, -1, .1] },
  slash: { hp: [0, -.24, .24], hr: [.14, .7, 0], sr: [.4, .5, 0], hd: [-.2, -.9, 0], rh: [.22, .72, .62], lh: [.34, .82, .46], lg: 1, rg: 1, re: [-1, 0, 0], lf: [.14, 0, .46, .1, 0], rf: [-.16, 0, -.4, -.7, .7] },
  point: { sr: [0, .25, 0], hd: [-.06, -.2, 0], rh: [-.16, 1.44, .56], rg: .7, rw: [0, 0, 0], lh: [.24, 1.04, .22], lg: .5 },
  laughA: { hp: [0, -.04, 0], sr: [.34, .1, 0], hd: [-.12, 0, .1], lh: [.05, 1.02, .24], rh: [-.12, 1.06, .24], lg: .5, rg: .5 }, laughB: { sr: [-.16, -.1, 0], hd: [-.26, 0, -.08], lh: [.12, 1.12, .24], rh: [-.30, 1.30, .36], lg: .4, rg: .3 },
  trapped: { hp: [0, -.76, 0], hr: [1.42, 0, 0], sr: [-.72, 0, 0], hd: [-.90, 0, 0], lh: [.24, .05, .62], rh: [-.18, .22, .82], lg: .2, rg: 0, le: [1, .5, 0], re: [-1, .5, 0], lf: [.12, .05, -.8, .1, 1.3], rf: [-.12, .05, -.8, -.1, 1.3], lk: [.2, -1, 0], rk: [-.2, -1, 0] },
};
export const pose = (n, o) => ({ ...P0, ...(typeof n === 'string' ? PO[n] : n), ...(o || {}) });
const NUM = ['lg', 'rg', 'sh'], ARR = ['hp', 'hr', 'sr', 'hd', 'lh', 'rh', 'le', 're', 'lf', 'rf', 'lk', 'rk', 'lw', 'rw'];
// hips lead, spine follows, hands and head trail: overlap instead of a whole body moving in one block
const LAG = { hp: 0, hr: 0, lf: 0, rf: .05, sr: .10, lh: .16, rh: .16, hd: .20 };
export function blend(a, b, u, o = {}) { const r = {}, ez = o.ez || E.io, ov = o.over ?? 1; const uu = k => ez(clamp((u - (LAG[k] || 0) * ov * .6) / (1 - .2 * ov * .6))); for (const k of NUM) r[k] = lerp(a[k], b[k], ez(u)); for (const k of ARR) { const q = uu(k); r[k] = a[k].map((v, i) => lerp(v, b[k][i], q)); }
  for (const k of ['lf', 'rf']) { const d = Math.hypot(b[k][0] - a[k][0], b[k][2] - a[k][2]); if (d > .03 && a[k][1] < .02 && b[k][1] < .02) r[k][1] += Math.min(.14, d * .35) * Math.sin(Math.PI * clamp(uu(k))); }
  // arcs: hands travel on a curve, never a straight line
  if (o.arc) for (const k of ['lh', 'rh']) { const q = Math.sin(Math.PI * uu(k)); r[k][1] += o.arc * q * .12; } return r; }
export function poseTrack(t, tr) { let i = 0; while (i < tr.length - 1 && t >= tr[i + 1][0]) i++; const A = tr[i], B = tr[i + 1]; const a = pose(A[1], A[4]); if (!B) return a; const d = B[2] ?? .3, t0 = B[0] - d; /* arrive at key time */ if (t <= t0) return a; return blend(a, pose(B[1], B[4]), clamp((t - t0) / d), B[3] ? (typeof B[3] === 'function' ? { ez: B[3] } : B[3]) : {}); }

const UP = V(0, 1, 0), tA = V(), tB = V(), tC = V(), M = new THREE.Matrix4();
function aim(obj, from, to, fwd) { const y = tA.copy(from).sub(to).normalize(); const z = tB.copy(fwd).addScaledVector(y, -fwd.dot(y)); if (z.lengthSq() < 1e-6) z.set(0, 0, 1); z.normalize(); const x = tC.crossVectors(y, z); M.makeBasis(x, y, z); obj.quaternion.setFromRotationMatrix(M); obj.position.copy(from); }
function ik(a, c, l1, l2, pole) { const d = c.clone().sub(a); let L = d.length(); const mx = (l1 + l2) * .999; if (L > mx) { d.multiplyScalar(mx / L); c.copy(a).add(d); L = mx; } if (L < Math.abs(l1 - l2) + .01) { L = Math.abs(l1 - l2) + .01; } const n = d.clone().normalize(), x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)); const p = pole.clone().addScaledVector(n, -pole.dot(n)); if (p.lengthSq() < 1e-6) p.set(0, 0, 1).addScaledVector(n, -n.z); p.normalize(); return a.clone().addScaledVector(n, x).addScaledVector(p, h); }

export class Char {
  constructor(d) { this.d = d; const s = this.s = d.h / 1.72, b = this.b = { sw: .185, hw: .092, ua: .275, fa: .255, th: .44, sh: .43, hy: .93, ...(d.b || {}) }; this.root = new THREE.Group(); this.root.scale.setScalar(s); this.m = mats({ w: d.ol || 2.2 }); this.face = d.face ? new Face(d.face) : null; this.bones = {}; const M = this.m;
    const fm = this.face ? (() => { const t = toon({ map: this.face.t, flash: M.flash, rim: .9 }); return { toon: t, ol: M.ol }; })() : null;
    for (const k of ['hips', 'chest', 'neck', 'head', 'uaL', 'uaR', 'faL', 'faR', 'fistL', 'fistR', 'openL', 'openR', 'thL', 'thR', 'shL', 'shR', 'ftL', 'ftR', 'skirt', 'cape']) { const p = new Part(); if (d.build[k]) d.build[k](p, b); else { const base = k.replace(/[LR]$/, ''); if (d.build[base]) d.build[base](p, b, k.endsWith('L') ? 1 : -1); } const g = p.mesh(M); this.bones[k] = g; this.root.add(g); }
    if (d.build.skull) { const p = new Part(); d.build.skull(p, b); const g = p.mesh(fm); this.bones.head.add(g); }
    this.hs = new THREE.Group(); this.root.add(this.hs); this.pos = V(); this.yaw = 0; this.prev = null; this.J = {}; }
  // state: {x,y,z,yaw, pose, look:Vector3|null, lookK, face, t, talk, sway}
  set(s) { const b = this.b, B = this.bones, r = this.root, p = s.pose; r.visible = s.vis !== false; if (!r.visible) return this; r.position.set(s.x || 0, s.y || 0, s.z || 0); r.rotation.set(s.pitch || 0, s.yaw || 0, s.roll || 0, 'YXZ'); r.updateMatrixWorld(true);
    const br = Math.sin((s.t || 0) * (s.breath || 1.6) + (this.d.seed || 0)) * (s.breathK ?? 1);
    const hips = V(p.hp[0], b.hy + p.hp[1], p.hp[2]), qh = Q(p.hr), qc = qh.clone().multiply(Q([p.sr[0] - br * .008, p.sr[1], p.sr[2]])); const waist = hips.clone().add(V(0, .11, 0).applyQuaternion(qh)); const at = (x, y, z) => waist.clone().add(V(x, y, z).applyQuaternion(qc));
    B.hips.position.copy(hips); B.hips.quaternion.copy(qh); B.skirt.position.copy(hips); B.skirt.quaternion.copy(qh); B.chest.position.copy(waist); B.chest.quaternion.copy(qc); B.chest.scale.set(1 + br * .006, 1, 1 + br * .014); B.cape.position.copy(waist); B.cape.quaternion.copy(qc);
    const nb = at(0, .372, -.012); let qhd = qc.clone().multiply(Q([p.hd[0] - p.sr[0] * .35, p.hd[1], p.hd[2]]));
    const top = nb.clone().add(V(0, .066, .014).applyQuaternion(qc.clone().slerp(qhd, .5)));
    if (s.look && (s.lookK ?? 1) > 0) { const lp = r.worldToLocal(s.look.clone()).sub(top).sub(V(0, .1, 0)); const inv = qc.clone().invert(); lp.applyQuaternion(inv); const y = clamp(Math.atan2(lp.x, lp.z), -1.15, 1.15), x = clamp(-Math.atan2(lp.y, Math.hypot(lp.x, lp.z)), -.75, .7); qhd.slerp(qc.clone().multiply(Q([x, y, (p.hd[2] || 0)])), (s.lookK ?? 1) * .85); this.eyeYaw = Math.atan2(lp.x, lp.z) - y * .85; }
    else this.eyeYaw = 0;
    B.neck.position.copy(nb); B.neck.quaternion.copy(qc.clone().slerp(qhd, .5)); B.head.position.copy(top); B.head.quaternion.copy(qhd); B.head.scale.setScalar(b.head || 1.21);
    const J = this.J; for (const [S, sg] of [['L', 1], ['R', -1]]) { const lo = S === 'L' ? 'l' : 'r'; let h = V(...p[lo + 'h']); const W = s['hand' + S]; const wk = s['hand' + S + 'K'] ?? 1; if (W) h.lerp(r.worldToLocal(W.clone()), wk);
      const raise = clamp((h.y - 1.25) * .12, 0, .06) + p.sh + (b.shY || 0); const sj = at(sg * b.sw * .95, .318 + raise, -.01 + clamp(h.z * .05, 0, .04)); const el = ik(sj, h, b.ua, b.fa, V(...p[lo + 'e'])); const fw = V(sg * .2, .1, 1);
      aim(B['ua' + S], sj, el, fw); aim(B['fa' + S], el, h, fw); const w = p[lo + 'w']; const g = p[lo + 'g'] > .5 ? 'fist' : 'open', n = g === 'fist' ? 'open' : 'fist'; B[g + S].visible = true; B[n + S].visible = false; B[g + S].position.copy(h); B[g + S].quaternion.copy(B['fa' + S].quaternion).multiply(Q(w)); J['h' + S] = h; J['e' + S] = el; J['s' + S] = sj;
      const hj = hips.clone().add(V(sg * b.hw, -.03, 0).applyQuaternion(qh)); const f = p[lo + 'f']; const qf = Q([f[4], f[3], 0]); const an = V(f[0], f[1] + .085, f[2]); if (f[4] > 0) an.y += Math.sin(Math.min(f[4], 1.4)) * .10; if (s['foot' + S]) { const q = r.worldToLocal(s['foot' + S].clone()); an.set(q.x, q.y + .085, q.z); } const kn = ik(hj, an, b.th, b.sh, V(...p[lo + 'k'])); const kf = V(...p[lo + 'k']);
      aim(B['th' + S], hj, kn, kf); aim(B['sh' + S], kn, an, kf); B['ft' + S].position.copy(an); B['ft' + S].quaternion.copy(qf); J['f' + S] = an; J['k' + S] = kn; }
    this.m.sway.value.copy(s.sway || V()); this.m.flash.value.set(...(s.flash || [0, 0, 0, 0]));
    if (this.face && s.face) { const f = { ...s.face }; f.open *= s.noBlink ? 1 : blink(s.t || 0, (this.d.seed || 1) + 3); f.lx = clamp(f.lx + this.eyeYaw * .9, -1, 1); if (s.talk > .02) { const k = s.talk; f.mo = Math.max(f.mo * .3, clamp(k * .75)); f.mw *= 1 + .18 * Math.sin((s.t || 0) * 23); } this.face.draw(f); }
    return this; }
  w(j) { this.root.updateMatrixWorld(true); return this.root.localToWorld(this.J[j].clone()); }
  head(y = .12) { this.root.updateMatrixWorld(true); return this.bones.head.localToWorld(V(0, y, .02)); }
  chest() { this.root.updateMatrixWorld(true); return this.bones.chest.localToWorld(V(0, .22, .1)); }
}
// world locked run or walk: feet land on marks along a straight path and stay there. dist = metres travelled
export function gait(ch, dist, o) { const st = o.stride || 1.5, run = o.run ?? 1, dx = Math.sin(o.yaw), dz = Math.cos(o.yaw), duty = run ? .36 : .62, s = ch.s; const ph = dist / st; const res = {}; const px = o.x0 + dx * dist, pz = o.z0 + dz * dist; const lift = run ? .34 : .11;
  for (const [S, off, sg] of [['L', 0, 1], ['R', .5, -1]]) { const q = ph + off, n = Math.floor(q), f = q - n; const mark = k => (k - off + duty / 2) * st; let d, h = 0, tw = 0; if (f < duty) { d = mark(n); tw = f > duty * .6 ? (f / duty - .6) * 2.0 : 0; } else { const u = (f - duty) / (1 - duty); d = lerp(mark(n), mark(n + 1), E.io(u)); h = lift * Math.sin(Math.PI * Math.min(1, u * 1.1)) * (1 - u * .2); tw = (1 - u) * 1.1 - u * .25; } const lat = .085 * sg * s; res['foot' + S] = V(o.x0 + dx * d + dz * lat, (o.y || 0) + h * s, o.z0 + dz * d - dx * lat); res[S === 'L' ? 'lt' : 'rt'] = tw; }
  const a = Math.sin(ph * Math.PI * 2 + .6), bob = run ? Math.abs(Math.sin(ph * Math.PI * 2 + .9)) * .07 - .10 : Math.abs(Math.sin(ph * Math.PI * 2)) * .02 - .02; const amp = run ? 1 : .4;
  res.pose = pose({ hp: [0, bob, 0], hr: [run ? .16 : .02, a * .16 * amp, 0], sr: [run ? .16 : .02, -a * .32 * amp, 0], hd: [run ? -.18 : 0, a * .16 * amp, 0], lh: run ? [.24, 1.06 + a * -.12, .10 - a * .30] : [.27, .82, .05 - a * .14], rh: run ? [-.24, 1.06 + a * .12, .10 + a * .30] : [-.27, .82, .05 + a * .14], lg: run ? 1 : .3, rg: run ? 1 : .3, le: [.4, -.3, -1], re: [-.4, -.3, -1] }); res.pose.lf = [.09, 0, 0, 0, res.lt]; res.pose.rf = [-.09, 0, 0, 0, res.rt]; res.x = px; res.z = pz; res.yaw = o.yaw; return res; }
