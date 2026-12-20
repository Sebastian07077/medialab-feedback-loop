# Proposed addition to the project instructions

Paste this into Project settings under section 10 (pre-publishing review), or as a new section 10A. It turns the Ep004 QC system into a standing rule. It replaces nothing already in the instructions.

---

## 10A. PRODUCTION QC SYSTEM (MANDATORY)

Follow `murkwell-shorts/studio/QC_WORKFLOW.md` for every episode.

- **Cameras come from the cinematography library.** Use the CINE templates with declared intent: type, subject, target, and whether backs or inserts are allowed. Literal camera coordinates are allowed only for declared establishing, crane or insert moves, and they still pass validation.
- **Before review:** every cut must pass, in this order:
  - storyboard sheet (3 frames per shot);
  - camera validator (0 critical; highs fixed or registered as exceptions);
  - 30 fps motion validator;
  - regression tests (all pass).
- **Independent review is a gate.** A fresh reviewer agent sees only the rubric, the timed script, unlabelled sheets and full-res stills. It must not see the code or the fix notes.
  - Publishable = weighted score ≥ 8.0/10 with no open critical defect.
  - Automated checks passing is never a quality claim.
- **Max 3 correction attempts per shot.** Then either accept the shot as a documented exception or escalate with: blocker, attempts, alternatives, recommendation and cost.
- **Every defect goes into `studio/defect_registry.json`** with: ID, category, severity, timestamp, evidence, root cause, correction, validation, regression test and status. A fixed engine defect gets a regression test.
- **Fix the system, not the coordinate.** Recurring defect classes are fixed in the library, validator or engine.
- **Re-render only what changed** (`reshoot.py diff` then `render --changed`), and verify the frame count after splicing.
- **State the review method honestly.** Say "stills / contact sheets", never "watched". Motion and audio judged from stills are low confidence.
- **Stationary performance beats bad locomotion.** Children use standing marks. Nothing rests below the floor. Skin must read the same across adjacent shots.
- **Every dialogue line shows the speaker's face or the listener's reaction.** Faces and mouths stay above the caption band.
