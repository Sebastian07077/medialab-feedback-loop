# Ep004 "Evil Child": QC system validation report (v4)

**Status: NOT publishable under the new standard.**
- Independent score: 6.2/10. The bar is 8.0.
- One open critical: the climax act is not shown. Fixing it is a story decision for Sebastian (see the escalation below).
- The v4 cut is better than the shipped v2 on every fixed defect. It is ready for Sebastian's review, not for posting.

## Scores (independent reviewer: fresh agent each round, stills only, never saw code or fix notes)

| Round | Build | Score | Critical | Notes |
|---|---|---|---|---|
| 1 | correction pass 1 | 5.7 | 2 | caption band over Mom's mouth, see-through eyelids |
| 2 | correction pass 2 | 5.8 | 1 | climax unreadable, toy hand-off tangle, skin continuity, blocked sign |
| 3 | v4 master | 6.2 | 1 | act not shown (story); Mom's back on her line; emblem moiré |

Round 3 category scores:
- Movement 6 (low confidence)
- Cinematography 5
- Story 7
- Performance 6
- Environment 7
- Lighting 7
- Audio 6 (not assessable from stills)
- Continuity 6

Automated gates on v4:
- Camera validator: 0 critical. 3 highs, all registered exceptions: shot 3 extra turning away, shot 28 crane over the table, shot 46 pietà face 33% hidden.
- Regression: 18/18 pass. The mutation check from the earlier pass proved that the tests catch reverted fixes.
- 30 fps motion QA: no new flags. The remaining flags are known limits and intended contact.

Every check above passed while the reviewer still found critical defects. The independent review gate is the real bar.

## Method disclosure

- Review was from extracted stills and contact sheets (3 frames per shot plus 47 full-res stills), with 30 fps numeric motion QA.
- Nobody watched the video continuously. Motion and audio judgements are low confidence.
- Before/after images are frame grabs from the shipped v2 `final.mp4` and v4 `final.mp4` at the same timestamps.

## What was corrected (reusable fixes in bold)

The full list is in `defect_registry.json` (60 rows).

- **Caption-band rule now covers the mouth and chin** (D034).
- **Per-shot camera fill light** for skin continuity (D045).
- **Floor clamp for bodies and limbs** (D040).
- **Age-card backing plate** (D039).
- **Crown insert from the insert template** (D036).
- **Eyelid slot isolation** (D033: mitigated, the reviewer still sees eye panels).
- Hospital framing pulled back and given a face fill (D037, D038).
- Readable door and deadbolt (D041).
- Toy recoloured (D046).
- Sign camera raised (D044).
- Max's reaction shot (D043).

## Escalation: why 8.0 was not reached

1. **Blocker (story).** The act at the climax is implied, not shown. Three reviewers in a row could not tell what Mom did.
   - Options:
     - (a) A brief, bloodless insert: her hand, an object, his reaction. This depicts filicide more explicitly, so check platform and advertiser suitability.
     - (b) Keep it implied, but add a clear cause beat, such as Mom taking the crown off him before he falls.
     - (c) Keep it as is and accept that the climax relies on narration.
   - Recommendation: (b). It stays brand-safe and makes the beat readable.
   - Cost: $0 and about 1 hour of engine work.
2. **Attempt limit.** The embrace shots used all 3 attempts. Round 2 asked for Max's face; round 3 then asked for Mom's face on her line. Fixing both needs a shot/reverse split of the line, which would be a 4th attempt.
3. **Not yet attempted** (each is cheap; listed in the registry):
   - emblem moiré (D051);
   - age-18 fists on face, Mom's head angle at 16.25, the 4-frame flash shot, wallet in the caption band (D052);
   - vase and shard colour, TV flower, leftover shards at 18;
   - cropped edge faces;
   - tiny final-shot faces, plus a closing beat on Mom's face for "Or were there?".

## Time and cost (this assignment)

- **Cash spent: $0.**
  - No paid APIs. No ElevenLabs generation; the narration mix was reused.
  - three-mesh-bvh is MIT-licensed and free.
- Measured compute:

| Step | Time |
|---|---|
| Full camera solve | about 6 min (7 s from cache) |
| Incremental camera validation | about 1.2 min |
| Storyboard, 141 frames at half scale | about 3 to 5 min |
| Regression suite | under 2 min |
| 30 fps motion QA | about 6 min |
| Shot-level re-render, 1,363 of 2,078 frames, 4 jobs | 24.7 min |
| Mux | 2.2 min |
| Each independent review | 3 to 4 min |

- A full re-render would have taken about 37 min. Shot-level re-rendering saved about 35% on this pass. It saves far more when only a few shots change.
- Sebastian's time: none required until the decision below.

## Deliverables

- `evil_child/v4/evil_child_v4_final.mp4` (captions burned in)
- `evil_child/v4/evil_child_v4_clean.mp4` (no captions)
- `evil_child/v4/phone_sheet_v4.jpg`
- `evil_child/before_after/` (10 comparisons)
- `studio/`:
  - `ROOT_CAUSE_ANALYSIS.md`
  - `CINEMATOGRAPHY.md`
  - `QC_WORKFLOW.md`
  - `RUBRIC.md`
  - `ANIMATION_STANDARDS.md`
  - `KNOWN_LIMITS.md`
  - `PROJECT_INSTRUCTIONS_UPDATE.md`
  - `defect_registry.json` and `DEFECTS.md`
  - `tools/`
  - `reference_frames/`

## Rounds 4-5 (Sebastian approved 3 more attempts; 2 used), 2026-12-20

| Round | Build | Score | Critical |
|---|---|---|---|
| 4 | v5 | 6.8 | 0 |
| 5 | v7 | 6.6 | 0 |

- **Fixes in this pass:**
  - collar z-fight (moiré), age-18 fists, Mom's head angle;
  - the 0.2 s flash shot removed;
  - new validator rule: a story prop under the captions is flagged;
  - Mom's second line split into shot and reverse shot, eyelids flush to the face;
  - stray fallen crown removed from the coronation;
  - pietà crane-out tilted down;
  - Max points on "He did it";
  - "Mom?" now reads as surprise.
- **Reviewer variance:** fresh reviewers score the same kind of cut 0.2 to 0.4 apart, and each one flags a different subset. Round 3 asked for Max's face on Mom's line; rounds 4 and 5 asked for Mom's face. The 8.0 bar sits well above the current plateau of 6.2 to 6.8.
- **What is left:** mostly engine-limit items:
  - head contact in the hug;
  - a distant pietà;
  - dark hall approach shots;
  - extras' default scowls;
  - costume and crown continuity between sets.
- **Files:** `evil_child/v7/` is the best cut so far.
