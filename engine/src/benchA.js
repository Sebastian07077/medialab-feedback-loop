// benchmark A: walk, run, stop, turn, walk back. fixed camera, no effects, no cuts
import { THREE, V, scene, cam, L, U, draw, gl, W, H } from './core.js'; import * as C from './cast.js'; import { ex } from './face.js'; import { Performer } from './mocap.js';
L.key.color.set(0xfff0dc); L.key.intensity = 2.5; L.hemi.color.set(0xc4d4ff); L.hemi.groundColor.set(0x8a6a70); L.hemi.intensity = 1.25; U.fogC.value.set(.32, .38, .52); U.fogD.value = .001; U.rimC.value.set(.8, .9, 1.2); U.rimK.value = .55;
const fl = new THREE.Mesh(new THREE.CircleGeometry(30, 40), new THREE.MeshToonMaterial({ color: 0x59607a })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl); const gr = new THREE.GridHelper(20, 40, 0x8890a8, 0x707890); gr.position.y = .003; scene.add(gr);
const ch = C.kael(); scene.add(ch.root); const R = Math.PI / 2;
const P = new Performer(ch, { style: 'instinct', end: 6, takes: [
  { at: 0, clip: 'walk', map: [[0, .2], [1.6, 1.8]], yaw: R, aim: 'body', x: -2.7, z: 0 },
  { at: 1.6, clip: 'run', map: [[1.6, .1], [2.6, 1.1]], yaw: R, aim: 'body' },
  { at: 2.6, clip: 'stanceA', map: [[2.6, .2], [3.7, 1.3]], yaw: R, aim: 'body' },
  { at: 3.7, clip: 'walk', map: [[3.7, .2], [5.6, 2.1]], yaw: -R, aim: 'body' }] }).bake();
const pose = t => { const s = P.at(t); s.face = ex('focus'); ch.set(s); ch.root.updateMatrixWorld(true); return s; };
window.joints = t => { pose(t); return ['hL', 'hR', 'fL', 'fR'].map(k => ch.w(k).toArray()).concat([ch.head(.08).toArray(), ch.bones.hips.getWorldPosition(V()).toArray()]); };
window.renderAt = (t, q = .9) => { pose(t); cam.fov = 40; cam.position.set(.25, 1.5, 17.6); cam.lookAt(.25, .9, 0); cam.updateProjectionMatrix(); L.key.position.set(-3, 6, 5); L.key.target.position.set(0, 0, 0); L.key.target.updateMatrixWorld(); draw(); return gl.domElement.toDataURL('image/jpeg', q); };
window.ready = true;
