# Murkwell Studios: production and QC workflow

This is the standing process for every episode. The rendered output is the source of truth. A shot is not "done" because its code looks right. It is done when its frames pass the gates below.

## Roles

Each role is a separate pass with its own inputs. The reviewer is always a fresh agent that never saw the code or the fix notes.

| Role | Who | Input | Output |
|---|---|---|---|
| Executive producer | Sebastian | concept, budget, publish decision | approval or rejection; story, brand and spend decisions |
| Screenwriter | Claude | concept | timed script (`script_timed.txt`), beat list with the intended reaction per beat |
| Director | Claude | script | shot list: one line per shot with beat, subject, shot type, declared intent |
| Cinematographer | CINE library (`cine.part`) | shot list | solved cameras from templates (no literal coordinates except declared crane/establishing moves) |
| Animation engineer | Claude | shot list | staging, performance, props; regression tests for every engine fix |
| Independent QC reviewer | fresh subagent | unlabelled sheets, full-res stills, rubric, script (no code, no verdicts, no fix notes) | weighted rubric score, timestamped defects |
| Editor | Claude | approved shots | shot-level re-render, splice, mux, captions, phone check |

## Stages and gates

1. **Script lock.** Every beat names what the viewer must see (the "story beat visible" check). Gate: Sebastian approves story changes.
2. **Shot list with intent.** Each shot declares `type` (cu/mcu/ms/full/two/ots/insert), `subj`, optional `target` prop, `allowBack`, `insert`. Gate: no shot without intent.
3. **Script-to-shot checklist (added after Ep005).** Every scripted beat (each action, prop move and reaction) maps to at least one shot where it is visible. A beat hidden in a cut fails the gate (E5-14).
3a. **Storyboard / animatic.** `storyboard.mjs --per 3 --scale .33` (3 frames per shot, about 1 min) plus `sheet_board.py`. The director reads every tile. Gate: every beat readable at thumbnail size.
4. **Camera validation.** `camqa.mjs --fps 6`. Gate: 0 critical; every high is fixed or written into the registry as an accepted exception with a reason.
5. **Motion validation.** `qa.mjs --fps 30` on changed ranges. Gate: no new flags against the last accepted report.
6. **Regression.** `regress.mjs WORKDIR`. Gate: all pass. Every fixed engine defect adds a test.
7. **Independent review.** A fresh reviewer gets `RUBRIC.md`, `script_timed.txt`, unlabelled sheets and full-res stills. Gate: weighted score ≥ 8.0 and no open critical.
8. **Shot-level re-render.** `reshoot.py diff` finds the shots whose picture changed. `reshoot.py render --changed diff.json --jobs 4` renders only those frame ranges and splices them into the master, then verifies the frame count.
9. **Mux and phone check.** Narration mix plus burned captions. Check a phone-size contact sheet for caption and face collisions.
10. **Publish decision.** Sebastian only. Nothing is posted by Claude.

## Storyboard checklist (added after Ep005; read every tile)
- Premise readable in the first 3 s with the sound off.
- Every speaking or reacting character shows a face (three-quarter or frontal) for at least 70% of the line.
- No important face or graphic cut by the frame edge (90% safe area).
- Look targets 60–90° off the eyeline; nobody "looks" at something behind them.
- Props in hand at the cut or reached for over 10+ frames; held props stay attached to the hand.
- Declared emotion matches the face on each key line.
- Money/graphics: every figure matches the episode ledger; cards held long enough to read (1.2 s headline, 1.8 s comparison).
- Cliffhanger: last shot is an isolated reaction with no caption, then 0.2 s black and a card of 1.5 s or less.

## Render, review, correct loop

- One loop is: correct → rebuild → camqa + regress → render stills of the changed shots → look → independent review.
- **Max 3 correction attempts per shot.** After the third attempt, the shot is either accepted as a documented exception or escalated.
- Every defect goes in `defect_registry.json` with its timestamp, evidence, root cause, correction, validation, regression test and status.
- Fix the system, not the coordinate. If a defect class can recur, the fix belongs in the library, validator or engine, with a test. Examples from Ep004: the caption-band rule now covers the mouth/chin, `E4.floorBody`/`floorLimbs`, the per-shot `fill` light, and the age-card plate.

## Escalation (to Sebastian)

Escalate only for:
- spending;
- a significant story change;
- a major brand decision;
- a genuine technical blocker;
- inability to reach the 8.0 bar after 3 attempts.

Each escalation states the blocker, the attempts made, the alternatives, a recommendation and the cost.

## Honesty rules for QC

- State what was inspected: "extracted stills" or "contact sheets". Never say a video was watched continuously.
- Motion and audio scores from stills are low confidence and must be marked as such.
- Automated gates passing is not a quality claim. In Ep004 the reviewer found critical defects that every automated check had passed. The independent review gate exists because of that.

## Commands (engine in `/tmp/sn` during a session; copies in `tools/` and the repo)

```
bash ep4build.sh                                   # build page
PAGE=ep4.html node camqa.mjs WORK --fps 6 --out R  # camera validator
PAGE=ep4.html node qa.mjs WORK --fps 30 > qa.json  # motion validator
PAGE=ep4.html node regress.mjs WORK                # regression tests
PAGE=ep4.html node storyboard.mjs WORK --per 3 --scale .33 --out board
python3 reshoot.py diff WORK MASTER.mp4 camqa.json --per 3
python3 reshoot.py render WORK MASTER.mp4 camqa.json --changed WORK/diff.json --jobs 4 --out video_vN.mp4
```
