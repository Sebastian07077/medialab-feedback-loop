# Captions from the voice timings: whole clauses, never overlapping, clear of the platform buttons.
import json
T=json.load(open('/tmp/hy/tl4.json')); head=''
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

# What If style: big bold white capitals, one yellow key word
import re
KEY='BROTHER. UNCLASSIFIED? SYMBOL... AGAIN. STEP. ORDERS? THEM. 800 RANK DETERMINES NOBODY EVER POWER? DISAPPOINTMENT? F-RANK! UNCLASSIFIED FIRE? RUN RUN! STOP STOP! KAEL KAEL! KAEL... NEVER SISTER SISTER! BROTHER EXECUTE FAIL A-RANK LIGHTNING TOUCH THREAT MEASURE LIVE POWER'.split()
F='Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n'
st=lambda n,col:f'Style: {n},Inter Black,72,{col},&H0,&H00100808,&H90000000,1,0,0,0,100,100,-0.5,0,1,7,3,2,110,110,420,1\n'
head='[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n[V4+ Styles]\n'+F+st('S','&H00FFFFFF')+st('N','&H00FFFFFF')+st('M','&H0050B4FF')+'[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'
def up(t):
    t=t.upper().replace('\\N','\n'); used=[0]
    def r(m):
        if m[0] in KEY and not used[0]: used[0]=1; return '{\\c&H28D8FF&}'+m[0]+'{\\c}'
        return m[0]
    return re.sub(r"[^\s]+",r,t).replace('\n','\\N')
open('/tmp/gb/cap.ass','w').write(head+''.join(f'Dialogue: 0,{f(max(0,a-.03))},{f(b)},{s},,0,0,0,,{{\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}}{up(t)}\n' for a,b,s,t in ev))
