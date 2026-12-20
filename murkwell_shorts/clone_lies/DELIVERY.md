# What If Every Lie Created a Clone of You? (Episode 003)

## Files (renders/)
- **final.mp4**: post this one. 1080×1920, 30 fps, 65.0 s, captions burned in, -14 LUFS.
- **clean.mp4**: same cut with no captions (for platform auto-captions or re-edits).
- **cover.jpg**: 1080×1920 cover. The text stays inside the centre 3:4 crop.
- **captions.ass**: caption source file.
- Posting copy (IG/TikTok captions, pinned comment, 3 alternative hooks): ../POSTING_COPY.md

## Lie math (population = 1 + every spoken lie)
| Moment | Lie | MAXES |
|---|---|---|
| Bedroom | "Yeah." (to Mom) | 2 |
| Life hack | "I love cleaning / doing dishes / going to work" | 3, 4, 5 |
| Montage | 4 clones repeat the hack (sped up) | 6 to 9 |
| Office | "Of course." / "Already finished." | 10, 11 |
| Home | "I already cleaned." | 12 |
| Apartment | narrated growth (clones keep lying) | ramps to 512 |
| Supermarket | "Yeah." (another card) | 513 |
| City | narrated doubling | ramps to 16,384 |
| Reporter | "No." | 16,385, then ramps to 32,768 |
| Girlfriend | "At work." | 32,769 (same moment as the cold open) |
| Girlfriend | "That's the only lie I've told today." | 32,770 |
| Government | "Are you all telling the truth?" "YES!" (only the original is telling the truth) | 2 × 32,770 − 1 = 65,539 |
| Ending | "Never." | 65,540 |

The ramps are narrated aggregate growth. They are not individually simulated characters: the foreground clones are full rigs and the crowds are instanced copies.

## QA (done on extracted frames and the audio mix; I cannot watch or listen in real time)
- Hook: in the first 2 s the girlfriend asks a question, Max lies, a clone pops in and the counter reads 32,769. The premise line runs 2.2 to 4.2 s, then the camera pulls back to show the army.
- Muted test: the MAXES counter, the pops and the burned-in captions carry the story without sound.
- Continuity: the counter matches every lie above. The cold open and S7 are the same moment, with the same count.
- Fixed in QA: bedroom camera angles, the supermarket shot (it was looking at a wall), fogged-out pull-backs, the government reverse angle, a clone overlapping Max's head, and a line-shimmer glitch on the street shots.
- Still to check by ear before posting: voice takes were picked from their waveforms. Listen once for pronunciation, and for the "YES!" crowd layering.
- Known small limits: the city crowds walk in simple loops, and park trees partly cover the crowd in the final aerial shot.
- Disclosure: "AI-assisted animation · AI voices" is on screen for the last 1.4 s. Also switch on the platform AI label.
- Brands: fictional only (GROCERWAY, GRAYLINE LOGISTICS, CH 9, MAPLE COURT APTS, BLOCK BRAWL 3, MURKWELL RADIO).

## Cost
- Cash: $0 new spend.
- ElevenLabs (existing plan credits): about 2,220 TTS characters over 62 calls, 50 s of music, 37 s of SFX.
- Compute: about 22 minutes of wall-clock render on the 4-core container (full pass plus two patch passes), no GPU.
