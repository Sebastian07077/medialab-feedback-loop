# What If #5 (Part 1): defect report for the final refinement pass (v4 → v6)

Inspection method: extracted stills only (3 frames per shot plus 5 fps motion strips), the 30 fps motion validator and the 10 fps camera validator. Nobody watched the cut in real time or listened to it end to end. Each independent review was done by a fresh reviewer who had not seen the code or earlier versions.

| Version | Independent score | Critical | High |
|---|---|---|---|
| v4 | 5.8 | 1 | 6 |
| v5 | 6.5 | 1 (new: photo drop not shown) | 4 |
| v6 | 6.3 | 0 | 9 (a different reviewer, stricter on expressions) |

The bar is 8.0, so v6 has **not** reached it.

## Fixed (v6 timestamps)
| Time | Defect | Correction |
|---|---|---|
| 0.0–1.9 | Hook: car hidden, no price visible (premise only in the caption) | Car close-up, then a $3.00 price card with $248,000 struck through, then Max's close-up. Reads in about 2 s without sound |
| 17.2–19.6 | Time-lapse shot from behind Jess's chair | Camera from Max's bedside: worried, then on her phone, then holding their photo |
| 19.6 | Photo pick-up popped into her hand | Photo already in her hand |
| 21.3–24.2 | Cold line said with a friendly smile | New `cold` face, eye-level front three-quarter, head shake and shrug |
| 24.3–25.0 | Photo drop never shown | 0.7 s insert of the photo falling onto his bed |
| 25.0–26.0 | Body snapped and walked into the lens | Turn happens during the insert; Max is in the bed behind her as she leaves |
| 26.0–29.7 | Couple sank behind the car, overlapped and teleported (102 sink, 14 teleport flags) | Static two-shot, car behind them, no getting into the car. 0 sink or teleport flags |
| 31.0 | Nurse vanished mid-shot and spun 150° | Leaves at the cut; no spin |
| 36.5–38.4 | Bill on screen 1.15 s | 1.9 s |
| 49.5–52.2 | $15,000 vs $24,999.95 shown in alternating 0.5 s cuts | One comparison card with bars to scale, held 2.7 s |
| 52.2–55.8 | Realization was a static medium-wide shot | Close-up squint, then a push-in to awe and a grin |
| 61.7–64.3 | Payoff too wide; fists at his face | A shot down the row of cars, then Max with V-arms and a wind-up |
| 64.3–67.0 | Phone sank into his torso | Phone held the whole shot |
| 68.0–70.3 | Cliffhanger: TV behind her, head tipped back, face under the caption (**critical**) | TV moved to the side wall. Medium shot, then the full TV held 1.2 s, then her head turn, then a shock close-up with no caption |
| 70.3–71.8 | End card over a dimmed frame | 0.2 s of black, then the PART 2 card on clean black (1.5 s total) |

## Still open after v6 (the third attempt on most of these shots)
| Time | Defect | Sev | Note |
|---|---|---|---|
| 26.0–29.7, 64.3–66.0 | Jess reads smug and the boyfriend reads stern, not happy; the car is mostly hidden | High | **Root cause is the face rig.** The neutral and "happy" brows on Max and the boyfriend read as a scowl at this scale |
| 52–67 | Max reads angry on "How much for all of them", "I'll take them" and the celebration | High | Same face-rig root cause |
| 17.2–19.6 | Date card overlaps Jess's head; her face is muddy in the time-lapse | High | Move the card higher and add a key light |
| 59.3–60.7, 1.9, 7.8 | Shot-start pose carry-over (salesman's arm across Max, Jess's lean) | High/Med | Needs a frame-0 vs frame-6 check |
| 39.8–40.8, 66.0 | Phone floats / covers Max's mouth | High | Re-block the phone |
| 61.7–62.5 | Ten cars can't be counted from roof height | High | Use a high three-quarter angle |
| 69.2–70.3 | Cliffhanger turn (0.45 s) and close-up (0.58 s) feel rushed | Med | Add about 0.8 s |
| various | Seated legs through chairs, "ONE YEAR EARLIER" wording, price ratios, small grade mismatches | Low/Med | |

The full rows are in the registry, `studio/DEFECTS.md`, under E5-01 to E5-22. The reviews are in `review_v6/`.
