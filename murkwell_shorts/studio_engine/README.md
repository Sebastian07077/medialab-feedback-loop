# Studio engine (QC system build, Ep004 v4)

These shared engine parts and QC tools supersede the copies in `engine_v2/`. Episode parts live under `ep004/engine/`. The workflow is in `../studio/QC_WORKFLOW.md`.

- `cine.part`: the cinematography library. Shot templates, candidate search, tracking, coverage fallbacks, the solve cache and the camera validator rules.
- `camqa.mjs`: camera validator runner, at 6 fps.
- `qa.mjs` + `qa.part`: 30 fps motion validator.
- `regress.mjs`: regression tests (18). Each one pins a defect that shipped or nearly shipped.
- `storyboard.mjs` + `sheet_board.py`: storyboard / animatic contact sheets.
- `reshoot.py`: change detection and shot-level re-render + splice.
- `base.part`: three-mesh-bvh accelerated raycasts (MIT) and the `PREVIEW_SCALE` preview renders.

Build: concatenate the parts with `ep4build.sh` (it expects them in one folder).
