# Cinematography library (CINE)

Code: `engine/cine.part` (repo: `murkwell_shorts/studio_engine/cine.part`). Every camera is written as **what it must show**, never as world coordinates. The library poses the scene at the key time, measures the subjects (head box, eye line, mouth, face direction, body box, feet), generates candidate cameras, scores every candidate with the camera validator and keeps the best one.

## How to write a camera
```js
CK(scene, t, {type: 'cu', subj: max})                                   // one key
CINE.track(scene, t0, t1, {type: 'mcu', subj: mom}, {dolly: .8})        // a moving camera, planned over the whole shot
CINE.track(sc, a, b, {type: 'two', subj: [kid, boy], alts: [{type: 'ms', subj: kid}]})   // with coverage fallbacks
```
Shot options (`{qa: {...}}`) declare intent the validator must respect: `allowBack` (a deliberate back view), `insert` (no face expected).

## Shot types
| type | framing (frame height) | eye line from top | default lens | notes |
|---|---|---|---|---|
| `ecu` | 1.35 head heights | 42% | 30 | eyes + mouth only |
| `cu` | 2.5 head heights | 36% | 34 | |
| `mcu` | 3.8 head heights | 33% | 36 | default dialogue shot |
| `ms` | 0.72 body heights (never tighter than 3.4 head heights) | 30% | 38 | the head-height floor keeps big-headed children readable |
| `full` | 1.3 body heights | 28% | 40 | walking, entrances |
| `wide` | 3.2 body heights | 42% | 46 | geography |
| `two` | both heads + spacing, or full bodies with `full: true` | 34% | 36 | bearing from both faces |
| `ots` | shoulder of `subj[0]`, face of `subj[1]` | 36% | 36 | camera height between the two eye lines (adult/child) |
| `pov` | from `subj` eyes to `target` | - | - | |
| `insert` | `target` (Object3D or Box3) fills ~45% | - | 36 | `elev`, `bearing` |
| `establish` | `region` Box3 | - | 46 | |

Angles: `angle: 'eye' | 'low' | 'high'` (elevation -0.26 / 0 / +0.3 rad). Side: `side` = radians off the face direction (0 = straight on, default 0.45 = three-quarter). Lead room is added toward the facing direction. `target` makes a story prop (wallet, toy, crown) a required, visible part of the frame; `targetFrom` starts that requirement at a given time.

## How a camera is chosen
1. **Candidates**: bearings around the requested side (+-1 rad in 0.2 steps), three distances, three focal lengths (99 candidates; over-the-shoulder uses its own set).
2. **Scoring** (lower is better), from the same checks the validator runs: camera inside geometry (critical), grazing a surface, face occluded or partly occluded, back of head, face or head cropped, eyes too high, face in the caption band (eyes between 66% and 82% of frame height), subject too small or large, near-field obstruction (a 5x7 ray grid; the floor is ignored), foreground subject dominating (over-the-shoulder), body hidden by furniture, story prop out of frame, hidden or behind a body. Small penalties for moving away from the requested side, distance and lens.
3. **Escalation**: if the best candidate still scores badly, search the full circle with a closer camera and wider lens, then a high and a low angle.
4. **Moving cameras** (`track`): the side is chosen on a coarse pass over the whole shot (so a character who turns stays readable), then every sample is solved with a continuity penalty (no flips), and the path is smoothed.
5. **Coverage fallbacks** (`alts`): if the preferred setup cannot be made clean, the next framing the director listed is used.
6. **Cache**: solved cameras are stored in `camcache.json`, keyed by scene, time, spec and the scene state (subject positions, facing, visibility). A change in staging re-solves only the affected cameras. Full Evil Child solve: about 6 minutes once; reload with the cache: 7 seconds.

## Safe zones (9:16, 1080x1920)
- Captions: 71-78% of frame height. Faces stay above 66% (check `face_in_caption_band`).
- Title/age cards: top 3-12%. Keep heads below 12% when a card is up (manual check; not automated yet).
- Platform UI: right edge 88-100% and bottom 82-100% carry buttons and captions on Reels/TikTok. Keep story-critical action inside 5-88% x, 8-80% y.

## Rules of thumb that the numbers encode
- A face that matters is shown at three-quarter or frontal. Back views need `allowBack` and a reason.
- A close-up crops the top of the head, never the side of the face.
- The thing the line is about (wallet, toy, crown) is in frame and unoccluded while it matters.
- Match cuts use one shared template applied in both scenes (`E4matchSpec`), so the match holds by construction.
- Child characters: frame by head heights, not body heights; camera height between adult and child eye lines for shared shots.
- A camera never moves faster than 2.2 rad/s or jumps faster than 60 m/s inside a shot (validator `camera_whip`, `camera_jump`).

## Reference frames
`reference_frames/` holds approved examples per shot type from Evil Child (after correction). Compare new storyboards against them.

## Added after Ep005 (Coma Reset), Dec 20
- **Hook rule:** the first 3 s must state the premise visually without sound. Shoot the object of the premise (car, price, document) as its own close-up or insert, then the reaction close-up (E5-02).
- **Reaction and payoff shots are CU or MCU.** A wide is allowed only as a separate 0.8 s geography shot before the reaction (E5-06, E5-09).
- **Key graphics (TV headlines, price cards) are fully in frame and held at least 1.2 s; comparison cards at least 1.8 s.** Never alternate two numbers in 0.5 s cuts (E5-07, E5-18).
- **Isolated reaction before a cliffhanger has no caption over it.** End the caption at the cut to the reaction (E5-01).
- **Check the solver in tight rooms.** In the hospital and dealership the solver twice returned a back-of-head or torso-only camera (E5-20). Every solved shot is read on the storyboard; replace with explicit keys when it fails.
- **Practical lights behind faces** (floor lamps, windows) are capped or balanced with `fill` so the face is the brightest skin in frame (E5-11).
