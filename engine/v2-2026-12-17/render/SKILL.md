---
name: block-cinematic-episode
description: Produce a code-drawn block-character 3D episode (Gull Point / Forgotten by Midnight style) from a script, at $0 cash: Kokoro voices, three.js render, clipping QC, captions, -14 LUFS.
---

# Block-cinematic episode (code-drawn 3D, vertical 1080x1920)

Use this for any episode in the blocky "Forgotten by Midnight" cinematic style: Gull Point, Lanternfall, or a new series. It turns a script into a finished, QC'd MP4 without paid APIs.

## Where the code lives
- Repo `sebastian07077/medialab-feedback-loop`, folder `gullpoint/render/`. A mirror is in `/mnt/project-files/gull-point/engine/render/`.
- `base.part` holds the renderer, textures, `cubeling()`, houses, lamps and lights.
- `cast.part` holds `survivor(id)`, the five cast looks.
- `motion.part` is the animation library. Always use it (see Motion rules).
- `fx.part` is the shared look engine (Murkwell Studios look): ambient occlusion, bloom, auto-focus depth of field, procedural weathering and block-face shading, volumetric shafts for every shadow-casting spotlight, optional ground mist. Every series includes it after `base.part` and renders with `FX.render(scene, cam, {time: t})`. Tune per series with `FX.cfg` (e.g. `FX.cfg.mist = {color, y, opacity}`) and per shot with an overrides object. It costs about 1.75x render time; `FX.cfg.ao = false` for fast drafts. The same file lives in `lanternfall/render/`; change both together.
- `gull.part` holds the series world, the shots, the HUD and the cards. A new series copies it and gets its own `<series>.part`.
- `build.sh` concatenates the parts into `page.html`.
- The other tools:
  - `render.mjs` produces stills or the full render.
  - `qc.mjs` runs the clipping check.
  - `mix.py` handles SFX and the bed.
  - `make.sh` runs everything with one command.
- Shared tools are in `/mnt/project-files/video-pipeline/codedrawn/`:
  - `tts_cd.py` makes `voice.wav` and `timeline.json`.
  - `captions_cd.py` makes the word captions.
- Setup in a fresh container:
  - `npm i three@0.170.0` into a folder, and point `NODE_MODULES` at it.
  - Playwright Chromium is preinstalled.
  - `pip install kokoro-onnx soundfile`.
  - Put the Kokoro `kokoro.onnx` and `voices.bin` in a models dir.

## Procedure
1. **Script → episode JSON** (`episodes/epNN.json`).
   - Fields: `id`, `day`, `title`, `no_hook_title`, `voice` (Kokoro voice per character), `scenes[]`, `decision`, `caption`, `cost`.
   - Each scene has these fields:
     - `shot`, `clock` (seconds left on the on-screen countdown), and `parts[]` (`{who?, text}`).
     - Optional: `sfx[]`, `sfx_at{}`, `vote{q,a,a_sub,b,b_sub,ask}`.
   - Write 5 hooks first and pick one: a person + a number + a paradox inside 2 s.
   - Target 60–90 s. Never pad.
2. **Voices and timing.** Run `tts_cd.py ep.json WORK MODELS` and check the printed duration.
   - If it's under 60 s, add story beats (a reaction line, a consequence line). Don't slow the voices down.
3. **Shots.** Each shot is a pure function of `t`. Place characters with `place()` and pose them with motion.part. Frame for 9:16: horizontal FOV is narrow, so keep the action within about ±3 units of the camera's centre line.
4. **Stills sheet before any full render.**
   - Render 6–10 stills: each scene's key moment plus every hard cut.
   - Run `render.mjs ep.json WORK hud.json --stills t1,t2,...`, then `ffmpeg hstack`, then look at the sheet yourself.
   - Fix framing, occlusion (camera inside a character or wall) and unreadable cards.
5. **Clipping QC (mandatory gate).** Run `node qc.mjs ep.json WORK hud.json`.
   - It must print `QC PASS`. It checks every character against buildings, cars, the hull and the ramp deck at 10 fps.
   - Any new set piece must be pushed to `WORLD.solids` or added to `qcAt`.
6. **Mix and captions.** Run `mix.py` and `captions_cd.py`.
   - Captions sit at about y=1320. Intro cards sit at y≥1470 and the HUD sits at the top. Nothing may overlap the caption band.
7. **Full render.**
   - Run `render.mjs ... --fps 30` in the background. It takes ~0.45 s/frame on 4 cores (about 14 min per 60 s).
   - Mux with `loudnorm=I=-14:TP=-1.5`.
8. **Pre-publish review.**
   - Pull frames every ~5 s from the final MP4 and look at them, including the captions as burned in.
   - Check:
     - loudness is about -14 LUFS
     - duration
     - the AI disclosure line
     - no clipping, no overlapping text
     - the decision card is readable for at least 2 s
   - Run the craft review: `python3 /mnt/project-files/craft/review_craft.py FINAL.mp4 --voice WORK/voice.wav --id <content_id> --out /mnt/project-files/craft/reviews/<content_id> --db /mnt/project-files/craft/craft_db.jsonl`. Fix every **high** flag before handing off, and read `/mnt/project-files/craft/STANDARDS.md` before writing the next episode.
   - Report the known weak spots honestly.
9. **Log and hand off.**
   - Copy the MP4 to `/mnt/project-files/<series>/renders/`.
   - Append a row to `/mnt/project-files/video-pipeline/production_log.jsonl`. Include the content_id, hypothesis, cost ($0 cash), render seconds, `posted:false`.
   - Commit to the repo.
   - **Never post. Publishing needs the owner's approval.**

## Motion rules (why the characters don't look stiff)
- Call `articulate(ch)` on every character after building it. It gives knees, elbows and a waist (chest) joint.
- Never hand-set a single limb on a frozen body. Use these:
  - `gait(ch, t, {kind: 'walk'|'run'|'sprint'|'shamble', speed})` bends the knees through the swing, adds a double bob per stride and a forward lean, counter-rotates hips and chest, and keeps the head stable.
  - `idle(ch, t, {seed, talking, hand})` adds breathing, a weight shift between feet, look-around, eye darts and, when talking, a hand gesture and a head nod on speech beats.
  - `blendPoses(ch, w, poseA, poseB)` handles every change of state (run → stop, walk → swing). Never snap.
- Big actions need three phases: anticipation (wind-up and twist away), a fast strike that overshoots, and a follow-through settle over ~0.5 s. Osei's wrench swing in `osei_save` is the template.
- Give each character a different `seed` so crowds never move in sync.
- Infected styles:
  - Drifters `shamble`: they drag one stiff leg, the head lolls and twitches, and the arms reach.
  - Fresh `sprint`: hunched, head up, reaching.
- Add `handheld(cam, t, amp)` to every shot (more shake for chases, ~0.4 for wide shots), and put the amounts in `SHAKE`.
- Keep everything stateless (a pure function of `t`), so stills, QC and the final render always match.

## Engine v2 modules (2026-12-17 sprint, opt-in)

- **Framing** (`M2.frame`, `M2.bestAngle`, `M2.frameCheck`, `M2.SHOTS`): name a shot size instead of guessing a distance. `M2.frame(subjects, {size: 'wide'|'full'|'mediumFull'|'medium'|'mcu'|'cu', dir, fov, x})` returns `{pos, look, fov}` for a 9:16 frame with headroom, so heads are never cropped; two or more subjects become a two-shot that fits the width. `M2.bestAngle(scene, subjects, {dir, ...})` tries nearby headings, a higher and lower camera and a wider lens, and returns the nearest one whose view of every head, chest and hips is clear of scenery and other characters and that sees faces (`ignore: [...]` for carried props or an intended over-the-shoulder). Plan it once per shot (pose the shot's middle, store the offsets) so the camera never jumps. `M2.frameCheck(cam, chars)` flags cropped heads, edge placement and tiny subjects. `M2.standH(ch)` is the standing height, measured once in the rest pose.

- **Fast depth of field** (`FX.cfg.fastDof = true`, default off): DoF reads the AO pass's depth instead of re-rendering the scene, and skips the 41-tap blur where the blur is under half a pixel. 11–15% faster per frame on the bench scenes. Only differs from normal DoF on in-focus 1-px edges (slightly crisper). Needs `ao` on; otherwise it falls back to normal DoF.
Every v2 feature is off until a shot calls it, so episodes written for v1 render unchanged (regression-checked). The test bed for all of them is `../bench/` (six scenes, before/after, metrics); `bench/scenes.part` shows each one in use.
- **Feet that stay planted: `motion2.part` (`M2`).**
  - `M2.begin(ch)` resets the pose. Then use `M2.locomote(ch, t, path)` for the gait, where `path = {at: t => Vector3, t0, t1, kind: 'walk'|'run'|'sneak'|'limp'|'lunge'}`.
  - Call `M2.stepFeet(ch, t, path, {turns, endYaw, maxDrop})` last. It plants each foot at a world spot, adds closing steps at stops and stepping turns (`turns: [[ta, tb, yawFrom, yawTo]]`), uses exact two-bone leg IK, and keeps soles flat with the ankle (`flatFeet`).
  - For a character standing in place, use `M2.plantFeet(ch)` (optionally after `M2.turn`).
  - Measured slide drops from 0.86–3.7 m/s to 0.03–0.10 m/s.
- **Acting: also in `M2`.**
  - `gaze` turns the eyes, then the head, then the chest toward timed targets.
  - `face` handles lids, pupils and mouth per emotion, with lip sync from a voice envelope.
  - The rest: `posture`, `breathe`, `idle2`, `gesture`, `react` (flinch, startle) and `reach` (arm IK to a world point).
  - Cameras: `M2.cam` and `M2.lowpass` give a centred, lag-free follow.
  - `M2.footfalls(path)` returns footstep events for the sound mix.
- **Look: `fx.part` 2.0.**
  - `FX.kind(obj, 'metal'|'wood'|'concrete'|'cloth'|'skin'|'rubber'|'water'|'glass', {rough, metal, rim})` sets procedural materials: edge wear, rust streaks, grain, pores, weave, and travelling waves on water.
  - `FX.character(ch, rim)` and `FX.preset(scene, 'night'|'dusk'|'day'|'interior')` handle characters and lighting presets.
  - `FX.followShadow(scene, focus, size)` is needed whenever action is more than 12 m from the origin. The default sun shadow covers only ±12 m.
  - Pass `edge`, `rust`, `detail`, `wet`, `wave`, `rim`, `followShadow` and `shadowSize` in `FX.render` options.
- **Set dressing: `props.part` (`PROPS`).**
  - Props: bollard, ropeCoil, crate, drum, vent, lifebuoy, toolbox, tarpPile, puddle, cableRun, lampPost (with a real light).
  - `PROPS.dress(parent, [{p, x, y, z, ry}])` places a list of them. `PROPS.lantern(group)` adds a framed lantern.
- **Effects.**
  - `particles.part`: `PFX.pool(scene, {n, color, opacity, additive}).draw(events, t)` draws stateless bursts for dust, fire, smoke, sparks and spray.
  - `weather.part`: `WEATHER.rain(scene, {...}).update(t, cam)` makes streaks and splashes. Also `WEATHER.lightning(t, flashes)` and `WEATHER.gust(t)`.
- **Sound: `video-pipeline/pipeline/foley.py`.**
  - `place_events(stage, events)` turns engine events into footsteps (from a bank by surface), cloth, breaths and impacts, panned by screen position.
  - Also `ambience(preset)`, `storm(flashes)` for rain and thunder, and `radio_voice`/`static`.
  - The footstep, rain and thunder bank in `video-pipeline/assets/foley_bank/` is procedural (rendered locally with earshot), so there is no licence issue.
  - Master with a true-peak guard; see `bench/bench_mix.py`.

## Content rules
- Never say "like", "follow" or "comment to vote" in the video. That's engagement bait on Meta, and a "false incentive" on TikTok.
- End on an open question ("What should Wren do?"). Explain mechanics in the bio or a pinned post. Report results only in the Morning Log.
- On-screen disclosure "AI-assisted animation · AI voices", plus the platform AI label at upload.
- Infected are ash-grey with amber Burn cracks, never green. When defeated they burst into ash, with no gore.
- Use only our own brands on signs (Gull Point Bait & Tackle, the funnel mark). No real logos or music.
- The numbers on screen come only from the world state. Hypothetical numbers are stamped SAMPLE.
- Cash budget: $150/month total. This pipeline costs $0. Never call a paid API unless the owner has approved the spend.
