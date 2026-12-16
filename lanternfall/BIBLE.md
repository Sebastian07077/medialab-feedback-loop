# Lanternfall: series bible v1 (Dec 15, 2026)

**Logline.** Every day, the dark comes one minute earlier, and anything left unwatched in it is gone by morning. Four survivors hold the last working lighthouse for forty miles. Its lamp burns brighter the more people are watching it. The viewer is one of those people.

**Why someone follows.** In this world, following is not a call to action. It is how the world works: Keepers (followers) are what keep the lamp burning. The beam's reach is computed from the real follower count. A longer beam means more survivors find the island, and it also means more of what lives in the dark notices it. Following the account makes you part of the survival system, and every daily episode shows what the Keepers' light did overnight.

**Relationship to Murkwell.** Independent brand with its own world, cast, sound and look. It shares only the code-drawn production engine. It needs its own Instagram and TikTok accounts; creating them needs your approval.

---

## 1. Five premises, scored

Scored on the project weights (viral 25, automation 20, cost 20, retention 15, monetization 10, sustainability 5, saturation 5). The scores are my judgment, not measured, and will be replaced by results.

| Premise | Core idea | Strengths | Risks | Score |
|---|---|---|---|---|
| **A. The Shortening** (recommended) | Each day the dark comes 1 minute earlier; whatever is unwatched in the dark is gone by morning; the last lighthouse burns brighter the more people watch it | A built-in countdown every day; a series-long clock (about 600 days to "the last sunrise"); the follower mechanic is part of the world's rules; light-vs-dark reads instantly in block style; cheap, because it is mostly one recurring island set | Light-vs-dark is a known theme (Alan Wake, Don't Starve); the originality has to come from the "watched" rule and the shrinking day | **82** |
| B. Static | A 3:33 a.m. broadcast made 9 in 10 people walk toward an unknown point, and they are still walking; survivors are those who were asleep or deaf | Strong single image (silent crowds walking); radio mysteries | Crowd animation is costly; close to Bird Box / A Quiet Place; the follower link is weak | 66 |
| C. Patch Notes | Reality gets nightly "patch notes" (Night 14: doors open to random places) | Endless daily hooks | Too close to our own Unauthorized Player (Murkwell); arbitrary rules weaken survival stakes | 64 |
| D. The Drift | The ground rearranges every night; the settlement is the only fixed point | Exploration-rich; a new map every day | Hard to read in 3 seconds; expensive environments; confusing for first-time viewers | 55 |
| E. Overgrowth | Plants grow a metre an hour and they are hungry | Strong visuals; environmental angle | Heavy environment rendering; close to The Happening and The Last of Us | 58 |

**Why A wins:** it is the only premise where (1) the daily countdown is a real narrative clock, (2) following the account has a reason inside the fiction, and (3) the cost per episode stays near $0 because the main set is one persistent island that changes visibly.

## 2. Brand

- **Name: LANTERNFALL** (working). A web search on Dec 15 found no game, show or book by that exact name (nearest: the novel "Lumenfall" and "Lantern" fantasy series). I have not yet run a USPTO/EUIPO search or checked handle availability on Instagram, TikTok or YouTube; those come before we commit. Backups: *Keepers of Gull Point*, *Shortday*, *The Watched Light*.
- **Wordmark:** wide-tracked LANTERNFALL in amber (#FFC861) on black. The icon is the red-and-white lighthouse silhouette with one beam.
- **Palette:** dusk violet sky, amber lamp, frost cyan (#BFF0FF) for the dark's edge; decision blue #2F6FE0 and red #D8343A (the Forgotten by Midnight system).
- **Recurring phrases:** "Keep the light on." · "Whatever it touches is gone by morning." · "So, Keeper…" (the narrator's turn to the viewer before every decision).
- **Sound:** Lantern horn (two-tone foghorn) on frame 1 and on the decision; ticking countdown; accelerating heartbeat.

## 3. Founding survivors

All five use the existing Cubeling block rig plus one or two simple props each, so they stay cheap and consistent. The reference sheet is `refs/cast_sheet.jpg`. The visual prompt is the code: `survivor('<id>')` in `render/lantern.part`. AI image prompts are given for thumbnails and posters only.

| | Wren Halloway, 48, Commander | Osei Brandt, 34, Engineer | Juno Park, 29, Medic | Kip Moreno, 19, Scout | Ansel (no surname), age unknown, the Unknown |
|---|---|---|---|---|---|
| Look | Navy peacoat with brass buttons, grey beanie | Hi-vis yellow vest, orange hard hat, tool belt | Teal scrubs, glasses, black bun, red-cross armband | Red hoodie, black cap with headlamp | Long grey coat, pale hair, a lantern that burns **blue** |
| Personality | Former ferry captain. Dry, counts minutes under her breath, decides fast and second-guesses at night | Power-company lineman. Practical, territorial about the generator, distrusts newcomers | Veterinary resident, not a doctor, which she hates being reminded of. Curious, keeps the Dark Notebook | Bike courier. Funny, brave, reckless; the island's eyes | Calm, polite, always knows the exact minute of dusk |
| Skills | Boats, navigation, command | Power, repairs, construction | Medicine, investigation | Scouting, climbing, speed | Unknown. The dark doesn't touch him |
| Weakness | Freezes on decisions involving her crew | Lies to prevent panic | Challenges every order | Leaves the island at night | Answers questions with questions |
| Secret | She left her ferry crew behind on Day Zero | He under-reports the fuel (revealed Day 3) | She has frost-black water samples under her bunk (Day 5) | Something across the causeway calls him at night | He has a sunset table for the next 600 days |
| Voice (Kokoro now; ElevenLabs to choose) | bf_isabella: low, clipped, British-leaning | am_eric: warm, measured | af_nova: quick, bright | am_puck: young, fast | bm_fable: soft, unhurried |
| Starting trust | Trusts Osei | Trusts Wren, not Kip | Close to Kip | Admires Juno, clashes with Osei | — |

Narrator: bm_george in the prototype, in second person to "you, Keeper". ElevenLabs voice IDs are **not selected yet**. I don't have the ElevenLabs key in this workspace. Pick voices on your machine and record the IDs in `ep*.json → voice.cast`. They must be different from Murkwell's voices.

Thumbnail/poster prompt template (fal, only if we ever pay for stills): *"low-poly blocky voxel character, {look}, standing on a tiny rocky island lighthouse at dusk, wall of grainy darkness on the horizon, amber lamp light, cinematic, 9:16"*.

## 4. Gull Point: the settlement map, fixed forever

The island is 22 m across. The lighthouse (P0) is at the north tip, the causeway runs east to the mainland town of Harlow, and the dock is at the south. Ten fixed build plots (P0–P9) plus mainland plots (M1–M3) mean every upgrade appears in the same place every day, so returning viewers can see what changed. Progression stills are in `refs/stage_*.jpg`.

| Stage | Keepers | What viewers see |
|---|---|---|
| Shelter | 0–9 | Lighthouse, cottage, crate barricade, rowboat; the lamp flickers at 0 |
| Outpost | 10–249 | Repaired boat, rain catchers, stone causeway gate, bunkhouse, fishing dock |
| Fortress | 250–2,499 | Greenhouse, wind turbine, radio mast, seawall, clinic |
| Village | 2,500–24,999 | Shore Camp on the mainland, fields, the Harlow dam lights up |
| Town → civilization | 25k → 1M | A second lighthouse lit, Harlow reclaimed, lantern convoys, the Second Dawn council |

## 5. Followers → the world (`world/canon.json`)

- **Keepers = Instagram followers + TikTok followers** of the Lanternfall accounts, from **verified snapshots only**: the platform API, or a count typed in by you with its source logged. One person following on both platforms counts twice; the screen says KEEPERS, never "people". If no fresh snapshot exists, the last verified number is used and marked stale. Growth is never estimated.
- **Beam reach** = 0.5 + 0.75·log₂(1 + Keepers) miles. 0 → 0.5 mi, 100 → 5.5 mi, 10k → 10.5 mi, 1M → 15.5 mi. Every single follower moves the beam, and a viral night doesn't break the scale.
- **Arrivals** = ⌊√(new Keepers)⌋ survivors reach the causeway. 5 new → 2 people; 50,000 new → 223 people, of whom at most 60 cross per day while the rest queue as INBOUND. People beyond the available beds camp outside the gate, where they eat but are not protected.
- **Milestones unlock blueprints, not buildings**: 1 lamp steady · 10 boat · 25 rain catchers · 50 gate · 100 bunkhouse · 250 greenhouse · 500 wind power · 1k radio + seawall · 2.5k clinic · 5k mainland foothold · 10k dam power · 25k second lighthouse · 100k Harlow · 250k convoys · 1M Second Dawn. Building still costs materials and days, and usually a vote.
- **Growth draws danger.** Threat = 10 + 0.6·day + 6·log₁₀(1 + Keepers). The light brings people and it brings the dark's attention.
- **If followers drop**, the beam shrinks that day; unlocks already earned stay.

Balance test (`tests/balance.py`, 30 simulated days, identical votes):
- 0 followers: stable but static. The story has to carry it; the lamp flickers on screen.
- +5 a day: arrivals overflow the beds by day 3, with food and fuel shortages and morale dips. Votes and builds decide whether it recovers.
- A 50,000 spike: 400+ arrivals; the outside camp hits 200 and the settlement starves until the mainland blueprints get built. Morale stays at 0 in that run. **This is a tuning flag.** Before a real spike we should add a "refugee council" event path so it is a dramatic arc and not a permanent dead state.

## 6. Survival rules (`lanternfall/world.py → tick`)

A deterministic daily tick, seeded per day, so every outcome is reproducible and auditable:
1. Arrivals from new Keepers; campers move inside when beds free up.
2. Construction progresses; finished buildings add beds, defense and production.
3. Production: lake water (3 + 0.9 per person inside), fishing and foraging (0.85 per person inside), salvage (materials), plus buildings. Consumption: 1 food and 1 water per person; perimeter-light fuel rises with night length and camp size. Storage cap is about a week per person.
4. Shortages cut morale in proportion to the shortfall; fuel shortages raise threat.
5. The night: incident chance = (threat − defense)/100, capped at 85%. Incidents cost materials and morale and can take people from the outside camp.
6. Morale drifts toward 55. Below 25, people leave. Founders leave only through story, never by dice.
7. Dusk comes one minute earlier; dawn comes one minute later every 2 days.

## 7. Audience voting (honest version)

- **Format:** the red/blue card, with an open question ("Send the boat, or shut the gate? Tell us why."). No "comment A or B" code words, per our Instagram engagement-bait rule of Dec 14.
- **Valid vote:** one per account per platform. On Instagram, Story-poll taps *or* comments, never both for the same episode. On TikTok, comments. A comment counts if its meaning clearly picks one option. Our own accounts don't count.
- **Deadline:** 2 PM ET the day after posting. It appears in the caption, never in the countdown.
- **Aggregation:** raw valid votes summed across platforms, equal weight. The next episode shows the real percentages.
- **Tie or zero votes:** Wren decides, using the option pre-marked as tiebreak (always the one that protects the people inside). The episode says so honestly ("Nobody answered. Wren made the call.").
- **Immutability:** `python -m lanternfall tally` writes the decision to the append-only, hash-chained log. A second decision for the same episode is refused unless it is a logged correction of a counting error.
- **What we can't promise yet:** we have no API access to Instagram Story-poll results, and TikTok comment access needs a TikTok developer app. Until those exist, you read the counts in the apps and I log them. The promise "the majority decides" is true as long as that manual count happens every day.

## 8. Daily episode template (30–35 s)

0–3 s hook (yesterday's consequence or a new threat) → 3–8 s "YOU CHOSE" result card with real percentages → 8–15 s Keepers overnight, arrivals and milestone stamp → 15–24 s new event and escalation, countdown active → about 24–32 s red/blue decision, Lantern horn. Every episode works on its own: the narrator restates the rule in the first 5 seconds.

## 9. Production economics

- **Per episode: $0 cash.** Code-drawn three.js render plus Kokoro local voices, or ElevenLabs inside the existing plan at about 700–900 characters. About 9–11 min CPU on 4 cores. No fal spend needed.
- **One-time:** this build. Optional fal stills for posters or thumbnails at about $0.05–0.15 each; none requested.
- **Human time per day, target about 8 min:** paste follower counts (2), tally votes (3), approve the render (2), post (1). With the Meta Graph API connected, followers and comments can be automatic, leaving only approval and posting.
- **Ledger:** a separate `brand=lanternfall` cost ledger in the analytics loop; currently $0.

## 10. 30-day launch plan

- **Before Day 1 (needs your approval):** run the trademark and handle checks; create @lanternfall (or the chosen name) on Instagram and TikTok; choose ElevenLabs voices; decide the post time (suggested 3 PM ET, matching the current slot).
- **Days 1–7:** daily episodes (scripts ready). Each day: snapshot followers, tally, `close-day`, render, post on both platforms at the same time. Post an Instagram Story poll with each episode.
- **Day 8 review**, against the Forgotten and Unauthorized baselines: follows per 1K reach (the core bet), average watch % of length, skip rate, comments per 1K, votes per 1K views. Day 1 must clearly beat Forgotten P1's follows per 1K (0 at about 3 h), or we change the Keepers framing.
- **Days 8–21:** week 2 arc (Meridian / siege, depending on votes) and week 3 (first arrivals, politics). Test one variable a week: decision at 20 s vs 28 s; result card on vs off; 30 s vs 45 s.
- **Days 22–30:** if follows per 1K is 2× the account baseline, automate the follower and comment collectors (Graph API), and start a weekly 2–3 min YouTube recap. If not, keep the world and test a different follow mechanic (for example, named Keepers in the credits, which needs a privacy review).
- **Kill or continue** follows the existing kill rules: 5 posts minimum, format median versus account median.

## 11. Monetization (later, not before the audience exists)

Sponsored "supply drops" (a real product appears as a crate the survivors open, clearly disclosed, and never tied to a vote outcome). Survival-gear and flashlight brands are the natural fit. Then a fictional settlement merch line (Gull Point Light patch, "Keep the light on" mug), longer YouTube recaps, and eventually an interactive web map of the world state. Sponsors never get to influence decisions, and every paid placement is disclosed.
