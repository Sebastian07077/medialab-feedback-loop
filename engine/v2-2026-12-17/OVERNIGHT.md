# Overnight engine list (Dec 17-18)

Sebastian, 10:59 PM ET: "keep working on your engine overnight." Work top to bottom; mark each [x] with a one-line result.
Rules: production defaults stay off (loudness card pending); no paid services; back up before changing; leave the machine
alone 5:30-6:15 AM for the daily run; one batch/render at a time (two in parallel deadlocked yesterday).

- [x] Sound v2: hit/whoosh on every cut. Tested and NOT adopted: earshot with picture shows cuts already 100% in sync with sound and 88% carrying a salient hit (refs 8-49%). Adding more would overmark. Left as opt-in story.cut_sfx.
- [x] Sound v2: music carries on under the end card (audio.run writes bed_tail.wav; edit_ai mixes it 6 dB under the sting, fading). Behind SOUND_V2. earshot: ending stays in range, closing level -2.5 -> -2.0 LU, no hard music stop at the cut.
- [x] Motion: foot sliding. Built window.footSlide/footDebug (pose-only, no render). Planted foot targets stay locked (0 cm drift while weight is on them, night Ansel checked frame by frame). The 'slides' the sole-box meter flagged are heel peel at toe-off (heel lifts and rotates back while the toe target stays put): natural, no fix needed.
- [x] Motion: secondary motion / snaps after stops. Built window.armTrace (pose-only, 60 fps). Night and interact stops are smooth (peak accel 28-40 rad/s2). Chase stumble had a real snap: the flail spring (settle .16) added 30 rad/s on top of the run swing in 3 frames. Fix: onset .1, settle .28, arm .9->.7 plus .35 elbow bend. Peak arm accel 1584 -> 396 rad/s2 (the run swing alone is ~250). Stills 5.1/5.2/5.3 checked: stumble still reads.
- [ ] Texture: edge wear on block sets (fx uEdge already exists): compare stills, tune or extend
- [ ] Depth: depth-aware mist (mist that thins near the camera and around characters' legs)
- [ ] Audio: harder audiolab round 3 (30 new HARD seeds) to make sure nothing regressed
- [ ] Rebuild the showcase with everything and send before/after in the morning

- [x] Camera + pose (found while testing edge wear): interact crouch shot B showed mostly the top/back of Kip's head filling half the frame. Two causes: camera 1.35 m above the box looking down, and a 'face-plant' crouch (torso 66 deg + head pitched down, face to the floor). Now: low three-quarter camera dollied by refit to fit him + box, and a lift-with-the-legs squat (hips drop .30, knees 1.9, torso 40 deg, head up). Face, hands and box read in one frame through crouch, grab and lift. Sample: samples_2026-12-18_overnight/crouch_shot_BEFORE_left_AFTER_mid_right.jpg. Backup scenes.part.pre_interactB_2026-12-18.
- [x] Camera audit chase (stills every 1 s): shot B tracked past a street lamp 1.4 m from the lens (black bar over a third of the frame at 5.5 s). Put chase B through the clutter-aware planner (SHOT_SPAN 4.1-7.6): it chose yaw +0.4, pitch .12, fov x1.5, clutter .57 -> 0. Pole gone and Juno now reads three-quarter (eye visible) instead of flat profile. Sample chase_shotB_BEFORE_left3_AFTER_right3.jpg.
- [x] Camera audit night / interact / aerial. Night and interact read fine (the night lamp pole on the left is the story lamp). Aerial OPENING frame cropped both characters (Kip half out left, Ansel's head cut right): start radius 4.2 -> 6.2 m, both now whole with crates as foreground depth. Tested ending swing .75/1.15/1.45 rad: the raised ramp foreground is in all of them, 1.45 (current) is cleanest, kept. Sample aerial_opening_BEFORE_left_AFTER_right.jpg.
