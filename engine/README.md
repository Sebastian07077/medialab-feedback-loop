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
| `duel.js` | Kael against Ren: the reference scene for the combat system |
| `combat.js`, `spar.js` | First combat system, kept working for older scenes |
| `ep01.js` | Episode 1 |

## Use

    cd engine && npm install
    npm test                                  # all checks, about 6 seconds
    node src/film.mjs duel.js out.mp4 --jobs 4    # full size film, about 3 minutes on 4 cores
    node src/film.mjs duel.js a.mp4 --init "window.MODE='A'"   # plain test, no effects

A new fight supplies keyed poses for each fighter, a list of hits and misses, and a list of beats that each state a purpose. `duel.js` is the example to copy.

`audio/duel_mix.py` builds the sound from the cue list of the engine. It reads recordings from the project folder, so its paths need changing elsewhere.
