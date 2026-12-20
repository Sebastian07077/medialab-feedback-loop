# Episode 005 captions (ASS): narration in 1-2 line chunks, dialogue in quotes and italics, key words in gold
import json, re
tl = json.load(open('/tmp/e5/work/timeline.json')); K = tl['K']
HDR = open('/home/user/medialab-feedback-loop/murkwell_shorts/sneeze_money/captions2.py').read().split('HDR="""')[1].split('"""')[0]
HI = r"{\c&H002BE6FF&}"; WH = r"{\c&H00FFFFFF&}"
KEY = re.compile(r"(rich|richest|richer|coma|reset|savings|survived|money|cents|dollars|nothing|successful)", re.I)
def ts(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
ev, cur = [], []
nar = [w for w in tl['words'] if w[3] == 'nar']
for i, w in enumerate(nar):
    cur.append(w); txt = ' '.join(x[0] for x in cur); nxt = nar[i + 1] if i + 1 < len(nar) else None
    if len(cur) >= 6 or len(txt) > 26 or re.search(r"[.?,!]$", w[0]) or (nxt and nxt[1] - w[2] > .35): ev.append([cur[0][1] - .05, cur[-1][2] + .3, [x[0] for x in cur], 0]); cur = []
if cur: ev.append([cur[0][1] - .05, cur[-1][2] + .3, [x[0] for x in cur], 0])
m = []
for e in ev:
    if m and len(e[2]) == 1 and len(' '.join(m[-1][2] + e[2])) <= 34 and e[0] - m[-1][1] < .4 and not re.search(r"[.?!]$", m[-1][2][-1]): m[-1][1] = e[1]; m[-1][2] += e[2]
    else: m.append(e)
ev = m
DIA = {'three1': "That'll be three dollars, sir.", 'gf_rich': "When are we actually going to be rich?", 'max_working': "I'm working on it.", 'gf_leave': "I can't spend my life waiting for someone who has nothing.", 'doc_year': "You've been asleep for an entire year.", 'max_cost': "How much is this going to cost me?", 'five': "Five cents?", 'wait': "Wait a minute...", 'three2': "That'll be three dollars, sir.", 'all': "How much for all of them?", 'thirty': "Thirty dollars.", 'take': "I'll take them.", 'anchor': "And we can now reveal his identity..."}
for k, t in DIA.items():
    w = t.split(); w[0] = '"' + w[0]; w[-1] = w[-1] + '"'; ev.append([K[k] - .05, K[k + '_end'] + .35, w, 1])
ev.append([K['ig'] + .3, K['smile'] - .05, ['"FINALLY', 'FOUND', 'SOMEONE', 'SUCCESSFUL."'], 1])
ev.sort(key=lambda e: e[0])
for i in range(len(ev) - 1):
    if ev[i][1] > ev[i + 1][0]: ev[i][1] = ev[i + 1][0]
ev[-1][1] = min(ev[-1][1], K['react'])
out = []
for e in ev:
    if e[1] - e[0] < .08: continue
    words = [(HI + w.upper() + WH) if KEY.fullmatch(re.sub(r"[^A-Za-z]", "", w)) else w.upper() for w in e[2]]
    line = ' '.join(words)
    if len(' '.join(e[2])) > 14 and len(e[2]) >= 3: k = (len(words) + 1) // 2; line = ' '.join(words[:k]) + r"\N" + ' '.join(words[k:])
    it = r"\i1" if e[3] else ""
    out.append(f"Dialogue: 0,{ts(max(0, e[0]))},{ts(min(e[1], K['end']))},Cap,,0,0,0,,{{{it}\\fscx108\\fscy108\\t(0,80,\\fscx100\\fscy100)}}{line}")
open('/tmp/e5/out/captions.ass', 'w').write(HDR + '\n'.join(out) + '\n'); print(len(out))
for o in out: print(o.split(',,')[0][10:32], re.sub(r'\{[^}]*\}', '', o.split(',,', 2)[2]))
