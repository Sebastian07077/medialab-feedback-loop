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
### What If: owner direction after Episode 002 (2026-12-19)
These are permanent rules. Build them up gradually in each new episode; there will be no engine overhaul.
1. **Living environments.** Every set needs purposeful background motion: pedestrians and vehicles (instanced and cheap), atmosphere (clouds, dust, steam, birds), and at least one background character reacting on their own each scene. No static sets.
2. **Cinematic scale.** Show anything enormous with a continuous or matched pullback past recognisable reference points (door, desk, bus, City Hall, skyline, clouds, Earth). Let the viewer feel the scale grow, not just see the end result. Reuse the world-shrink trick: keep Max at a fixed visual scale and shrink the world group.
3. **Physical comedy.** Each scene needs one visual joke that works on mute, with setup, anticipation and payoff. Reactions are exaggerated and include environmental interaction (props, furniture, architecture).
4. **Max's performance.** Add to the REACT library with each episode: hesitation, frustration, deadpan, a look to camera, and the exhausted sigh. Max should be recognisable from his body language alone.
5. **Lighting and depth.** Keep a clear foreground, midground and background in every shot. Use atmospheric haze on distance, readable contact shadows, and contrast between each subject and its background.
6. **Retention.** Get the premise across in the first 3 s: the rule plus the consequence, shown and said. After that, every scene must add a new consequence, a joke, a twist or a step up in scale. Use a cut or a new development every 2–4 s.
7. **Efficiency.** Keep and reuse sets, characters, camera helpers (F/camFM), HUD and overlay systems, the timeline-driven mix and captions, and segment re-renders (re-render only the changed seconds and splice by frame).
