# Captions from the voice timings: whole clauses, never overlapping, clear of the platform buttons.
import json
T=json.load(open('/tmp/hy/tl4.json')); head=open('/tmp/hy/cap4.ass').read().split('Dialogue')[0].replace(',106,&',',132,&')
ST={'':'N','ren':'S'}; f=lambda t:'%d:%02d:%05.2f'%(t//3600,t%3600//60,t%60); ev=[]
S={'nar_1':['In this world,','your rank\\Ndetermines everything.'],'nar_3':['nobody had ever\\Nreceived his.'],'st1_even':["He couldn't even\\Nget F-rank!"],'dar_quiet':["So what's\\Nyour power?",'Disappointment?'],'ren_since':['Kael...','since when can\\Nyou use fire?'],'vos_fail':["The stone didn't fail\\Nto find his power."],'vos_never':['It was never designed\\Nto measure it.']}
TAIL={'st1_even':1.0,'ren_since':.1,'sil_execute':.0}
for n,a,b,w,c,sp in T['lines']:
    if not c and n!='vet_inside': continue
    p=S.get(n,c.split('|')); sty='M' if n=='vet_inside' else('N' if n[:3]=='nar' else 'S')
    c0=a+(.35 if n=='ren_since' else 0)
    if len(p)==2: ev+=[[c0,a+sp,sty,p[0]],[a+sp,b,sty,p[1]]]
    else: ev.append([a,b,sty,'\\N'.join(p)])
for i,e in enumerate(ev):
    e[1]+=.12
    for c in T['cuts']:                          # a caption never hangs over into the next shot
        if e[0]+.5<c['a']<e[1] and e[1]-c['a']<.4: e[1]=c['a']
        if c['a']>e[0]>c['a']-.12: e[0]=c['a']+.03
    if i+1<len(ev): e[1]=min(e[1],ev[i+1][0]-.05)
KEY=['F-rank!','rank','nobody','Unclassified?','Disappointment?','sister!','fire?','never','Execute him.','symbol...']
def hi(t):
    for k in KEY:
        if k in t: return t.replace(k,'{\\c&H3CC8FF&}'+k+'{\\r}',1)
    return t
head=head.replace('Style: M,Barlow Condensed,132,&H004AA8FF','Style: M,Barlow Condensed,132,&H00FFFFFF')
for e in ev: e[3]=hi(e[3])
open('/tmp/hy/cap4.ass','w').write(head+''.join(f'Dialogue: 0,{f(max(0,a-.03))},{f(b)},{s},,0,0,0,,{{\\fad(40,30)}}{t}\n' for a,b,s,t in ev))
for e in ev: print('%.2f %.2f %s'%(e[0],e[1],e[3]))
