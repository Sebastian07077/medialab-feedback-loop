# Animation and performance standards

**Principle (from Sebastian):** a well-executed stationary character performance is preferable to poorly executed locomotion.

## Locomotion

- **Child-scale walks slide their feet.** This is an engine limit: the stride does not scale with the child rig. Use standing marks (`STAGE.stand`) for children unless the walk is short, distant or covered by a cut.
- **Turn in place only off-camera** or under 3 frames. The engine pops the feet when a character turns in place.
- **No walking through characters or props.** Paths are checked by `qa.mjs` (body_overlap) and by regression test D026.
- **Departure blends** start from the yaw the character arrives at, never from the yaw of the run being started. This is regression test D025.

## Heads, eyes and faces

- Gaze targets carry a side hint, so the head never flips through the back (regression test D017).
- Pitch convention: **+ is down.** Bigger nods take longer.
- Eyelids use their own slot (`u.e4lids`). Never reuse a slot that `M2.face` animates (D033).
- **Caption band:** eyes **and** mouth/chin must sit above the band in any shot with dialogue (validator rule).

## Contact and floors

- Nothing may rest below the floor. Lying, kneeling or fallen bodies go through `E4.floorBody(ch, pin, axis)`, which swings the body about its contact point and then lifts it, then `E4.floorLimbs(ch, legs, knees)`. Props landing on the floor are clamped so their bounding box min.y ≥ 0. Regression test D040.
- Hand-offs: a prop has exactly one holder per frame (`e3Release`). A prop's colour must differ from the costumes of the people holding it (D046).

## Lighting for faces

- **Skin must read the same across consecutive shots.** When set lighting darkens a face, add a per-shot camera fill (`opts.fill`, intensity 2 to 8). Do not change the character material.
- Check skin in the storyboard sheet: the same character in adjacent tiles should look like the same person.

## Performance

- Every dialogue line shows either the speaker's face or the listener's reaction. Never show the backs of both heads (D043).
- Each beat declares the intended emotion. When the reviewer reads a different one (for example "Mom?" read as a sneer), log it.

## Added after Ep005 (Coma Reset), Dec 20
- **Look targets sit 60–90° off the eyeline, never behind the character.** A TV, door or person the character must look at is placed so the look keeps the face toward camera (E5-01). If the script puts it behind them, move the prop, not the head.
- **Props never pop.** A prop is either already in hand at the cut or arrives with a reach of at least 10 frames. Never ramp a prop's hold weight across a cut (E5-04, E5-12).
- **Turns and walk starts happen off camera** (during an insert or before the cut) unless the turn is the beat (E5-16).
- **Vehicles are set dressing.** No getting in or out of cars, no sinking behind doors. Use a standing two-shot by the car (E5-05).
- **Every line declares its emotion** and the face table must have it: `cold` (heavy lids, flat mouth), `happy` (wide open smile), `awe` (wide eyes, open mouth), `tired`. Reviewers check each key line against the declared emotion (E5-03, E5-06, E5-17).
- **Celebrations read as V-arms over the head with a wind-up of at least 0.4 s.** Fists at the face read as distress (E5-09).
