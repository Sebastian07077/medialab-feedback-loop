# Captions from the locked timeline. Colour tells you who is speaking when the mouth is not on screen.
import json; T=json.load(open('/root/hm/eng/timeline2.json'))
H='''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: S,Barlow Condensed,92,&H00FFFFFF,&H0,&H00120A10,&H90000000,1,0,0,0,100,100,0.5,0,1,7,3,2,110,110,450,1
Style: N,Barlow Condensed,92,&H00C8F0FF,&H0,&H00120A10,&H90000000,1,0,0,0,100,100,0.5,0,1,7,3,2,110,110,450,1
Style: M,Barlow Condensed,96,&H004AA8FF,&H0,&H00100818,&H90000000,1,1,0,0,100,100,1,0,1,7,3,2,110,110,450,1
Style: W,Barlow Condensed,96,&H00FFA0C8,&H0,&H00200818,&H90000000,1,1,0,0,100,100,3,0,1,7,3,2,110,110,450,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
BR={"The stronger your rank, the greater your future.":"The stronger your rank,\\Nthe greater your future.","Your turn, brother.":"Your turn, brother.","He couldn't even get F-rank!":"He couldn't even\\Nget F-rank!","The stone didn't fail to find his power.":"The stone didn't fail\\Nto find his power.","It was never designed to measure it.":"It was never designed\\Nto measure it.","At sixteen, everyone awakens a power.":"At sixteen, everyone\\Nawakens a power.","Your rank determines your entire future.":"Your rank determines\\Nyour entire future.","Bro couldn't even get F-rank!":"Bro couldn't even\\Nget F-rank!","What's your power? Disappointment?":None,"Let's see what Unclassified can do.":"Let's see what\\NUnclassified can do.","It's not that the stone couldn't find his power.":"It's not that the stone\\Ncouldn't find his power.","It's that the stone was never designed to measure it.":"It's that the stone was\\Nnever designed to measure it.","Since when can you use fire?":"Since when can\\Nyou use fire?","Get away from my sister.":"Get away\\Nfrom my sister."}
f=lambda t:'%d:%02d:%05.2f'%(t//3600,t%3600//60,t%60); o=[]
L=[l for l in T['lines'] if l[4]]
for i,(n,a,b,w,c,_k) in enumerate(L):
    nx=L[i+1][1] if i+1<len(L) else 99; e=min(b+.28,nx-.03); st='N' if n.startswith('nar') else 'M' if n=='vet_protect2' else 'W' if n.startswith('wsp') else 'S'
    if n=='wsp_more': e=63.10
    parts=[(a,a+1.02,"What's your power?"),(a+1.02,e,"Disappointment?")] if n=='dar_power' else [(a,e,BR.get(c,c))]
    for x,y,t in parts: o.append(f'Dialogue: 0,{f(max(0,x-.04))},{f(y)},{st},,0,0,0,,{{\\fad(50,40)}}{t}')
open('/tmp/hy/gm.ass','w').write(H+'\n'.join(o)+'\n'); print(len(o),'captions')
