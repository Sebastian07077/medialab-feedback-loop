# Publish-ready checklist

Ep007 (Richest Man Alive, part 2) is the quality floor from 2026-12-22, by Sebastian's decision; before that it was Ep006. Ep007 is the floor, not the goal: every new episode must also be measurably better. An episode is called **publish-ready** only when every line below is ticked and the evidence is saved in its folder under `benchmark/`. Sebastian still makes the decision to post.

## 0. Before the final render
- [ ] `scene_plan.json` answers the six questions for every shot and `plan_check.py` says **GO**.
- [ ] `direction/pre_render.sh` says **GATE: PASS** and every still was looked at. Failing scenes were repaired or restaged without asking Sebastian. See `direction/README.md`.
- [ ] The final video was rendered from the `_directed.html` page, and `qa.mjs` ran on that page.

## 1. Automatic check
- [ ] `framing_stats.mjs` run on the final timeline, then `benchmark_check.py` run on the final MP4 with `--audit`. Result is **PASS**.
- [ ] `progress.py` says **IMPROVED** over the last approved episode: better on at least 3 of the 11 direction measures and clearly worse on none.
- [ ] Music plays through the whole video without stopping and starting (three episodes in a row had this fault; Ep007 has music in 93% of its length).
- [ ] Every benchmark floor that was missed on purpose is in `exceptions.json` with a reason a viewer would agree with ("the story is about size, so three wides"). Technical checks have no exceptions.

## 2. Side by side with the approved frames
Fill in `pairs.json` with at least 8 reference frames from `reference_frames/ep007/` (look, light, graphics) and `reference_frames/ep006/` (faces), using your closest shot for each. Always include `ep007/grand_interior`, `ep007/golden_exterior` or another place shot, one full-screen graphic, `ep007/final_payoff`, one Ep006 reaction and one Ep006 emotional turn.
- [ ] The `side_by_side` sheets were judged by a fresh reviewer who didn't build the episode, one verdict per pair: better, equal or worse.
- [ ] No pair is "worse", or the shot was fixed and judged again.

## 3. The ten things we keep, and what must get better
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
- [ ] **Better direction than last time.** Name the three shots whose camera or acting beat anything in Ep007.
- [ ] **Same people throughout.** Clothes, colours, faces and props match across all scenes.

## 4. Blind comparison with Ep007
This is the main quality gate. Scores from single reviewers drift too much to use alone: the same Ep006 cut got 6.3, 6.5 and 7.5 from three reviewers on the same day. A direct comparison is steadier.
- [ ] Build the packet with `review_packet.py`. Put it next to `benchmark/ep007_packet/` as folders A and B in random order, with no names, code or notes. Give the reviewer the scoring table from `RUBRIC.md` without the calibration log.
- [ ] A fresh reviewer ranks the two in all eight categories: movement, cinematography, story clarity, performance, environment, lighting, continuity, on-screen information.
- [ ] The new episode is ranked **equal or better overall**, **better in cinematography or performance**, and worse in **no more than two** of the eight. Fix those shots or list them for Sebastian.
- [ ] Zero open critical defects. Every remaining high is listed for Sebastian with a reason.
- [ ] The reviewer's score out of 10 goes in the `RUBRIC.md` log. 8.0 is still the target. No episode has reached it yet, Ep006 included.

## 5. Length
- [ ] No pause survives without a job (a reaction, a joke landing, or the comment question). Then stop cutting: length follows the story and there is no fixed limit.

## 6. What we couldn't check
- [ ] The delivery note says plainly that reviewers saw stills and that nobody has listened to or watched the video at full speed, unless someone has.

## Commands
```
# in the episode's engine folder (see template/README.md)
PAGE=ep8_directed.html node framing_stats.mjs ../work --fps 4 --out ../work/stats.json      # seconds, not minutes
S=/mnt/project-files/murkwell-shorts/studio
python3 $S/benchmark/benchmark_check.py FINAL.mp4 --stats ../work/stats.json --audit ../work/direction/audit.json --pairs pairs.json --exceptions exceptions.json --out benchmark
python3 $S/benchmark/progress.py benchmark/benchmark.json --name ep008      # add --approve after Sebastian accepts it
```
`pairs.json` example: `{"ep007/grand_interior": 12.4, "ep006/hurt_reaction": 31.0, "ep007/final_payoff": 71.2}` (reference id, then seconds in your video). Reference ids and what to judge are in `reference_frames/ep007/index.json` and `reference_frames/ep006/index.json`.

A different kind of episode (no numbers, or a big outdoor story) still uses this list. Use the exceptions file for the floors that don't fit and keep the faces, light and clarity standards.
