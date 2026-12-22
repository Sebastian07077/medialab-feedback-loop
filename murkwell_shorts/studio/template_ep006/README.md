> **Superseded on 2026-12-22 by `../template_ep007/`.** Start new episodes there. The reuse table and the traps below still apply.

# Episode template (from Ep006)

Every new What If episode starts here, not from an empty scene. This is the Ep006 engine as it stands after the 78.4 s cut, with the fixes found in the benchmark review. It isn't a new engine.

## Start
```
bash /mnt/project-files/murkwell-shorts/studio/template_ep006/tools/setup.sh /tmp/ep7
cd /tmp/ep7/engine && node stills.mjs ../out/test.jpg '[38]' .5        # should show Dre with $20 on the couch
```
You get `engine/` (parts and tools), `work/` (the Ep006 timeline as a working example), `out/` and `render/`. Copy `e6_shots.part`, `ep6_main.part` and `e6_timeline.py` to your episode's names, change the list in `ep6build.sh`, and replace the scenes. Save your `engine/` folder to the shared folder when you finish. The container is temporary.

## Reuse as is
| What | Where | Use it for |
|---|---|---|
| Subject cameras `e6C`, `e6CT` (slow push), `e6Two`, `e6TwoT`, `e6POV` | `e6_shots.part` | Every face shot. Frame sizes: `cu` 2.3, `mcu` 3.1, `ms` 4.5, `mls` 5.6 head heights. `rel` is the angle off the face, `h` the camera height, `eye` where the eyes sit in frame. Push .93 to .97 |
| Insert cameras, `qa: {insert: true}` | shot lists in `e6_shots.part` | Cash, phone, plate |
| Light per shot: `fill` 3 to 6, `exposure`, `stage` | shot options | Keeping skin readable while the mood changes |
| Colour stages (warm, cool, night, home) | `GRADE` / `TINT` in `ep6_main.part` | Making the feeling change visible |
| Numbers over heads: `e6Tag`, `e6DrawNumber` | both | Any value that belongs to a person. Give a tag a start 0.4 s before a cut if it must be fully there on frame 1 |
| Phone and message screens `e6UIshot` | both | Texts, notifications |
| Faces: emotion functions, `e6Smile`, `beats` (sigh and so on) | `e6_shots.part` | Every line declares an emotion |
| Seats `e6SeatA` | `e6_shots.part` | Putting people properly on chairs and couches |
| Sets: restaurant, couch flat, store, office, street, diner, mom's kitchen, bedroom | `e3_sets`, `e4_sets`, `e5_sets`, `e6_sets` | Re-dress before building new |
| Cast: Max, Jess, Dre, Mom and extras | `e6_shots.part`, `e4_cast.part` | Same faces, same clothes |
| Timing from real voice files | `e6_timeline.py` | Record first, then the timeline builds itself |
| Mix with levels and ducking | `mix6.py` | -14 LUFS. See its header for the master chain in `ep006_price/engine/README.md` |
| Captions in the lower band, ending at the cut | `captions6.py` | Run `framing_stats.mjs` first so it knows the cuts |

## Belongs to Ep006 only. Don't copy it
The price idea, red for a price and green saved for Mom, the $20 bill gag, the messages montage, "What would YOUR best friend's price be?", and the smile ending in place of a hand-hold. Your episode needs its own rule, its own colour logic and its own final image.

## Traps that cost time
1. **Heads turn over several frames.** Start a look at least 0.5 s before the cut to a reaction shot. When you render part of a scene, use `render.mjs --warm SCENE_START` so the head is where it would be in the full render. A cold still can lie.
2. **Render ranges overlap by one frame and can leave one-frame gaps.** Count the frames after joining, and assemble with `-fps_mode passthrough`.
3. **A shot shorter than 6 frames is a glitch.** Shots built from two time keys can end up tiny when the audio timing moves. `benchmark_check.py` catches this.
4. **A number needs to stay still and in the picture for 0.4 s or more**, better 0.6 s. The check catches this too.
5. In `.part` and `.py` files, don't put a comment in the middle of a one-line statement. One of these had silently broken the timeline script.
6. Smile corners must be hidden every frame when unused (already handled in `renderAt`).
7. The camera check still flags faces between 66% and 69% of the height as "in the caption band". Our captions now start at about 69%, so ignore those (E6-15).
