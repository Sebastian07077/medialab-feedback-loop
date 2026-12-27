# Sound for a fight made with the combat engine. Impacts come from the engine's own cue list, so sound cannot drift from the picture.
import sys, json, random, subprocess; sys.path[:0]=['/root/hm','/root/hm/ep']; from au import *
from scipy.signal import butter,sosfilt,fftconvolve
C=json.load(open('/tmp/cues5.json')); D=C['dur']; ST=sorted((float(a),b) for a,b in C['story'].items()); T=lambda s: float(np.interp(s,[q[0] for q in ST],[q[1] for q in ST]))
N=int(D*SR); Z=lambda:np.zeros((N,2)); lp=lambda a,f:sosfilt(butter(2,f,'low',fs=SR,output='sos'),a,axis=0); hp=lambda a,f:sosfilt(butter(2,f,'high',fs=SR,output='sos'),a,axis=0)
rng=np.random.default_rng(3); IR=np.stack([lp(rng.normal(size=int(1.6*SR))*np.exp(-np.arange(int(1.6*SR))/SR*4.6),5000) for _ in 'LR'],1)*.03; wet=lambda x:np.stack([fftconvolve(x[:,k],IR[:,k])[:N] for k in (0,1)],1)
X,A,V=Z(),Z(),Z()
def hit(n,t,g,rate=1,dur=None,pan=0,fout=.2,B=None): a,q=peak(n,t,dur,rate); place(X if B is None else B,a,q,g,pan,0,fout)
def bed(B,n,t0,t1,g,fin=.3,fout=.5,rate=1,frm=0):
    a=cut(n,frm,None,rate); L=int((t1-t0)*SR); o=np.zeros(L); i=0; f=int(.25*SR); w=np.ones(len(a)); w[:f]=np.linspace(0,1,f); w[-f:]=np.linspace(1,0,f)
    while i<L: k=min(len(a),L-i); o[i:i+k]+=(a*w)[:k]; i+=len(a)-f
    place(B,o,t0,g,0,min(fin,L/SR*.4),min(fout,L/SR*.4))
def sub(t,g,f0=70,f1=34,d=.5): u=np.arange(int(d*SR))/SR; a=np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-u*14))/SR)*np.exp(-u*7); place(X,a,t,g)   # weight you feel more than hear
def crack(t,g,d=.03,f=1800): a=rng.normal(size=int(d*SR))*np.exp(-np.arange(int(d*SR))/SR*150); place(X,hp(a,f)*.5+lp(a,900)*1.1,t,g,0,0,.01)   # the hard edge of a hit, exactly on the contact frame
def noise(t,d,g,f0,f1,B=None,pan0=0,pan1=0,pw=1.6):                             # air: a band of noise whose pitch and place move with the limb or body
    n0=int(d*SR); u=np.arange(n0)/n0; w=rng.normal(size=n0); y=np.zeros(n0); z1=z2=0.; f=f0*(f1/f0)**u; k=2*np.sin(np.pi*np.minimum(f,7000)/SR); lo=ba=0.
    for i in range(n0): lo+=k[i]*ba; hh=w[i]-lo-.7*ba; ba+=k[i]*hh; y[i]=ba
    e=np.sin(np.pi*u**.6)**pw; y=y/np.abs(y).max()*e; p=pan0+(pan1-pan0)*u; b=X if B is None else B; i=int(t*SR); m=min(n0,N-i); b[i:i+m,0]+=(y*g*.5*np.cos((p+1)*np.pi/4)*1.4)[:m]; b[i:i+m,1]+=(y*g*.5*np.sin((p+1)*np.pi/4)*1.4)[:m]
CRK={'catch':.34,'flame':.62,'lightning':.75,'stone':.45,'block':.28,'light':.3,'medium':.42,'heavy':.55,'super':.7,'slam':.35}
LAY={'catch':.22,'flame':1.0,'lightning':1.35,'stone':.9,'pull':0,'whiff':0,'block':.25,'light':.3,'medium':.6,'heavy':.9,'super':1.3,'slam':.8,'step':0,'ignite':.7,'dash':.5,'foot':0}
for c in C['cues']:
    pan=max(-.5,min(.5,(c.get('x') or 0)*.12))
    for n,g,r in c['sfx']: hit(n,c['t'],g*(1.5 if c['prof'] in ('catch','block') else .8),r,1.9 if n=='bolt_big' else None,pan,.5)
    if c['prof'] in CRK: crack(c['t'],CRK[c['prof']])
    if c['prof']=='catch': noise(c['t']+.012,.09,.30,2600,900,None,pan,pan,1.1)
    if LAY[c['prof']]: sub(c['t'],LAY[c['prof']]*.75)


rn=random.Random(4); teleport=T(11.75),T(13.10)
for c in C['cues']:                                                              # footsteps come from the motion itself, harder when the body moves faster
    if c['prof']=='foot' and c['v']>.6 and not (c['who']=='n' and teleport[0]-1<c['t']<teleport[1]+1): p=max(-.5,min(.5,c['x']*.05)); hit('body_hit',c['t'],min(.36,.07+.05*c['v']),1.75+rn.random()*.5,.13,p,.05)
def ring(t,g,f,d=1.6): u=np.arange(int(d*SR))/SR; place(X,sum(np.sin(2*np.pi*f*q*u)*w for q,w in ((1,1),(1.501,.35),(2.003,.2)))*np.exp(-u*2.6)*np.minimum(1,u*60),t,g)
def heart(t,g): hit('body_hit',t,g,.42,.35); hit('body_hit',t+.17,g*.6,.40,.3); sub(t,g*.9,62,38,.3)
OF=1.86; OD=OF+1.9
# ---- he comes down out of the air
noise(0,T(.585),.42,240,1500,None,-.4,.2,.9); hit('claw_swing',T(.52),.34,.8); noise(T(.78),.42,.34,1500,300,None,-.1,.5)                       # his own weight carries him past
hit('body_hit',T(.86),.34,1.2,.25,.2); noise(T(1.02),T(1.18)-T(1.02)+.10,.46,400,1900,None,.5,-.2); noise(T(1.42),.34,.42,300,1200,None,.5,-.4); bed(X,'quake',T(1.52),T(1.80),.12,.03,.2,2.2); noise(T(1.94),.20,.40,500,2200,None,.2,-.1); noise(T(2.34),.18,.40,400,1700,None,.3,0)
noise(T(2.56),T(3.10)-T(2.56),.46,300,1100,None,.2,-.5,.8); hit('claw_swing',T(2.72),.36,.7); hit('body_hit',T(3.06),.9,.75,.4,-.35); hit('breath_scared',T(3.07),.22,1.3,.35,-.3); hit('body_hit',T(3.34),.40,1.1,.3,-.4); bed(X,'quake',T(3.34),T(3.62),.20,.02,.2,2.0)
hit('breath_scared',T(3.70),.18,1.0,.8); hit('body_hit',T(3.92),.16,2.0,.12); heart(T(4.02),.16)
for q in (4.34,4.44): hit('body_hit',T(q)+.005,.34,1.75,.12); noise(T(q),.10,.24,3800,700)                                                         # the same slap of skin, twice, as he remembers it
# ---- he runs. the feet get louder than the crowd
noise(T(5.30),T(5.60)-T(5.30),.34,260,900,None,-.6,-.1); noise(T(5.62),.13,.36,700,2400); noise(T(5.88),.13,.34,500,2000); noise(T(6.36),T(6.55)-T(6.36),.52,300,1500,None,-.3,.1)
bed(X,'quake',T(6.60),T(6.72),.05,.05,.02,2.4); hit('claw_swing',T(6.73),.30,1.1); noise(T(6.86),.26,.36,900,260,None,.1,-.3); noise(T(7.06),T(7.23)-T(7.06),.62,260,2300,None,-.4,.2,.7)
hit('fire_shot',T(7.24)+.02,.42,.7,.7,.1); bed(X,'flame_loop',T(7.24)+.1,T(8.9),.16,.05,.8,.62); fb=cut('burst_black',0,None,.55)[::-1]; place(X,lp(fb,1200),T(7.14)-len(fb)/SR+.30,.22,.1,.1,.05)
noise(T(7.40),T(7.84)-T(7.40),.40,900,300,None,.1,.5,.8); hit('body_hit',T(7.84),.44,.95,.4,.4); hit('rubble_settle',T(7.86),.26,1.5,.9,.4); bed(X,'quake',T(7.84),T(8.28),.24,.02,.3,2.0)
hit('breath_scared',T(8.46),.18,.95,.9); hit('body_hit',T(9.40),.14,2.0,.12,.1)
# ---- Thunderstep. wind leaves, a high thread of current climbs, the sky answers once
ring(T(10.46),.018,1760,2.2); bed(X,'arc_loop',T(10.5),T(11.05),.10,.5,.02,1.5); noise(T(10.2),T(11.04)-T(10.2),.16,220,1300,None,0,0,.8)
hit('bolt_big',T(11.05),1.0,1.05,2.0); hit('stone_charge',T(11.15),.5,1.1); sub(T(11.05),1.1,80,30,.8); bed(X,'arc_loop',T(11.05),T(11.75),.24,.02,.01,1.15); bed(X,'quake',T(11.08),T(11.75),.22,.1,.01,1.1); noise(T(11.3),T(11.75)-T(11.3),.32,180,2600,None,0,0,.5)
hit('thunderstep',T(11.76),.75,1.25,.5,-.3); noise(T(11.75),.20,.5,3200,500,None,.7,-.7)
ring(T(11.80),.030,2637,2.4); heart(T(11.94),.40); noise(T(12.02),.24,.10,900,400,None,.9,-.9); noise(T(12.26),.16,.5,500,2400,None,-.1,-.4); hit('thunderstep',T(12.39),.55,1.5,.4,-.2); heart(T(12.60),.36); heart(T(12.86),.30)
bed(X,'arc_loop',T(12.75),T(13.05),.08,.12,.01,.9); noise(T(13.02),T(13.095)-T(13.02),.5,200,3000,None,-.1,.1,.6)
noise(T(13.13),T(13.46)-T(13.13),.46,1800,500,None,-.3,.3,.8); noise(T(13.52),T(13.80)-T(13.52),.34,500,1300,None,0,.3); hit('body_hit',T(13.80),.44,.9,.4,.3); bed(X,'quake',T(13.80),T(14.27),.28,.02,.03,1.7); hit('claw_swing',T(13.86),.30,.6); bed(X,'arc_loop',T(13.2),T(15.2),.12,.02,1.0,1.0)
# ---- the pillar: crack, groan, collapse, stones settling
TS=T(14.28); hit('stone_glitch',TS+.10,.18,.7,.5); hit('rubble_settle',TS+.35,.30,.8,1.2); L0=C['lands']; bed(X,'quake',TS+.35,L0[0],.24,.5,.1,1.0)
hit('wall_explode',L0[0],.75,.8,2.0,.3,.8); hit('heavy_slam',L0[0],.75,.6,None,.3); hit('heavy_slam',L0[2],.5,.8,None,.35); sub(L0[0],1.3,60,28,.7); hit('rubble_settle',L0[0]+.35,.42,1.0,1.8,.2,1.0)
hit('body_hit',T(14.74+OF),.24,1.4,.2,.2); hit('rubble_settle',T(14.76+OF),.12,1.7,.5); hit('breath_scared',T(14.35+OF),.26,.95,1.0,.1)
for q in (15.02,15.14): hit('body_hit',T(q+OF),.20,1.5,.15,-.2)
crack(T(15.80+OF),.26,.02); hit('body_hit',T(15.80+OF),.52,1.55,.2); noise(T(15.80+OF)+.01,.12,.30,2400,700,None,.1,-.3)                                         # he slaps it away
hit('body_hit',T(16.80+OF),.24,1.4,.2,.2); hit('breath_scared',T(16.40+OF),.24,.9,1.0,.1)
hit('body_hit',T(16.50+OD),.52,1.6,.2); noise(T(16.50+OD),.12,.20,1500,600); hit('claw_swing',T(17.0+OD),.12,1.3); hit('body_hit',T(17.7+OD),.18,1.6,.15)
for q in (.2,.98,1.36,1.70,2.24,3.3,3.80,4.8,5.2,6.2,6.95,7.6,8.4,9.3,9.6,10.6,11.2,12.3,14.9,15.6,16.2+OF,16.65+OF,17.3+OF,17.3+OD,18.2+OD): hit('body_hit',T(q),.09,2.1,.12)              # cloth
def voc(i,t,g,frm=0,dur=.5,rate=1): a=trim(load(f'/mnt/project-files/hollow-mark/ep01/audio_in/dialogue/kae_effort_{i}.mp3')); a=a/np.abs(a).max(); a=resamp(a,rate)[int(frm*SR):][:int(dur*SR)]; place(V,hp(a,90),t,g,0,.01,.12)
voc(1,T(.20),.42,0,.42); voc(2,T(1.90),.30,0,.35); voc(4,T(2.62),.24,0,.35); voc(3,T(7.02),.52,0,.6); voc(5,T(13.16),.36,0,.4); voc(4,T(14.30),.30,0,.4,.92); voc(6,T(14.62+OF),.24,0,.5); voc(6,T(16.66+OF),.22,0,.5,.94)
bed(A,'crowd_cheer',0,T(.60),.20,.05,.05,.95); bed(A,'crowd_laugh',0,T(5.4),.05,.3,.6,.8); bed(A,'crowd_cheer',T(.9),T(2.46),.13,.2,.1,1.0); bed(A,'crowd_cheer',T(2.62),T(3.8),.22,.05,.5); bed(A,'crowd_cheer',T(5.4),T(6.56),.18,.3,.04,1.05); bed(A,'crowd_cheer',T(7.30),T(10.2),.44,.05,1.2,1.05); bed(A,'crowd_panic',T(11.1),T(11.75),.13,.05,.02); bed(A,'crowd_panic',T(13.15),T(15.4),.13,.05,.8,.95); bed(A,'crowd_cheer',T(17.4+OD),D,.44,.8,.4)
# ---------- score. Kael: three notes that climb and trip over themselves. Ren: one falling fifth, unhurried ----------
src=open('/root/hm/ep/score.py').read(); hd=src[:src.index('# ---- S1')]; tail=src[src.index('def write'):src.index("if __name__")]; _N=N; exec(hd+tail)
NN,PP,SW=n,perc,swell
def CC(i,t,d,ns,v): [NN(i,t,d,q,v) for q in ns.split()]
def KAEL(t,ins=('horn',),v=100,s=.15,tr=('D4','F4','A4'),last=.7):
    for i in ins: NN(i,t,s*.9,tr[0],v); NN(i,t+s,s*.9,tr[1],v+3); NN(i,t+2*s,last,tr[2],v+8)
def REN(t,ins=('harp',),v=62,d=.55,p=('A5','D5')):
    for i in ins: NN(i,t,d*.95,p[0],v); NN(i,t+d,d*2,p[1],v-4)
def DR(a,b,root,v=84,s=.1071,up=0):
    k=0; t=a
    while t<b-.02: NN('bass',t,s*.9,root if k%8<6 else root[:-1]+str(int(root[-1])+1),v+(k%4==0)*22); NN('vln',t,s*.8,(['D5','F5','A5','F5','Eb5','F5','A5','Bb5'] if not up else ['F5','A5','D6','A5','G5','Bb5','D6','Eb6'])[k%8],v-10+(k%4==0)*14); (k%8 in (0,3,6)) and NN('taiko',t,.3,'D2',v+24); (k%2==1) and PP(t,42,34); t+=s; k+=1
def HITC(q,ns,v,d=.24): CC('brass',T(q),d,ns,v)
# out of the air: his three notes, sure of themselves
CC('trem',0,T(.585),'D3 A3 D4',84); SW('trem',0,T(.585),70,124); NN('timp',0,.5,'D2',108); [NN('taiko',t,.25,'D2',86+i*9) for i,t in enumerate(T(.60)*z for z in (0,.24,.46,.63,.78,.90))]; ks=(T(.60)-.16)/3; KAEL(.05,('horn','tpt'),98,ks,last=ks*.95)
# a hand takes his wrist: the music stops, and two notes answer
REN(T(.60)+.09,('harp','slow'),70,.26)
DR(T(1.02),T(2.44),'D2',98); HITC(1.16,'D3 A3 D4',104); HITC(1.58,'F3 A3 D4',106); HITC(2.02,'G3 Bb3 D4',110)
# again: stop, two notes
REN(T(2.46)+.07,('harp','slow'),74,.22); CC('brass',T(3.06),.8,'G2 D3 Bb3',112); NN('timp',T(3.06),.7,'D2',118); PP(T(3.06),49,84)
# he looks at his wrist. his melody has only two of its notes
CC('slow',T(3.70),T(5.14)-T(3.70),'D3 F3 Ab3',52); NN('cello',T(3.72),1.0,'D2',60); NN('piano',T(3.86),.4,'D4',60); NN('piano',T(4.08),.7,'F4',62)
NN('harp',T(4.34),.12,'A5',92); NN('harp',T(4.44),.12,'A5',98); CC('trem',T(4.54),T(5.14)-T(4.54),'D4 F4',70); SW('trem',T(4.54),T(5.14),30,100); NN('piano',T(4.66),.8,'A4',78); NN('horn',T(4.66),.9,'A4',72)
DR(T(5.14),T(6.54),'D2',94,.1071,0); CC('trem',T(5.6),T(6.54)-T(5.6),'A4 D5',84); SW('trem',T(5.6),T(6.54),50,122); HITC(5.74,'D3 A3 D4',108); HITC(6.00,'F3 A3 D4',110)
# the same stop, the same first note from Ren. the second one never comes: Kael's three notes do
NN('harp',T(6.56)+.08,.3,'A5',80); q0=T(6.72)+.10; dq=(T(7.24)-q0)/3.0
for i,(a1,b1,v) in enumerate((('D3','D4',100),('F3','F4',108),('G#3','G#4',116))): NN('horn',q0+i*dq,dq*.9,b1,v); NN('brass',q0+i*dq,dq*.9,a1,v); NN('taiko',q0+i*dq,.3,'D2',v)
SW('trem',q0,T(7.24),60,126); CC('trem',q0,T(7.24)-q0,'D5 G#5',96)
HK=T(7.24); CC('brass',HK,1.1,'A2 A3 E4 A4',127); CC('choir',HK+.12,1.5,'D4 F4 A4 D5',108); NN('timp',HK,.6,'D2',127); PP(HK,49,118); NN('timp',T(7.84),.5,'A2',104); KAEL(T(7.90),('horn','tpt'),104,.17,('D5','F5','A5'),1.0)
# was that me. and the other one, looking at the hand he had not meant to use: his two notes the other way up
CC('slow',T(8.42),T(10.40)-T(8.42),'Bb2 F3 D4',56); NN('piano',T(9.36),.5,'D5',60); NN('piano',T(9.36)+.42,1.0,'A5',62); NN('harp',T(9.36)+.42,1.0,'A5',52); CC('slow',T(9.96),.5,'C3 G3 E4',58)
# the smile goes away
CC('trem',T(10.45),T(11.04)-T(10.45),'D4 Eb4',70); SW('trem',T(10.45),T(11.04),24,112)
CC('brass',T(11.05),.8,'D2 A2 D3 A3',122); CC('choir',T(11.05),T(11.74)-T(11.05),'D4 A4 D5',114); NN('timp',T(11.05),.8,'D2',126); PP(T(11.05),49,112); t=T(11.12); i=0
while t<T(11.73): NN('vln',t,.07,['D5','A5','D6','A5','F5','A5'][i%6],92+i); NN('taiko',t,.2,'D2',90+2*i) if i%3==0 else None; t+=.072; i+=1
# nothing. then a hand on his chest, and the two notes, finished
REN(T(12.52)+.06,('harp',),72,.30,('A4','D4')); CC('choir',T(12.70),T(13.03)-T(12.70),'D3 Eb3 A3',78); CC('trem',T(12.80),T(13.03)-T(12.80),'D5 Eb5',84)
KT=T(13.10); CC('brass',KT,T(14.27)-KT,'D2 A2 D3 F3 A3',124); CC('choir',KT,T(14.27)-KT,'D4 F4 A4 D5',112); NN('timp',KT,1,'D2',127); PP(KT,49,120); REN(KT+.30,('horn','tpt','vln'),112,.34,('A4','D4'))
CC('brass',TS,1.0,'Bb1 F2 D3',116); NN('timp',TS,1,'Bb1',122); NN('taiko',TS,.6,'D2',122)
CC('slow',TS+.9,T(15.0+OF)-TS-.9,'D3 F3 A3',50); NN('cello',TS+1.0,1.4,'D2',52); NN('piano',T(14.2+OF),.4,'D4',56); NN('piano',T(14.2+OF)+.30,.6,'F4',52)
# a hand: his fifth. a no: the chord goes sour under it
a0=T(15.04+OF); CC('slow',a0,T(15.78+OF)-a0,'Bb2 F3 D4',56); REN(a0+.10,('piano',),64,.30); n0=T(15.80+OF); CC('cello',n0,.9,'D2 Ab2',84); NN('timp',n0,.4,'D2',70); CC('slow',n0+.25,T(17.0+OF)-n0-.25,'D3 F3 Ab3',46); NN('piano',T(16.34+OF),.3,'D4',52)
# the hand is still there
b0=T(17.02+OF); CC('slow',b0,T(17.66+OF)-b0,'Bb2 F3 D4',62); REN(b0+.10,('piano','harp'),68,.40); c1=T(17.66+OF); CC('slow',c1,T(16.44+OD)-c1,'C3 G3 E4',74); KAEL(c1+.18,('piano',),64,.18,('D4','E4','G4'),.4)
c0=T(16.50+OD); CC('slow',c0,D-c0,'D3 A3 F#4',92); CC('choir',c0,D-c0,'D4 F#4 A4',68); NN('timp',c0,.9,'D2',82); KAEL(c0+.12,('horn','piano','vln'),84,.22,('D5','F#5','A5'),1.4); REN(T(17.84+OD)+.1,('harp','cello','piano'),74,.46,('A4','D4'))
write('/tmp/duel5_score.wav'); N=_N; M,_=sf.read('/tmp/duel5_score.wav'); M=np.pad(M,((0,max(0,N-len(M))),(0,0)))[:N]
M=M/np.abs(M).max()*.62; q=int(.05*SR); env=np.sqrt(np.maximum(0,fftconvolve((M**2).mean(1),np.ones(int(.6*SR))/int(.6*SR),'same')))[::q]+1e-6; gn=np.clip((10**(-19/20)/env)**.5,.5,4); M=M*np.interp(np.arange(N),np.arange(len(gn))*q,gn)[:,None]
g=np.ones(N); gc=np.ones(N)
def mute(G,a,b,lo=0,fi=.02,fo=.05): i,j=int(a*SR),int(b*SR); G[i:j]*=lo; f=int(fi*SR); G[max(0,i-f):i]*=np.linspace(1,lo,f); f=int(fo*SR); G[j:j+f]*=np.linspace(lo,1,f)[:len(G[j:j+f])]
mute(g,T(.60)-.012,T(.60)+.08); mute(gc,T(.60),T(1.0),.35); mute(g,T(2.46)-.012,T(2.46)+.06); mute(gc,T(3.7),T(5.1),.3); mute(g,T(6.56)-.012,T(6.56)+.07); mute(gc,T(6.56),T(7.28),0); mute(g,HK+.04,HK+.12,.4)
mute(gc,T(9.4),T(11.05),.25); mute(g,T(11.75),T(12.52)+.04); mute(gc,T(11.75),T(13.10),0); mute(g,T(13.035),KT-.004); mute(g,KT+.02,KT+.26,.15); mute(g,n0-.02,n0+.06)
duck=np.ones(N)
for a,b in ((T(.60),T(3.4)),(T(5.6),T(7.3))): i,j=int(a*SR),int(b*SR); duck[i:j]=.72
duck=np.convolve(duck,np.ones(4800)/4800,'same'); M=hp(M,38)*(g*duck)[:,None]; A=(A+wet(A)*.4)*gc[:,None]; X=hp(hp(X+wet(X)*.35,30),30); V=V+wet(V)*.25
x=M*1.05+np.tanh(X*.8)/.8*.42+A*.62+V*.62; x=np.tanh(x*1.1)/1.1; x[-int(.45*SR):]*=np.linspace(1,0,int(.45*SR))[:,None]; master(x,'/tmp/duel5.wav')
for nm,a in (('effects',X*.42),('crowd',A*.6),('music',M*1.05),('voice',V*.62)): print(nm,round(rms(a),1)); sf.write(f'/tmp/d5stem_{nm}.wav',a.astype(np.float32),SR)
