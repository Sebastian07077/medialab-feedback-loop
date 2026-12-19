# Sneeze Money (mws_sneeze_money_001) — delivery pack

Murkwell Studios standalone short, separate from Gull Point. **Not posted.** Publishing needs Sebastian's approval.

## Files
- `renders/sneeze_money_final.mp4` — 1080×1920, 30 fps, ~64.7 s, captions burned in, -14 LUFS
- `renders/sneeze_money_clean.mp4` — same, no captions (for repurposing)
- `renders/sneeze_money_cover.jpg` — cover / thumbnail
- `audio/voice.wav`, `audio/mix.wav`, `audio/mix_noVO.wav` — stems
- `engine/` — source parts (page builds with `build.sh`; renders with Gull Point's `render.mjs`)

## Instagram Reel caption
What if every sneeze doubled your bank account? 🤧💸
Max started with $100. Things escalated.
#whatif #animation #comedy #hypothetical #murkwellstudios

## TikTok caption
one sneeze = double your money. what could go wrong 🤧💸 #whatif #animation #comedy #fyp

(Turn on each platform's AI-generated content label at upload. The end card also carries "AI-assisted animation · AI voices".)

## Pinned comment
How many sneezes are you stopping at?

## Three alternative opening hooks to test later
1. "Every time this guy sneezes, his bank account doubles." (open on the $200 ding, no question)
2. "You'd be a trillionaire in 40 sneezes. Here's how it ruins the planet." (lead with the end number)
3. Cold open on the government agents freezing as his nose twitches, then "Six hours earlier, he had a hundred dollars." (flash-forward)

## Background jokes for rewatchers
- Coworker holding a "TAKE ME WITH YOU" sign while Max walks to quit.
- The resignation letter: "I have a medical condition. It pays very well."
- Gary's résumé skills: "Will hold your nose".
- The phone's transaction list reads "Deposit · ACHOO".
- The original windowsill flower moves to the mansion coffee table, and it's the one the agents carry out.
- Flower shop "SOLD OUT" sign with one lonely leaf on the shelf.

## Money check (balance = $100 × 2^sneezes, displayed truncated)
| Sneezes | Shown | Exact |
|---|---|---|
| 0 / 1 / 2 | $100.00 / $200.00 / $400.00 | same |
| 5 → 10 | $3,200.00 → $102,400 | 3,200 → 102,400 |
| 15 | $3.27M | 3,276,800 |
| 16 (quits job) | $6.55M | 6,553,600 |
| 20 | $104.85M | 104,857,600 |
| 30 | $107.37B | 107,374,182,400 |
| 31 (boardroom sneeze) | $214.74B | 214,748,364,800 |
| 40 | $109.95T | 109,951,162,777,600 |
| 41 (final) | $219.90T | 219,902,325,555,200 |
The counter never skips: off-screen sneezes tick through quickly on the card.

## Cost and time report
- Cash spent: **$0**. Narration (2 takes × 9 lines, 846 characters per take on eleven_multilingual_v2), 12 SFX and 3 music cues came from the existing ElevenLabs plan credits. Everything else is local (three.js engine, ffmpeg, numpy mix).
- Render: 1,941 frames on 4 CPU cores, 4 parallel segments, about 2.2 s per frame per process (~18 min wall clock). Stills checks: ~6 sheets.
- Human time: 0 so far (approval + upload still needed, ~5 min).
- Production time (agent): ~45 min writing sets/shots + ~20 min render + ~15 min audio/QA.

## Reusable assets created (engine/sn_*.part)
`makeMax(outfit)` (hoodie / suit / robe), `sneeze()` 7-phase sneeze performance, `sit()`, `expr()` extra emotions, phone with live bank screen, 2D bank card that escalates in style, sets: modest apartment, flower shop, suburb street, office, mansion exterior (garage, pool, jet), jet cockpit, boardroom, city skyline with billboard, bank trading floor, summit room, mansion living room with flower field.

## QA results (from frames every 2 s of the finished MP4, plus still sheets during the build)
- 3-second test: pass. The $100 card is on screen from frame 1, the sneeze lands at 1.4 s and the card pops to $200.
- Muted test: pass. Card, sneeze counter and captions carry the story; every stage changes location.
- Escalation: pass. Apartment, flower shop, office, mansion, boardroom, city, summit, agents, flower field.
- Money continuity: pass (table above). Loudness -14.9 LUFS integrated, true peak -1.4 dBFS, 64.7 s, 1,941 frames.
- I could not listen to the audio. Levels were checked by measurement only (narration sits 5-7 dB above the bed). Please give it one listen before posting.
- Known weak spots: (1) the slow-motion office exit (22.4-23.4 s) is partly blocked by the manager's head in the foreground; (2) during the news shot the captions sit just under the BREAKING NEWS bar and touch it; (3) the twelve cars read as coloured blocks, not clearly as cars; (4) cartoon officials' "dive" is stiff (whole-body tilt).

---
# v2 (consequence-first recut, 2026-12-18 evening)
Files: `renders/sneeze_money_v2_final.mp4`, `renders/sneeze_money_v2_clean.mp4`. 64.87 s, -15.0 LUFS, true peak -2.0 dBTP. Room tone runs under every pause (no window below -45 dB).

## What changed
- **Cold open:** the 0-3.3 s cold open shows the climax frozen: agents mid-dive, pollen storm, Max mid-inhale, the card at $109.95T with "NEXT SNEEZE: x2". New line: "This man is about to crash the entire world economy... with a sneeze." A 0.55 s rewind follows ("EARLIER THAT DAY", counter unwinds), then the story.
- **Counter sync:**
  - "Fifteen" now shows $3.27M on the word (it lagged 1 s).
  - "Twenty" now shows $104.85M (it was still ticking up).
  - The boardroom sneeze is now the 30th sneeze, landing on "Thirty sneezes... a hundred and seven billion". v1 added an unnarrated 31st sneeze that showed $214.74B.
  - "Forty" shows $109.95T on the cut. v1 still showed $214.74B under "Forty sneezes".
- **Gags added:** phone fumble, flower trail, florist's useless sneeze, paper tower blowout, cockpit airbag, boardroom dives under the table, fainting delegate.
- **Pacing:** dead air trimmed on shot boundaries (3.9 s removed). The ending is now text over the final frame, with no black screen.
- **Fixes:** office exit reframed (no head in the way), garage camera lowered, news bars moved up so they don't touch the captions.

## v1 vs v2 test
Post one, or both on different days. Compare 3-second hold and completion. v2's cold open is the hypothesis.

## Narrated numbers vs card in v2 (story time; add 3.85 s minus cuts for video time)
| Word | Card |
|---|---|
| "Fifteen" | $3.27M (15) |
| "Twenty" | $104.85M (20) |
| "Thirty" | $53.68B (29), then the sneeze 0.4 s later makes $107.37B (30) on "sneezes... a hundred and seven billion" |
| "Forty" | $109.95T (40) |
| final sneeze | $219.90T (41) |
