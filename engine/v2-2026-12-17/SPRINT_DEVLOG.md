# Overnight engine sprint, dev log (2026-12-17, UTC)

Rollback point: `craft/backups/engine-2026-12-17-presprint/` (+ repo `engine/baseline-2026-12-17/`, commit 31c7db6).

## ~02:55–03:35: baseline, look v2, effects, sound
- Backup + SHA256SUMS; baseline bench pages built from the frozen copy.
- fx 2.0: material kinds (metal/wood/concrete/cloth/skin/rubber/water/glass), edge wear, rust streaks, wet, water waves, rim light, light presets, follow-shadow. New uniforms default off, so Day 2 output is unchanged (regression mean pixel diff 0.12–0.24 / 255).
- Found production bug: sun shadow camera covers only ±12 m around origin; ferry at z −52 had no sun shadows. `FX.followShadow` fixes it in look v2.
- props.part, particles.part, weather.part (rain, splashes, lightning, gusts).
- foley.py: footsteps by surface, cloth, impacts, breaths, 4 ambience beds, radio voice, event placement with pan and distance. All synthesized in code; no third-party audio.

## 03:35–04:00: motion v2 foot contact
- Fixed syntax error in stepFeet (a `//` comment had swallowed a `return`).
- Run: shorter stance (72% swing), stance centred at mid-contact, CYCLE run 2.0 → 1.6 m, heel-kick swing recovery. Hip drop clamped (`maxDrop`, default .16) after a leg target out of reach pulled a character's hips to the floor (4.6 rad single-frame leg flip).
- New `flatFeet` ankle: shoe counter-rotates and pivots about its sole. The old rig has no ankle, so tilted shins dug toe and heel corners about 6 cm into the floor and the sole crept about 4 cm per step.
- stepFeet plan: closing steps at every stop (not just path end), `o.turns` stepping turns in place, cached contact plan.
- Interact: one stepping path through walk, stop, crouch, turn and carry-away; shallower stoop (shin blocks were 12–18 cm through the deck); camera B moved across the box so face, hands and box read in one frame.
- New metric `plant_slip` (movement of a foot whose IK target is fixed). The old "lowest foot" metric over-counts in runs, where both feet are airborne.

Measured skate, median m/s of grounded feet (v1 baseline → v2 now):

| Window | v1 | v2 |
|---|---|---|
| Ferry Kip walk 0.3–2.9 | 0.861 | 0.046 |
| Ferry Kip stop/turn 2.9–3.6 | 0.016 (stands still) | 0.008 |
| Interact walk-in 0.3–2.1 | 1.496 | 0.032 |
| Interact carry-away 4.9–7.4 | 0.973 | 0.032 |
| Chase Juno sprint 0.4–5 | 3.688 | 0.104 (plant slip 0.053) |
| Chase infected lunge 0.2–7.8 | 3.366 | 0.266 (plant slip 0.19) |

- Production regression re-checked after the motion2 changes: identical (0.178 / 0.122 / 0.237).

## 04:00–04:25: night scene, sound fixes, Lanternfall sync
- New benchmark `night` (Harlow street): Ansel walks with his lantern; a streetlamp buzzes (1.9–2.5 s), sputters and dies (5.42 s); a fire barrel flickers (flame + hot core + smoke particles, flickering point light). In this scene the moon key is 40%, so practical lights carry it and the lamp's death reads as a warm-to-cold change.
- Interact: camera B moved across the box; chase camera A capped at x 0.6 (it drove through a parked van at x 1.4–4.1).
- Sound: the listening check (earshot) heard v1 asphalt footsteps as keyboard clicks and drum hits (no match). Footsteps now come from a 36-variant bank rendered with the local earshot synthesizer (procedural, no samples): concrete and metal now match "footsteps" strongly (#1–2 of 322 descriptions). Synth fallback kept.
- Rain and thunder bank (earshot procedural) + `foley.storm()`; bench_mix takes a storm argument.
- Mixes: soft-knee limiter plus a 4x oversampled true-peak guard. All benchmark mixes are now about −16.6 LUFS with true peak ≤ −1.5 dBTP (night was +0.5 dBTP).
- Streetlamp buzz synthesized from the same flicker curve as the picture, with a pop on death.
- Lanternfall: fx 1.0 → fx 2.0 (identical output: mean diff 0.08–0.16 / 255 on 3 stills of ep01). The fx 1.0 copy is in the presprint backup.

## 04:25–05:00: final renders, timing, report
- Rim light: full on bevel edges, 35% on flat faces (edge-on block faces had washed shirts to pink and white). All after renders and the showcase were redone on this build.
- Final before/after renders, side-by-sides and the 24.6 s storm showcase are in craft/engine/bench/.
- Timing on the idle machine: three.js 1.46 → 1.86 s/frame; Blender Workbench 1.31, EEVEE-32 21.5, Cycles-32 27.7, Cycles-128 66.6 s (proxy); Godot 4.5.1 Forward+ on lavapipe 0.42 s (simple proxy).
- Production regression after the final change: 0.177 / 0.118 / 0.235.
- Report: Claude Doc "Engine sprint report: Dec 17 overnight".

## 05:00–05:15: motion v2.1 polish
- Eye micro-saccades in `M2.face` (stateless, about every 0.9 s, 60 ms move, on top of gaze). v2 eyes had been dead between gaze targets.
- `M2.gaze`: a target more than about 150° behind keeps one shoulder (`o.side`). Juno's look-back had flipped her chest 1.2 rad in one frame.
- Leg IK: soft reach limit near full extension (tanh). This removes knee pops at the singularity.
- Interact: the arm eases from the grab into the carry, and the gaze looks past the path end (it was 0.98 rad and undefined at arrival).
- Result (v2 → v2.1): ferry walk slide 0.046 → 0.035; interact 0.032 → 0.030; Juno 0.104 → 0.087; infected 0.128 → 0.093; Ansel 0.032 → 0.024. Worst snaps: Juno 1.22 → 0.43, interact 0.98 → under 0.35, Ansel 0.38 → 0.25.

## 12:40 AM: fast depth of field (opt-in)
- Profiled DoF: of its ~410 ms/frame, the depth re-render is ~80 ms and the 41-tap full-res gather is ~320 ms.
- `FX.cfg.fastDof` (default off): reuses GTAO's depth texture (no extra scene render) and early-outs the gather where blur radius < 0.5 px.
- Per-frame (ms, full → fast): ferry 1843 → 1684, chase 1700 → 1483, night 2108 → 1805, interact 1846 → 1573, aerial 1861 → 1661. That is 9–15% faster.
- Visual: mean pixel diff 0.15–0.45 / 255; only 0.05–0.18% of pixels differ > 16, all on 1-px in-focus edges (fast is slightly crisper, no softening halo).
- Production default unchanged: Day 2 regression 0.176 / 0.119 / 0.235.
- Recommendation: turn on for drafts now; for finals after Sebastian has seen a side-by-side.

## 3:00 AM: motion v2.2 polish (smoother joints)
- Counted true snaps (per-joint acceleration > .12 rad/frame², 60 fps) instead of only the worst frame.
- Cause 1: the pelvis drop used a hard max() over both legs and zero, which kinked every knee at each hand-over. Now a smooth upper-bound max plus a C1 ramp (never less drop than needed, so feet stay planted).
- Cause 2: head/chest yaw hit hard clamps. Now soft limits (linear to 80%, then tanh into the stop).
- Cause 3: every keyed spring started at full acceleration. Now a 50 ms eased onset (`onset()`), shared with talk-gesture onsets (120 ms).
- Tried and reverted: quintic swing easing (raised mid-swing peak speed, more jolts).
- Snap counts (after v2.1 → v2.2): fresh infected 300 → 273, Juno 260 → 239, Kip ferry 57 → 47, Ansel 9 → 4, Kip interact 13 → 6.
- Worst-frame snap: ferry walk .337 → .307, infected .641 → .615, Ansel .25 → .238, interact .299 → .282. Skate unchanged or better (Kip .024 → .023, Juno .086 → .083).
- Remaining big frame steps are intended: the ferry flinch at 7.37 s and sprint leg swings.
- Day 2 regression: 0.175 / 0.119 / 0.234.
- 3:40 AM: showcase, chase and interact before/after/side-by-side re-rendered on v2.2 and swapped into craft/engine/bench/ (v2.1 copies in craft/engine/bench/v2.1/). Ferry, night and aerial videos stay on v2.1; their motion change is too small to see.

## 4:55 AM: sprint style (run gait)
- Run only: chest pitches forward an extra .14 rad, the forward-swinging hand pumps up and across the body, and the head cancels the extra pitch and most of the bob nod, so the eyes stay level.
- Visible mostly from side angles (chase camera B). Metrics unchanged (Juno skate .083, snap .646, jolts 239). Day 2 regression 0.176 / 0.119 / 0.234.
- 5:15 AM: chase after/side-by-side and showcase re-rendered on v2.3 (v2.2 copies in craft/engine/bench/v2.2/).

## Dec 17, 7:35 AM: camera framing (Sebastian: "some scenes are too zoomed in")
- Audit (head-top projection per shot, 0.5 s steps): heads cropped in ferry B (3.4-6.6 s), ferry D (Kip), interact C (4.6-6.1 s); ferry two-shot had both characters at the frame edges (x .10 / .93); interact B head touching the top; night B a tight close-up.
- New in motion2: `frame()` (named shot sizes for a 9:16 frame, headroom, two-shot width fit), `bestAngle()` (occlusion-aware search over heading, height and lens, prefers seeing faces, penalises props and poles at the lens), `frameCheck()`, `standH()` (rest-pose height so a crouch does not change the shot size).
- Bench: each shot keeps its intended angle; `refit()` sets distance, height and aim; shots are planned once at their middle (`SHOT_PLAN`) so cameras never jump. Ferry B medium on Kip, ferry C full two-shot (turned 1 rad and widened 1.25x to clear crates), ferry D medium-full on Ansel, interact A/C full (C turned .6 rad to see his face, wider lens to stay inside the rails), night B medium-full. Interact B stays hand-placed (the search picked the top of his crouched head).
- After: no cropped heads in any shot; subjects 0.58-0.97 of frame height with 7-12% headroom.
- Gotcha fixed: standH measured mid-crouch made stills tighter than video; now measured in the rest pose.
- Day 2 regression: 0.178 / 0.121 / 0.237 (production cameras untouched; Part 2 not touched).
- Chase B (side tracking) also refit: full shot on Juno at x .42 so she has room to run into; her head had clipped at the stumble. A hunter-and-hunted two-shot was tried and dropped (both figures shrank to 0.25 of frame at opposite edges).

## Dec 17, 9:15 AM: loudness (Sebastian: "sound is insanely loud")
- Measured every delivered video: integrated -15.3 to -17.8 LUFS, but momentary loudness spiked up to 7.4 LU above the body (thunder, impacts) and the showcase peaked at -0.4 dBTP. The rain bed was also harsh (spectral centroid 3.5-4.5 kHz, earshot flagged 1-4 kHz high).
- New shared stage `video-pipeline/pipeline/loudgate.py`: de-harsh EQ when the mix is bright, momentary-loudness rider (no moment > +4 LU over the body; 60 ms attack, 400 ms release), integrated -16 LUFS, true peak <= -2 dBTP. Wired into bench_mix.py and showcase.sh; storm rain .55 -> .4, thunder .9 -> .55.
- Bug caught in testing: the envelope used per-sample coefficients on 64-sample blocks (3.8 s attack), so nothing was turned down. Fixed and re-measured.
- After: all bench videos -16.0 to -17.9 LUFS, peaks -1.7 to -3.4 dBFS, loudest moment +3.7 LU (was +7.4). earshot: mid 1-4 kHz back in range.
- Production renders measured too (not changed): door_p4 +4.7 LU spikes, happy_man_p4 +5.3, rank_f_p5 +6.7, Gull Point d02 +6.2, Lanternfall d01 +3.7. Rolling loudgate into the series mixers needs Sebastian's OK (changes the daily pipeline).
- 9:45 AM: loudgate gained a soft-knee limiter before the true-peak guard (without it, voice plosives pulled the Day 2 mix down to -19.9 LUFS). Production mixers (gull-point and lanternfall mix.py, video-pipeline audio.py) now have loudgate behind a switch (LOUDGATE=1 or story["loudgate"]), off until Sebastian approves. Test on a copy of the Day 2 work dir: -16.0 LUFS, -3.4 dBTP, loudest 3 s +2.6 LU; earshot verdict "launch-grade", 22 of 22 in range. Backups in craft/backups/*.pre_loudgate_2026-12-17.
- 10:05 AM: self-check gate `bench/qc_audio.py` (fails on > -13.5 or < -20 LUFS, moments > +5 LU, true peak > -1 dBTP, centroid > 4.8 kHz) now runs at the end of compare.sh and showcase.sh. On its first run it caught (1) night: the lamp arc was white noise (centroid 11.6 kHz), now a 300 Hz-3.5 kHz crackle, and the pop is low-passed; (2) the showcase: ffmpeg's AAC at 192k overshot the mix by +3.8 dB (wav -4.3 dBTP, mp4 -0.5); at 256k it stays -4.2. Bench scripts now encode at 256k. All 16 deliverables pass. Production encoders (edit_ai.py, make_video.py) still use 192k: part of the pending rollout.
- 10:15 AM: gaze `o.slow` (heavier head spring). Juno's look-back uses slow 1.3 and holds the glance to .62 s; the 0.6 s head whip (0.28 rad/frame jump) is gone, chase jolts 239 -> 235.

## 12:00 PM - 5:45 PM ET: audio, "quadruple check" on random scenes
- audiolab rounds 4-8. Same 12 seeds were overfitting, so from round 5 every round adds 16-20 unseen seeds and re-runs all earlier ones.
- Round 5 hang: two batches in parallel deadlocked (onnxruntime + Whisper threads on 4 cores). Batches now run one at a time (~25 s/scene).
- Mixer fixes found by new seeds: repeated small sounds step back 4 dB per repeat within 2 s; the bed waits 250 ms past a line's tail before rising (soft last syllables were being masked); talked-over lines trail off 5 dB; bed loop length bug for short beds.
- Judge: consistency now uses active speech level (P.56-style) on each line's non-overlapped part (RMS over the region counted pauses and crosstalk).
- Music: soundstage.score_bed has a click at every note end (pulse and piano cut mid-wave; HF spikes to -47 dBFS). musicbed.score_bed_clean fixes it (-80 dBFS). soundstage.py left alone (live series import it).
- Biggest finding: the showcase's backgrounds (foley.ambience) score .01-.29 on earshot realness, and the synth score .03. New earshot-made bank ambiences ferry_deck .96, open_sea .85, town_fire .82, night_street .71, rain_sea .88; new musicbed.piano_score from earshot piano notes (.90-.96). Showcase: realness .74 -> .87, earshot critique launch-grade 23/23 incl. sync. bench_mix.py backup in craft/backups.
- Round 7 new seeds: fast dialogue = too many salient hits (it was the voices' consonant onsets, not the SFX) -> dialogue.peak_tame (2 ms, 3:1 above line loudness +8 dB). Whisper voice af_nicole sibilance -7 dB -> deess_rel + tilt_match (per-voice high shelf up to 12 dB).
- Not applied to production (Gull Point / daily) yet: waiting on the loudness decision card; same applies to these.

## 2:35 PM - 4:30 PM ET: "keep working on the engine today on all levels" (no post today)
- Lighting (fx 2.5): FX.cfg.skinKnee / render opt skinKnee. Skin + cloth materials roll off highlights above a knee (luminance soft-knee before tone mapping), so a face under a close practical stops clipping white + blooming. Bench on at .9; production off until the rollout decision.
- Motion: night scene gaze pitch was inverted (M2.gaze pitch + = look DOWN). Ansel's look up at the lamp was a look down. Fixed values; documented the sign in motion2 header.
- Camera: M2.bestAngle now takes o.poses (callbacks that pose the scene at other moments of the shot, each may return the shot's own camera dir) and scores every candidate angle across all of them. New clutter term: 5x7 ray grid over the frame centre; anything between lens and subjects (not the floor) costs up to 3. Bench: SHOT_SPAN for ferry A-D, interact A/C, night B; ferry A now planned too (A2). Pole through Kip in the ferry opening and over Ansel in ferry D gone. Night A camera moved off the lamp-pole line (pole was dead centre).
- bench.mjs: --dump-plan, --eval; bench.part probeObj/probeRays debug hooks.
- Sound: HARD=1 stress mode in gen.py (3-4 people, 8-14 lines, 35% overlaps, 4-8 effects, storms/diner weighted, music 60%). Round 1: 15/16 (miss = real raindrop transient in storm_room bed at a line edge). Bank: apartment .63->.87, park .66->.86, storm_room .53->.84 (new prompts).

## 11:00 PM ET Dec 17: overnight (Sebastian: "keep working on your engine overnight"). List: craft/engine/OVERNIGHT.md
- Cut whooshes: tested, not adopted. earshot with picture on unauthorized_p2: sound onsets already on 100% of visual events, 88% carry a salient hit (refs 8-49%). Left as opt-in story.cut_sfx.
- Bed tail under the end card (SOUND_V2): audio.run writes bed_tail.wav (next 4 s of the same music); edit_ai mixes it -6 LU under the sting with a fading curve.
- Foot slide: bench.part window.footSlide(id, t0, t1) and footDebug(id, ts). Night Ansel walk start: IK targets static while planted (0.00 drift); sole box moved 2-5 cm/frame only during heel peel (target lifting). No sliding to fix. Note for the meter: measure at the toe, not the sole-box centre.

## 00:25 ET Dec 18 — chase stumble snap
armTrace at 60 fps showed Juno's arms moving 30 rad/s for 3 frames at the stumble (5.13-5.18 s), on top of a ~14 rad/s run swing. Cause: stumble spring settle .16 with no onset. Now onset .1, settle .28, arms .7 + elbow .35. Peak accel 1584 -> 396 rad/s2, peak speed 30 -> 21.5. Backup scenes.part.pre_stumble2_2026-12-18.

## 00:40 ET Dec 18 — interact crouch shot
Before: half the frame was the back of Kip's head (camera above a forward-pitched head). New camTrace(ts) debug hook (pose-only positions). Crouch params now [.3,.3,1.3,1.9,.4,-.1] (was [.17,.4,1,1.55,.75,.25]); shot B camera low 3/4 + refit size full. PLAN.ib / PLAN.crouch / PLAN.edge are test overrides only.

## 00:43 ET — chase B lamp wipe
probeObj found base.part lamp (x 3.4, z 14) between lens and Juno. chaseB added to SHOT_MID/SHOT_SPAN; plan yaw .4 p .12 f1.5. Backup bench.part.pre_chaseB_2026-12-18.

## 00:47 ET — audit night/interact/aerial
Aerial start rad 4.2 -> 6.2 (PLAN.aer override for tests). Backup scenes.part.pre_aerial_2026-12-18.

## 00:55 ET — fx 2.6 edge wear
Curved meshes skip bevel wear (fixes pole striping). Box-edge wear built behind cfg.boxEdge (default 0) after A/B on interact 0.5/3.0: ~1% pixels change, reads as faint lighter cloth edges. Kept off. Backup fx.part.pre_curve_2026-12-18.

## 01:00 ET — fx 2.7 mist parting
mistChars(scene, r) collects up to 6 characters (userData.head) into mist uniforms. Switch: cfg.mistPart (0 = off). Backup fx.part.pre_mistpart_2026-12-18.

## 01:20 ET — audiolab HARD round 3
30/30 judge pass (/tmp/al/h3). earshot: sub 20-60 Hz share is the one recurring miss; scenemix low-shelf on music tried and reverted (sub -28.8 -> -28.7).

## 02:00 ET — showcase rebuild
showcase.sh adds 'interact 2.2 6.0'. bench_mix score gains .55/.9 -> .8 (1.0 eerie)/1.1 chase after music presence fell to 50%. 23/23 launch-grade. Backups showcase.sh.pre_interact, bench_mix.py.pre_eerie.

## 02:17 ET — planner sliver rule
motion2 bestAngle: others (visible userData.head, visible parents) projected bbox; 2-45% in frame = +2.5. fz .8 candidate. Plans: chaseB .4 -> .8 (pursuer in frame), ferry/night/interact same. Backup motion2.part.pre_sliver_2026-12-18.

## 02:35 ET — audit + flinch snap
audit.sh full run (/tmp/audit18) flagged ferry arms 621 rad/s2 @7.43. react(): hit = spring(onset(x,.08), .24, .55). Backup motion2.part.pre_reactonset_2026-12-18.

## 03:10 ET — gesture pad
refit planning: pad = max over poses/subjects of |bbox corner . right - root . right| - .35 (visible opaque meshes only); SHOT_PLAN.pad = min(.3, pad/2); M2.frame o.pad widens xMin/xMax. Backups *.pre_pad_2026-12-18.

## 03:35 ET — Sound v2 sub room
scenemix _sub_room (SUB_UNDER env, default 14 LU) behind SOUND_V2. Backup scenemix.py.pre_sub_2026-12-18 (pre-change).
