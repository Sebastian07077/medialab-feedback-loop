# Gull Point — Episode 1 production pack ("Kip Moreno has four minutes.")

Source of truth for the cut: `episodes/ep01.json` (script, voices, decision, caption). Render code: `render/gull.part`.

## 1. Five hooks (first 2 s)
| # | Hook (VO + picture) | Mechanism | Verdict |
|---|---|---|---|
| 1 | "Kip Moreno has four minutes to reach the only boat in Harlow that can't sink." Kip sprinting at camera, three Fresh behind, tide clock 04:00 | Named stakes + visible countdown + paradox ("boat that can't sink") | **Selected** |
| 2 | "The tap water in Harlow glows now. Don't drink it." Close-up of an amber faucet | Curiosity, origin-first | Slow start; better as a Day 3 cold open |
| 3 | Ferry horn over black, then "The only safe place in Harlow is a ship that ran aground." | Sound-first pattern interrupt | Good for re-hooks; no character in frame |
| 4 | "Every infected in Harlow is walking toward the same sound." Crowd turning to the horn | Swarm image | Strong, but promises a horde we don't pay off on Day 1 |
| 5 | "They're slow today. By Day 5, they won't be." Drifter close-up | Mutation threat | Save for the first Mutation Report |

Why #1: a person, a number and a paradox inside 2 s, and the countdown carries straight into the tide mechanic, so the hook is also the rules.

## 2. Storyboard (as rendered, Kokoro timing, 60.2 s)
| Time | Shot | Picture | Audio / VO | Overlay |
|---|---|---|---|---|
| 0.0–6.2 | chase | Kip sprints down Harlow's main street toward camera; 3 Fresh behind; Gull Point Bait & Tackle storefront; amber Harlow Water tower behind | N: "Kip Moreno has four minutes…" Kip: "Nope. Nope. Nope!" | GULL POINT wordmark (0–2.4 s), tide clock 04:00, Kip intro card at 2.3 s |
| 6.2–12.0 | osei_save | Osei steps out of the alley, wrench swing at 1.15 s, lead Fresh bursts into grey-amber ash (no gore) | Osei: "Down!" Kip: "Who are you?" Osei: "I ran the town's water pumps. So this is partly my fault." Kip: "Partly?!" | Osei card |
| 12.0–24.7 | clinic | Juno in the Harlow Veterinary doorway; Drifters shamble up the street | N: "Three days ago, the tap water… the Burn." Kip/Juno exchange | Juno card |
| 24.7–34.5 | ferry_reveal | Wide: the Harlow Belle aground, bow ramp down on the sand; cut to Wren on the bridge wing with a megaphone | Horn. N: "…At high tide, she's an island." Wren: "Ramp's down for two more minutes! Run!" | Wren card |
| 34.5–42.2 | beach_run | Three run across the sand; Drifters spill from the dunes; the waterline creeping up | Kip, Osei, N: "The slow ones are called Drifters. Everything in Harlow is getting faster." | Clock turns red under 0:30 |
| 42.2–49.5 | ramp_look | From the ramp, looking back: a grey-coated man with a blue lantern walks calmly through the Drifters; they circle him and don't touch him | Kip, Juno, Wren: "Tide's turning. Twenty seconds…" | Clock 0:24 → 0:17 |
| 49.5–60.2 | vote | Slow aerial orbit; Ansel still walking toward the ramp | N: "Hold the ramp… or raise it now? Whatever you decide stays decided." Horn. | Decision card: HOLD THE RAMP / RAISE IT NOW, "What should Wren do?" |

Decision outcomes (both preserve Ansel boarding on Day 1; no founder death before Day 11):
- HOLD: Osei's ankle (build speed −30% for 6 days), Ember revealed 2 days earlier.
- RAISE: Ansel climbs the anchor chain (visible on the starboard bow in every ferry shot), trust −30, Ember revealed 3 days later.
- Tie → RAISE (protective), per rules.json.

## 3. Viewer-facing mechanics and platform policy (checked 2026-12-15)
- Meta's distribution guidelines treat posts that "explicitly request engagement (such as votes, shares, comments, tags, likes, or other reactions)" as engagement bait. Source: transparency.meta.com engagement-bait page (fetched copy, no date on the page).
- TikTok makes content ineligible for the For You feed when it uses "false incentives for engaging with content" or tricks people into likes and follows (Integrity & Authenticity guidelines).
- Rules we follow, in video and caption:
  - The video never says "like", "follow" or "comment to vote". It ends on an open question ("What should Wren do?").
  - The three mechanics (Listeners grow the settlement, Supply Caches come from likes, the Council decides) are explained once, in the bio link and a pinned post. Episodes only report results in the Morning Log.
  - Every outcome is real and auditable in the ledger, so nothing is a "false incentive". This is our reading of the policy, not a platform ruling. Re-check before launch, and stop the likes→caches mechanic if either platform flags it.
- AI disclosure: on-screen "AI-assisted animation · AI voices" plus the platform AI label at upload.

## 4. Morning Log test (Day 2 onward)
- A: a 4 s strip (Listeners, Supply Caches, Council).
- B: a 9 s logbook page with seven lines.
- Same episode otherwise. Compare 3 s hold, average watch and completion on comparable posts (≥3 pairs) before choosing. Sample renders use hypothetical numbers and are stamped SAMPLE.

## 5. Cost estimate (Episode 1)
| Item | Cash | Note |
|---|---|---|
| Voices | $0 | Kokoro, local open weights. ElevenLabs only if a key with existing plan credit is supplied (≈1,000 characters/episode) |
| 3D render | $0 | three.js in headless Chromium, ~0.4 s/frame on 4 CPU cores (~12–13 min for 60 s) |
| Music/SFX | $0 | All synthesized in mix.py; no third-party audio |
| Generative video/image APIs | $0 | Not used |
| **Total cash** | **$0.00** | Within the $150/month budget; no new spending committed |
| Human time | ~5 min | Watch the cut, approve, post |
