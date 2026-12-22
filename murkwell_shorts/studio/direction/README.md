# Direction: camera and acting, decided before rendering

Sebastian's rule from 2026-12-22: Episode 007 is the quality floor. Keep its environments, depth, light, character consistency, on-screen information and escalation. Improve camera work and acting in every new episode. When a scene fails, fix it without asking him.

## 1. Plan (before any animation)
Write `scene_plan.json`, one entry per shot. `plan_check.py --blank shots.json` makes an empty one. Example: `../template_ep007/example_ep007/example_scene_plan.json`.

| His question | Field | Rule |
|---|---|---|
| What should the viewer feel? | `emotion` | one of 15 named emotions |
| Which angle says that best? | `camera` {setup, move, why} | the reason is a sentence about the emotion; front-facing mediums in at most 1 of 5 dialogue shots |
| What do face and body do? | `characters` {name: {face, body, why}} | for everyone in frame, listeners too. Blank and still needs `restrained: true` and a reason |
| What gives depth? | `depth` {foreground, midground, background} | three different things |
| Is there enough new to look at? | `new_information`, `duration_reason` | different from the last three shots. A final image may use `hold_ok` with a reason |
| Is it repetitive? | checked across the plan | not the same setup on the same person within three shots; each conversation of 4+ lines has 4+ setups, 4+ expressions, a reaction shot and a shot where place or object tells the story |

## 2. Gate (after the page is built, before the final render; about 2 minutes)
```
bash direction/pre_render.sh ep8.html ../work ../work/scene_plan.json
```
It measures what each shot really shows, then repairs failures in this order: stronger acting, a different camera, the listener instead of the speaker, a split into two shots. It writes `ep8_directed.html`, an audit and one still per shot. **Render the directed page.** Look at every still first.
- `GATE: PASS`: carry on.
- `GATE: NOT YET`: rewrite or restage the listed shots yourself and run it again, three rounds at most. A shot that still fails goes in the delivery note with the reason.

Then run the motion check (`qa.mjs`) on the **directed** page, because new poses can bring arms and bodies together.

## 3. What the measurements mean
- **Front-facing medium**: camera within 50 degrees of the face, at eye level, one person alone, head 15 to 52% of frame height.
- **Repeats**: same person and scene, angle within 24 degrees, height within 10, size within 7% of frame height, inside the last three shots. A view used three times in one scene also fails.
- **Edge-on**: over 68 degrees. Block faces are flat, so a true profile hides the expression. "Profile" setups stop at about 60.
- **Acting**: distance of brows, lids, mouth, smile, head, chest and hands from a neutral character. It tells us a pose exists, not that it is good. The reviewer judges that.
- Pass limits: `../benchmark/floors.json`, section `direction`. Improvement over the last approved episode: `../benchmark/progress.py`.

## 4. Test on Episode 007
Its own numbers: 68% front-facing mediums in dialogue, no camera clearly above or below eye level, 9% repeats. A flat version of the gate scene made on purpose was rejected on every person shot. The repaired gate scene (`demo_ep007_gate/`) was scored 7.5 against 5 by one fresh reviewer who saw unlabelled stills of an early version. That reviewer's findings (an arm across the chest, a shoulder too close to her face) became rules, and the clip in the folder was made after that. Episode 007 itself was not changed.

## 5. Known limits
- The tools choose among existing poses and places. They don't write better jokes, build a new set or animate a new action.
- A small prop can be hard to see in the chosen view (the dollar handover in shot 12 of the demo). Plan an `insert` when the object is the point.
- The camera picks from still moments. Watch cuts between setups in the storyboard.
- `faces`, `bodies` and `setups` can be extended in `direct.js`; add the same names to `plan_check.py`.
