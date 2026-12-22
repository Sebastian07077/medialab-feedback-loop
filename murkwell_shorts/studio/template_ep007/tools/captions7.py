# Episode 007 captions (ASS): hand-set phrase breaks ('|' = new caption, '/' = line break); narration timed from its word alignment, dialogue in quotes and italics
import json, re
tl = json.load(open('__DIR__/work/timeline.json')); K = tl['K']
HDR = open('/mnt/project-files/murkwell-shorts/sneeze_money/engine/captions2.py').read().split('HDR="""')[1].split('"""')[0]
HDR = re.sub(r"(Style: Cap,[^\n]*,)(\d+),1\n", lambda m: m.group(1) + "420,1\n", HDR)
HI, WH = r"{\c&H002BE6FF&}", r"{\c&H00FFFFFF&}"
NAR = {'L1': "Your girlfriend left you|while you were / in a *coma.|Now you're the / *richest *man|in human history.", 'L2': "Meanwhile,|you decided to see|how far *twenty-five / *thousand *dollars|could actually go.",
  'L3': "Even *billionaires / thought you were|*disgustingly *rich.", 'L4': "You really should've|taken another *nap."}
DIA = {'anchor_max': "The world's / *richest *individual|has been identified / as *Max.", 'gf_max': "*MAX?!", 'bf_know': "You know him?", 'max_thatsit': "That's it?", 'tycoon_ten': "I just crossed|*ten *thousand *dollars.", 'tycoon_worth': "How much / are you worth?",
  'max_twentythree': "*Twenty-three / *thousand.", 'gf_awake': "Max! Oh my God,|you're awake!", 'gf_worried': "I was so worried / about you.", 'max_wholeyear': "For the / *whole *year?", 'gf_ofcourse': "Of course!", 'max_boyfriend': "What happened / to your *boyfriend?", 'gf_whatbf': "What *boyfriend?",
  'gf_money': "Money doesn't / matter to me.|It never did.", 'max_right': "You're right.", 'max_salary': "Here's almost / *two *years' *salary.|Good luck.", 'advisor_next': "Sir, you've barely / touched your fortune.|What would you like / to purchase next?", 'max_city': "How much / is the *city?",
  'advisor_eight': "About *eight / *thousand *dollars.", 'max_furnished': "Does it come / *furnished?"}
norm = lambda s: re.sub(r"[^a-z]", "", s.lower())
req = {l['name']: l['text'] for l in json.load(open('/mnt/project-files/murkwell-shorts/ep007_richest_p2/audio_request/dialogue.json'))['lines']}
for k, v in DIA.items(): assert norm(v) == norm(req[k]), (k, req[k])
nar = [w for w in tl['words'] if w[3] == 'nar']; ev = []
def render(c, q): return ' '.join(r'\N' if w == '/' else (HI + w[1:].upper() + WH if w[0] == '*' else w.upper()) for w in c.split()).replace(r' \N ', r'\N')
i = 0
for k, v in NAR.items():
    for c in v.split('|'):
        n = [w for w in c.split() if w != '/']; W = nar[i:i + len(n)]; assert norm(''.join(n)) == norm(''.join(w[0] for w in W)), (c, W); i += len(n); ev.append([W[0][1] - .05, W[-1][2] + .3, c, 0])
assert i == len(nar)
for k, v in DIA.items():
    a, b = K[k] - .05, K[k + '_end']; P = v.split('|'); L = [len(p) + (8 if p.rstrip()[-1] in '.?!,' else 0) for p in P]; t = a
    P = ['"' + P[0]] + P[1:]; P[-1] += '"'
    for p, l in zip(P, L): e = t + (b - a) * l / sum(L); ev.append([t, e if p is not P[-1] else b + .35, re.sub(r'^"\*', '*"', p), 1]); t = e
ev.sort(key=lambda e: e[0])
for x, y in zip(ev, ev[1:]): x[1] = min(x[1], y[0])
ev[-1][1] = min(ev[-1][1], K['black'])
CUTS = [x['a'] for x in json.load(open('__DIR__/work/stats.json'))['shots']]   # captions end at the cut when the line is already over
for x in ev:
    near = [c for c in CUTS if x[1] - .42 < c < x[1] and c - x[0] > .45]
    if near: x[1] = near[0]
ts = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
out = [f"Dialogue: 0,{ts(max(0, a))},{ts(b)},Cap,,0,0,0,,{{{chr(92) + 'i1' if q else ''}\\fscx108\\fscy108\\t(0,80,\\fscx100\\fscy100)}}{render(c, q)}" for a, b, c, q in ev]
open('__DIR__/out/cap.ass', 'w').write(HDR + '\n'.join(out) + '\n'); print(len(out)); [print(round(a, 2), round(b - a, 2), c) for a, b, c, q in ev if b - a < .45]
