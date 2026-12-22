# Episode 006 captions (ASS): narration in 1-2 line chunks, dialogue in quotes and italics, key words in gold
import json, os, re
tl = json.load(open('/tmp/e6/work/timeline.json')); K = tl['K']
HDR = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'captions_header.ass')).read()
HDR = re.sub(r"(Style: Cap,[^\n]*,)(\d+),1\n", lambda m: m.group(1) + "420,1\n", HDR)   # E6: lower band (from ~69% of frame height) so faces framed at 50-68% stay clear
HI = r"{\c&H002BE6FF&}"; WH = r"{\c&H00FFFFFF&}"
KEY = re.compile(r"(betray|price|money|dollars|hundred|twenty|family|protect|red|trust|everyone)", re.I)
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
d = json.load(open('/mnt/project-files/murkwell-shorts/ep006_price/audio_request/dialogue.json'))
DIA = {l['name']: l['text'] for l in d['lines']}
for k, t in DIA.items():
    w = t.split(); w[0] = '"' + w[0]; w[-1] = w[-1] + '"'; ev.append([K[k] - .05, K[k + '_end'] + .35, w, 1])
# long lines (more than ~32 characters) become two timed captions so nothing wraps to three lines on a phone
sp = []
for e in ev:
    if len(' '.join(e[2])) > 32:
        n = len(e[2]); k = n // 2; tm = e[0] + (e[1] - e[0]) * sum(len(w) + 1 for w in e[2][:k]) / sum(len(w) + 1 for w in e[2])
        a, b = e[2][:k], e[2][k:]
        if e[3]: a = a[:-1] + [a[-1] + '...']; b = ['...' + b[0]] + b[1:]
        sp += [[e[0], tm, a, e[3]], [tm, e[1], b, e[3]]]
    else: sp.append(e)
ev = sp
ev.sort(key=lambda e: e[0])
for i in range(len(ev) - 1):
    if ev[i][1] > ev[i + 1][0]: ev[i][1] = ev[i + 1][0]
ev[-1][1] = min(ev[-1][1], K['black'])
if 'L13' in K:   # the comment-hook question stays up through the held beat
    q = [e for e in ev if K['L13'] - .15 <= e[0] < K['s5']]
    if q:
        m = [q[0][0], K['s5'] - .05, sum((e[2] for e in q), []), 0]
        ev = [e for e in ev if e not in q] + [m]; ev.sort(key=lambda e: e[0])
# a caption that outlives its line by a few frames ends at the cut, not over the next face (E6-35); needs work/stats.json from framing_stats.mjs
if os.path.exists('/tmp/e6/work/stats.json'):
    CUTS = [x['a'] for x in json.load(open('/tmp/e6/work/stats.json'))['shots']]
    for e in ev:
        for c in CUTS:
            if .03 < e[1] - c <= .36 and c - e[0] > .45: e[1] = c
out = []
for e in ev:
    if e[1] - e[0] < .08: continue
    words = [(HI + w.upper() + WH) if (KEY.fullmatch(re.sub(r"[^A-Za-z]", "", w)) or w == 'YOUR') else w.upper() for w in e[2]]
    line = ' '.join(words)
    if len(' '.join(e[2])) > 14 and len(e[2]) >= 3:
        k = (len(words) + 1) // 2
        for j in range(1, len(e[2])):   # prefer a break after sentence punctuation near the middle
            if re.search(r"[.?!,]$", e[2][j - 1]) and abs(j - len(words) / 2) <= 1: k = j
        line = ' '.join(words[:k]) + r"\N" + ' '.join(words[k:])
    it = r"\i1" if e[3] else ""
    out.append(f"Dialogue: 0,{ts(max(0, e[0]))},{ts(min(e[1], K['end']))},Cap,,0,0,0,,{{{it}\\fscx108\\fscy108\\t(0,80,\\fscx100\\fscy100)}}{line}")
open('/tmp/e6/out/captions.ass', 'w').write(HDR + '\n'.join(out) + '\n'); print(len(out))
for o in out: print(o.split(',,')[0][10:32], re.sub(r'\{[^}]*\}', '', o.split(',,', 2)[2]))
