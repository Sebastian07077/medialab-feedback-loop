# What If 002: "What If You Grew an Inch Every Time Someone Said Your Name?"

Content ID: `mws_name_growth_002` · 1080×1920 · 30 fps · 64.0 s · Max + the Ep 001 narrator voice (Chris)

## Files (renders/)
- `name_growth_final.mp4`: captions burned in, -14 LUFS target
- `name_growth_clean.mp4`: no captions (for platforms that read their own captions, and for re-cuts)
- `name_growth_cover.jpg`: IG cover, "EVERY TIME THEY SAY YOUR NAME…"
- `qa_contact_sheet.jpg`: one frame per second, which I used for QA

## Instagram caption
He just wanted to be six feet tall. 📏
Every time someone says your name, you grow an inch. What could go wrong?
.
.
#whatif #animation #absurd #comedy #shorts
(AI-assisted animation · AI voices)

## TikTok caption
every time someone says your name you grow an inch 📏 his mom did NOT help #whatif #animation #comedy #fyp

**Pinned comment:** How cooked would you be with your name?

**Before you post:** turn on the AI-generated content label on both platforms.

## Alternate hooks (first 2 s)
1. Used (v2 cold open): the pilot says "Max, can you hear us?" at 0:00, he gets +1 inch, and "SAY HIS NAME = HE GROWS 1 INCH" is on screen from 0.3 s to 2.9 s. The narrator then says "This guy is so tall, airplanes have to fly around him" as the airliner banks around his head.
2. "His mom said his name 14 times at breakfast. He's now 7 feet tall."
3. "The government made it illegal to say this man's name."

## Universe rules, followed on screen
- Height = 5'10" + 1 inch per spoken "Max" that refers to him. Written words don't count, which is why the headline "DO NOT SAY 'MAX'" and the comments are safe.
- The narrator never says the name.
- Every on-screen count comes from the timeline mention list:
  - 2 = 6'0"
  - 14 = 7'0"
  - 50 = 10'0"
  - 1,130 = 100 ft
  - 63,290 = 1 mile
  - 633,530 = 10 miles (the cold-open shot repeats here)
  - 1,000,000,001 = 15,783 miles after Mom's "Max?"

## Background jokes
- Mom keeps eating while the bowl slides away.
- The Ep 001 tissue box is on the kitchen counter.
- The office mug says "WORLD'S BIGGEST EMPLOYEE".
- "EMPLOYEE OF THE MONTH (STILL VACANT)".
- A commenter asks "can he reach my top shelf".
- The lower third reads "LOCAL MAN GETS TOO MUCH ATTENTION".
- The government room has a "PLEASE STOP HELPING" sign, and officials hold signs saying "THE LARGE GENTLEMAN" and "THE GUY OUTSIDE".
- A billboard reads "MURKWELL RADIO: SAY IT LOUD!".
- The cereal is MURK-O's.

## QA (done on the rendered file: a 1 fps contact sheet plus spot frames at every scene)
- 64.03 s, 1080×1920, 30 fps (1,921 frames). Loudness -14.9 LUFS integrated, -1.9 dBFS peak. The loudest-to-quietest check found no dead-air gaps: the quietest 0.25 s window is -47.7 dB, sitting on the room tone.
- The counter matches the dialogue: each audible "Max" from Mom, the manager, the coworker, the commenters, the anchor, the official, the pilot and Mom's phone call is +1 at the moment it's spoken. Ramps only run where crowds are chanting.
- The cold-open helicopter shot is repeated at 0:58.5, and the count there is 633,531.
- Fixed after the first full render:
  - the bedroom opening was 5 s of one static shot, so I added a cut to the height chart at "But every time…"
  - the news lower third and the app comments sat under the captions, so I moved both up
- Known limits:
  - The voice takes were picked by duration and pitch range, not by listening, because I can't hear audio here. Please give it one listen with sound on before posting.
  - The +1 inch at 10 miles and at 15,782 miles is shown as a "boing" pop plus the HUD, because one real inch at that size is invisible.
  - Cartoon physics: clouds are at his chest at one mile.

## Cost and render report
- Cash spend: **$0**.
- ElevenLabs, on the existing plan: about 1,916 TTS characters (54 calls, 2 takes per line), 61 s of music and 49 s of SFX.
- Render: about 15 min for the full pass (4 parallel processes, CPU only), plus about 6.5 min of re-renders for the two fixes. The mux and caption burn took under 2 min.
- Human time from Sebastian: the brief, plus about 2 min to review and post.

## Final QA pass (Sebastian's request, 2026-12-19)
- **Math.** I checked all 27 spoken mentions and 6 crowd ramps against height = 70 in + mentions. 6'0" lands at 2, 7'0" at 14, 10'0" at 50, 100 FT at 1,130, 1.0 MILE at 63,290 and 10.0 MILES at 633,530. The cold-open shot comes back at 633,531, and the final count is 1,000,000,001 = 15,783 miles. One fix: the HUD used to truncate to 15,782, and it now rounds.
- **Sync.** Narration, subtitles, dialogue, growth pops and growth sounds are all generated from one timeline.json. Subtitles follow ElevenLabs' word timings, and each +1 sits on the spoken "Max". A spot check of 11 frames on the final file confirmed it.
- **Premise in 3 s.** I reordered the cold open with the same scene and the same length: the name, then +1 inch, then the on-screen rule, then the consequence line. I re-rendered only 0–4.4 s and 59.2–64 s. Everything else in the picture is unchanged.
