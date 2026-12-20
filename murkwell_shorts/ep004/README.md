# What If 004: "What If One Evil Person Was Born Into a Perfect World?"

Episode-specific parts on top of the shared engine. Build order is in `engine/ep4build.sh`
(gull-point base/fx/helpers/motion, engine_v2 motion2/stage/stage2/qa/dm_set, sneeze_money sn_core/sn_sets,
name_growth ng_*, clone_lies cl_core, ep003_v2 e3_sets/ep3_shots, then the e4 parts here), assembled in /tmp/sn.

- `engine/e4_sets.part`: throne hall (with council-chamber dressing), hospital room, painted city panorama, crown, banners
- `engine/e4_cast.part`: Mom at three ages with the necklace, Max at 0/5/10/18/30, lids, tears, cradle
- `engine/e4_shots.part`: cold open, hospital birth, throne ending (doors, embrace, crown, pietà matched to the birth framing)
- `engine/e4_mid.part`: paradise montage, first lie, age 10, 18, 30, chamber, paradise lost, the window
- `engine/ep4_main.part`: grades per story stage, age cards, renderAt, QA hooks
- `engine/e4_timeline.py`: lays out narration/dialogue/beat keys from the ElevenLabs files; `audio/p2.json` is the take pick used
- `audio/mix4.py`: mix (felt-piano motif A C E D C B, slowed at the end; low grand-piano notes for Max); `audio/captions4.py`: ASS captions

Shared engine changes made for this episode (backwards compatible): `STAGE.act` accepts `floor` as a function of t,
`e3RigCrowd` agents accept a per-agent scale `sc`, `render.mjs --pre <js>` evaluates code after setPlan.
