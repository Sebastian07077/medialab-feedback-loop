# Craft standards (living)

Every rule here says where it came from. Tags: **[measured]** came from real post analytics,
**[review]** came from the automatic craft review or frame inspection, **[hypothesis]** is being tested.
Production threads read this before writing or rendering. The scheduled craft runs update it.

## Hook (first 3 s)
- First word by 0.3 s. **[review]** every recent video passes; keep it.
- Frame 1 must already move: the AI path now opens with a 0.4 s punch-in (edit_ai `punch`). Block-3D: open mid-action or on a push. **[review]** 8 of 13 videos barely changed picture in the first 2 s.
- Keep the subject's face clear for the first 3 s. The "PART N" badge is now a compact tag under the hook title, not a 150 pt block at screen centre. **[hypothesis, from measured skips]** the two worst skip rates (Rank F P2 42%, Forgotten P1 41%) had the badge over the face; the best (Rank F E01 20%) had none, Unauthorized P1 (25%) had it at the top. Only 5 posts, so re-check after 10 more.
- Hook = person + number/paradox in one line, readable with sound off. **[measured]** Rank F E01 ("worst superpower imaginable... then they wanted it back") is still the only post past 2k views.

## Movement
- Never hold a dead frame over 1.5 s. **[review]**
- No shot over ~6.5 s without a change. AI path auto-splits long stills with a cut-in re-frame (edit_ai `MAX_HOLD`). **[review]** longest shots were 9-13 s on 9 of 13 videos.
- Block-3D: `articulate()`, `gait()`, `idle()` with different seeds, anticipation / strike / settle on big actions, `handheld()` on every shot (see the render SKILL.md).
- Decision and end cards: something must still move (a slow push on the blurred background, a ticking HUD). **[review]** end cards were the main frozen stretch on the AI path.

## Shading and look
- Avoid crushed blacks over ~25% of pixels; night scenes need a hemisphere or fill light so silhouettes keep their shape on a phone. **[review]** Lanternfall D01 had 33% crushed black.
- Snow / white ground in Gull Point blows out flat (ACES at exposure 1.25). Lower exposure or darken the ground albedo in white scenes, and add contact shadows under feet. **[review, frame inspection]**
- Block faces read flat when every side of a head has the same tone. Give the top face a lighter tint and the underside a darker one, or rely on a stronger key/rim ratio. **[review, frame inspection]**
- Give each act its own grade (warm safe, cold threat). **[review]** palette variety is fine on the AI path; keep it.

## Voice and inflection
- Save the isolated narration (`voice.wav`) with every render; the review measures pitch range, monotone phrases and cadence repetition from it. The AI path now runs the review with it automatically.
- Targets (Kokoro and ElevenLabs): median phrase pitch range ≥ 3 semitones, under 30% monotone phrases, cadence repetition under 0.55, not every line ending on a fall. **[review]** Gull Point trailer narration repeated the same melodic shape (0.64) and 100% of phrases fell at the end.
- Write for the voice: alternate long and 2-3 word lines, put the stress word last, use "?" and "..." where tension should carry.
- Do not change ElevenLabs stability blindly. AI-path narration measured from the mix looks expressive (11-19 st ranges), but those numbers are approximate; decide after reviews with the isolated track.

## Audio
- -14 LUFS, true peak -1.5. **[review]** all within range.
- No digital silence anywhere. The AI path's vote/end card now carries room tone instead of `anullsrc`. **[review]** 7 videos had 2-3.5 s of dead air at the end, which also makes the loop seam obvious.
- The end card should land, not fade: a struck sting on the cut, about 3 LU under the body, short ring-out. **[review]** the brown-noise room tone sits 25-27 LU under the body and reads as code-made (realness .02-.04) on all 3 Dec 17 dailies; a recorded-piano sting brought door_p4's ending into range (-3.3 LU). Whether it changes completion or replays is untested (**hypothesis**).

## Pacing
- 1.5-3 visual changes per 10 s on story shorts. **[hypothesis]** the two best-retaining posts (Rank F E01 3.5/10 s, Unauthorized P1 3.8/10 s) cut the most; the 42% skip post cut 1.8/10 s.
