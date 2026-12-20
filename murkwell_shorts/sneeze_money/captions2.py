import json, re
tl=json.load(open('/tmp/sn/work2/timeline.json'))
HDR="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,1,0,0,0,100,100,0,0,1,7,3,2,90,90,470,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
HI=r"{\c&H002BE6FF&}"; WH=r"{\c&H00FFFFFF&}"
KEY=re.compile(r"(hundred|thousand|grand|million|millionaire|billion|trillion|double|doubled|sneeze|sneezed|sneezes|quit|jet|job|panicking|emergency|not|allergy|season|ten|fifteen|twenty|thirty|forty|twelve|seven|two|four|one)",re.I)
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
out=[]
for L in tl['lines']:
    ws=L['words']; chunks=[]; cur=[]
    for w in ws:
        cur.append(w); txt=' '.join(x['w'] for x in cur)
        if len(cur)>=4 or len(txt)>16 or re.search(r"[.?,]$|\.\.\.$",w['w']): chunks.append(cur); cur=[]
    if cur: chunks.append(cur)
    for i,c in enumerate(chunks):
        s=c[0]['s']-.05; e=(chunks[i+1][0]['s']-.05) if i+1<len(chunks) else min(c[-1]['e']+.35, L['end']+.4)
        words=[]
        for w in c:
            t=w['w'].upper()
            words.append((HI+t+WH) if KEY.fullmatch(re.sub(r"[^A-Za-z]","",w['w'])) else t)
        line=' '.join(words)
        if len(' '.join(x['w'] for x in c))>12 and len(c)>=3: k=(len(c)+1)//2; line=' '.join(words[:k])+r"\N"+' '.join(words[k:])
        out.append(f"Dialogue: 0,{ts(s)},{ts(e)},Cap,,0,0,0,,{{\\fscx108\\fscy108\\t(0,80,\\fscx100\\fscy100)}}{line}")
open('/tmp/sn/work2/captions.ass','w').write(HDR+'\n'.join(out)+'\n')
print(len(out)); print('\n'.join(out[:6]))
