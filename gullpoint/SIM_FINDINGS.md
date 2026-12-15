# Gull Point — 30-day economy stress test (HYPOTHETICAL DATA)
All follower/like inputs are synthetic S-curves, not real analytics. Median of 5 seeds. Engine: gullpoint/engine.py, rules: world/rules.json v2.1.
Likes model (assumption): 30 + 6×new followers + 0.15×total followers per day.

| Scenario (Day 30 listeners) | Pop/beds | Builds | Waiting list | Deaths/seed | Shortage days | Morale |
|---|---|---|---|---|---|---|
| 100 | 8/8 | 4 | 33 | 0–1 | 1 | 57 |
| 1K | 20/20 | 10 | 97 | 1–3 | 0 | 53 |
| 10K | 110/110 | 21 | 249 | 0–1 | 0 | 83 |
| 100K | 134/150 | 22 (all) | 539, absorbed gradually | 0 | 0 | 88 |

## Findings
- Slow (100): survivable, visible progress every ~5 days, meds and materials run dry by Day 30. Tuned so a small audience still sees the ferry improve.
- Moderate (1K) is the hardest tier: housing caps at 20 while the Waiting List grows, morale sags, most deaths. Intended pressure point; watch it.
- Viral (100K) is not punished: the backlog is an opportunity (more lifeboats, mainland outpost). It may be too easy; 2,500 caches go unhauled. Lever: haul capacity becomes a story beat (new boats, mainland depot) rather than a penalty.
- Founders cannot die Days 1–10 (death → critical injury), disclosed on-screen as "no deaths before Day 11".

## Contradiction fixes (encoded in rules.json)
1. Risk is multiplicative: injured ×1.6, exhausted ×1.3 (danger); armor, escorts, watchtower <1 (protection).
2. Fuel/ammo: car-deck clearing (4 bays), salvage, expeditions every 3rd day when low, cache conversions.
3. Blocked plots: fallback plot, else "Reopen the car deck" project unlocks it.
4. Ramp is low-tide only, forever; no upgrade changes it.
5. Council ties always go to the protective option. Wren's erratic phase affects dialogue, never rules.
6. Every conditional event lists `requires` and a `fallback` episode.
7. Founder grace Days 1–10 matches the disclosure exactly.
8. Rounding: floor for credits/signals, largest-remainder for splits, half-up for display.
9. Mutation emergence (calendar) is separate from discovery (25%/day, ×2 watchtower, ×1.5 floodlights).
