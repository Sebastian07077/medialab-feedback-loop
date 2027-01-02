# Craft log

One entry per review run. Newest first. Each entry: what was reviewed, what the evidence says,
what was changed in code, and what to check next time.

## 2026-12-17 00:55 UTC (craft run 7:42 PM ET: Sound v2 shipped for block-3D)

No new renders to review. Engine item: Sound v2. New shared module `video-pipeline/pipeline/soundstage.py`: an original continuous score synthesized in code, stereo stage with equal-power panning and a synthesized room, whooshes into cuts, sub hits under reveals (`"reveal": true` on a scene), an end sting, voice ducking of 5 dB with a 1-3 kHz pocket, and a 2 dB mid cut on the voice. Wired into `gull-point/engine/render/mix.py` and `lanternfall/render/mix.py` (old mono mix via `SOUND_V1=1`; backups in `craft/backups/sound-2026-12-17/`). The series' identity beds and SFX are kept.

Earshot critique on Gull Point D01 (same picture, voice and SFX, -14 LUFS): "needs work" 18/23 → "launch-grade" 23/23. Music presence 25% → 100%, stereo width -40 → -13 dB, final moment -7.5 → -0.4 LU. Listenable A/B: `craft/engine/gullpoint_d01_sound_v1.mp4` vs `_v2.mp4`. Lanternfall: compiles, not yet heard (no voice track on disk). Not yet done: the AI-path `audio.py` (production thread to be told first).

## 2026-12-17 00:50 UTC (listening added: earshot + sfxwright)

Sebastian approved earshot (MIT, pinned commit 7a7f7c5) and sfxwright (MIT, vendored in `craft/vendor/sfxwright`). Openverse is allowed by the network but deliberately unused (copyright caution). `review_craft.py` now runs earshot `critique` (scorecard vs 7 professional reference films), earshot `timeline` (every sound event, sections, sync to cuts) and sfxwright `avsync` on every review. Set `CRAFT_LISTEN=0` to skip. These cannot judge speech content, emotion or taste.

First results:
- Gull Point D01 (ML-0013): "needs work". Music is heard in only 17% of the film (refs 67-100%, critical). It ends 7.5 LU quieter than the body on a 3.3 s fade instead of a sting. The mix is mono. Mids are harsh at 1-3 kHz. Only 36% of motion events get a sound, and 3 cuts have none (20.3, 26.3, 50.4 s). The AST model tagged 26-45 s as "speech synthesizer" (a hint that the narration reads synthetic).
- Door P3 (ML-0014, posted cut): "close". 4.0 s dead air at the end (already fixed in edit_ai by room tone), mono, thin low end (-38.6 dB sub share vs refs -16 to -4), 3 cuts with no sound.
- Note: ffmpeg ebur128 says ML-0013 is -15.3 LUFS; earshot reports -12.3. Trust ffmpeg for the -14 target.

Next: Sound v2 moves to the top of the engine roadmap (continuous ducked music bed, stereo panning, end stings, sub layer under reveals, a hit or whoosh on every cut).

## 2026-12-16 22:45 UTC (engine: look layer fx 1.0)

Sebastian set the six-pillar engine goal. Shipped `fx.part` (shared by Gull Point and Lanternfall): GTAO ambient occlusion at half resolution, bloom on practical lights, auto-focus depth of field, procedural grime, stains, roughness breakup and block-face shading, white surfaces capped at 74% albedo, volumetric shafts on shadow-casting spotlights, and an opt-in ground mist (on for Gull Point). Same 8 frames before and after are in `craft/engine/`. Stills went from 0.9 to 1.6 s. Lanternfall: local detail +20%, but crushed blacks rose from 17% to 22% (needs a fill-light pass). Gull Point: mist lowers global contrast on purpose. Roadmap: https://claude.ai/artifact/9kB2NuZF4YMfVATqxhkKCo. Backups are in `craft/backups/engine-2026-12-16/`.

## 2026-12-16 22:05 UTC (smoke-test follow-up)

The production thread re-edited door_p3 with the new edit_ai.py (passed in 203 s). Review of that cut: dead air gone (audio 100), cuts per 10 s up from 1.3 to 2.1, longest shot down from 9.4 to 8.5 s, PART tag clear of the eye. Two gaps found and fixed:
1. The hook still did not move: door_p3 opens on a hero clip, and the punch-in only applied to stills. `render_clip` now has the same 0.4 s punch (checked on test frames).
2. Voice analysis was silently skipped because librosa was missing in the production container. `craft_review()` now installs it when absent.

## 2026-12-16 21:45 UTC (first run)

**Reviewed:** 13 renders (AI path ML-0003, 0005, 0006, 0007, 0014, 0015, 0016; block-3D ML-0011, 0012, 0013, Unauthorized P2, Gull Point trailer v2, Lanternfall D01). Tool: `craft/review_craft.py`; sheets looked at by eye for the hooks of ML-0003, 0005, 0011, 0012, 0013 and the contact sheets of door_p3 and gullpoint_d01.

**What the evidence says**
- Hooks: 8 of 13 barely change picture in the first 2 s. The worst skip rates (42%, 41%) both had a giant "PART N" block over the face; the best (20%) had none. Small sample, logged as a hypothesis.
- Movement: AI-path stills are held 9-13 s at a time, and every AI-path video ends on 2-3.5 s of frozen, silent end card.
- Shading: Lanternfall D01 crushes a third of the frame to black. Gull Point's snow scenes blow out flat white, and block heads have no tonal change between faces.
- Voice: the Gull Point trailer narration repeats one melodic shape and always ends phrases falling (reads as reading). AI-path voice can only be measured approximately because the isolated track was not kept.

**Changed in code** (`video-pipeline/pipeline/edit_ai.py`, backup in `craft/backups/`)
1. 0.4 s punch-in on frame 1 of every AI-path video.
2. Part badge moved off the face: compact tag under the hook title.
3. Stills longer than 6.5 s split with a cut-in re-frame (skipped when laugh markers are on the shot).
4. Room tone under the vote/end card instead of digital silence.
5. The craft review now runs automatically at the end of every AI-path render, with the isolated voice, and writes to `craft/reviews/<id>/` and `craft_db.jsonl`.

**Check next run**
- First renders with these changes: confirm the punch, badge placement and cut-ins on the contact sheet, and that hook/longest-shot/dead-air flags are gone.
- Block-3D: try the shading fixes (exposure in white scenes, head face tints, lifted night fill) on a stills sheet before touching the full render.
- When 24 h skip rates come in for ML-0014..16 (old badge) and the first posts with the new badge, compare.

## 2026-12-17 7:42 AM ET run
- Review: no new renders; today's door_p4, rank_f_p5 and happy_man_p4 were already reviewed at 6:07 AM (scores 96 / 96 / 93; shared flags: quiet ending, long fade-out, mono, thin low end).
- Engine: this slot went to Sebastian's camera-framing request (engine v2.4: shot sizes, best-angle search, framing check; see craft/engine/SPRINT_DEVLOG.md). Roadmap order unchanged; Sound v2 for the daily pipeline stays next, and the review flags above support it.

## 2026-12-17 2:30 PM ET: craft/engine runs (10:42 AM and 1:42 PM, run together late)
- Review: no new renders since the 6:14 AM batch (door_p4, happy_man_p4, rank_f_p5, gullpoint_d02 all already in craft_db).
- Engine: the slots went to Sebastian's audio request (random-scene audio lab). 118/118 random scenes pass 8 checks; showcase gets earshot launch-grade 23/23, realness .74 -> .87 (bank ambiences, recorded-piano score). Details in craft/engine/SPRINT_DEVLOG.md. Repo commits 3b760d1, f78cd3c, bd19b5a.
- Not rolled out to series mixers: waiting on the loudness decision card.

## 2026-12-17 4:42 PM ET: craft/engine run
- Review: door_p4, rank_f_p5, happy_man_p4 were re-encoded at 11:14 UTC after their 11:07-11:13 reviews; re-reviewed. Same pattern on all 3: vote end card audio is ffmpeg brown noise (edit_ai._vote_tail), 25-27 LU under the body, 3.4-3.8 s fade, realness .02-.04 in that window. earshot flags it as a major ending issue on every daily.
- Engine (Sound v2 row, "end on a sting"): musicbed.endcard_sting (recorded-piano chord, rolled, stereo, room; realness .99). edit_ai uses it when SOUND_V2=1 or vote.sting; default off (rollout waits on the loudness card). door_p4 test: final moment -26.9 -> -3.3 LU (in range), fade 3.36 -> 2.52 s (in range), overall realness .69 -> .74, critique 17 -> 18 of 22. Evidence: craft/engine/samples_2026-12-17_evening/door_p4_ending_*.mp4. Backup: craft/backups/edit_ai.py.pre_sting_2026-12-17.
- Engine work earlier this afternoon: see SPRINT_DEVLOG (skin highlight rolloff, gaze pitch fix, whole-shot angle planning, audio stress tests, bank rebuilds).

## 2026-12-17 7:42 PM ET: craft/engine run
- Review: no new renders (the 3 dailies were re-reviewed at 4:42 PM). No new analytics rows.
- Engine (Sound v2 row, "stereo panning of SFX"): video-pipeline/pipeline/audio.py gets a stereo path behind SOUND_V2=1 / story.sound_v2 (default off): voice centre, music decorrelated with two short random-phase FIRs (width .8), effects equal-power panned (optional 4th cue value = pan; otherwise a gentle fixed spread, never hard sides). Test on unauthorized_p2 voice/timeline: earshot stereo width -40.0 dB (mono, flagged) -> -14.6 dB (in range). Mono fold-down is 1.5 dB quieter in the music only; dialogue unaffected. Evidence: craft/engine/samples_2026-12-17_evening/daily_mix_*.wav. Backup: craft/backups/audio.py.pre_stereo_2026-12-17.

## 2026-12-17 10:42 PM ET: craft/engine run
- Review: no new renders.
- Engine (Sound v2 row, "sub layer under reveals"): audio.music(sub=True) adds a sine an octave under the bass (root/4, soft attack); scenes with "reveal": true get soundstage.sub_hit on the cut. Both only under SOUND_V2 / story.sound_v2 (default off). Test on unauthorized_p2: earshot sub 20-60 Hz share -27.1 dB (flagged "thin bottom") -> -13.1 dB (in range); low 60-250 unchanged (-5.9); critique 15 -> 16 of 22. Backup: craft/backups/audio.py.pre_sub_2026-12-17.
- Sound v2 status for the daily pipeline: end-card sting, stereo, sub layer all built and tested behind one switch. Remaining Sound v2 items: hit/whoosh on every cut, continuous bed under end card. Rollout waits on Sebastian's loudness decision.

## 04:05 AM Dec 18 — overnight engine sprint
Fixed: chase stumble and ferry flinch arm snaps (eased onsets), interact crouch (camera + lift-with-legs pose), chase lamp-pole wipe and pursuer-in-frame (planner + new sliver rule), aerial opening crop, framer room for leans, pole edge-wear striping. Built: engine audit tool, box-edge wear and mist parting (off), Sound v2 sub room (off). Audio HARD round 3 30/30. Showcase 23/23. Open: ferry D staging (Kip's arm in Ansel's single).

## 7:42 AM Dec 18 — craft run
A. Review: no new renders since the Dec 17 dailies (all 30 files already in craft_db; no 2026-12-18 render folder). Nothing to score.
B. Engine: the overnight sprint already covered this run's roadmap work (Motion v2 snaps, edge wear, mist parting, Sound v2 sub layer). Roadmap doc statuses updated: row 2 in progress, row 6 partly built, row 7 tested and kept off.
C. Next run: Motion v2 secondary motion on accessories (Juno's bun, Ansel's coat tail), measured with armTrace-style lag traces.

## Dec 18 (morning) — CINE 1.0 cinematography overhaul (Sebastian's camera request)
- Root causes of the "mechanical" camera: FOV ramps used as zooms (ferry 150/301 frames, aerial 152/301), camera positions bolted to actors with direct lookAt, no lens model, per-frame refit breathing, no clipping check, shake on every shot, no shot grammar.
- New library `render/cine.part` + `render/CINE_README.md`: 24/35/50/85 full-frame lenses (one per shot), head/body-based sizes with headroom and thirds for 9:16, min-jerk push/pull/track/crane/orbit/OTS/rack focus, scene-purpose grammar, clipping solve, camAudit metrics. Bench only (`"cine": true`); production build unchanged.
- Bugs found on the way: eye height read from the neck pivot (fixed: 55% up the head box); subject height measured mid-crouch when the first still was a crouch (fixed: measured on the rest pose at setPlan); audit used stale head matrices (fixed).
- Measured old → CINE: FOV-change frames 150→0 (ferry), 152→0 (aerial); max jerk 28→9, 28→16, 30→6, 43→6, 51→4; no shot needed a scenery correction; no character blocks a subject.
- Next: port CINE to production `gull.part` cameras only with Sebastian's go-ahead.

## 10:42 AM Dec 18 — craft run (fired during the CINE overhaul, handled at 12:36 PM)
A. Review: no new renders (Dec 17 dailies already in craft_db; no Dec 18 renders). Nothing to score.
B. Engine: this cycle's engine work was CINE 1.0 (camera overhaul Sebastian asked for at 8:28 AM): library, 5 bench scenes rebuilt, QC pass, 4 before/after videos in craft/engine/samples_2026-12-18_cine/. No second roadmap item this run, so the machine stayed on one render at a time.
C. Next run: Motion v2 secondary motion (Juno's bun, Ansel's coat tail), unless Sebastian gives the go-ahead to port CINE to the Gull Point episode cameras.

## 1:42 PM Dec 18 — craft run
A. Review: new render gullpoint_d02_v2_cine.mp4 (Part 2 re-shot with CINE cameras, same audio/captions as Dec 17). review_craft: overall 100, audio 95 (heard: 29% of motion events have a sound; partly inflated by the new cuts/camera moves), 23 cuts (4.3/10 s), longest shot 5.5 s, -13.9 LUFS. Frames checked by eye every ~2 s: faces readable, no blocked lenses; two soft spots (Juno single 0:38 partly behind Wren, Kip cropped at frame edge 0:21).
B. Engine: CINE ported to the episode engine as a separate build (render/build_cine.sh + d02_cine.part, PAGE env in render.mjs/qc.mjs); production page.html untouched. Added blocking-aware angle search (eye/chin/cheek rays vs solids and other actors). No second roadmap item: the machine ran one render at a time.
C. Next: Sebastian's review of Part 2 v2; then Motion v2 secondary motion.

## 4:42 PM Dec 18 — craft review run (engine frozen)
A. Review: two new renders from the format-redesign thread (gull-point/poc/gullpoint_bellecam_poc.mp4, gull-point/bellecam/day02/gullpoint_d02_bellecam.mp4). bellecam POC: -14.9 LUFS, realness .95, music 86%, sync 75%; earshot's one major flag is sparse audio (0.6 onsets/s vs refs 2.5–8.2): UI foley on on-screen actions would help. day02 bellecam: overall 89, hook 75, audio 59; two major earshot flags: loudness swings 21.2 LU (quietest 0:22.6–0:25.6 at -34.6 LUFS short-term, loudest ~0:13.4 at -11.6) and sparse audio (1.0 onsets/s); -16.2 LUFS integrated; 7 cuts, longest shot 13.2 s. No blockers. Dec 14 rank_f renders predate the db and were left alone.
B. Blockers: none.
C. Engine frozen: no engine work this run.

## 7:42 PM Dec 18 — craft review run (engine frozen)
A. Review: gull-point/bellecam/day02/gullpoint_d02_bellecam_final.mp4 (Belle Cam thread). Overall 100 (audio 95); the earlier loudness-swing and sparse-audio flags are gone; one low flag: 30% of motion events have a sound. 11 cuts (2.9/10 s), longest shot 7.8 s. The kokoro/_v2 file is an intermediate; skipped.
B. Blockers: none. C. No engine work.

## 10:42 PM Dec 18 — craft review run (engine frozen)
A. Review: murkwell-shorts/sneeze_money/renders/sneeze_money_final.mp4. Overall 98 (audio 83). Medium: dead air 38.5–40.0 s (fill with room tone or an SFX). Low: very high motion peaks (p90 26, check shake), pauses over 1.2 s at 29.9/38.2/47.6/53.5, 30% of motion events with a sound. 41 cuts (6.3/10 s), longest shot 3.6 s, -15.1 LUFS. _clean.mp4 is the no-caption variant; skipped.
B. Blockers: none (dead air is a mix fix, not an engine limitation). C. No engine work.

## 7:42 AM Dec 19 — craft review run (engine frozen)
A. Review: murkwell-shorts/sneeze_money/renders/sneeze_money_v2_final.mp4. Overall 97. The v1 dead air is gone. Medium: one 8.8 s shot (break it or keep it if the hold is the joke). Low: motion peaks p90 32, pauses at 49.1/54.8, 20% of motion events with a sound. 36 cuts, -15.2 LUFS. _clean variant skipped.
B. Blockers: none. C. No engine work.

## 10:42 AM Dec 19 — craft review run (engine frozen)
A. Review:
- murkwell-shorts/name_growth/renders/name_growth_final.mp4: overall 88, hook 63. High: first 3 s move less than the rest and have no cut; medium: the picture barely changes in the first 2 s. Low: pause at 17.6 s, 21% of motion events with a sound. 27 cuts, -15.3 LUFS.
- gull-point/bellecam/day03/gullpoint_d03_bellecam.mp4: overall 99 (audio 88). Medium: sound lags picture by 136 ms (shift SFX earlier). 12 cuts, longest 7.2 s, -14.4 LUFS.
B. Blockers: none. C. No engine work.

## 1:42 PM Dec 19 — craft review run (engine frozen)
No new renders since 10:42 AM. No blockers, no engine work.

## 4:42 PM Dec 19 — craft review run (engine frozen)
A. Review: murkwell-shorts/clone_lies/renders/final.mp4: overall 100 (audio 95, low flag: 21% of motion events with a sound). 28 cuts, longest 5.6 s, -14.9 LUFS. animation_overhaul tech demos and before/after are internal comparisons; not scored.
B. Blockers: none. C. No engine work.

## 7:42 PM Dec 19 — craft review run (engine frozen)
A. Review: murkwell-shorts/clone_lies/v2/ep003_v2_final.mp4: overall 98. Medium: one 11.7 s shot (break it unless the hold is the joke). Low: motion peaks p90 40, 15% of motion events with a sound. 12 cuts (1.8/10 s, down from 4.3 in v1), -14.7 LUFS.
B. Blockers: none. C. No engine work.

## 10:42 PM Dec 19 — craft review run (engine frozen)
A. Review:
- murkwell-shorts/evil_child/final.mp4: overall 99. Low: pauses over 1.2 s at 10.6/18.9/24.1/31.8/51.0, 11% of motion events with a sound. 37 cuts, -14.4 LUFS.
- clone_lies/v2/ep003_v2_final.mp4 (re-rendered since 7:42 PM): overall 97. Same 11.7 s shot; audio now flags a thin low end and harsh 1–3 kHz mids (low severity).
B. Blockers: none. C. No engine work.

## 7:42 AM Dec 20 — craft review run (engine frozen)
A. Review: murkwell-shorts/evil_child/v4/evil_child_v4_final.mp4: overall 99, same low flags as v3 (five pauses over 1.2 s, 11% of motion events with a sound). 40 cuts, longest 6.9 s, -14.4 LUFS. evil_child/final.mp4 re-touched; same scores as 10:42 PM.
B. Blockers: none. C. No engine work.

## 10:42 AM Dec 20 — craft review run (engine frozen)
A. Review: murkwell-shorts/evil_child/v7/evil_child_v7_final.mp4: overall 99, same low flags as v4. 41 cuts, -14.4 LUFS.
B. Blockers: none. C. No engine work.

## 2026-12-20 1:42 PM ET — review run
No new renders since the 10:42 AM run. No new analytics snapshots reviewed. Engine freeze in force; nothing built.

## 2026-12-20 4:42 PM ET — review run
New: murkwell-shorts/ep005 v3, v4, v6 (What If #5, coma reset). Reviewed v6 only; v3/v4 superseded.
- ep005_v6_final: overall 94 (hook 100, motion 100, pacing 95, audio 0). 46 cuts, longest shot 3.8 s. Hook strip checked: car, $3.00 placard, salesman, all readable.
- Audio is the blocker the thread's own reviews could not score (stills only): -18.3 LUFS (needs +4.2 dB to -14, TP -1 dBTP); music only in 47% of 5 s windows (none 0:00-0:10, 0:15-0:40); 1.9 s dead air 1:05.4-1:07.4; 29/50 visual events have no sound onset.
- Proposed fix (not built, engine freeze): continuous music bed ducked 3-6 dB under VO, room tone in holes, LOUDGATE normalise to -14 LUFS. Sent to the ep005 thread.

## 2026-12-20 7:42 PM ET — review run
- ep005_v6_final re-mixed at 4:47 PM: overall 96 (was 94), audio 88 (was 0). -14.3 LUFS, continuous bed, dead air gone; earshot verdict launch-grade (22/23 in range). Remaining medium: 29/50 visual events lack a sound onset; 33% monotone phrases. No blocker.

## 2026-12-20 10:42 PM ET — review run
- ep005_v7_final (What If #5): overall 100, earshot launch-grade 23/23, -14.3 LUFS, 46 cuts, longest shot 4.0 s. Contact sheet checked: readable, consistent sets and captions. Only low flag: pauses >1.2 s at 17.0/24.6/36.8/45.3/65.5. No blocker.

## 2026-12-21 7:42 AM ET — review run
No new renders since 10:42 PM Dec 20. Engine freeze in force; nothing built.

## 2026-12-21 10:42 AM ET — review run
No new renders since 10:42 PM Dec 20. Engine freeze in force; nothing built.

## 2026-12-21 1:42 PM ET — review run
No new renders since 10:42 PM Dec 20. Engine freeze in force; nothing built.

## 2026-12-21 4:42 PM ET — review run
No new renders since 10:42 PM Dec 20. Engine freeze in force; nothing built.

## 2026-12-21 7:42 PM ET — review run
- ep006_final (What If: everyone's price): overall 91, earshot launch-grade 20/23, -14.0 LUFS, 52 cuts, longest 3.8 s.
- Hook / high: first 3 s are one static shot with no cut (hook motion 2.9 vs median 3.3). Frame 0 shows an empty red ring before "$500" pops in at 0.5 s. Proposed fix: open with $500 already on screen, add a push-in or a cut at 1.0-1.5 s. Low: thin bass, near-mono, harsh mids. Not a blocker; sent to the episode thread.

## 2026-12-21 10:42 PM ET — review run
- ep006_final (re-cut): overall 99, hook fixed (100). -14.0 LUFS, launch-grade 20/23.
- ep006_tight_final (78.5 s): overall 98, hook 100, but music heard in only 56% of 5 s windows (none 0:00-0:05, 0:25-0:40, 0:45-1:00); earshot "close". Sent to the episode thread. No blocker.

## 2026-12-22 7:42 AM ET — review run
- ep007_final (Richest Man Alive part 2, 74.7 s): overall 98, hook 100, 61 cuts, -14.1 LUFS. Contact sheet checked: clean, readable, consistent. Critical (audio): music heard in only 33% of 5 s windows (none 0:00-0:05, 0:10-0:15, 0:25-0:30, 0:35-1:05).
- ep006_tight_final re-rendered: unchanged, 98, music in 56% of windows.
- Pattern (review, n=3: ep005 v6, ep006 tight, ep007): music beds stop and start instead of running continuously under VO. Proposed fix (not built): a continuous-bed rule in the mix step, ducked 3-6 dB under VO. Sent to the ep007 thread.

## 2026-12-22 10:42 AM ET — review run
- ep007_final remixed: overall 99, audio 90, launch-grade 21/23, -14.5 LUFS. Music-bed gap fixed.
- ep006_post_this (tight cut, 78.5 s): overall 99, launch-grade 20/23, -14.0 LUFS. Music-bed gap fixed.
- gate_before_after.mp4 (studio demo) skipped: comparison reel, not an episode. No blockers.

## 2026-12-22 1:42 PM ET — review run
- ep008_final (restart, 75 s): overall 99, launch-grade 21/23, -14.9 LUFS, 62 cuts, longest 2.4 s. Contact sheet: clean; the 15.6 s frame is an abstract extreme close-up that reads unclearly as a still (low, check in motion).
- ep009_final (75 s): overall 99, launch-grade 21/23, -14.6 LUFS, 55 cuts. Contact sheet clean, emotional payoff reads.
- Music beds continuous in both. No blockers.

## 2026-12-22 4:42 PM ET — review run
- ep008_final and ep009_final re-rendered (old versions moved to final/v1/): both overall 99, launch-grade 21/23, -14.8 / -14.7 LUFS, longest shot 3.2 s. No blockers.

## 2026-12-22 7:42 PM ET — review run
No new renders since 4:42 PM. Engine freeze in force; nothing built.

## 2026-12-22 10:42 PM ET — review run
No new renders since 4:42 PM. Engine freeze in force; nothing built.

## 2026-12-23 7:42 AM ET — review run
- ep010_final (Only Man on Earth p1, 79.1 s): overall 100, launch-grade, -14.6 LUFS.
- ep011_final (p2, 90.3 s): overall 99, launch-grade, -14.6 LUFS.
- ep012_final (Mimic Apocalypse, horror, 75 s): overall 98, -14.4 LUFS, but music detected in only 20% of 5 s windows (none 0:00-0:40, 0:50-1:10) and one 6.5 s shot. May be deliberate horror ambience the detector does not count as music; flagged to the episode thread to confirm. Not a blocker.

## 2026-12-23 10:42 AM ET — review run
- ep010/ep011/ep012 finals re-written since 7:42 AM; re-reviewed with identical results (100 / 99 / 98). ep012 music-detection flag unchanged; already with the episode thread. No blockers.

## 2026-12-23 1:42 PM ET — review run
No new renders since 10:42 AM. Engine freeze in force; nothing built.

## 2026-12-23 4:42 PM ET — review run
No new renders since 10:42 AM. Engine freeze in force; nothing built.

## 2026-12-23 7:42 PM ET — review run
No new renders since 10:42 AM. Engine freeze in force; nothing built.

## 2026-12-23 10:42 PM ET — review run
- ep013_final (attention, 70 s): overall 100, launch-grade, -14.5 LUFS, 62 cuts.
- short_cuts: cut01_whos_asking (14.4 s) 97, voice monotone 50% (medium); cut02_what_boyfriend (19.3 s) 99, earshot "close"; cut03_gone_fishing (17.4 s) 100. All -14.0 to -14.3 LUFS.
- *_noai.mp4 variants of ep003/005/006/007/009, name_growth and sneeze_money appeared (no notes found on what changed). Not re-reviewed. Note: if these drop the on-video AI disclosure, the platform AI label still has to be applied at posting.
- ep010-012 finals touched again; already reviewed. No blockers.

## 2026-12-24 7:42 AM ET — review run
- ep014_v2_final (No Filter, thought broadcast, 69.9 s): overall 97, -14.4 LUFS, 60 cuts. Contact sheet clean and readable. Earshot "close" with 2 majors: music in only 57% of 5 s windows (none 0:05-0:25, 0:50-0:55, 1:05-end) and too many salient hits (2.0/s vs refs up to 1.66/s). Sent to the episode thread. Not a blocker.
- ep014 v1 superseded; assets/reactions clips are source assets, not reviewed.

## 2026-12-24 10:42 AM ET — review run
- ep014_v3_final: overall 99, -14.5 LUFS. Music-bed gap fixed; hit density still high (2.06/s vs refs up to 1.66/s), earshot "close". Already sent to the episode thread.
- ep014_v2_new_sound_final: 98, same hit-density flag; superseded by v3.
- clips/ep014_tiktok_buddy (10.2 s): 99; dense hits, no loudness peak for the payoff (0.6 LU over body).
- clips/max_follow_ending (2.1 s end tag): hook flags not applicable to a tag. No blockers.

## 2026-12-24 1:42 PM ET — review run
No new renders since 10:42 AM. Engine freeze in force; nothing built.

## 2026-12-24 4:42 PM ET — review run
No new renders since 10:42 AM. Engine freeze in force; nothing built.

## 2026-12-24 7:42 PM ET — review run
- ep015_final (crow part 1, 75.1 s): overall 100, earshot 23/23 launch-grade, -15.1 LUFS, 57 cuts.
- ep016_final (crow part 2, 74.6 s): overall 99, launch-grade 22/23, -15.2 LUFS, 64 cuts.
- crow_kit/crow_animation_test.mp4: asset test, not reviewed. No blockers.

## 2026-12-24 10:42 PM ET — review run
No new renders since 7:42 PM. Engine freeze in force; nothing built.

## 2026-12-25 7:42 AM ET — review run
No new renders since 7:42 PM Dec 24. Engine freeze in force; nothing built.

## 2026-12-25 10:42 AM ET — review run
No new renders since 7:42 PM Dec 24. Engine freeze in force; nothing built.

## 2026-12-25 1:42 PM ET — review run
No new renders since 7:42 PM Dec 24. Engine freeze in force; nothing built.

## 2026-12-25 4:42 PM ET — review run
No new renders since 7:42 PM Dec 24. Engine freeze in force; nothing built.

## 2026-12-25 7:42 PM ET — review run
No new renders since 7:42 PM Dec 24. Engine freeze in force; nothing built.

## 2026-12-25 10:42 PM ET — review run
No new renders since 7:42 PM Dec 24. Engine freeze in force; nothing built.

## 2026-12-26 7:42 AM ET — review run
- ep017_final (talent part 1, 74.9 s): overall 100, launch-grade 22/23, -15.0 LUFS, 66 cuts.
- ep018_final (talent part 2, 74.9 s): overall 99, launch-grade 22/23, -15.4 LUFS, 70 cuts.
- face_engine/final demos (before_after, face_demo, face_demo_master): engine demos from another thread, not episodes; not reviewed. No blockers.

## 2026-12-26 10:42 AM ET — review run
No new renders since 7:42 AM. Engine freeze in force; nothing built.

## 2026-12-26 1:42 PM ET — review run
- ep019_final (family replaced, 75 s): overall 87. Hook / high: first 3 s static with no cut (motion 2.5 vs median 4.1). Audio: 2 s silent holes in the last 13 s (1:01-1:14), dead air 1:12.5-1:14, 31/46 visual events without a sound onset; earshot "close".
- ep019 openings: A_message_first hook 63 (likely what the final uses), B_voice_first hook 100 (overall 97), C_rehearsal_first hook 63 (overall 80). Recommend B. Sent to the episode thread.
- ep020_final (fairy godparents, 50.4 s): overall 100, launch-grade, -14.8 LUFS. Contact sheet checked: fairy designs read as original (blue and lilac block characters, no franchise look-alike). B_dare opening identical score.
- nofilter clips: clip2_lobster 99; clip1_meeting and clip3_dinner 95 with music missing in their second halves (critical on earshot) and dense hits.
- *_no_subtitles variants not reviewed separately. No blockers.

## 2026-12-26 4:42 PM ET — review run
- ep019_opening_B (new full cut with opening B): overall 98, hook 100. Remaining: three silent holes in the ending (longest 2.0 s at 1:12.4-1:14.5), dead-air flag cleared.
- ep019_final re-mixed: still opening A, hook 63, overall 87; ending holes reduced to three.
- Not a blocker; already with the episode thread.

## 2026-12-26 7:42 PM ET — review run
- ep021_final (wife, 28.5 s): overall 99, launch-grade, -14.4 LUFS. Openings B_ringing (26.5 s) 99 and C_kids (31.3 s) 99; the tool does not separate them, so the pick is a creative call.
- ep020_final re-written: 100, unchanged. Openings B_dare, C_photo_first, D_330 all 100; same note.
- No blockers.

## 2026-12-26 10:42 PM ET — review run
No new renders since 7:42 PM. Engine freeze in force; nothing built.

## 2026-12-27 7:42 AM ET — review run
No new renders since 7:42 PM Dec 26. Engine freeze in force; nothing built.

## 2026-12-27 10:42 AM ET — review run
- ep021_v2_final (wife, 46.8 s): overall 99, launch-grade, -14.6 LUFS.
- dance_german_flow (2 files, 14.4 s and 12.4 s): visuals hook 100 and motion 100. Audio flags (silence after 2.0 s, -inf LUFS) are expected: per README the song is added inside TikTok from its licensed library, not baked in. Re-check the mix in the TikTok draft before posting. Choreography follows a public trend reel; the song is used only through the platform library. No blockers.

## 2026-12-27 1:42 PM ET — review run
- New series folder hollow-mark/: only a fight test (ep01/tests/fight_test_01_kael_vs_ren.mp4), not an episode; not reviewed. Will review its episode renders when they land.
- No other new renders. No blockers.

## 2026-12-27 4:42 PM ET — review run
- hollow-mark/: combat_v2 tests (A/B/C, before/after), combat_v3 previews and ep01/holding first cut. All work in progress or held, no final episode; not reviewed. No blockers.

## 2026-12-27 7:42 PM ET — review run
- hollow-mark/: audit, benchmark, hybrid look and video_model_test files (generated video model outputs plus side-by-side). These are engine and look benchmarks from another thread, not episodes; not reviewed. No final episode renders. No blockers.

## 2026-12-27 10:42 PM ET — review run
- hollow-mark ep01 rough cut 1 (gravemark_ep01_rough_cut_1, 66.1 s): overall 98, launch-grade 21/23, -14.9 LUFS, 31 cuts, longest shot 7.9 s. Contact sheet: anime-styled cast reads clearly, rank-reveal and fire beats legible. Notes for the final: rendered at 720x1280, where Murkwell finals are 1080x1920; one 7.9 s shot; sparse sound (2.0 onsets/s). It is a rough cut, so these are not blockers.
- Many ep01/night and ep01/paid shot clips, spar5 and hook tests: source shots, not reviewed.

## 2026-12-28 7:42 AM ET — review run
- Gravemark ep01 final_painted (72.5 s, 1080x1920): overall 96, -14.8 LUFS. Contact sheet: painted anime frames are strong, consistent and legible; hook 100. Flags: slow cutting (17 cuts, 2.3 per 10 s vs 5-9 on Murkwell), one 11.2 s shot, sparse sound (1.9 onsets/s, 66 of 108 visual events without an attack). Earshot "close". Sent to the series thread. Not a blocker.

## 2026-12-28 10:42 AM ET — review run
- Gravemark ep01 final_painted_v2 (71.8 s): overall 94, earshot launch-grade 21/23, -14.9 LUFS. Sound density improved (no "sparse" flag). Still 14 detected cuts with the longest at 12.8 s; soft dissolves between painted frames may be under-counted as cuts. New: 33% monotone phrases. Already with the series thread. Not a blocker.

## 2026-12-28 1:42 PM ET — review run
- Gravemark ep01 final_painted_v3 (74.9 s): overall 97, earshot launch-grade 22/23, -14.9 LUFS. Sound-sync flags cleared.
- Tool limitation found: the reported 19.6 s "shot" (55.3 s to end) is at least 5 distinct shots (stills at 56/60/64/68/72 s show 5 different framings). Cut detection misses the soft dissolves between painted frames, so the cut count and long-shot flags on the Gravemark painted cuts (v1/v2/v3) are false positives. Treat Gravemark pacing scores as unreliable until review_craft detects dissolves. Proposed fix, not built: add a histogram-difference dissolve detector over 6-12 frame windows. Correcting my earlier note to the series thread.
- promo_final_attack (12.2 s): overall 90; its hook and long-shot flags may be the same dissolve issue.

## 2026-12-28 4:42 PM ET — review run
- ep022_final (lie counter, 54.7 s): overall 99, launch-grade 22/23, -14.4 LUFS, 30 cuts.
- ep023_final (stolen years, 54.9 s): overall 100, launch-grade 23/23, -14.2 LUFS, 29 cuts.
- ep023 evidence/animatic: pre-production, not reviewed. No blockers.

## 2026-12-28 7:42 PM ET — review run
- Gravemark ep01 final_blocky_v2 (block-3D version, 74.9 s): overall 98, launch-grade 21/23, -14.9 LUFS, 38 cuts, longest 6.3 s. One medium flag: 42 of 68 visual events have no sound onset. blocky v1 superseded.
- ep023_final re-written: unchanged, 100.
- combat-engine/films (locomotion, light vs heavy, connected fight, remnant, cinematic, pass2 A/B): engine demo films from another thread, not episodes; not reviewed. No blockers.

## 2026-12-28 10:42 PM ET — review run
- ep024_final (night shift p1, 61.6 s): overall 99, launch-grade 22/23, -15.1 LUFS, 38 cuts.
- ep025_final (night shift p2, 70.5 s): overall 99, launch-grade 22/23, -14.9 LUFS, 45 cuts; one medium flag (32 of 51 visual events without a sound onset). No blockers.

## 2026-12-29 7:42 AM ET — review run
No new renders since 10:42 PM Dec 28. Engine freeze in force; nothing built.

## 2026-12-29 10:42 AM ET — review run
- ep024/ep025 finals re-written; re-reviewed, unchanged (99 / 99). No blockers.

## 2026-12-29 1:42 PM ET — review run
No new renders since 10:42 AM. Engine freeze in force; nothing built.

## 2026-12-29 4:42 PM ET — review run
No new renders since 10:42 AM. Engine freeze in force; nothing built.

## 2026-12-29 7:42 PM ET — review run
No new renders since 10:42 AM. Engine freeze in force; nothing built.

## 2026-12-29 10:42 PM ET — review run
No new renders since 10:42 AM. Engine freeze in force; nothing built.

## 2026-12-30 7:42 AM ET — review run
No new renders since 10:42 AM Dec 29. Engine freeze in force; nothing built.

## 2026-12-30 10:42 AM ET — review run
- ep026_final (double minute, 71.1 s): overall 100, launch-grade 23/23, -14.4 LUFS.
- ep027_final (doubling mom, 73.4 s): overall 99, launch-grade 22/23, -14.4 LUFS.
- ep028_final (embarrassment, 75 s): overall 98, earshot "close"; the loudest 3 s around 0:43.9 hit -9.5 LUFS short-term, 4.5 LU over the body (refs up to 3.5). Low severity: a loud spike, not clipping. No blockers.

## 2026-12-30 1:42 PM ET — review run
No new renders since 10:42 AM. Engine freeze in force; nothing built.

## 2026-12-30 4:42 PM ET — review run
No new renders since 10:42 AM. Engine freeze in force; nothing built.

## 2026-12-30 7:42 PM ET — review run
- ep029_final (resolutions, 14.6 s short): overall 92, -14.5 LUFS. The hook flag is a soft false positive: hook motion (13.0) is above the median (12.1), and the strip shows the resolution card pop at 0.5 s, the "LEGALLY BINDING" stamp at 1.5 s and the 12:01 AM / donut turn at 3 s. It fired only because there is no hard cut. One 7.0 s shot.
- ep030_final (double Dave, 62.3 s): overall 100, launch-grade 22/23, -14.3 LUFS. No blockers.

## 2026-12-30 10:42 PM ET — review run
No new renders since 7:42 PM. Engine freeze in force; nothing built.

## 2026-12-31 7:42 AM ET — review run
No new renders since 7:42 PM Dec 30. Engine freeze in force; nothing built.

## 2026-12-31 10:42 AM ET — review run
No new renders since 7:42 PM Dec 30. Engine freeze in force; nothing built.

## 2026-12-31 1:42 PM ET — review run
No new renders since 7:42 PM Dec 30. Engine freeze in force; nothing built.

## 2026-12-31 4:42 PM ET — review run
No new renders since 7:42 PM Dec 30. Engine freeze in force; nothing built.

## 2026-12-31 7:42 PM ET — review run
No new renders since 7:42 PM Dec 30. Engine freeze in force; nothing built.

## 2026-12-31 10:42 PM ET — review run
No new renders since 7:42 PM Dec 30. Engine freeze in force; nothing built.

## 2027-01-01 7:42 AM ET — review run
No new renders since 7:42 PM Dec 30. Engine freeze in force; nothing built.

## 2027-01-01 10:42 AM ET — review run
No new renders since 7:42 PM Dec 30. Engine freeze in force; nothing built.

## 2027-01-01 1:42 PM ET — review run
No new renders since 7:42 PM Dec 30. Engine freeze in force; nothing built.

## 2027-01-01 4:42 PM ET — review run
No new renders since 7:42 PM Dec 30. Engine freeze in force; nothing built.

## 2027-01-01 7:42 PM ET — review run
No new renders since 7:42 PM Dec 30. Engine freeze in force; nothing built.

## 2027-01-01 10:42 PM ET — review run
No new renders since 7:42 PM Dec 30. Engine freeze in force; nothing built.

## 2027-01-02 7:42 AM ET — review run
No new renders since 7:42 PM Dec 30 (14 empty runs in a row). Engine freeze in force; nothing built. Flagged to Sebastian that production looks paused; offered to slow the schedule to once a day.
