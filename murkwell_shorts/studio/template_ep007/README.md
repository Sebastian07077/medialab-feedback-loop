# Episode template (from Ep007). Start here

Use this one. It holds everything from `template_ep006/` with the Ep006 fixes, plus the Ep007 sets, cast and screens. Read `../template_ep006/README.md` for the camera helpers and the list of traps; they still apply.

```
bash /mnt/project-files/murkwell-shorts/studio/template_ep007/tools/setup.sh /tmp/ep8
cd /tmp/ep8/engine && bash direction/pre_render.sh ep7.html ../work ../work/example_scene_plan.json     # try the gate on the example
```
New in this template: mansion with gold gate, private jet, island, yacht, pool, billionaires' club, penthouse study, city with sign; tycoons, advisor, guard, Luke; missed-calls, broadcast, balance, calculator and price-card screens (`e7_sets`, `e7_shots`, `ep7_main`).

For a new episode, copy `e7_shots.part`, `ep7_main.part`, `e7_timeline.py`, `captions7.py`, `mix7.py`, `seg7.sh` and `assemble7.sh` to your own names, replace the scenes, times and file paths, and write your own `scene_plan.json` and `speakers.json` (line prefix to character name). `seg7.sh` and `assemble7.sh` hold Ep007's scene times. `regress.mjs` holds tests for earlier episodes.

Belongs to Ep007 only: the $25,000 fortune, the dollar bill joke, "Maxville". Don't repeat its gate coverage either; see `do_not_copy` in `../reference_frames/ep007/index.json`.
