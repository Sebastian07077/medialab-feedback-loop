# Lanternfall: Days 1–7 scripts (week 1 arc: "The Blue Lantern")

Rules that apply to every episode
- Runtime target 30–35 s. The decision card is on screen by ~24 s (Unauthorized Player P1 held viewers for 12 of 31 s, so the ask comes earlier).
- Every number on screen (KEEPERS, POP, FOOD, WATER, FUEL, MEDS, beam miles) comes from `python -m lanternfall hud` at render time. Script lines that mention numbers are written as `{fuel}`, `{keepers_new}` and so on, and are filled in from the state. Nothing is typed by hand.
- The countdown is always the story clock (time until dusk, gates, or a convoy), labelled on screen. The real voting deadline appears only in the caption ("Votes close 2 PM ET tomorrow") and never in the countdown.
- Dusk comes one minute earlier each day: Day 1 17:00, Day 2 16:59, Day 3 16:58 … The day pill shows it.
- Only the opening (3–8 s) differs by branch. The rest of each episode is shared, so we never render an ending that nobody chose. Branch openings are produced after the vote closes.
- Cost per episode, every episode: $0 cash (code-drawn render + Kokoro voices, or ElevenLabs within the existing plan at about 700–900 characters). Machine time is about 9–11 min on 4 CPU cores. Human time is about 8 min: type the follower counts, tally the votes, approve, post.
- Second person: the narrator speaks to the viewer as the Keeper ("you"). The survivors never see the viewer and never break the fourth wall. Only the narrator does.

Sound identity (all synthesized, in `render/mix.py`)
- **Lantern horn**: a two-tone foghorn (G2 then D2). It plays on the first frame of every episode and again when the decision card lands.
- **Countdown tick**: a soft tick every second while the clock runs.
- **Heartbeat**: a low pulse that speeds up as the countdown nears zero.
- **SOS beeps**: synced to the torch on the far shore (Day 1 only).
- **Flicker buzz**: plays when the lamp struggles, which is whenever we have 0 Keepers.

---

## Day 1: "The Last Light" (rendered prototype: `lanternfall_d01.mp4`)
Five candidate hooks
1. "Every day, the dark comes one minute earlier. Whatever it touches is gone by morning." **(selected)**
2. "This is the last working light for forty miles. It only burns while you watch it."
3. "Fifty-eight seconds until dark. Someone is still out there."
4. "Four people made it to the lighthouse. The fifth is signaling from the dark."
5. "In this world, being forgotten in the dark is literal."

Why hook 1: in nine words it states the rule of the world, the threat, and a stake that rises every day, which gives the series hundreds of episodes of escalation. The countdown and the closing ring of dark on screen show the same idea that the line says.

| # | Time | Shot / camera | Audio | On screen |
|---|---|---|---|---|
| 1 | 0–5.6 s | `dusk_wave`: high aerial descending on Gull Point while a grainy wall of dark closes in around the lake | Lantern horn, heartbeat. N: hook 1 | DAY 1 · UNTIL DARK 00:00:58, LANTERNFALL wordmark (0–2.6 s) |
| 2 | 5.6–10.4 s | `island_reveal`: ¾ aerial; four survivors run up the causeway with game-style name tags | whoosh. N: "Four survivors made it to Gull Point. The last light for forty miles." | Resource row: POP 4, FOOD 14, WATER 10, FUEL 6, MEDS 3, then the KEEPERS chip |
| 3 | 10.4–17.5 s | `lamp_room`: Osei on the gallery in front of the flickering lamp; slow push in | flicker buzz. OSEI: "It's not fuel. The lamp only burns when someone's watching." N: "That's you. Every Keeper who follows makes the light reach farther." | The KEEPERS panel rises with the real count (0 at launch), the beam gauge, and "NEXT: THE LAMP HOLDS STEADY AT 1" |
| 4 | 17.5–22.1 s | `far_shore`: over Kip's shoulder on the north rocks; a torch blinks SOS on the far shore just as the frost line reaches it | SOS beeps. KIP: "Wren! Someone's signaling from the far shore!" N: "Three short. Three long. Three short." | Clock turns red under 22 s |
| 5 | 22.1–25.4 s | `wren_gate`: Wren at the barricade, the others behind her | creak. WREN: "The boat can reach them. It can't get back before dark." | |
| 6 | 25.4–31.7 s | `vote`: slow orbit above the island as the dark closes in | Lantern horn. N: "So, Keeper. Send the boat, or shut the gate?" | DAY 1 DECISION / SOMEONE IS SIGNALING FROM THE DARK / blue SEND THE BOAT / red SHUT THE GATE / "Day 2 follows what most of you choose" |

What each choice leads to (stored in `ep01.json`, applied by `lanternfall tally 1 …`)
- **A, send the boat:** Wren and Kip reach the stranger, Ansel, who carries a lantern that burns **blue**. The dark catches the boat 20 m from the dock. Kip's hand trails in the water and comes out frost-black. Ansel's lantern keeps the dark off the boat. Effects: fuel −2, Kip health −25 and "frostbitten hand", Ansel joins (POP 5), morale +6.
- **B, shut the gate:** the SOS stops at 17:00 exactly. At dawn a man is standing at the gate, unharmed, holding an unlit lantern. He spent the night in the dark, which should be impossible. Effects: morale −8, Kip's trust in Wren −15, threat +5. Ansel waits at the gate.
- **Tie or no votes:** B (protect the people already inside). The Day 2 opening says it was a tie, or that nobody answered.

Assets: all reusable (Gull Point world, the five survivors, HUD). New for this episode: the SOS torch. Runtime 31.7 s.

---

## Day 2: "The Man From the Dark"
Hooks
1. "He spent the whole night in the dark. And he's not even cold." (opening B) **(selected for B)**
2. "We saved him. It cost Kip his hand." (opening A) **(selected for A)**
3. "His lantern burns blue. Nothing else in this world does."
4. "Yesterday, 4 people. Today, a fifth. Nobody knows where he came from."
5. "Dusk tonight: 4:59. One minute earlier, like every day."

Why: the result of yesterday's vote is the hook, so voters get paid off in the first second and new viewers get an impossible image straight away.

Storyboard
- 0–3 s, branch opening. A: close on Kip's hand, black to the wrist and steaming with frost, while Juno wraps it. B: dawn, a fog-white causeway, and a tall man in grey standing perfectly still at the gate.
- 3–8 s, result card. "YOU CHOSE: SEND THE BOAT (A 61% · B 39%)" with the real tallies, or "IT WAS A TIE: WREN DECIDED" or "NOBODY ANSWERED: WREN DECIDED". Brief stamp animation.
- 8–15 s, progression. KEEPERS {total} (+{keepers_new} overnight). If arrivals > 0: figures appear at the far end of the causeway. If 0: the beam visibly reaches only to the frost line. Any milestone crossed: a stamp, for example "THE LAMP HOLDS STEADY", and the flicker stops for the rest of the episode.
- 15–24 s, new event: Juno holds a match next to Ansel's lantern. The blue flame leans **away** from the dark side of the island, like a compass. ANSEL: "It points to the people it's going to take next." JUNO: "Then why is it pointing at us?"
- 24–30 s, decision card, countdown UNTIL DARK 00:00:30.

Decision, the same on both branches: **WHERE DOES ANSEL SLEEP TONIGHT?** Blue: INSIDE WITH US. Red: LOCKED IN THE BOATHOUSE.
- A, inside: morale +4, trust +; that night the lamp dims every time Ansel passes it, which is clue M2 ("the watched light"). Juno starts the Dark Notebook.
- B, boathouse: Osei's trust in Wren rises, Ansel's trust in Wren falls; overnight the dark pools around the boathouse but does not touch it, and the blue glow is visible from the lamp room. Threat +3, because "something noticed the boathouse".
- Tie: B.

Assets: Kip's black-hand variant (a material swap), the dawn lighting preset, a gate close-up angle, Ansel's lantern compass motion, and the result card (`decisionResult()`, which does not exist yet).

---

## Day 3: "Four Hours of Fuel"
Hooks
1. "The lamp runs on you. Everything else runs on fuel. We have {fuel} left." **(selected)**
2. "Dusk at 4:58. The gas station is 50 minutes away."
3. "Osei has been lying about the fuel log."
4. "There's a gas station across the causeway. The dark got there first."
5. "If the perimeter lights go out, the dark walks in."

Why: it teaches the resource system through a real, visible number, and introduces Osei's secret (he has been under-reporting fuel to stop panic).

Storyboard: branch-specific 0–3 s open (A: Ansel sleeping by the lamp as it dims; B: blue glow leaking out of the boathouse cracks). Result card. Progression. Then Osei and Wren at the fuel drums: OSEI: "I told you we had eight. We had four." Map insert: Harlow gas station, 2.1 mi along the causeway. Countdown: UNTIL DARK 00:41:00 against "RUN TIME 00:50:00", both on screen. This countdown is in minutes because the trip is long.

Decision: **WE'RE OUT OF FUEL.** Blue: RAID THE GAS STATION. Red: BURN THE BOATHOUSE.
- A: fuel +8 and a roll on threat. Kip goes if his hand is fine; if it is frostbitten (Day 1 A), Wren goes and Kip resents it. They find a road map with one town circled in red marker: **MERIDIAN** (opens mystery M5).
- B: fuel +3, materials −4, the boat loses its shelter (rowboat repairs −1 day). If Ansel is locked in the boathouse (Day 2 B), he has to be moved, so the decision collides with the earlier one.
- Tie: B.

Assets: gas station set (a reusable mainland location), fuel drums, map insert (2D, drawn in code).

---

## Day 4: "Who Saw the Light" (follower milestone episode)
Hooks
1. "{keepers_new} people saw our light last night. {arrivals} of them made it across." (if arrivals > 0) **(selected)**
2. "Nobody came. The beam stopped at the frost." (if arrivals = 0) **(selected)**
3. "The radio has been silent for four days. Tonight it said our names."
4. "Someone is broadcasting the exact minute the sun will set."
5. "Every light in the dark gets noticed. Ours just did."

Why: this episode puts real follower growth on screen as story. Both versions work. Growth produces new survivors (and more mouths to feed). No growth produces an eerie empty causeway with a pile of clothes lying in the frost.

Middle (shared): the radio on the lighthouse wall wakes up: "*Meridian to any light. Sunset today: four fifty-six. Sunset tomorrow: four fifty-five. Please respond.*" Ansel turns the radio off. Wren turns it back on. Countdown: UNTIL THE TRANSMISSION ENDS 00:00:20, a different clock and a different label.

Decision: **SOMEONE IS BROADCASTING.** Blue: ANSWER THE RADIO. Red: STAY SILENT.
- A: contact with Meridian, which knows about Gull Point now (relations.meridian = "contact"). Ansel refuses to speak for the rest of the day (trust −). Threat +4, because the broadcast was heard by more than Meridian.
- B: Meridian keeps broadcasting, and starts reading out the names of lighthouses it has lost. Gull Point is on the list. Morale −3.
- Tie: B.

Assets: radio prop, transmission waveform overlay, arrival animation (reusable for every future day).

---

## Day 5: "Who Took the Water"
Hooks
1. "Someone drained the water barrels in the night. There are {pop} of us. One is lying." **(selected)**
2. "Kip's boots are wet. He says he hasn't left the island."
3. "The gate was locked from the inside."
4. "WATER {water}. Yesterday it was {water_prev}."
5. "The first rule of a settlement: don't steal the water."

Why: the week's first internal conflict. Suspicion falls on whichever character the audience has been trusting (Ansel if they let him inside, Kip if he has been "going out at night", which is his secret).

Countdown: UNTIL THE GATES CLOSE 00:15:00 (Wren's curfew). Decision: **SOMEONE IS STEALING WATER.** Blue: SEARCH EVERY BUNK. Red: RATION AND TRUST.
- A: Juno's bunk holds a jar of frost-black water: samples for the Dark Notebook. She wasn't stealing, she was studying it. Juno's trust in Wren −20 and morale −4. Clue M4: the frosted water stays below freezing at room temperature.
- B: water −4 per day for 2 days, morale +3. The real thief, Kip, keeps going out at night, and the audience sees it in the last frame.
- Tie: B.

Assets: bunk interiors (one reusable interior set), barrels.

---

## Day 6: "The Hospital Light"
Hooks
1. "Every light in Harlow went out on Day One. Tonight, one came back on." **(selected)**
2. "St. Agnes Hospital, fourth floor. Someone is flicking the lights."
3. "We have {meds} doses of medicine. Kip needs all of them."
4. "Juno says it's a trap. Juno also wants to go."
5. "The dark doesn't take things that are watched. So who is watching the hospital?"

Countdown: UNTIL DARK, with the trip shown as a progress bar.
Decision: **A LIGHT IN THE HOSPITAL.** Blue: JUNO AND KIP GO. Red: FORTIFY BEFORE NIGHT.
- A: medicine +6. Location "St. Agnes" is discovered. They find an occupied ward, every bed made and a TV playing static, plus a whiteboard that says "WATCH EACH OTHER". Juno's health is checked against the threat roll.
- B: defense +8; the causeway barricade is upgraded (visible from now on). That night the hospital light blinks: three short, three long, three short.
- Tie: B.

Assets: Harlow street set (shared with the gas station), hospital facade with a lit window.

---

## Day 7: "It Came Early" (week 1 finale)
Hooks
1. "Dusk was supposed to be 4:54. It came at 4:48." **(selected)**
2. "Something is walking across the causeway. It's leaving frost footprints."
3. "Ansel says it's not the dark. It's what lives in it."
4. "Seven days. Seven minutes earlier. Tonight it skipped six."
5. "If you're watching this, keep watching. Please."

Why: the first rule break. The dark arrives six minutes early (an anomaly logged as M1 evidence), and footprints of frost walk up the causeway toward the gate. It ends on the biggest dilemma yet, a choice about the rules of the world.

Countdown: UNTIL IT REACHES THE GATE 00:00:25, a moving threat clock.
Decision: **IT'S AT THE GATE.** Blue: LIGHT EVERY LAMP (burns all the fuel). Red: KILL THE LIGHTS AND HIDE.
- A: fuel to 0 and defense +; the footprints stop at the light line. Ansel: "Now it knows exactly where we are." Threat rises permanently. This opens a "siege" arc.
- B: the island goes dark except for the lamp, which the Keepers keep lit. The footprints walk past the gate, circle the lighthouse once, and leave. In the morning one survivor is missing. Who goes missing depends on the world state: the lowest-health character who is not a founder, or the camp if there is one. Never a founder in week 1.
- Tie: A, because it protects the people inside: the threat is at the gate.

Assets: frost-footprint decal animation (reusable), siege lighting preset.

---

## Long-term arcs these seed
- **M1, why the day is shrinking.** Small clues each week; the Day 7 anomaly; Meridian's sunset tables; the 600-day horizon ("the last sunrise").
- **M2, the watched light.** Why observation protects things. This is the in-world explanation of Keepers, and it should pay off around day 60.
- **M3, Ansel.** Blue lantern, immune to the dark, knows the sunset times. Is he from Meridian? Is he the reason the day shrinks?
- **M4, the frost.** What the dark leaves behind; Kip's hand; Juno's notebook.
- **M5, Meridian.** A facility that broadcasts sunset times. Weekly arcs alternate between survival and settlement (fuel, water, building) and exploration and mystery (hospital, gas station, Meridian), with one internal conflict a week.
