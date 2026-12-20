# Known engine and QC limits (as of Ep004 correction, 2026-12-20)

These are real limits of the current pipeline. Plan shots around them rather than reshooting into them.

| Limit | Effect | Workaround | Fix cost |
|---|---|---|---|
| Child-rig stride doesn't scale | Children's feet slide 1.6 to 3.3 cm/frame when walking | Standing marks; cut on the walk; keep the child small in frame | Medium: stride scale in the motion module plus re-validating every walk |
| Turn-in-place foot planting | Single-frame 12 to 21 cm foot pop | Turn off-camera or during a cut | Medium |
| No stair stepping | Feet sink and slide on stairs | Cut away from stair descents | Medium/high |
| Reach IK with child proportions | Arms can pass into the torso while holding props | Hold props low and to the side; framing | Medium |
| Validator sees geometry, not meaning | Every camera check passed while the reviewer found a critical defect (Ep004: climax unreadable, caption over mouth) | Independent review gate is mandatory | n/a (process) |
| No moiré / z-fighting check | Fine emblems shimmer (red "T" emblem) | Thicker emblem geometry, offset from the surface | Low |
| Review is stills only | Motion and timing are judged from 3 frames per shot plus 30 fps numeric QA. Nobody watches the video continuously | Sebastian's phone watch before publishing | n/a |
| Audio not machine-checked | No automated check of mix levels vs dialogue, or lip-sync timing | Loudness normalised; manual listen | Low/medium |
| Headless software rendering | About 2.5 s/frame at 1080x1920. A full 69 s master takes about 25 min with 4 jobs | Shot-level re-render (`reshoot.py`) | n/a |
| Solve time | The full camera solve takes about 6 min; cached reloads take 7 s | Solve cache keyed by scene state | n/a |
