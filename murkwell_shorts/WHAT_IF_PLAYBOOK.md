# Murkwell Shorts: "What If" playbook

The production standard for standalone hypothetical comedies starring Max. The approved creative direction comes from Sebastian's review of Sneeze Money v1 (2026-12-18). Code lives in `sneeze_money/engine/` (same parts as the repo branch `claude/project-thread-w9e1z2`, folder `murkwell_shorts/sneeze_money/`).

## The goal
The animation itself is the joke. Someone watching on mute should laugh and send it to a friend. If a beat only works because the narrator explains it, it isn't finished.

## Max (character bible)
- Ordinary young adult. Messy dark hair with a two-spike cowlick, a heavy brow line, a block nose (it twitches before sneezes and comedy beats), red hoodie by default.
- Outfits escalate with the story: `makeMax('hoodie' | 'suit' | 'robe')`, plus `u.shades`.
- Personality: he takes absurd situations completely seriously, gets smug fast, and is terrified at the end. His reactions are big and his poses read in silhouette.
- Keep him out of any series canon. Every What If episode starts from scratch: same Max, new premise.

## Episode structure (60 s target, 58-65 s hard limits)
| Beat | Time | Rule |
|---|---|---|
| Cold open | 0-3.3 s | The climax frozen on the brink. Counter or other stakes on screen. Open-loop line by 2 s. |
| Rewind | 0.5 s | Scrub the timeline backwards with an "EARLIER THAT DAY" overlay. The counter unwinds. |
| Premise demo | 3-8 s | Show the rule happening once, before explaining it. |
| Escalation stages | 8-50 s | 5-7 stages. Each is a new, bigger location with one visual gag and a wide shot that's bigger than the last stage's. |
| Intervention | 50-56 s | The world tries to stop him. Silence builds. |
| Payoff | last 6 s | The inevitable thing happens. Punchline text over the final frame, then end. No black outro. |

## Shot rules
- Use wide shots for scale and CUs for comedy. Every reaction gets a CU (face width at least 60% of frame).
- Check stills for occlusion before rendering. No head, desk, lamp or particle may cover the subject's face, and pollen and other particles are culled within 1.4 m of the lens.
- Use one purposeful camera move per shot: push for tension, crane-out for reveals, track to follow. Don't move the camera for its own sake.
- Change the picture every 2-4 s (new angle, reaction, number, location or gag).
- Captions sit at y ≈ 1360-1500 and must not touch any overlay (news bars sit at 980-1160).

## Comedy toolkit: the `REACT` library (`sn_core.part`)
| Call | What it does | Use for |
|---|---|---|
| `REACT.doubleTake(ch, t, t0)` | glance away, snap back, eyes pop | discovering the premise |
| `REACT.jawDrop(ch, t, t0)` | mouth falls open, brows fly up | bystanders seeing the result |
| `REACT.duck(ch, t, t0, t1)` | seated character dives under the table, peeks up | a crowd fearing Max |
| `REACT.faint(ch, t, t0)` | stiff fall backwards | officials, advisors |
| `REACT.fumble(prop, t, t0, base)` | prop leaps out of the hand and is caught | the phone on the first sneeze |
| `REACT.celebrate(ch, t, t0)` | jump loop with arms up | milestones |
| `REACT.airbag(bag, t, t0)` | inflates a bag in someone's face | pressing the wrong button |
| `REACT.flinch(ch, t, t0)` | startle recoil | loud events |
| `sneeze(ch, t, t0, {short, long, k})` | 7-phase sneeze: twitch, head back, chest fills, eyes shut, burst, recover | any sneeze |
| `lookAtCam(ch, cam, w)` | fourth-wall look | the "are you seeing this?" beat |
| `expr(ch, t, em)` | wide, greedy, grin, smug, terror, tired, furious + M2 emotions | every shot |

Add a new reaction to the library when you invent it. Don't hand-pose it inside one shot.

## Gag checklist (write one per stage before rendering)
Sneeze Money v2 examples:
- **Apartment:** the first sneeze makes him fumble the phone.
- **Street:** flowers fall out of the cart behind him.
- **Shop:** the florist sneezes too and nothing happens.
- **Office:** his sneeze blows the paperwork tower onto the manager.
- **Cockpit:** he pokes one button and an airbag hits him.
- **Boardroom:** he reaches for a tissue and the whole board dives under the table.
- **Summit:** a delegate faints.
- **Agents:** they confiscate the original flower.
- **Payoff:** the agents are frozen mid-dive.

## Numbers and continuity
- Every on-screen value must equal what the narrator says, on that word. Do off-screen jumps while the card is hidden.
- The counter never skips a number. Fast ticks are fine.
- Keep a table of narrated numbers, word times and card values in DELIVERY.md, and check it on the final file.

## Sound
- Narration sits 5-7 dB RMS above the bed during speech. Effects stay under the voice except the sneezes and the final hit.
- The recurring notification rises in pitch and gains layers as stakes grow.
- Go silent before the payoff, then hit hard on the burst.

## QA before delivery
Pull frames every 2 s from the final MP4 and check:
- muted readability
- occlusion
- captions against overlays
- counter against narration
- ending length

Then measure loudness (-14 LUFS, true peak ≤ -1.5).
