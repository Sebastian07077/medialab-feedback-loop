# CINE 1.0: virtual camera library (2026-12-18)

`render/cine.part` is a reusable cinematography library for the block-3D engine. It is self-contained: any production
that concatenates it after `base`/`motion2` gets a global `CINE` object. The production build (`engine/build.sh`) is
unchanged. CINE is wired into the bench (`bench/build.sh` adds `cine.part` and `bench/cine_bench.part`) and switched on
per render with `"cine": true` in the plan. With `cine` off, the old cameras run exactly as before.

## Why the old camera felt mechanical (root causes)

1. **Zoom used for framing.** Shots ramped the FOV during the shot (ferry 46→40, 38→35, 34→32, 31→29; aerial 46→45...).
   150 of 301 ferry frames and 152 of 301 aerial frames had a changing FOV. A real camera does not do that unless it is
   a deliberate zoom.
2. **Camera bolted to the actors.** Positions were written as `actor + offset` with a direct `lookAt`, so every step and
   bob went straight into the camera.
3. **No lens model.** FOVs were arbitrary numbers (31°, 34°, 44°, 66°), not lenses, so perspective and distance had no
   consistent relationship.
4. **Hand-typed coordinates or a per-frame refit.** No headroom, no thirds; the refit re-solved distance every frame, so the
   framing "breathed".
5. **No clipping check.** Nothing stopped the lens going inside scenery.
6. **Operator shake on every shot**, including locked-off dialogue.
7. **No shot grammar.** No 30°/180° rules and no idea of what each scene needs; every scene moved.

## Lenses (full-frame, vertical 9:16 sensor 20.25 × 36 mm)

| Lens | Vertical FOV | Min distance to a face | Use |
|---|---|---|---|
| 24 mm | 73.7° | 1.6 m | establishing, action, reveals |
| 35 mm | 54.4° | 1.1 m | walk-and-talk, two-shots, process |
| 50 mm | 39.6° | 0.8 m | dialogue, OTS, suspense |
| 85 mm | 23.9° | 0.6 m | emotional close-ups |

`CINE.lens(mm)` gives FOV, the minimum face distance (to avoid wide-angle distortion on faces) and a depth-of-field
aperture. **Every shot keeps one lens.** Size changes come from moving the camera (dolly), never from the FOV.

## Framing

Sizes are measured on the character's own proportions. Block characters have heads about 40% of their height, so close
sizes are measured in **head heights** and wider sizes in **body heights**:

| Size | Frame height | Anchor |
|---|---|---|
| ECU / CU / MCU / MS | 1.3 / 1.9 / 2.6 / 3.4 heads | eyes on the upper third line |
| MFS | 1.2 × body | eyes on the upper third |
| FS / WS / EWS / VISTA | 1.45 / 2.6 / 7 / 16 × body | top of head under 10 / 20 / 38 / 42% headroom |

`x` places the subject horizontally (±1/3 = the thirds lines; give lead room on the side they face or move toward).
Two-shots fit both eye lines into 70% of the width. Eye and head heights are measured once on the standing rest pose.

## Moves

All moves use minimum-jerk easing (`u³(10−15u+6u²)`), so they start and stop with zero acceleration, and follow a
smoothed subject path (centred triangular low-pass), so walk bob never reaches the camera.

- `CINE.static(o)` locked-off tripod (`lockT` picks the framing moment)
- `CINE.push(o, t0, t1, a, b)` / `CINE.pull` dolly in or out (distance scale a→b, log-space)
- `CINE.track(o)` tracking / dolly beside a moving subject at a fixed heading
- `CINE.crane(o, t0, t1, size0, size1, elev0, elev1, yaw0, yaw1)` crane / aerial reveal on a spherical arc
- `CINE.orbit(o, t0, t1, yaw0, yaw1, maxDegPerSec = 8)` controlled orbit with a speed cap
- `CINE.ots(o)` over-the-shoulder: camera behind `fg`, far subject on a third, distance enforced so the lens never enters the shoulder
- `CINE.handheld(shot, deg)` subtle operator noise, only where the grammar asks for it (action)
- `CINE.rack(shot, subjA, subjB, t0, t1)` rack focus between two subjects (drives the DoF pass)

Each move returns a shot: a function `t → {pos, look, fov, focus, aperture}` with `.meta`.

## Camera intelligence: `CINE.GRAMMAR`

| Scene purpose | Lens | Size | Move |
|---|---|---|---|
| establish | 24 | WS | static |
| dialogue | 50 | MCU | static (OTS for the listener) |
| emotion | 85 | CU | very slow push (4%) |
| action | 24 | FS | track + light handheld |
| reveal | 24 | EWS | crane |
| suspense | 50 | MS | slow push, low angle |
| process | 35 | MFS | static |

"Not every scene requires camera movement": dialogue, process and establishing shots are locked off by default.
`CINE.recipe(purpose, overrides)` returns the settings.

## Quality control

- `CINE.solve(shot, t0, t1, scene)` raycasts from the subject's eye to the lens over the shot. If scenery is in the way it
  moves the camera in once for the whole shot (never per frame, so no breathing). It also counts other characters
  crossing the line of sight.
- `CINE.cutCheck(a, b)` flags jump cuts (under 30° with little size change) and 180° line crossings.
- `CINE.metrics(samples)` and, in the bench, `window.camAudit(t0, t1, fps, cine)` sample the real camera every frame in
  either mode: FOV ramps and jumps inside a shot, speed, acceleration, jerk, turn rate and head-crop frames.

## Bench measurements, old vs CINE (30 fps, whole scene)

| Scene | FOV-change frames | Max jerk (m/s³) | Max turn (°/s) | Head-crop frames |
|---|---|---|---|---|
| ferry (dialogue + 85 mm CU) | 150 → 0 | 28 → 9 | 15.2 → 0 | 0 → 0 |
| chase (action) | 0 → 0 | 28 → 16 | 3.1 → 0.9 | 0 → 1 |
| interact (process) | 0 → 0 | 30 → 6 | 24.3 → 0 | 0 → 2 (he walks into a locked frame) |
| aerial (reveal) | 152 → 0 | 43 → 6 | 16.5 → 9.6 | 0 → 0 |
| night (suspense + CU) | 0 → 0 | 51 → 4 | 0.7 → 0 | 0 → 0 |

All 12 CINE shots solved without moving the lens for scenery, and no other character blocks a subject.

## Using it in a production

```js
const kip = CINE.subj(P('kip'), t => kipFeetAt(t));
const shot = CINE.solve(CINE.push({subjects: [kip], lens: 85, size: 'CU', yaw, x: .2}, 8.1, 10, 1.08, .94), 8.1, 10, WORLD.scene);
const f = shot(t); cam.position.copy(f.pos); cam.lookAt(f.look); cam.fov = f.fov; cam.updateProjectionMatrix();
```

Conventions: `yaw` is the heading from the subject to the camera (`dir = (sin yaw, 0, cos yaw)`); screen right is
`(cos yaw, 0, −sin yaw)`. Measure subjects (`CINE.subj`) on the standing rest pose.
