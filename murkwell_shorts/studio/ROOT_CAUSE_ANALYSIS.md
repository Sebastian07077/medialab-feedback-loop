# Root-cause analysis: why the same defects kept shipping

Scope: What If Ep001 (Sneeze Money), Ep002 (Name Growth), Ep003 (Clone Lies), Ep004 (Evil Child, v1 and v2), plus the animation overhaul report.
Evidence: each episode's DELIVERY.md, the v2 Evil Child camera audit (`episodes/ep004_camqa_before.md`), the 30 fps animation validator runs, and code measurements in the engine.
Labels: **[measured]** = counted or reproduced; **[documented]** = written in an earlier delivery note; **[inferred]** = my explanation of the evidence.

## 1. What kept going wrong

| Defect class | Ep001 | Ep002 | Ep003 | Ep004 v2 | Where it was caught |
|---|---|---|---|---|---|
| Camera shows the wrong thing (back of head, a wall, a foreground head, cropped face) | manager's head blocking the office exit **[documented]** | - | "bedroom camera angles", supermarket shot "looking at a wall", government reverse angle **[documented]** | 25 framing flags (3 critical, 22 high) in 21 of 46 shots; 18 shots after removing 3 intentional framings **[measured]** | by eye, late, after full renders (or not at all) |
| Text or faces colliding with the caption band | captions touching the BREAKING NEWS bar **[documented]** | - | - | 3 shots with the face in the caption band **[measured]** | by eye |
| Characters intersecting each other or props | - | bowl slides, mom eats on **[documented]** | clone overlapping Max's head **[documented]** | Max10 walking through the boy at the market cut **[measured]** | by eye or not caught |
| Motion pops (snap turns, head whips, foot slides) | - | - | 3 head whips on Max **[measured, overhaul report]** | 180° head flip on Max5 (19.1 s), 65° body snap on young Mom (18.3 s) **[measured]** | validator existed but was not a gate |
| Story prop not visible | - | - | - | the returned wallet was invisible for the whole wallet shot **[measured]** | never caught before this audit |
| Hidden state leaks between scenes | - | - | - | crown/pose leaking from the throne into the council chamber, crowds hidden by a default **[documented in v1 to v2 fixes]** | by eye |

The pattern: camera placement is the single most frequent defect class, in every episode, and it was always found by a human-style look at finished frames instead of by a check that runs before rendering.

## 2. Root causes, with evidence

### RC1. Cameras were written as world coordinates, not as intent  (primary cause)
- Ep004 shot code contained **53 literal camera keys** (22 in `e4_shots`, 31 in `e4_mid`) versus **6** auto-framed (`FR`) and **10** `e4CU` close-ups **[measured]**.
- A literal key such as `[-3.6, 2.0, 4.6] -> [-0.9, 1.0, 1.4]` encodes nothing about who must be seen. When blocking changed (an actor moved, a head turned), the camera silently kept pointing at the old spot.
- Auto-framing with occlusion search existed (`M2.bestAngle`) but was bypassed because it was slow and had no notion of faces, caption safety or shot type **[measured: `best: false` on every FR call in Ep004]**.
- The close-up helper `e4CU` placed the camera at a fixed bearing with no knowledge of where the face pointed, which produced most of the back-of-head shots **[measured: shots 7-13, 16, 18 in the v2 audit]**.

### RC2. Nothing validated cameras  (primary cause)
- The validator (`qa.mjs`) checked bodies and feet only; the only camera check was `camera_in_body` **[measured]**.
- No check existed for face visibility, crop, headroom, occlusion, caption band, near-field obstruction or camera motion.

### RC3. The validator gave false alarms at preview frame rates, so it was ignored  (enabling cause)
- Thresholds were per-frame at 30 fps. At 6 fps every 1.2 m/s walk read as a "teleport" **[measured]**. A noisy validator trains people to skip it, which is what happened.

### RC4. The implementer was the only reviewer, and review came after the expensive render  (process cause)
- Stills were sparse and chosen by the same person who placed the cameras. No storyboard or animatic existed, so framing was first seen in a full-resolution render (about 2 s/frame, 7-16 s/frame in the plaza) **[measured]**.
- Fixing a shot meant re-rendering long ranges by hand; there was no shot-level re-render tool **[measured: manual ffmpeg splices in v1/v2]**.

### RC5. Performance systems had silent edge cases  (engine cause)
- **Gaze**: when a look target passed straight behind a character, the head flipped from one shoulder to the other in one frame (Max5, 19.1 s: 3.3 rad in 0.15 s) **[measured]**.
- **Departure**: a walk that began after a hold took its starting yaw from the run being started instead of the previous one, snapping young Mom 65° in one frame **[measured]**.
- **Prop hand-off**: two `e3Hold1` calls per frame on the same prop (giver, then receiver) meant the receiver's "not holding" call hid the prop the giver was holding **[measured]**.
- **Child-scale walking**: the walk cycle slides the feet at child scale (1.6-3.3 cm/frame vs a 1.2 cm limit) **[measured]**. This is an engine limit, not a bug.

### RC6. API footguns
- Crowd `ts` default of -50 hid entire crowds; shared character objects carried pose and prop state between scenes **[documented, fixed in v2]**.
- A head-pitch sign convention (+ is down) led to Mom looking up at a vase on the floor **[measured]**.

## 3. Engine limit vs scene construction vs review (the question asked)
Counted over the 27 defects that were present in the shipped v2 (`defect_registry.json`, origin "v2 shipped"):

| Cause | Count | Fix type |
|---|---|---|
| Scene construction: camera placement | 16 | reusable: cinematography library + camera validator (14 fixed, 2 accepted exceptions) |
| Scene construction: staging (paths, pitch sign) | 2 | scene fixes, caught by the 30 fps validator |
| Engine bugs (gaze flip, departure snap, prop hand-off) | 3 | engine fixes + regression tests that fail on the old engine |
| Engine limits (child walk slide, turn-in-place pops, stairs) | 3 | documented; staged around where it showed (standing performance) |
| Editorial choices flagged by the validator | 2 | accepted, documented |
| Cosmetic (look-alike extras) | 1 | open |
| Review process | all 27 reached a delivered "final" | process: gates, storyboard, independent review |

## 4. What was changed (each maps to a cause)
- RC1 -> `CINE` cinematography library: every camera is described by shot type + subject + intent and solved against the posed scene. See `CINEMATOGRAPHY.md`.
- RC2 -> `camqa.mjs` camera validator (face, crop, headroom, occlusion, caption band, obstruction, foreground, story prop, camera motion). See `QC_WORKFLOW.md`.
- RC3 -> rate-based animation thresholds; the same episode now gives the same verdict at 6 and 30 fps.
- RC4 -> storyboard sheet tool, preview renders, change detection and shot-level re-render; independent visual review as a required gate.
- RC5 -> gaze side-hint, departure blend from the previous run, prop holder tracking, scene pitch fix; all pinned by regression tests that fail on the old engine.
- RC6 -> regression tests for crowd visibility and scene state leaks.
