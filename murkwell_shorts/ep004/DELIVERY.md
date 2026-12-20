# What If 004 — delivery report

Status: **v2 (polish pass) ready for Sebastian's final approval. Nothing posted.**

## Files (this folder)
| File | What |
|---|---|
| final.mp4 | 1080×1920, 30 fps, 69.2 s, burned captions, -14.4 LUFS / -1.5 dBTP |
| clean.mp4 | same cut, no captions |
| cover.jpg | IG cover: Max on the throne, "8 BILLION GOOD PEOPLE. 1 EVIL CHILD." |
| POSTING_COPY.md | IG caption, TikTok caption, pinned comment, 3 alt hooks, AI disclosure |
| captions.ass | caption file (for re-burning or edits) |
| qa_contact_sheet.jpg | one frame every 2 s of final.mp4 |
| phone_test_sheet.jpg | key frames at phone size (270×480) |
| picks.json | voice takes used |

## Runtime
**v2: 69.2 s.** The polish pass added about 3.4 s on purpose: 2.3 s of breathing room in the ending and 0.6 s so Max walks (instead of racing) off the throne to his mother. v1 was 65.8 s against the 60–65 s target. To get there I used the script's allowance to trim middle narration: line 5 uses the short alternate ("promises you never kept" instead of "never intended to keep"). Opening and closing lines are exactly as approved. The mother's final lines never overlap narration.

## v2 polish pass (Sebastian's 8 notes)
1. **Opening:** the first frame is now a close-up of crowned Max filling the screen, the throne room is brighter (higher exposure and grade), and one continuous pullback reveals the hall and the city. The cover uses the brighter throne frame.
2. **Exteriors:** distance haze; street trees along the main street (bare trees in the ruined city); bunting across the street, window boxes on Maple Court and a rooftop garden in paradise. In the ruin these are replaced by antennas and red cameras. AC units, vents and a water tower are on the shop roofs.
3. **Rally crowd:** 9 different people mixed instead of 1 repeated model, with heights from 0.86 to 1.12×, varied facing, offset clap timing and jittered spacing. Mom is still the only one not clapping.
4. **Wealth:** a giant NET WORTH ticker on the MAX & CO. tower races from $1,000 to $50 billion, ending on "RICHEST MAN ALIVE", before the camera tilts up the tower. It reads with the sound off.
5. **Ending:** Max's realization holds about 0.8 s longer on his face. After the crown hits the floor there's a beat of silence, then the hospital frame returns (eyes open), then a match cut to the pietà with the same framing (Mom's face above, Max's face below, eyes closing). Mom's grief now gets 1.5 s before the narration, and there's more silence before "Or were there?". The embrace was reframed so Mom's face, closed eyes and tears read over his shoulder.
6. **Animation:** walks slowed to natural speeds (the wallet exchange, the honor stall, Mom at age 5, Max at 10, the boy walking home, Mom in the bedroom, Max coming off the throne). Turns are softer. Note: at 6 fps the validator over-reports speed and head turns, because its thresholds assume 30 fps. Re-checked against real speeds, nothing in the cut moves faster than a walk, except Mom's intended editorial jumps, which are hidden by cuts.
7. **Audio:** the motif's first notes play on the returning birth frame. The slowed motif (A C E D C B) plays under the pietà and stops about 0.5 s before "Or were there?", which now sits in near-silence (about -54 dBFS) until the hard cut.
8. **Phone test:** key frames at 270×480 (phone_test_sheet.jpg). Captions, the age cards, the ticker and the faces in the opening, embrace and pietà all read at that size.

## Cost
- Cash: **$0**.
- ElevenLabs (existing plan): about 2,078 TTS characters (43 calls), 52 s of music, 67 s of SFX.
- Piano motif: composed locally from our felt-piano note bank (A C E D C B; slowed and lowered at the end, left unresolved under "Or were there?").

## Render time (cloud container, 4 CPU cores, no GPU)
- Full render: about 31 min wall clock in 4 parallel pieces (about 1.6 h of single-core time). The 2,600-person plaza crowd is the slowest stretch (~7 s a frame).
- Re-render of the embrace after review: about 2 min.
- v2 polish full re-render: about 30 min wall clock in 6 pieces (the 2,600-person mixed crowd is the slow part). Cash cost $0; no new ElevenLabs usage.
- Iteration (stills, fixes, mix, captions): most of the session; not timed separately.

## How I checked it (and the limits)
I can't watch the video in real time. I reviewed stills: a contact sheet every 2 s plus close checks on every shot I changed, the automatic validator over the whole timeline at 6 fps, and loudness measurement. I did not listen to the audio, so the voice performances, the pitched-up 5-year-old (Jessica take, +10%), the piano motif and the music beds (requested with "no piano") need Sebastian's ears.

Validator flags left in, all judged acceptable:
- Body overlap Max×Mom in the embrace and the pietà (they are touching by design).
- Seated legs inside the throne and council chairs (seated poses).
- Mom's walk to the throne has editorial jumps (hidden by cuts).
- A few background walkers in the paradise montage move fast between frames.

Known weak spots:
- "You could lie." (~18.3 s): Max starts with his back to camera and turns into his look; the realization reads on the turn rather than a held close-up.
- Faces are block faces: emotion is carried by framing, the motif, the crown and silence, as planned.

## Before posting
- Turn on the platform AI label; captions carry "AI-assisted animation · AI voices".
- Pinned comment contains the spoiler: post it as a comment after the video is live.
- Dark theme: possible limited ad eligibility on some placements. Nothing graphic is shown.
