# Quality rubric and gates

Score each category 0-10, multiply by its weight, add up. **8.0 means genuinely publishable** on a public Reels/TikTok account today, judged against good animated shorts, not against our earlier episodes. No inflation: when unsure between two scores, take the lower.

| Category | Weight | 10 | 8 (publishable) | 6 | 4 or below |
|---|---|---|---|---|---|
| Movement / animation | 20% | no visible pops, slides or intersections; weight and timing feel deliberate | at most 2 brief flaws a viewer would only see on replay | flaws visible at normal speed but not story-breaking | flaws that pull a viewer out (snaps, skating, clipping in close-up) |
| Cinematography | 20% | every shot motivated, faces readable, clean geometry, no caption collisions | 1-2 weak shots, nothing that hides a story beat | several weak shots or one hidden beat | wrong subject, cropped faces, cameras inside walls |
| Story / pacing | 15% | hook in 1.5 s, no dead air, payoff lands | hook in 3 s, one soft patch | confusing beat or drag | hard to follow |
| Performance / acting | 10% | readable emotion on every key line, looks and gestures motivated | key beats readable | flat or mistimed on a key beat | wrong emotion or nothing readable |
| Environment / art | 10% | consistent, specific, branded naturally | consistent with small gaps | generic or inconsistent | broken sets, missing pieces |
| Lighting / grade | 10% | mood supports each beat, faces lit | faces lit, grade consistent | muddy or flat in places | unreadable shots |
| Audio | 10% | clean narration, mix supports beats, -14 LUFS / -1.5 dBTP | clean, minor mix issues | levels or timing issues | distortion, clipping, wrong sync |
| Continuity | 5% | props, wardrobe, positions consistent across cuts | 1 minor slip | noticeable slip | contradictory |

## Defect severities and gates
- **Critical** (blocks delivery, no exceptions without the founder): story beat not visible (subject hidden, prop invisible, face cropped through), camera inside geometry, wrong or missing audio, caption covering a face on a key line, rights or policy problem, anything misleading.
- **High** (must be fixed where practical; each remaining one is listed with a reason): back of head on a speaking or reacting character, face in the caption band, visible pop/snap/skate in a featured character, intersection in frame, camera grazing geometry.
- **Medium / low**: background extras, sub-3-frame flaws at a cut, cosmetic.

A critical defect overrides the score: an episode with an open critical is "not publishable" whatever the number says.

## Gates (in order)
1. **Script gate** (EP): hook, mechanism, payoff, duration, compliance.
2. **Storyboard gate** (Director + QC): `storyboard.mjs` sheet + `camqa` report. No critical camera issues; every high either fixed or listed as an intentional exception (`qa: {allowBack}` / `{insert}` with a reason).
3. **Animation gate** (Animation engineer): 30 fps `qa.mjs` on every changed shot; no featured-character snaps, whips, skates or overlaps; engine-limit residue listed.
4. **Regression gate**: `regress.mjs` all pass.
5. **Independent visual review** (a reviewer who did not build the shots; gets frames and this rubric, not the builder's notes): scores, lists defects with timestamps and specific corrective instructions.
6. **Correction loop**: shot-level fixes, re-render only changed shots (`reshoot.py`), at most **3 correction attempts per shot**; after the third, escalate or record an exception.
7. **Final gate** (EP): full-resolution master, audio mux, caption check, phone-size contact sheet, rubric score >= 8.0, zero open criticals.

## Calibration
Record the review score next to the measured performance (views, retention, shares) for each published video in the episode review. If high-scoring videos underperform, the rubric is wrong somewhere: adjust weights from evidence, not taste.

## Calibration log (rubric score vs. live performance)
| Episode | Cut | Independent score | Live result | Notes |
|---|---|---|---|---|
| Ep003 Clone Lies | v2 (65.6 s, assumed the posted cut) | 6.6 (2026-12-20, stills only) | 1,092 IG views about 1 h after posting (reported by the analytics thread, Dec 20 about 02:07 UTC) | Main misses: speaker's back to camera on key lines (0-1.6 s, 47.5 s, 61.8 s); tiny "+1" spawn cue; 19.8 s faceless ECU |
| Ep004 Evil Child | v4 | 6.2 | not posted | Climax act not shown (story decision pending) |
Fill in 24 h / 7 d views as the analytics loop records them. Re-weight the rubric only after 8 or more episodes; one point is not evidence.
