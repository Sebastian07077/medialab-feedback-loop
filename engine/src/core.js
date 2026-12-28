// Hollow Mark engine: core. Everything drawn is a pure function of time, so stills, previews and split renders agree.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
export { THREE, mergeGeometries };
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const lerp = (a, b, u) => a + (b - a) * u;
export const sat = (t, a, b) => clamp((t - a) / (b - a));
export const smooth = u => { u = clamp(u); return u * u * (3 - 2 * u); };
export const E = {
  lin: u => u, io: smooth, in2: u => u * u, in3: u => u * u * u, out2: u => 1 - (1 - u) ** 2, out3: u => 1 - (1 - u) ** 3, out5: u => 1 - (1 - u) ** 5,
  back: u => { const c = 1.9; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2; },
  settle: u => u >= 1 ? 1 : 1 - Math.exp(-6 * u) * Math.cos(9 * u) * (1 - u * u * .9),
  snap: u => u < .5 ? 8 * u ** 4 : 1 - 8 * (1 - u) ** 4, hold: u => u >= 1 ? 1 : 0 };
export function rng(seed) { let s = (seed * 2654435761) >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
export const hash = n => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
export const vnoise = (x, seed = 0) => { const i = Math.floor(x), f = smooth(x - i); return lerp(hash(i + seed * 57), hash(i + 1 + seed * 57), f) * 2 - 1; };
// piecewise keys [[t, value, ease?], ...] value = number | array
export function key(t, ks) {
  if (t <= ks[0][0]) return ks[0][1]; const L = ks[ks.length - 1]; if (t >= L[0]) return L[1];
  for (let i = 1; i < ks.length; i++) if (t < ks[i][0]) { const a = ks[i - 1], b = ks[i], u = (b[2] || E.io)((t - a[0]) / (b[0] - a[0]));
    return Array.isArray(a[1]) ? a[1].map((v, j) => lerp(v, b[1][j], u)) : lerp(a[1], b[1], u); } }
// story time from shot time: hit stop and slow motion. list of {t (video), d (duration), k (speed 0..1)}
export function warp(t, list) { let out = 0, prev = 0; for (const w of [...list].sort((a, b) => a.t - b.t)) { if (t <= w.t) break; out += w.t - prev; const d = Math.min(t - w.t, w.d); out += d * w.k; prev = w.t + d; } return out + t - prev; }

// ---------- renderer ----------
const WIDE = typeof window !== 'undefined' && window.WIDE; // window.WIDE = 1 films the same scene in 1920 x 1080
export const W = WIDE ? 1920 : 1080, H = WIDE ? 1080 : 1920, SC = (typeof window !== 'undefined' && window.SCALE) || 1;
export const RW = Math.round(W * SC), RH = Math.round(H * SC);
export const gl = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
gl.setPixelRatio(1); gl.setSize(RW, RH, false); gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFShadowMap; gl.outputColorSpace = THREE.LinearSRGBColorSpace; gl.toneMapping = THREE.NoToneMapping;
export const scene = new THREE.Scene(); export const cam = new THREE.PerspectiveCamera(35, W / H, .05, 400);

// ---------- light rig (one key with shadows, hemisphere, four power lights) ----------
export const L = { key: new THREE.DirectionalLight(0xffffff, 2), hemi: new THREE.HemisphereLight(0xffffff, 0x888888, 1), pts: [0, 1, 2, 3].map(() => new THREE.PointLight(0xffffff, 0, 14, 1.4)) };
L.key.castShadow = true; L.key.shadow.mapSize.set(1536, 1536); L.key.shadow.bias = -.0008; L.key.shadow.normalBias = .05;
scene.add(L.key, L.key.target, L.hemi, ...L.pts);
export const U = { rimC: { value: new THREE.Color(1, 1, 1) }, rimK: { value: .5 }, fogC: { value: new THREE.Color(.6, .7, .8) }, fogD: { value: .006 }, px: { value: 1 / RH }, olK: { value: 1 }, sil: { value: 0 }, silC: { value: new THREE.Color(0, 0, 0) }, time: { value: 0 },
  // drawn shading: how far the shadow shapes are pushed towards a painted look, the colour they are multiplied with, and the warm line where light turns into shadow
  inkK: { value: 0 }, sty: { value: 0 }, keyV: { value: new THREE.Vector3(0, 1, 0) }, shT: { value: new THREE.Color(.62, .56, .92) }, tmT: { value: new THREE.Color(.34, .07, .03) }, keyN: { value: 1 } };
const ramp = new THREE.DataTexture(new Uint8Array([70, 70, 150, 236, 255, 255].flatMap(v => [v, v, v, 255])), 6, 1); ramp.minFilter = ramp.magFilter = THREE.NearestFilter; ramp.needsUpdate = true;

// ---------- toon material: 3 tone ramp, rim light, fog, sway (hair and cloth lag), per vertex glow ----------
const VH = `attribute float sw; attribute float glow; attribute float mt; varying float vMt; varying float vSw; varying float vGlow; varying vec3 vVN; varying vec3 vVP; varying vec3 vWP; varying vec3 vWN; uniform vec3 uSway, uSway2;\n`;
export function toon(o = {}) {
  const m = new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: ramp, side: o.side || THREE.FrontSide, map: o.map || null, transparent: !!o.transparent });
  m.userData.u = { uSway: o.sway || { value: V() }, uSway2: o.sway2 || { value: V() }, uRim: { value: o.rim ?? 1 }, uGlow: o.glow || { value: 1 }, uFlash: o.flash || { value: new THREE.Vector4(0, 0, 0, 0) } };
  m.onBeforeCompile = s => { Object.assign(s.uniforms, m.userData.u, { rimC: U.rimC, rimK: U.rimK, fogC: U.fogC, fogD: U.fogD, sil: U.sil, silC: U.silC, inkK: U.inkK, shT: U.shT, tmT: U.tmT, keyN: U.keyN, sty: U.sty, keyV: U.keyV });
    s.vertexShader = VH + s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>\n mvPosition.xyz += (viewMatrix * vec4(uSway * sw + uSway2 * sw * sw, 0.)).xyz; vMt = mt; vSw = sw; gl_Position = projectionMatrix * mvPosition; vGlow = glow; vVN = normalize(transformedNormal); vVP = -mvPosition.xyz; vWP = (modelMatrix * vec4(transformed, 1.)).xyz; vWN = normalize(mat3(modelMatrix) * objectNormal);`);
    const GR = o.grain ? `float gh(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); } float gn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(gh(i),gh(i+vec2(1,0)),f.x),mix(gh(i+vec2(0,1)),gh(i+vec2(1,1)),f.x),f.y); }\n` : '';
    s.fragmentShader = GR + `varying float vGlow; varying vec3 vVN; varying vec3 vVP; varying vec3 vWP; varying vec3 vWN; varying float vMt; varying float vSw; uniform vec3 rimC, fogC, silC, shT, tmT, keyV; uniform float rimK, fogD, uRim, uGlow, sil, inkK, keyN, sty; uniform vec4 uFlash;\n` + s.fragmentShader.replace('#include <opaque_fragment>', (o.grain ? `{ vec3 aw = abs(vWN); vec2 gp = aw.y > .6 ? vWP.xz : vec2(aw.x > aw.z ? vWP.z : vWP.x, vWP.y); float a1 = gn(gp * .55 + 4.), a2 = gn(gp * vec2(2.6, 3.4)), a3 = gn(gp * 11.), dr = gn(vec2(gp.x * 3.1, gp.y * .28)); float k = 1. + (step(.56, a1 * .6 + a2 * .4) - .5) * .10 + (a3 - .5) * .07 - smoothstep(.60, .78, dr) * .13 * (1. - aw.y) - (1. - smoothstep(0., 1.3, vWP.y)) * .16 * (1. - aw.y); float ck = abs(gn(gp * 1.3 + 9.) - .5) + abs(gn(gp * 4.1) - .5) * .25; k -= (1. - smoothstep(.008, .020, ck)) * .28; outgoingLight *= mix(1., k, 1. - vGlow); }` : '') + `
      if (inkK > .001) { float lt = dot(reflectedLight.directDiffuse, vec3(.33)) / max(.004, dot(diffuseColor.rgb, vec3(.33)) * keyN); float shd = 1. - smoothstep(.34, .46, lt); float mid = smoothstep(.40, .50, lt) * (1. - smoothstep(.72, .84, lt)); float mk = ${o.mt ? o.mt.toFixed(1) : 'floor(vMt + .5)'}; vec3 st = mix(shT, mix(shT, vec3(1.02, .60, .66), .62), sty * step(1.5, mk) * step(mk, 2.5)); outgoingLight *= mix(vec3(1.), st, shd * inkK * (1. - vGlow)); outgoingLight += diffuseColor.rgb * tmT * mid * inkK * ${o.grain ? '.25' : '1.'} * (1. - vGlow); outgoingLight = mix(outgoingLight, outgoingLight * 1.10, smoothstep(.84, .95, lt) * inkK); }
      if (sty > .01) { float mk = floor(vMt + .5); vec3 hv = normalize(keyV + normalize(vVP)); float nh = dot(normalize(vVN), hv); if (mk == 1.) { float zig = .02 * sin(vWP.x * 90. + vWP.y * 60.); float chip = smoothstep(.035, .055, vSw + zig) * (1. - smoothstep(.17, .20, vSw + zig * 2.)) * smoothstep(.50, .58, nh); outgoingLight = mix(outgoingLight, outgoingLight * 1.9 + vec3(.050, .036, .085), chip * sty); outgoingLight *= 1. - .22 * sty * smoothstep(.55, .95, vSw); } if (mk == 3.) { float sp = smoothstep(.955, .965, nh); outgoingLight = mix(outgoingLight, vec3(1.02, 1.02, 1.06), sp * .0 * sty); } }
      vec3 base = diffuseColor.rgb; float nv = 1. - max(0., dot(normalize(vVN), normalize(vVP)));
      float rm = smoothstep(.62, .70, nv + vVN.y * .16 + vVN.x * .10) * step(0., vVN.y + .55);
      outgoingLight += base * rimC * rm * rimK * uRim + rimC * rm * rimK * uRim * .08;
      outgoingLight = mix(outgoingLight, base * 2.6 * uGlow, vGlow);
      outgoingLight = mix(outgoingLight, uFlash.rgb, uFlash.a);
      float fg = 1. - exp(-fogD * length(vVP)); outgoingLight = mix(outgoingLight, fogC, fg * (1. - vGlow * .7));
      outgoingLight = mix(outgoingLight, mix(silC, uFlash.rgb, uFlash.a), sil);
      #include <opaque_fragment>${o.ch ? '\n gl_FragColor.a = 0.;' : ''}`); };
  m.customProgramCacheKey = () => 'toon' + (o.map ? 1 : 0) + (o.grain ? 'g' : '') + (o.ch ? 'c' : '') + (o.mt || ''); return m; }
export function outline(o = {}) { return new THREE.ShaderMaterial({ side: THREE.BackSide, vertexColors: true, uniforms: { uSway: o.sway || { value: V() }, uSway2: o.sway2 || { value: V() }, sty: U.sty, keyV: U.keyV, px: U.px, olK: U.olK, w: { value: o.w || 2.1 }, fogC: U.fogC, fogD: U.fogD, sil: U.sil, silC: U.silC },
  vertexShader: `attribute float sw; attribute float glow; attribute vec3 sn; uniform vec3 uSway, uSway2, keyV; uniform float px, w, olK, sty; varying vec3 vC; varying float vD;
   void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.); mv.xyz += (viewMatrix * vec4(uSway * sw + uSway2 * sw * sw, 0.)).xyz; vec3 n = normalize(normalMatrix * sn); vec4 p = projectionMatrix * mv; vec2 d = normalize((projectionMatrix * vec4(n, 0.)).xy + 1e-5);
   float wd = w * olK * clamp(3.4 / -mv.z, .28, 1.7) * mix(1., mix(.62, 1.55, smoothstep(.55, -.55, dot(n, keyV))) * (.82 + .36 * sin(position.x * 23. + position.y * 17. + position.z * 29.)), sty); p.xy += d * px * wd * 2. * p.w * vec2(${(H / W).toFixed(4)}, 1.); p.z += .0004 * p.w; gl_Position = p; vC = color * .16; vD = -mv.z; if (glow > .5) vC = color; }`,
  fragmentShader: `varying vec3 vC; varying float vD; uniform vec3 fogC, silC; uniform float fogD, sil; void main(){ vec3 c = mix(vC, fogC, 1. - exp(-fogD * vD)); gl_FragColor = vec4(mix(c, silC, sil), ${o.ch ? '0.' : '1.'}); }` }); }

// ---------- geometry kit: everything rigid to one bone is merged into one mesh with vertex colours ----------
export const col = c => new THREE.Color(c);
function dress(g, c, o = {}) { g = g.index ? g : g; const n = g.attributes.position.count, C = col(c), a = new Float32Array(n * 3); const P = g.attributes.position; g.computeBoundingBox(); const bb = g.boundingBox;
  for (let i = 0; i < n; i++) { let k = 1; if (o.grad) k = lerp(1 - o.grad, 1, sat(P.getY(i), bb.min.y, bb.max.y)); a[i * 3] = C.r * k; a[i * 3 + 1] = C.g * k; a[i * 3 + 2] = C.b * k; }
  g.setAttribute('color', new THREE.BufferAttribute(a, 3)); if (!g.attributes.sw) g.setAttribute('sw', new THREE.BufferAttribute(new Float32Array(n), 1));
  if (o.sway) { const s = g.attributes.sw; for (let i = 0; i < n; i++) s.setX(i, typeof o.sway === 'function' ? o.sway(P.getX(i), P.getY(i), P.getZ(i)) : o.sway); }
  g.setAttribute('glow', new THREE.BufferAttribute(new Float32Array(n).fill(o.glow || 0), 1)); g.setAttribute('mt', new THREE.BufferAttribute(new Float32Array(n).fill(o.mt || 0), 1)); if (!g.attributes.uv) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(n * 2), 2)); if (!g.index) g.setIndex([...Array(n).keys()]);
  // smooth normals for the outline
  const map = new Map(), N = g.attributes.normal, sn = new Float32Array(n * 3), k = i => `${Math.round(P.getX(i) * 5e3)},${Math.round(P.getY(i) * 5e3)},${Math.round(P.getZ(i) * 5e3)}`;
  for (let i = 0; i < n; i++) { const q = k(i), v = map.get(q) || [0, 0, 0]; v[0] += N.getX(i); v[1] += N.getY(i); v[2] += N.getZ(i); map.set(q, v); }
  for (let i = 0; i < n; i++) { const v = map.get(k(i)), l = Math.hypot(...v) || 1; sn.set([v[0] / l, v[1] / l, v[2] / l], i * 3); } g.setAttribute('sn', new THREE.BufferAttribute(sn, 3)); return g; }
// loft: rings [{y, x, z, rx, rz, p}] with superellipse power p; smooth shaded, closed ends
export function loft(rings, seg = 16, o = {}) { const pos = [], idx = [], uv = []; const R = rings.length;
  rings.forEach((r, j) => { for (let i = 0; i < seg; i++) { const a = i / seg * Math.PI * 2 + (o.rot || 0), c = Math.cos(a), s = Math.sin(a), p = 2 / (r.p || o.p || 2); const X = Math.sign(c) * Math.abs(c) ** p * r.rx, Z = Math.sign(s) * Math.abs(s) ** p * (r.rz ?? r.rx) * (s > 0 ? (r.f || 1) : (r.b || 1)); pos.push((r.x || 0) + X, r.y, (r.z || 0) + Z); uv.push(i / seg, j / (R - 1)); } });
  for (let j = 0; j < R - 1; j++) for (let i = 0; i < seg; i++) { const a = j * seg + i, b = j * seg + (i + 1) % seg, c = a + seg, d = b + seg; rings[R - 1].y > rings[0].y ? idx.push(a, c, b, b, c, d) : idx.push(a, b, c, b, d, c); }
  const cap = (j, up) => { const r = rings[j], k = pos.length / 3; pos.push(r.x || 0, r.y, r.z || 0); uv.push(.5, up); for (let i = 0; i < seg; i++) { const a = j * seg + i, b = j * seg + (i + 1) % seg; up === (rings[R - 1].y > rings[0].y ? 1 : 0) ? idx.push(k, b, a) : idx.push(k, a, b); } };
  if (!o.open) { cap(0, 0); cap(R - 1, 1); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); return g; }
// lock: a pointed ribbon of hair (or a horn, claw, flame of cloth) along a quadratic curve
export function lock(a, b, c, w, th, o = {}) { const seg = o.seg || 7, pos = [], idx = [], sw = [], A = V(...a), B = V(...b), C = V(...c), out = V(...(o.out || [0, 0, 0])); const cur = new THREE.QuadraticBezierCurve3(A, B, C), n = 6;
  for (let j = 0; j <= seg; j++) { const u = j / seg, p = cur.getPoint(u), t = cur.getTangent(u); const nn = out.lengthSq() ? out.clone() : p.clone().sub(V(...(o.c || [0, .1, 0]))).normalize(); const side = V().crossVectors(t, nn).normalize(); const nor = V().crossVectors(side, t).normalize();
    const k = (o.prof || (u => Math.pow(1 - u, .75) * (.72 + .9 * u * (1 - u) * 1.6)))(u) + .002; for (let i = 0; i < n; i++) { const an = i / n * Math.PI * 2; pos.push(...p.clone().addScaledVector(side, Math.cos(an) * w * k).addScaledVector(nor, Math.sin(an) * th * k).toArray()); sw.push(u * u * (o.sway ?? 1)); } }
  for (let j = 0; j < seg; j++) for (let i = 0; i < n; i++) { const a = j * n + i, b = j * n + (i + 1) % n; idx.push(a, a + n, b, b, a + n, b + n); }
  const k0 = pos.length / 3; pos.push(...A.toArray()); sw.push(0); for (let i = 0; i < n; i++) idx.push(k0, i, (i + 1) % n);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('sw', new THREE.Float32BufferAttribute(sw, 1)); g.setIndex(idx); g.computeVertexNormals(); return g; }
export function rbox(w, h, d, r = .15) { const k = Math.min(w, d) * r, rh = Math.min(h * .3, k); return loft([{ y: -h / 2, rx: w / 2 - k * .7, rz: d / 2 - k * .7 }, { y: -h / 2 + rh, rx: w / 2, rz: d / 2 }, { y: h / 2 - rh, rx: w / 2, rz: d / 2 }, { y: h / 2, rx: w / 2 - k * .7, rz: d / 2 - k * .7 }], 20, { p: 9 }); }
export function shard(w, h, d, seed = 1) { const r = rng(seed), g = new THREE.IcosahedronGeometry(1, 0), P = g.attributes.position, m = new Map(); for (let i = 0; i < P.count; i++) { const k = [P.getX(i), P.getY(i), P.getZ(i)].map(v => v.toFixed(3)).join(); if (!m.has(k)) m.set(k, .75 + r() * .5); const s = m.get(k); P.setXYZ(i, P.getX(i) * s * w / 2, P.getY(i) * s * h / 2, P.getZ(i) * s * d / 2); } g.computeVertexNormals(); return g; }
export const sph = (r, a = 14, b = 10) => { const g = new THREE.SphereGeometry(r, a, b); return g; };
export const place = (g, p = [0, 0, 0], r = [0, 0, 0], s = 1) => { const m = new THREE.Matrix4().compose(V(...p), new THREE.Quaternion().setFromEuler(new THREE.Euler(...r, 'YXZ')), Array.isArray(s) ? V(...s) : V(s, s, s)); g.applyMatrix4(m); return g; };
export class Part { constructor(tag) { this.g = []; this.tag = tag; } add(g, c, o = {}) { if (this.tag && o.mt === undefined) o = { ...o, mt: this.tag(c) }; if (o.at || o.rot || o.scale) place(g, o.at, o.rot, o.scale); this.g.push(dress(g, c, o)); return this; }
  mirror(fn) { fn(1); fn(-1); return this; }
  mesh(mats, o = {}) { const grp = new THREE.Group(); if (!this.g.length) return grp; const gs = this.g.map(g => { const q = new THREE.BufferGeometry(); for (const k of ['position', 'normal', 'color', 'sw', 'glow', 'mt', 'sn', 'uv']) q.setAttribute(k, g.attributes[k]); q.setIndex(g.index); return q; }); const G = mergeGeometries(gs);
    const m = new THREE.Mesh(G, mats.toon); m.castShadow = o.cast ?? true; m.receiveShadow = o.recv ?? true; grp.add(m); if (mats.ol && !o.noOl) { const q = new THREE.Mesh(G, mats.ol); q.castShadow = false; grp.add(q); } m.frustumCulled = false; grp.children.forEach(c => c.frustumCulled = false); return grp; } }
// like: share glow and flash with another set, so one body can carry cloth that moves on its own spring
export const mats = (o = {}) => { const sway = { value: V() }, sway2 = { value: V() }, glow = o.like ? o.like.glow : { value: 1 }, flash = o.like ? o.like.flash : { value: new THREE.Vector4(0, 0, 0, 0) }; return { sway, sway2, glow, flash, toon: toon({ sway, sway2, glow, flash, rim: o.rim, grain: o.grain, ch: o.ch }), ol: o.noOl ? null : outline({ sway, sway2, w: o.w, ch: o.ch }) }; };

// ---------- post: bloom at quarter size, grade, impact frame, zoom blur, vignette ----------
const RT = (w, h, o = {}) => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, ...o });
const rtS = RT(RW, RH, { samples: window.NOAA ? 0 : 4, depthTexture: new THREE.DepthTexture(RW, RH, THREE.UnsignedIntType) }), qe = RT(RW >> 2, RH >> 2), qf = RT(RW >> 2, RH >> 2), qa = RT(RW >> 2, RH >> 2), qb = RT(RW >> 2, RH >> 2), qc = RT(RW >> 3, RH >> 3), qd = RT(RW >> 3, RH >> 3);
const fsq = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), fcam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), fsc = new THREE.Scene(); fsq.frustumCulled = false; fsc.add(fsq);
const vs = 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0., 1.); }';
const pm = (fs, un) => new THREE.ShaderMaterial({ vertexShader: vs, fragmentShader: 'varying vec2 u;' + fs, uniforms: un, depthTest: false, depthWrite: false });
const mBr = pm('uniform sampler2D t; uniform vec2 d; void main(){ vec3 c = vec3(0.); for(int x=0;x<2;x++) for(int y=0;y<2;y++){ vec3 q = min(texture2D(t, u + (vec2(x,y)*2.-1.)*d).rgb, vec3(5.)); float l = max(q.r, max(q.g, q.b)); c += q * smoothstep(.98, 1.5, l); } gl_FragColor = vec4(c/4., 1.); }', { t: { value: null }, d: { value: new THREE.Vector2(1 / RW, 1 / RH) } });
const mBl = pm('uniform sampler2D t; uniform vec2 d; void main(){ vec3 c = texture2D(t,u).rgb*.19; float w[5]; w[0]=.16; w[1]=.115; w[2]=.07; w[3]=.036; w[4]=.016; for(int i=0;i<5;i++){ vec2 o = d*float(i+1); c += (texture2D(t,u+o).rgb + texture2D(t,u-o).rgb)*w[i]; } gl_FragColor = vec4(c,1.); }', { t: { value: null }, d: { value: new THREE.Vector2() } });
export const POST = { bloom: { value: 1 }, expo: { value: 1 }, satn: { value: 1.08 }, con: { value: 1.06 }, lift: { value: new THREE.Color(0, 0, 0) }, gain: { value: new THREE.Color(1, 1, 1) }, vig: { value: .35 }, flash: { value: new THREE.Vector4(1, 1, 1, 0) }, impact: { value: 0 }, impC: { value: new THREE.Color(1, 1, 1) }, impT: { value: .3 }, zoom: { value: new THREE.Vector3(.5, .5, 0) }, ca: { value: 0 }, dark: { value: 0 },
  // depth of field: distance in focus, how deep the sharp zone is, strength of the blur. grain: paper texture of the final picture. halo: warm glow around light
  dof: { value: new THREE.Vector3(4, 2, 0) }, grain: { value: 0 }, seed: { value: 0 }, nf: { value: new THREE.Vector2(.05, 400) }, split: { value: 0 },
  // paint: the place is laid down in flat brush areas while the figures stay crisp, as background art and cels are different materials
  paint: { value: 0 },
  // drawn inner lines: folds, plates and steps found in the depth picture, in pixels of a 1920 high frame. 0 = off
  line: { value: 0 } };
const mC = pm(`uniform sampler2D t, b1, b2, bf, dz, pt; uniform vec3 dof; uniform vec2 nf; uniform float grain, seed, split, paint, line; float ld(vec2 p){ float z = texture2D(dz, p).r * 2. - 1.; return 2. * nf.x * nf.y / (nf.y + nf.x - z * (nf.y - nf.x)); } uniform float bloom, expo, satn, con, vig, impact, impT, ca, dark; uniform vec3 lift, gain, impC, zoom; uniform vec4 flash;
  vec3 S(vec2 p){ vec2 o = (p - .5) * ca; return ca > 0. ? vec3(texture2D(t, p + o).r, texture2D(t, p).g, texture2D(t, p - o).b) : texture2D(t, p).rgb; }
  void main(){ vec3 c; if (zoom.z > .001) { c = vec3(0.); vec2 d = (zoom.xy - u); d *= zoom.z * smoothstep(.05, .42, length(d * vec2(.5625, 1.))); float j = fract(sin(dot(gl_FragCoord.xy, vec2(12.99, 78.23))) * 43758.5); for (int i = 0; i < 22; i++) c += S(u + d * (float(i) + j) / 22.); c /= 22.; } else { c = S(u); if (paint > .001) c = mix(c, texture2D(pt, u).rgb, paint * smoothstep(.35, .9, texture2D(t, u).a)); } if (dof.z > .001) { float z = texture2D(dz, u).r * 2. - 1.; float d = 2. * nf.x * nf.y / (nf.y + nf.x - z * (nf.y - nf.x)); float k = max(smoothstep(dof.x + dof.y, dof.x + dof.y * 4. + 6., d), 1. - smoothstep(dof.x * .30, dof.x * .55, d)); c = mix(c, texture2D(bf, u).rgb, k * dof.z); }
  if (line > .01) { vec2 e = vec2(.5625, 1.); vec2 o = line / 1920. / vec2(.5625, 1.); float d0 = ld(u), a1 = ld(u + vec2(o.x, 0.)), a2 = ld(u - vec2(o.x, 0.)), b3 = ld(u + vec2(0., o.y)), b4 = ld(u - vec2(0., o.y)); float k = (abs(a1 + a2 - 2. * d0) + abs(b3 + b4 - 2. * d0)) / d0; float ch = 1. - texture2D(t, u).a; float th = mix(.030, .0052, ch); float q = smoothstep(th, th * 2.2, k) * (1. - smoothstep(14., 40., d0)); c = mix(c, c * mix(.42, .16, ch), q * mix(.75, .95, ch)); }
  vec3 b = texture2D(b1, u).rgb * .55 + texture2D(b2, u).rgb * .75; c = c + b * bloom; c *= expo * gain; c += lift; float l = dot(c, vec3(.3, .6, .1)); c = max(vec3(0.), mix(vec3(l), c, satn)); c = max(vec3(0.), (c - .18) * con + .18);
  c = mix(c, 1. - exp(-(c - .72) / .30) , step(.72, c) * 0.) ; vec3 hi = .75 + .25 * (1. - exp(-(c - .75) / .25)); c = mix(c, hi, step(.75, c));
  float v = length((u - vec2(.5, .52)) * vec2(.9, .8)); c *= 1. - vig * smoothstep(.35, .85, v); c *= 1. - dark;
  if (impact > .001) { float k = dot(c, vec3(.35, .5, .15)); vec3 q = mix(vec3(0.015, .01, .02), impC, smoothstep(impT - .03, impT + .03, k)); if (impact > 1.5) q = impC - q; c = mix(c, q, min(1., impact)); }
  if (split > .001) { float q = dot(c, vec3(.3, .6, .1)); c = mix(c, c * mix(vec3(.86, .90, 1.16), vec3(1.07, 1.0, .90), smoothstep(.06, .55, q)), split); } if (grain > .001) { float n = fract(sin(dot(floor(gl_FragCoord.xy / 1.6), vec2(12.9898, 78.233)) + seed) * 43758.5453) - .5; c *= 1. + n * grain; }
  c = mix(c, flash.rgb, flash.a); c = clamp(c, 0., 1.); c = mix(c * 12.92, 1.055 * pow(c, vec3(1. / 2.4)) - .055, step(.0031308, c)); gl_FragColor = vec4(c, 1.); }`, { t: { value: rtS.texture }, b1: { value: qa.texture }, b2: { value: qc.texture }, bf: { value: qe.texture }, dz: { value: rtS.depthTexture }, pt: { value: null }, ...POST });
const rtP = RT(RW >> 1, RH >> 1); mC.uniforms.pt.value = rtP.texture;
// flat brush areas: of four neighbouring patches the calmest one gives the colour. figures (alpha 0) never bleed into the place
const mPt = pm(`uniform sampler2D t; uniform vec2 d; void main(){ vec3 best = texture2D(t, u).rgb; float bv = 1e9; for (int q = 0; q < 4; q++) { vec2 s = vec2(q == 0 || q == 2 ? -1. : 1., q < 2 ? -1. : 1.); vec3 m = vec3(0.), m2 = vec3(0.); float w = 0.; for (int x = 0; x < 4; x++) for (int y = 0; y < 4; y++) { vec4 c = texture2D(t, u + s * vec2(float(x), float(y)) * d); vec3 k = min(c.rgb, vec3(3.)); float a = c.a + .001; m += k * a; m2 += k * k * a; w += a; } m /= w; m2 = m2 / w - m * m; float v = m2.r + m2.g + m2.b + (w < 3. ? 9. : 0.); if (v < bv) { bv = v; best = m; } } gl_FragColor = vec4(best, 1.); }`, { t: { value: rtS.texture }, d: { value: new THREE.Vector2(1.5 / 1080, 1.5 / 1920) } });
const mDn = pm('uniform sampler2D t; uniform vec2 d; void main(){ vec3 c = vec3(0.); for (int x = 0; x < 2; x++) for (int y = 0; y < 2; y++) c += min(texture2D(t, u + (vec2(x, y) * 2. - 1.) * d).rgb, vec3(3.)); gl_FragColor = vec4(c / 4., 1.); }', { t: { value: rtS.texture }, d: { value: new THREE.Vector2(1 / RW, 1 / RH) } });
const pass = (m, rt) => { fsq.material = m; gl.setRenderTarget(rt); gl.render(fsc, fcam); };
export function draw() { cam.updateMatrixWorld(); { const c = L.key.color; U.keyN.value = (c.r + c.g + c.b) * .33 * L.key.intensity / Math.PI; POST.nf.value.set(cam.near, cam.far); U.keyV.value.copy(L.key.position).sub(L.key.target.position).normalize().transformDirection(cam.matrixWorldInverse); } gl.setRenderTarget(rtS); gl.setClearColor(U.fogC.value, 1); gl.clear(); gl.render(scene, cam);
  mBr.uniforms.t.value = rtS.texture; pass(mBr, qa); const bl = (a, b, w, h) => { mBl.uniforms.t.value = a.texture; mBl.uniforms.d.value.set(1.3 / w, 0); pass(mBl, b); mBl.uniforms.t.value = b.texture; mBl.uniforms.d.value.set(0, 1.3 / h); pass(mBl, a); };
  bl(qa, qb, qa.width, qa.height); if (POST.dof.value.z > .001) { pass(mDn, qe); bl(qe, qf, qe.width, qe.height); bl(qe, qf, qe.width * .55, qe.height * .55); } if (POST.paint.value > .001) pass(mPt, rtP); mBl.uniforms.t.value = qa.texture; mBl.uniforms.d.value.set(0, 0); pass(mBl, qc); bl(qc, qd, qc.width, qc.height); bl(qc, qd, qc.width * .5, qc.height * .5); pass(mC, null); }
