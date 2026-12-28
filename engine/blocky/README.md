# Blocky Gravemark, work in progress
Base: parts from the Episode 023 engine, unchanged: base, fx, motion, motion2, face_rig, face_lib, face_perf (face_rig is patched at build time in mk.py for coloured irises). core = a few helpers and makeChar from sn_core.
New: gb_cast (all characters and the Remnant), gb_rig (pose, face, camera, simple walk/run/STRIKE), gb_set (arena, balcony, memories, effect pools), gb_mood (light), gb_shots (one function per cut), gb_main (frame).
Build: python3 mk.py  -> gb.html. Stills: node shot.mjs OUTDIR 0.5 t=12.3 "sheet('kael')"  (paths are /tmp/gb/eng, node_modules needs three 0.170 and three-mesh-bvh 0.9).
## Skeleton (everyone, same as makeChar + articulate)
G.cast.<id>.userData: hips (pivot at the ground), legs[2] (hip joint y .72, x -+.16), knees[2] (.36 below), chest (y .95), arms[2] (shoulder y .55 in chest, x -+.5), elbows[2] (.36 below), hands[2] (.34 below the elbow, 4 fingers + thumb, curl(h, 0..1)), head. Index 0 = the character's right (local -x), 1 = left. Faces +z at rotation 0. Shoe sole .39 below the knee.
Remnant: the same joints, root scale 2.75, shoulders at x -+.78, leg joints x -+.27, plus jaw, mask, feet[2] (pitch), hands[2] with claws, core / cracks (chest glow).
Extras driven by pose(): tails (scarf), wrapTail, cape, pig, sword/blade (vet, in hand 0).
Fight area: camera looks +z from (0,2,-7), hole in the wall at z +17, stone at z -10.
