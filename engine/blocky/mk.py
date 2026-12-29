import json,re
P=['base','fx','motion','motion2','core','face_rig','face_lib','face_perf','gb_cast','ce','gb_rig','gb_set','gb_mood','gb_shots','gb_shots2','gb_shots3','gb_ce','gb_main']
R={p:open(f'/tmp/gb/eng/{p}.part').read() for p in P}
f=R['face_rig']
# coloured iris with a dark centre
f=f.replace("pup: [S(5, M.pupil), S(5, M.pupil)]","pup: [S(5, M.pupil), S(5, M.pupil)], core: [S(3, M.core), S(3, M.core)]",1).replace("glint: new THREE","core: flat(0x0a0a0c, {roughness: 1, envMapIntensity: 0}), glint: new THREE",1).replace("[...f.white, ...f.pup, ...f.gl]","[...f.white, ...f.pup, ...f.core, ...f.gl]",1)
i="const gx0 = px + .004"; assert i in f
f=f.replace(i,"{ const cw = pw * .5, ch = ph * .6, cx = [px - cw, px, px + cw].map(x => clamp(x, pxs[0], pxs[4])); f.core[i].set(cx, cx.map(x => Math.min(py + ch, at(up, x) - .003)), cx.map(x => Math.max(py - ch, at(lo, x) + .003)), Z, .3295, .006); } "+i,1)
R['face_rig']=f
tl=json.load(open('/tmp/hy/tl4.json')); vis=json.load(open('/tmp/gb/vis.json'))
data=f"const CUTS={json.dumps(tl['cuts'])}, LINES=Object.fromEntries({json.dumps(tl['lines'])}.map(l=>[l[0],l])), VIS={json.dumps(vis)};\nfor (const k in VIS) FACE.vis[k] = FACE.settle(VIS[k]);\n"
s=""
for p in P:
    if p=='gb_cast': s+=data
    if p=="face_perf": s+="const STAGE = {act(){}, solids: []};\n"
    s+=R[p]+"\n"
open('/tmp/gb/eng/gb.html','w').write(s)
m=s.split('<script type="module">')[1].split('</script>')[0]; open('/tmp/gb/eng/_chk.mjs','w').write(m)
