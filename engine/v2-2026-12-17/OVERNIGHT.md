# Overnight engine list (Dec 17-18)

Sebastian, 10:59 PM ET: "keep working on your engine overnight." Work top to bottom; mark each [x] with a one-line result.
Rules: production defaults stay off (loudness card pending); no paid services; back up before changing; leave the machine
alone 5:30-6:15 AM for the daily run; one batch/render at a time (two in parallel deadlocked yesterday).

- [x] Sound v2: hit/whoosh on every cut. Tested and NOT adopted: earshot with picture shows cuts already 100% in sync with sound and 88% carrying a salient hit (refs 8-49%). Adding more would overmark. Left as opt-in story.cut_sfx.
- [x] Sound v2: music carries on under the end card (audio.run writes bed_tail.wav; edit_ai mixes it 6 dB under the sting, fading). Behind SOUND_V2. earshot: ending stays in range, closing level -2.5 -> -2.0 LU, no hard music stop at the cut.
- [x] Motion: foot sliding. Built window.footSlide/footDebug (pose-only, no render). Planted foot targets stay locked (0 cm drift while weight is on them, night Ansel checked frame by frame). The 'slides' the sole-box meter flagged are heel peel at toe-off (heel lifts and rotates back while the toe target stays put): natural, no fix needed.
- [ ] Motion: secondary motion (coat/hair/lantern settle after stops) check on bench scenes
- [ ] Texture: edge wear on block sets (fx uEdge already exists): compare stills, tune or extend
- [ ] Depth: depth-aware mist (mist that thins near the camera and around characters' legs)
- [ ] Audio: harder audiolab round 3 (30 new HARD seeds) to make sure nothing regressed
- [ ] Rebuild the showcase with everything and send before/after in the morning
