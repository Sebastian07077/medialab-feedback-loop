# Lanternfall: audience-built apocalypse series

Creative source of truth: `BIBLE.md`. Scripts: `episodes/scripts_d01-07.md`. Episode render files: `episodes/epNN.json`.

## World state (persistent, versioned)
- `world/canon.json`: fixed rules, milestones, buildings, plots, vote rules.
- `world/events.jsonl`: **append-only, hash-chained** log of every follower snapshot, decision, build, story event and day close.
- `world/states/day_NNN.json` + `world/current.json`: snapshots rebuilt from the log (`python -m lanternfall state`).

Daily loop (about 8 min of human time):

    python -m lanternfall followers instagram 412 --source "IG Insights, 14:05 ET, Sebastian"
    python -m lanternfall followers tiktok 980 --source "TikTok profile, 14:06 ET, Sebastian"
    python -m lanternfall tally 1 --instagram 31:22 --tiktok 54:61 --method "IG story poll + TT comments"
    python -m lanternfall close-day            # night falls: arrivals, consumption, threat roll, dusk -1 min
    render/make.sh episodes/ep02.json /tmp/d02 # numbers on screen come from the state, never typed
    python -m lanternfall published 2 instagram https://www.instagram.com/reel/...

Balance check: `python tests/balance.py` (30 days under 0 / slow / viral follower curves).

## Render engine (code-drawn, $0)
`render/page.html` is built by `render/build.sh` from three parts: the shared Cubeling and three.js helpers (`base.part`, copied from `video-pipeline/codedrawn`), the 2D helpers, and the Lanternfall world, shots and interface (`lantern.part`). The island, the plots and the lamp brightness are built from `hud.json`, so the settlement changes on screen when the state changes.

Needs: Node 22 + `three@0.170.0` (NODE_MODULES=...), Playwright Chromium, ffmpeg, `pip install kokoro-onnx soundfile numpy` + Kokoro models (KOKORO_MODELS=...). Voices go through `video-pipeline/codedrawn/tts_cd.py`, which uses ElevenLabs when a key is present.
