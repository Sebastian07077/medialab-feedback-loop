# Publish-ready checklist

Ep006 (Betrayal Price) is the minimum standard from 2026-12-22, by Sebastian's decision. An episode is called **publish-ready** only when every line below is ticked and the evidence is saved in its folder under `benchmark/`. Sebastian still makes the decision to post.

## 1. Automatic check
- [ ] `framing_stats.mjs` run on the final timeline, then `benchmark_check.py` run on the final MP4. Result is **PASS**.
- [ ] Every benchmark floor that was missed on purpose is in `exceptions.json` with a reason a viewer would agree with ("the story is about size, so three wides"). Technical checks have no exceptions.

## 2. Side by side with the approved frames
Fill in `pairs.json` with at least 8 of the 13 reference frames, using your closest shot for each. Always include `speaker_with_number` (or your speaker shot), one hurt or deadpan reaction, `interior_two_shot`, `prop_insert`, one emotional turn and `ending_smile` (your final image).
- [ ] The `side_by_side` sheets were judged by a fresh reviewer who didn't build the episode, one verdict per pair: better, equal or worse.
- [ ] No pair is "worse", or the shot was fixed and judged again.

## 3. The ten things Ep006 does that we keep
Answer each with a timestamp, not a yes.
- [ ] **Framing on purpose.** Every shot has one subject and one reason. Name the subject for any shot that looks empty.
- [ ] **Close-ups and reactions.** Every reveal is followed by the face of the person it hurts or helps.
- [ ] **Character first.** The story still works if you describe it only through what the lead wants and feels.
- [ ] **Faces act.** Each key line has a declared emotion and the still shows it with the caption covered.
- [ ] **Rooms look lived in.** Each main set has a practical light, wall detail and at least two props that belong to its owner.
- [ ] **Movement is controlled.** People sit or stand and perform. Any walk is short and there for a reason.
- [ ] **Light has a job.** The colour and brightness change when the feeling changes.
- [ ] **Information is instant.** Numbers and signs read at phone size, are held long enough, and never sit on a similar colour.
- [ ] **The feeling moves.** Name the start, the low point and the end. The last shot differs clearly from the low point.
- [ ] **Same people throughout.** Clothes, colours, faces and props match across all scenes.

## 4. Blind comparison with Ep006
This is the main quality gate. Scores from single reviewers drift too much to use alone: the same Ep006 cut got 6.3, 6.5 and 7.5 from three reviewers on the same day. A direct comparison is steadier.
- [ ] Build the packet with `review_packet.py`. Put it next to `benchmark/ep006_packet/` as folders A and B in random order, with no names, code or notes. Give the reviewer the scoring table from `RUBRIC.md` without the calibration log.
- [ ] A fresh reviewer ranks the two in all eight categories: movement, cinematography, story clarity, performance, environment, lighting, continuity, on-screen information.
- [ ] The new episode is ranked **equal or better overall**, and worse in **no more than two** of the eight. Fix those shots or list them for Sebastian.
- [ ] Zero open critical defects. Every remaining high is listed for Sebastian with a reason.
- [ ] The reviewer's score out of 10 goes in the `RUBRIC.md` log. 8.0 is still the target. No episode has reached it yet, Ep006 included.

## 5. Length
- [ ] No pause survives without a job (a reaction, a joke landing, or the comment question). Then stop cutting: length follows the story and there is no fixed limit.

## 6. What we couldn't check
- [ ] The delivery note says plainly that reviewers saw stills and that nobody has listened to or watched the video at full speed, unless someone has.

## Commands
```
# in the episode's engine folder (see template/README.md)
PAGE=ep7.html node framing_stats.mjs ../work --fps 4 --out ../work/stats.json      # seconds, not minutes
S=/mnt/project-files/murkwell-shorts/studio
python3 $S/benchmark/benchmark_check.py FINAL.mp4 --stats ../work/stats.json --pairs pairs.json --exceptions exceptions.json --out benchmark
```
`pairs.json` example: `{"speaker_with_number": 2.4, "hurt_reaction": 31.0, "ending_smile": 71.2}` (reference id, then seconds in your video). Reference ids and what to judge are in `reference_frames/ep006/index.json`.

A different kind of episode (no numbers, or a big outdoor story) still uses this list. Use the exceptions file for the floors that don't fit and keep the faces, light and clarity standards.
