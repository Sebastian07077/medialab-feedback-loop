import json, re
tl=json.load(open('/tmp/cl/work/timeline.json')); K=tl['K']
HDR=open('/tmp/sn/captions2.py').read().split('HDR="""')[1].split('"""')[0]
HI=r"{\c&H002BE6FF&}"; WH=r"{\c&H00FFFFFF&}"
KEY=re.compile(r"(lie|lies|lying|lied|clone|copy|another|you|population|government|everyone|nobody|city|original|million|thousand)",re.I)
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
ev=[]
ws=tl['words']; chunks=[]; cur=[]
for i,w in enumerate(ws):
    cur.append(w); txt=' '.join(x[0] for x in cur); nxt=ws[i+1] if i+1<len(ws) else None
    if len(cur)>=4 or len(txt)>15 or re.search(r"[.?,!]$|\.\.\.$",w[0]) or (nxt and nxt[1]-w[2]>.35): chunks.append(cur); cur=[]
if cur: chunks.append(cur)
for i,c in enumerate(chunks):
    nx=chunks[i+1][0][1] if i+1<len(chunks) else 99
    ev.append([c[0][1]-.05, min(nx-.05, c[-1][2]+.3), [x[0] for x in c]])
T={x['name']:x['text'] for x in json.load(open('/mnt/project-files/murkwell-shorts/clone_lies/audio_request/dialogue.json'))['lines']} if False else None
d=json.load(open('/mnt/project-files/murkwell-shorts/clone_lies/audio_request/dialogue.json')); items=next(v for v in d.values() if isinstance(v,list)); T={x['name']:x['text'] for x in items}
T['max_onlylie']="That's the only lie|I've told today."; T['official_raise']='Will the original Max|please raise his hand?'; T['gf_never']='Are you ever going|to lie to me again?'
for c in tl['clips']:
    if c['kind']!='dlg' or not c.get('cap'): continue
    name=re.sub(r'_\d$','',c['f']); parts=T[name].split('|'); dur=c['e']-c['s']
    for j,p in enumerate(parts):
        w=p.split(); w[0]='"'+w[0]; w[-1]=w[-1]+'"'
        ev.append([c['at']+dur*j/len(parts)-.03, c['at']+dur*(j+1)/len(parts)+.12, w, 'dlg'])
ev.append([K['yes']-.02, K['yes']+.75, ['"YES!"'], 'dlg'])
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
    out.append(f"Dialogue: 0,{ts(max(0,e[0]))},{ts(min(e[1],K['end']))},Cap,,0,0,0,,{{{it}\\fscx108\\fscy108\\t(0,80,\\fscx100\\fscy100)}}{line}")
open('/tmp/cl/out/captions.ass','w').write(HDR+'\n'.join(out)+'\n'); print(len(out))
for o in out: print(o.split(',,')[0][10:32], re.sub(r'\{[^}]*\}','',o.split(',,',2)[2][0:]) )
