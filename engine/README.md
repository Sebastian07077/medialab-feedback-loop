# Murkwell scene engine

A code-driven 3D cel-shaded animation engine for vertical video (1080 x 1920, 30 fps). Every frame is a pure function of time, so any moment can be redrawn alone and a film can be rendered in parallel parts. It runs on three.js in headless Chromium and needs no paid service.

Scenes and systems are in `src/`, sound in `audio/`.

| File | Does |
| --- | --- |
| `core.js`, `rig.js`, `face.js`, `stage.js` | Renderer, characters, expressions |
| `motion.js` | Weight, planted feet, fighting styles (`Fighter`) |
| `impact.js` | Aimed strikes, reactions, time stops, damage, sound cues (`Fight2`, `PROFILES`) |
| `director.js` | Camera library and shot selection by purpose (`LENS`, `PURPOSE`, `Director`) |
| `contact.js` | Hands that meet palm to palm |
| `fx.js`, `arena.js` | Smoke, lightning, cracks, stones, the arena |
| `cast.js`, `remnant.js` | Characters and creatures of the first series |
| `poses.js` | 106 drawn key poses, mirrored on demand with `~`, chained into motion with timing curves (`chain`, `MOVES`, `LIBRARY`) |
| `choreo.js` | Fight as a list of beats with intention, expectation, answer and result. No beat returns to neutral (`Choreo`) |
| `duet.js` | Hands that hold another body: wrist catches, traps, a palm on a chest, pulling someone up (`Duet`) |
| `cloth.js` | Scarves, coat tails and hair, simulated once and looked up per frame (`Cloth`) |
| `impactart.js` | Drawn frames for each kind of impact (`KIND`, `TONE`) |
| `mocap.js` | Recorded motion mixed with drawn poses (`Performer`) |
| `cine.js` | Lens shots and framing (`Cine`, `forced`) |
| `aethros.js` | Statues, towers, blades and the seal of the arena |
| `thunder.js`, `props.js` | Thunderstep, ink graphics, the breaking pillar |
| `duel5.js` | Benchmark 2, the reference scene to copy |
| `duel4.js`, `duel3.js`, `duel.js` | Earlier scenes, kept working as regression tests |
| `lab_*.js` | Side by side tests of poses, looks and the arena |
| `combat.js`, `spar.js` | First combat system, kept working for older scenes |
| `ep01.js` | Episode 1 |

## Use

    cd engine && npm install
    npm test                                  # all checks, about 6 seconds
    node src/film.mjs duel.js out.mp4 --jobs 4    # full size film, about 3 minutes on 4 cores
    node src/film.mjs duel.js a.mp4 --init "window.MODE='A'"   # plain test, no effects

A new fight supplies a list of beats for `Choreo`, holds for `Duet`, hits, misses and shots. `duel5.js` is the example to copy. `node src/regress5.mjs`, `regress4.mjs`, `regress3.mjs` and `regress.mjs` check it and the older scenes.

`mocap.js` reads `src/clips.json`, which is not in this repository. It holds converted takes from the CMU motion capture database, whose terms do not allow the data itself to be resold. The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

`audio/duel_mix.py` builds the sound from the cue list of the engine. It reads recordings from the project folder, so its paths need changing elsewhere.
