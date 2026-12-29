// Hand to hand contact that is solved, not guessed. Two people close their hands on one point: each wrist is set back along its own forearm
// so that the palms meet, and the point is kept inside the reach of both arms. Works for any two characters.
import { V, clamp } from './core.js';
const PALM = .062;   // wrist to middle of the palm, metres on a 1.72 m body
export function grip(sa, A, sb, B, w = 1, bias = .5, o = {}) { const ha = o.handA || 'R', hb = o.handB || 'R'; sa['hand' + ha] = sb['hand' + hb] = null; A.set({ ...sa, face: null }); B.set({ ...sb, face: null }); const m = A.w('h' + ha).lerp(B.w('h' + hb), bias);
  for (const [C, h] of [[A, ha], [B, hb], [A, ha]]) { const s = C.w('s' + h), R = (C.b.ua + C.b.fa) * C.s * .95 + PALM * C.s, d = m.clone().sub(s); if (d.length() > R) m.copy(s).add(d.setLength(R)); }
  for (let i = 0; i < 5; i++) for (const [st, C, h] of [[sa, A, ha], [sb, B, hb]]) { const f = C.w('h' + h).sub(C.w('e' + h)).normalize(); st['hand' + h] = m.clone().addScaledVector(f, -PALM * C.s); st['hand' + h + 'K'] = 1; C.set({ ...st, face: null }); }
  sa['hand' + ha + 'K'] = sb['hand' + hb + 'K'] = w; return m; }
export const palm = (C, h = 'R') => { const f = C.w('h' + h).sub(C.w('e' + h)).normalize(); return C.w('h' + h).addScaledVector(f, PALM * C.s); };
