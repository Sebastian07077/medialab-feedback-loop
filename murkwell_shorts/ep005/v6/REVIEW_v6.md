# Ep005 rev6: independent visual review

Reviewer: independent QC. I did not build any of these shots and had not seen earlier versions. I used only the inputs listed: RUBRIC.md, timed_script.md, sheet_1-3, motion_01-06, full-resolution mid-shot stills in `s/`, and 5 fps samples in `m/`.

**Limits of this review:** I reviewed still frames only. I did not listen to the audio, so Audio is not scored. Every motion finding (pops, slides, snaps) comes from 5 fps samples and is marked *(inferred)*. A flaw shorter than about 0.2 s can be missed or exaggerated at that sample rate. It needs to be confirmed with `qa.mjs` at 30 fps.

## Verdict
**6.3 / 10. Not publishable yet** (the bar is 8.0). There are **no open criticals** by the rubric definitions, and **9 highs**.

What works:
- The hook reads in about 2 s without sound: car (0-0.8 s), then the $3.00 card (0.8-1.9 s), then Max's stunned face (from 1.9 s).
- All the financial graphics are clear, and the numbers are consistent: $25,000.00 → −$0.05 → $24,999.95 → −$30.00 → $24,969.95. The bill items add up: 0.03 + 0.01 + 0.00 + 0.01 = $0.05.
- In the comparison card, the $15,000 bar sits at about 60% of Max's bar. That matches 15,000 / 24,999.95.
- The breaking-news TV is legible.

The main losses are performance and framing on the girlfriend's beats:
- The three time-lapse moments (S09-S11) are mostly hidden behind the date card and her own hand.
- The "happy with the richer man" beat (S17, reused in S39) shows a smug, half-lidded Jess next to a frowning man. Neither is happy, and his car is hidden.
- Max's reactions in act 3 (S34, S36, S38, S40) read as angry scowls.

## Scores
| Category | Weight | Score | Weighted | Basis |
|---|---|---|---|---|
| Movement / animation | 20% | 6 | 1.20 | Mostly static blocking keeps risk low. Still: pose pops at shot heads (S02, S05, S36), a floating phone (S24), floating or intersecting legs when seated (S12, S41), and two bodies interpenetrating (S17). All inferred. |
| Cinematography | 20% | 6 | 1.20 | The date card sits over Jess's head in 3 shots, and her face is hidden in S10/S11. The car reprise (S32) is an unreadable orange slab. The lot shot (S37) is low and grazes the car roofs. The phone covers Max's mouth (S40). Wrong eyeline in S35. The exit in S16 is cropped. |
| Story / pacing | 15% | 7 | 1.05 | Hook within 3 s, clean mechanism, payoff lands. Soft spots: S02 (3.7 s) and S07 (3.65 s) are static holds under narration. The cliffhanger turn and reaction are rushed (0.45 s + 0.58 s). |
| Performance / acting | 10% | 5 | 0.50 | Jess's coldness reads in S12/S14. "Worried" and "bored on phone" don't read. "Happy with the rich man" is the wrong emotion. Max's realization is a brief grin that turns into a scowl. His celebration and purchase lines are scowls. |
| Environment / art | 10% | 7 | 0.70 | Consistent sets and good diegetic branding (Murkwell, NestEgg, Loopr, MNN, St. Mercy). The supercar model reads as a plank with a wheel in the S00 close-up. The ten-car lot reads as a pile of blocks. |
| Lighting / grade | 10% | 7 | 0.70 | Faces are lit in most shots. S09-S11 are muddy, with Jess's face in shadow. S37 has a blown-out top half. Restaurant mood is good. |
| Audio | 10% | n/a | — | Not assessed (stills only). |
| Continuity | 5% | 7 | 0.35 | The gown shifts from light blue (S21-S27) to near-white (S30/S31). "ONE YEAR EARLIER" doesn't fit the timeline. Where the photo lands is ambiguous. The reset ratios on the price cards don't agree. |
| **Total** | 90% scored | | **5.70 / 0.90 = 6.33** | |

## Defects
Severity uses the rubric. Times are seconds into the cut.

| ID | Sev | Time | Shot | Problem | Correction |
|---|---|---|---|---|---|
| R01 | High | 25.98-29.73; 64.30-66.00 | S17, S39 | The "left you for someone with more money" beat shows the wrong emotion. Jess is half-lidded and smug, not happy. The rich man has angry brows and a downturned mouth. The car that should signal wealth is hidden behind their bodies; only a grey roof edge and a green shape show. The Loopr post (S39) reuses the same frame, so the error repeats. | Re-pose as a two-shot with clear space between them, set slightly in front of a fully visible car at three-quarter view (car in the top/middle third, characters in the lower middle, faces above the caption band). Jess: open-mouth smile, eyes wide (not half-lidded), head tilted toward him, hand on his arm. Rich man: smug smile, relaxed brows. Re-render the S39 post photo from this new frame. |
| R02 | High | 26.0-29.6 | S17 | The bodies intersect: the rich man's screen-left arm and shoulder pass into Jess's torso (about x 500-610 in the 27.86 s still). Their shoulders overlap with no gap. | Separate them by about 0.15 character widths, or turn them toward each other in a cheated three-quarter so the arms overlap in depth rather than interpenetrate. |
| R03 | High | 17.25-19.55 | S09, S10, S11 | The time-lapse date card covers Jess's head, and in S09 the top of her glasses. In S10 ("bored on phone") her face is turned away and hidden behind her hand, and the phone can't be identified. In S11 ("holding photo") her face is in profile, in shadow, and under the card. Only "worried" (S09) partly reads. | Move the date card to the upper-left safe area above head height, or to a top band, and scale it about 70%. Re-block each beat as a frontal medium close-up with the face lit. S09: worried brows, hand on the bed rail. S10: bored half-lids, phone held low in front of her chest with its glowing screen visible, a yawn or eye-roll. S11: she looks at the photo with flat, detached eyes and the photo faces camera. |
| R04 | Med | 17.25-19.55 | S09-S11 | The faces are underexposed because of backlighting from the window side, and the grade is muddy compared with the rest of the hospital set. | Add a key light from camera side for these three shots, matched to S12/S14. |
| R05 | High | 66.00-67.05 | S40 | Max holds the phone backwards in front of his mouth. It hides his reaction, and he looks at camera instead of at the screen. The beat is unclear: is he seeing Jess's post? | Either cut S40 and go straight from S39 to the restaurant, or re-block: the phone held low at chest height, Max looking down at it, then a lift to a smug grin. Keep the mouth clear. |
| R06 | High | 59.33-60.47 | S35 | Eyeline is wrong on a speaking line: the salesman says "Thirty dollars" while his pupils look screen-left, away from Max, who is screen-right in the over-the-shoulder shot. | Re-aim the eyes and head yaw toward Max's head position, about 10-15° screen-right. |
| R07 | High (inferred) | 60.47-60.69 | S36 head | At the start of S36 the salesman's arm is extended across Max's torso and overlaps his arm. By the next sample (+0.2 s) it snaps down to his side. This is a pose carried over from S35's gesture, followed by a pop. | Finish the S35 arm gesture before the cut, or start S36 with the arm already down. Check the first 6 frames at 30 fps. |
| R08 | Med (inferred) | 1.91-2.12 | S02 head | The salesman's arm reaches across Max for the first frames, then disappears. The previous caption also hangs over the cut. | Start S02 with the salesman's arm already at rest, and trim the caption to the cut. |
| R09 | Med (inferred) | 7.77-8.39 | S05 | At shot start Jess is tilted almost sideways and swings upright in about 0.6 s. It reads as a whip, not a motivated lean. | Start the shot already upright, or ease the lean over at least 0.8 s with a hold. |
| R10 | High | 39.79-40.79 | S24 | The phone floats beside Max's torso with no hand gripping it, while his near arm hangs down. | Parent the phone to his right hand at chest height. If the grip can't be posed well, cut to S25 and introduce the phone in S27 instead. |
| R11 | Med | 19.55-20.20 | S12 | The sitting pose is awkward. Her shins hang straight down in front of the stool face, and her shoes hover in front of the stool instead of resting on the floor. No thighs or knees are visible. | Lower the hips into the stool seat and bring the feet forward and down to the floor. Or frame at waist height: the beat is the face and the photo, not the legs. |
| R12 | Med | 67.05-69.70 | S41, S43 | Jess's shins appear to come out through the front of the booth seat. | Push the knees forward past the seat edge, or frame above the knees. |
| R13 | High | 61.70-62.50 | S37 | The camera sits at car-roof height and grazes the nearest spoiler. The "ten cars" read as a slanted stack of coloured blocks and can't be counted. The top half of the frame is blown-out empty wall or sky. | Raise the camera to a high three-quarter angle over the lot so all ten cars line up in rows, with Max small in the foreground or middle ground. Optionally add a "×10" or "10 CARS · $30" tag. Pull exposure down. |
| R14 | Med | 55.80-56.60 | S32 | The car reprise is an extreme close-up of an orange slab with no readable car shape, and the sign is cropped to "OTORS". | Reuse the S00 framing, or better, the R18 replacement opener, so the reprise rhymes with the hook. |
| R15 | Med | 52.17-55.80 | S30, S31 | Max's realization is under-sold. A grin lasts about 1 s (53.45-54.25), then flattens into a scowl with angry brows for "man on Earth". There is no push-in and no beat for the comparison to land. The head is cropped at frame-left. | Add a slow push-in from medium shot to close-up across S31. Eyes widen first (shock), then hold a wide open-mouth grin to the end of the shot. Remove the angry-brow preset. Re-centre the head with 10% headroom. |
| R16 | Med | 57.75-59.33; 60.47-61.70; 62.50-64.30 | S34, S36, S38 | Max scowls (angry brows, sneer) on "How much for all of them?", "I'll take them" and the arms-up celebration. It reads as hostile, not cocky or elated. | Use a confident smirk (one raised brow, closed smile) for the lines, and a big open grin for the celebration. |
| R17 | Med | 24.28-25.98 | S15, S16 | The abandonment beat is weak. In S15 the photo seems to land beside the bed, behind the mattress, rather than on it, and Max isn't in the shot. In S16 Jess's exit is half out of frame-right from the first frame and mostly shows her back, for 0.4 s. | S15: frame the photo landing on the blanket next to Max's still face, as a high-angle medium close-up. S16: a static wide shot with Jess walking from the bed toward a door at frame-left, three-quarter to camera, about 1.2 s, then gone. |
| R18 | Med | 0.00-0.80 | S00 | The opener car close-up is a low nose-on view in which the car reads as a flat orange plank with an oversized wheel. The dealership sign is cropped to "MURK". The hook works overall, but the most attractive asset isn't sold. | Use a low three-quarter front angle on the whole car (wedge silhouette, headlights, both wheels) with a slow push. Keep it 0.8 s, then cut to the card. |
| R19 | Low | 31.08-32.03 | S19 | The doctor enters with his back and side to camera, so his face is never seen. | Acceptable as an entrance insert. Better: let him turn toward the bed so his face shows by the last 0.3 s. |
| R20 | Med | 69.25-70.28 | S43, S44 | The cliffhanger is rushed. The turn takes 0.45 s, with the head rotation done in about 0.2 s (inferred), and the shocked close-up lasts 0.58 s. The reaction barely registers before the cut to black. | Extend S43 to about 0.8 s with an eased 0.4 s head turn. Extend S44 to about 1.0-1.2 s with a slow push and a mouth drop on the final frames, then hard cut to black. Keep the 1.5 s card as is. |
| R21 | Low | 69.70-70.28 | S44 | The close-up crowds frame-left: the left lens touches the edge while the dark hair block fills the right third. | Re-centre the face, with eyes on the upper third. |
| R22 | Low | 5.62-6.72 | S03 | "ONE YEAR EARLIER" is logically wrong. The coma lasted a year and the dealership comes after he wakes, so the flashback is more than a year earlier. | Change to "BEFORE THE COMA" or "TWO YEARS EARLIER". |
| R23 | Low | 40.79-43.67 | S25 | The reset ratios on the price cards disagree. Car: ÷82,667. Salary $58,000 → $0.60: ÷96,667. Gas $3.89 → $0.00004: ÷97,250. | Use one factor, for example ÷100,000: car $2.48 (or keep $3.00 and set the original to $300,000), salary $0.58, gas $0.00004. |
| R24 | Low | 52.17-55.80 | S30, S31 | Continuity: Max's gown and hair look lighter (near-white, light brown) than in S21-S27 (light blue, dark brown). | Match the grade or exposure to S23. |
| R25 | Low | 34.40-36.51; 53.4-55.8 | S21, S31 | Stray dark geometry: a black box with a green LED behind Max's neck in S21, and a black wedge poking into the bottom-right of S31. | Hide or move the offending props for these cameras. |
| R26 | Low | 9.69-14.46 | S06, S07 | S07 is a 3.65 s static two-shot under narration, and Max's arms are splayed in an A-pose. | Relax the arms to his lap. Add a slow push or a mid-shot cut on "twenty-five thousand dollars". |
| R27 | Low | 64.30-66.00 | S39 | The post caption line is clipped at the bottom edge of the phone mock-up. | Raise the caption by about 20 px or shrink the photo. |
| R28 | Low (inferred) | 59.33, 60.49 | S35, S36 heads | The previous line's caption carries about 0.15 s across the cut. | Snap caption out-points to the cut. |

The brief asked for checks of the following, which passed:
- The price card (S01) is legible, with the strikethrough readable.
- The bill gets 1.9 s full-screen plus the "Five cents?" reaction (S23) with the photo in shot, which is enough.
- The comparison card (S29, 2.7 s) is clear, and "#1 RICHEST" lands.
- The bank graphics are preserved.
- The news (S42) is clear, with "BREAKING NEWS · MYSTERY MAN BECOMES WORLD'S RICHEST PERSON".
- S44 is isolated with no caption.
- The end card is 1.5 s, which is not over-extended.
- Captions sit below faces on every spoken line.

## Recurring patterns to add to the defect registry
1. **Shot-head pose carry-over:** the first 1-3 frames of a shot hold the previous shot's gesture, then snap (S02, S05, S36). Add a regression check comparing frame 0 with frame 6 on featured characters.
2. **Expression preset drift:** the angry or scowl brow preset appears on lines meant to be happy, cocky or celebratory (S17 rich man, S31, S34, S36, S38, S40). Add a script-to-expression check on the key lines.
3. **Overlays over faces:** date cards placed over the head (S09-S11). Add a check that no overlay intersects a face bounding box.
4. **Props with no hand contact** (phone in S24, phone in front of the mouth in S40).
5. **Seated legs intersecting or floating** (S12, S41).

## The three changes that would most raise the score
1. **Rebuild Jess's arc (R01, R02, R03, R04, R17).** This means:
   - Frontal, lit medium close-ups for worried, bored-on-phone and detached, with the date card moved off her head.
   - A photo landing on the bed next to Max.
   - A clean exit.
   - A genuinely happy Jess beside a smiling rich man and his visible car, with S39 re-rendered from it.

   This fixes the biggest performance and cinematography losses. Expected effect: Performance 5 → 7, Cinematography +1.
2. **Fix Max's act-3 expressions and the realization (R15, R16, R05).** That means a push-in with eyes-wide-then-grin on "richest man on Earth", smirks rather than scowls on the purchase lines, a real grin on the celebration, and either removing S40 or re-blocking it with his face clear.
3. **Clean up the motion and the payoff shots (R07, R08, R09, R10, R13, R20).** Remove the shot-head pops and parent the phone to his hand. Re-shoot the ten-car lot as a high angle where the cars can be counted. Give the cliffhanger turn and the shocked close-up about 2 s in total before the black. Expected effect: Movement 6 → 7 and Story 7 → 8.

If all three land, with no new defects found at 30 fps and audio confirmed clean, this cut should score in the high 7s to about 8.
