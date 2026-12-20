# Ep003 v2: "What If Every Lie Created a Clone of You?" rebuilt in its original locations

Build: `./ep3build.sh` concatenates the shared engine parts (base, fx, motion v1/v2, STAGE, STAGE2, QA) with:

- `e3_sets.part`: reusable locations: messy bedroom, Grayline office, Grocerway supermarket, Murkwell town (Maple Court street, a 9 x 9 block city, the City Hall plaza with an emergency stage, a bus), plus the **rig crowd** (instanced copies of a real character rig, with a procedural walk/idle/raise/shout per agent) and `e3Spots` (even, non-overlapping placement).
- `ep3_shots.part`: scene machinery (one scene = set + cast + crowds + shots; characters move between sets), staging for every scene, auto-framing (`e3Frame`: M2.frame + M2.bestAngle, with the lens widened until the camera is inside the room) and per-shot crowd clearance (agents at the lens or on its line of sight are left out of the shot, fixed for the whole shot).
- `ep3_main.part`: overlays (card, rewind, fast-forward, news), grade, HUD, AI disclosure.

Stills: `sheet.sh "t1,t2" name`. Validator: `PAGE=ep3.html node qa.mjs work --from a --to b`.
