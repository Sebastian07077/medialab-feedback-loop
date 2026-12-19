import json, re
tl=json.load(open('/tmp/ng/work/timeline.json')); K=tl['K']
HDR=open('/tmp/sn/captions2.py').read().split('HDR="""')[1].split('"""')[0]
HI=r"{\c&H002BE6FF&}"; WH=r"{\c&H00FFFFFF&}"
KEY=re.compile(r"(max|inch|six|seven|feet|tall|name|famous|bigger|million|government|bans|hand|signals|internet|worst|world|chanting|airplanes)",re.I)
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
ev=[]   # (start, end, [words])
# narration, chunked
ws=tl['words']; chunks=[]; cur=[]
for i,w in enumerate(ws):
    cur.append(w); txt=' '.join(x[0] for x in cur)
    nxt=ws[i+1] if i+1<len(ws) else None
    if len(cur)>=4 or len(txt)>15 or re.search(r"[.?,]$|\.\.\.$",w[0]) or (nxt and nxt[1]-w[2]>.35): chunks.append(cur); cur=[]
if cur: chunks.append(cur)
for i,c in enumerate(chunks):
    nx=chunks[i+1][0][1] if i+1<len(chunks) else 99
    ev.append([c[0][1]-.05, min(nx-.05, c[-1][2]+.3), [x[0] for x in c]])
# dialogue (said out loud = counts). Background crowd lines are not captioned.
D={'pilot_hear_2':'"Max, can you hear us?"','mom_breakfast_1':'"Max! Breakfast!"','mom_max_call_1':'"Max!"','mom_max_plain_1':'"Max."','mom_max_plain_2':'"Max."','mom_max_plain_3':'"Max."','mom_max_plain_4':'"Max."',
   'mgr_max_2':'"Max! Max! MAX!"','coworker_whoa_1':'"Whoa... Max?"','is_that_1':'"Is that Max?"','thats_max_1':'"That\'s Max!"','anchor_max_2':'"Local man Max is now|taller than City Hall."','official_oops_1':'"Has anyone|checked on Max?"','mom_phone_1':'"Max?"'}
seen=set()
for c in tl['clips']:
    if c['kind']!='dlg' or c['f'] not in D or c.get('fx'): continue
    if c['f']=='pilot_hear_2' and c['at']>10: D2='"Max—"'
    else: D2=D[c['f']]
    if c['f'].startswith('mom_max_plain') and (c['f'],round(c['at'])) in seen: continue
    seen.add((c['f'],round(c['at'])))
    parts=D2.split('|'); dur=c['e']-c['s']
    for j,p in enumerate(parts): ev.append([c['at']+dur*j/len(parts)-.03, c['at']+dur*(j+1)/len(parts)+.1, p.split(), 'dlg'])
ev.append([K['chorus']-.05, K['chorus_end']+.1, '"MAX! MAX! MAX! MAX!"'.split(), 'dlg'])
ev.append([K['ff'], K['ff_end'], '"Max. Max. Max. Max."'.split(), 'dlg'])
ev.sort(key=lambda e:e[0])
for i in range(len(ev)-1):
    if ev[i][1]>ev[i+1][0]: ev[i][1]=ev[i+1][0]
out=[]
for e in ev:
    if e[1]-e[0]<.08: continue
    words=[(HI+w.upper()+WH) if KEY.fullmatch(re.sub(r"[^A-Za-z]","",w)) else w.upper() for w in e[2]]
    line=' '.join(words)
    if len(' '.join(e[2]))>13 and len(e[2])>=3: k=(len(words)+1)//2; line=' '.join(words[:k])+r"\N"+' '.join(words[k:])
    it=r"\i1" if len(e)>3 else ""
    out.append(f"Dialogue: 0,{ts(max(0,e[0]))},{ts(e[1])},Cap,,0,0,0,,{{{it}\\fscx108\\fscy108\\t(0,80,\\fscx100\\fscy100)}}{line}")
open('/tmp/ng/out/captions.ass','w').write(HDR+'\n'.join(out)+'\n'); print(len(out)); print('\n'.join(out[:12]))
