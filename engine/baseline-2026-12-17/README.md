# Engine rollback point: 2026-12-17 (before the overnight sprint)

Exact copy of the working code-drawn engine as Day 2 of Gull Point was rendered with it.
- `*.part`, `build.sh`, `render.mjs`, `mix*.py`: Gull Point engine (`/mnt/project-files/gull-point/engine/render/`)
- `lanternfall/`: Lanternfall engine parts
- `edit_ai.py`, `soundstage.py`, `audio.py`: AI-stills pipeline at the same moment
- `SHA256SUMS`: integrity check

Roll back: copy these files over `/mnt/project-files/gull-point/engine/render/` and run `bash build.sh`.
Also mirrored at `/mnt/project-files/craft/backups/engine-2026-12-17-presprint/`.
