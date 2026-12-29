# Sound for a fight made with the combat engine. Impacts come from the engine's own cue list, so sound cannot drift from the picture.
import sys, json, random, subprocess; sys.path[:0]=['/root/hm','/root/hm/ep']; from au import *
from scipy.signal import butter,sosfilt,fftconvolve
C=json.load(open('/tmp/cues4.json')); D=C['dur']; ST=sorted((float(a),b) for a,b in C['story'].items()); T=lambda s: float(np.interp(s,[q[0] for q in ST],[q[1] for q in ST]))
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
CRK={'block':.28,'light':.3,'medium':.42,'heavy':.55,'super':.7,'slam':.35}
LAY={'pull':0,'whiff':0,'block':.25,'light':.3,'medium':.6,'heavy':.9,'super':1.3,'slam':.8,'step':0,'ignite':.7,'dash':.5,'foot':0}
for c in C['cues']:
    pan=max(-.5,min(.5,(c.get('x') or 0)*.12))
    for n,g,r in c['sfx']: hit(n,c['t'],g*.8,r,1.9 if n=='bolt_big' else None,pan,.5)
    if c['prof'] in CRK: crack(c['t'],CRK[c['prof']])
    if LAY[c['prof']]: sub(c['t'],LAY[c['prof']]*.75)


rn=random.Random(4); teleport=T(11.75),T(13.42)
for c in C['cues']:                                                              # footsteps come from the motion itself, harder when the body moves faster
    if c['prof']=='foot' and c['v']>.6 and not (c['who']=='n' and teleport[0]-1<c['t']<teleport[1]+1): p=max(-.5,min(.5,c['x']*.05)); hit('body_hit',c['t'],min(.36,.07+.05*c['v']),1.75+rn.random()*.5,.13,p,.05)
def noise(t,d,g,f0,f1,B=None,pan0=0,pan1=0,pw=1.6):                             # air: a band of noise whose pitch and place move with the limb or body
    n0=int(d*SR); u=np.arange(n0)/n0; w=rng.normal(size=n0); y=np.zeros(n0); z1=z2=0.; f=f0*(f1/f0)**u; k=2*np.sin(np.pi*np.minimum(f,7000)/SR); lo=ba=0.
    for i in range(n0): lo+=k[i]*ba; hh=w[i]-lo-.7*ba; ba+=k[i]*hh; y[i]=ba
    e=np.sin(np.pi*u**.6)**pw; y=y/np.abs(y).max()*e; p=pan0+(pan1-pan0)*u; b=X if B is None else B; i=int(t*SR); m=min(n0,N-i); b[i:i+m,0]+=(y*g*.5*np.cos((p+1)*np.pi/4)*1.4)[:m]; b[i:i+m,1]+=(y*g*.5*np.sin((p+1)*np.pi/4)*1.4)[:m]
def ring(t,g,f,d=1.6): u=np.arange(int(d*SR))/SR; place(X,sum(np.sin(2*np.pi*f*q*u)*w for q,w in ((1,1),(1.501,.35),(2.003,.2)))*np.exp(-u*2.6)*np.minimum(1,u*60),t,g)
def heart(t,g): hit('body_hit',t,g,.42,.35); hit('body_hit',t+.17,g*.6,.40,.3); sub(t,g*.9,62,38,.3)
# ---- the hook
bed(X,'quake',0,T(.95),.10,.05,.1,2.0); noise(T(.80),T(1.04)-T(.80),.55,300,1900,None,-.2,.3); noise(T(1.0),.55,.34,1400,260,None,.2,.5,1.1)          # the fist passes his ear, slowly
hit('body_hit',T(1.62),.30,.9,.3,.2); bed(X,'quake',T(1.62),T(2.12),.24,.02,.3,1.9); hit('rubble_settle',T(1.66),.26,1.4,.8,.3)
for st,r,g in ((2.36,1.4,.30),(2.62,1.6,.26),(2.88,1.3,.32),(3.30,1.0,.42)): hit('claw_swing',T(st),g,r)
noise(T(3.22),.32,.42,260,1500,None,.4,-.5)
# ---- the punch that does not arrive: one gust, then nothing
noise(T(3.60),.16,.5,500,2600); noise(T(3.74),.75,.42,1500,180,None,-.1,.6,1.0); ring(T(3.76),.035,1318,1.2)
bed(X,'quake',T(4.54),T(5.05),.26,.02,.4,1.9); hit('rubble_settle',T(4.56),.30,1.3,1.0,.3)
# ---- Kael's flame: breath played backwards, low, uneven. it never sounds like Ren
fb=cut('burst_black',0,None,.55)[::-1]; place(X,lp(fb,1400),T(6.02)-len(fb)/SR+.15,.50,.1,.1,.08); bed(X,'flame_loop',T(5.6),T(7.9),.22,.35,.6,.62); bed(X,'hollow_roar',T(5.75),T(6.25),.12,.2,.2,.8)
heart(T(5.30),.24); heart(T(5.72),.30)
for st,r,g in ((6.60,.8,.24),(6.90,1.8,.30),(7.06,1.3,.32),(7.30,1.3,.32),(7.63,.9,.44)): hit('claw_swing',T(st),g,r)
hit('fire_shot',T(7.70),.40,.7,.7); noise(T(7.94),.55,.30,300,900,None,0,-.4); hit('body_hit',T(8.44),.42,.9,.4,-.3); hit('rubble_settle',T(8.46),.28,1.5,.9,-.3); bed(X,'quake',T(8.44),T(9.0),.22,.02,.35,2.0)
hit('breath_scared',T(8.80),.16,1.0,.8,.2)
# ---- Thunderstep. wind leaves, a high thread of current climbs, the sky answers once
bed(A,'crowd_laugh',0,T(5.2),.05,.3,.6,.8); ring(T(10.30),.018,1760,2.2); bed(X,'arc_loop',T(10.35),T(10.89),.10,.5,.02,1.5); noise(T(10.05),T(10.88)-T(10.05),.16,220,1300,None,0,0,.8)
hit('bolt_big',T(10.89),1.0,1.05,2.0); hit('stone_charge',T(11.0),.5,1.1); sub(T(10.89),1.1,80,30,.8); bed(X,'arc_loop',T(10.89),T(11.75),.24,.02,.01,1.15); bed(X,'quake',T(10.95),T(11.75),.22,.1,.01,1.1); noise(T(11.2),T(11.75)-T(11.2),.32,180,2600,None,0,0,.5)
hit('thunderstep',T(11.76),.75,1.25,.5,-.3); noise(T(11.75),.20,.5,3200,500,None,-.7,.7)
ring(T(11.80),.030,2637,2.4); heart(T(12.02),.40); heart(T(12.40),.34); noise(T(12.02),.30,.10,900,400,None,-.9,.9)                              # only his own heart, and something passing behind it
bed(X,'arc_loop',T(12.5),T(12.90),.07,.1,.01,.9); hit('claw_swing',T(12.90),.45,.8); hit('thunderstep',T(12.91),.6,1.5,.4,.3); hit('wall_explode',T(12.945),.22,2.2,.4,.2)
noise(T(13.12),T(13.41)-T(13.12),.55,160,3000,None,-.1,.1,.6); hit('breath_scared',T(13.16),.20,1.25,.4)
bed(X,'quake',T(13.46),T(14.28),.20,.02,.03,1.6); noise(T(13.50),T(14.29)-T(13.50),.42,900,2400,None,-.6,.7,.7); bed(X,'arc_loop',T(13.46),T(15.6),.13,.02,1.0,1.0)
# ---- the pillar: crack, groan, collapse, stones settling
TS=T(14.30); hit('wall_explode',TS+.03,.55,1.1,1.2,.1); hit('stone_glitch',TS+.10,.18,.7,.5); hit('rubble_settle',TS+.35,.30,.8,1.2); L0=C['lands']; bed(X,'quake',TS+.35,L0[0],.24,.5,.1,1.0)
hit('wall_explode',L0[0],.75,.8,2.0,.3,.8); hit('heavy_slam',L0[0],.75,.6,None,.3); hit('heavy_slam',L0[2],.5,.8,None,.35); sub(L0[0],1.3,60,28,.7); hit('rubble_settle',L0[0]+.35,.42,1.0,1.8,.2,1.0)
hit('body_hit',T(16.60),.24,1.4,.2,.2); hit('rubble_settle',T(16.62),.12,1.7,.5); hit('breath_scared',T(16.2),.26,.95,1.0,.1)
for q in (17.25,17.45,17.65): hit('body_hit',T(q),.22,1.5,.15,-.2)                                                                             # his steps, walking, not fighting
hit('body_hit',T(16.62+1.88),.48,1.5,.2); hit('claw_swing',T(17.1+1.88),.10,1.3); hit('body_hit',T(17.9+1.88),.18,1.6,.15)
for q in (.9,1.3,2.0,2.35,3.2,3.6,4.45,6.0,6.6,7.0,7.5,8.0,8.8,11.15,12.0,13.3,16.4,16.65,18.9,19.4): hit('body_hit',T(q),.09,2.1,.12)              # cloth
def voc(i,t,g,frm=0,dur=.5,rate=1): a=trim(load(f'/mnt/project-files/hollow-mark/ep01/audio_in/dialogue/kae_effort_{i}.mp3')); a=a/np.abs(a).max(); a=resamp(a,rate)[int(frm*SR):][:int(dur*SR)]; place(V,hp(a,90),t,g,0,.01,.12)
voc(1,T(.84),.42,0,.42); voc(2,T(3.18),.30,0,.4); voc(3,T(7.56),.50,0,.6); voc(4,T(4.51),.26,0,.4); voc(5,T(12.84),.36,0,.4); voc(6,T(16.50),.24,0,.5)
bed(A,'crowd_cheer',0,T(1.0),.16,.1,.1,.95); bed(A,'crowd_cheer',T(3.3),T(3.7),.16,.05,.05); bed(A,'crowd_cheer',T(4.5),T(5.6),.22,.05,.6); bed(A,'crowd_cheer',T(7.72),T(9.9),.42,.04,1.0,1.05); bed(A,'crowd_panic',T(10.95),T(11.75),.13,.05,.02); bed(A,'crowd_panic',T(13.5),T(15.6),.13,.05,.8,.95); bed(A,'crowd_cheer',T(18.9),D,.46,.8,.4)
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
# he runs
CC('trem',0,T(.98),'D3 A3 D4',72); SW('trem',0,T(.98),56,122); NN('timp',0,.5,'D2',100); [NN('taiko',t,.25,'D2',78+i*9) for i,t in enumerate((0,.27,.52,.72,.86,.96))]; KAEL(.30,('horn','tpt'),86,.17,last=.35)
# a finger is enough: his two notes, nothing else
REN(T(1.06),('harp','slow'),64,.42)
NN('timp',T(1.62),.5,'D2',92); CC('cello',T(1.7),T(2.28)-T(1.7),'D2 A2',70); SW('trem',T(1.95),T(2.31),40,116); CC('trem',T(1.95),T(2.31)-T(1.95),'D4 Eb4',80)
DR(T(2.31),T(3.60),'D2',96); HITC(2.42,'D3 A3 D4',102); HITC(2.68,'F3 A3 D4',104); HITC(2.94,'G3 Bb3 D4',108); HITC(3.36,'A3 C4 E4',110,.3)
REN(T(3.84),('harp',),58,.40,('E6','A5'))                                                                                                      # he could have
CC('brass',T(4.50),.9,'G2 D3 Bb3',118); PP(T(4.50),49,96); NN('timp',T(4.50),.8,'D2',120)
CC('slow',T(5.15),T(6.2)-T(5.15),'D3 F3 Ab3',56); NN('cello',T(5.2),.9,'D2',62); KAEL(T(5.28),('cello',),84,.26,('D3','F3','Ab3'),.5)
# the same punch again
DR(T(6.24),T(6.90),'D2',102); SW('trem',T(6.4),T(6.90),50,122); CC('trem',T(6.4),T(6.9)-T(6.4),'A4 Bb4',90)
# three blows are his three notes
for q,ns,v in ((7.10,'D2 D3 A3 D4',114),(7.34,'F2 F3 C4 F4',118),(7.70,'A2 A3 E4 A4',126)): CC('brass',T(q),.30 if q<7.5 else 1.0,ns,v); NN('timp',T(q),.4,'D2',v)
DR(T(7.10),T(7.66),'D2',90,.1071,1); CC('choir',T(7.72)+.2,1.3,'D4 F4 A4 D5',104); PP(T(7.70)+.2,49,112); KAEL(T(7.96),('horn','tpt'),108,.16,('D4','F4','A4'),.9)
# friends, for a moment
CC('slow',T(9.0),T(10.3)-T(9.0),'Bb2 F3 D4',54); REN(T(9.55),('harp','piano'),60,.42); KAEL(T(8.9),('piano',),52,.2,('D5','F5','A5'),.6)
# the smile goes away
CC('trem',T(10.35),T(10.88)-T(10.35),'D4 Eb4',70); SW('trem',T(10.35),T(10.88),24,112)
CC('brass',T(10.89),.8,'D2 A2 D3 A3',122); CC('choir',T(10.89),T(11.74)-T(10.89),'D4 A4 D5',114); NN('timp',T(10.89),.8,'D2',126); PP(T(10.89),49,112); t=T(10.98); i=0
while t<T(11.73): NN('vln',t,.07,['D5','A5','D6','A5','F5','A5'][i%6],92+i); NN('taiko',t,.2,'D2',90+2*i) if i%3==0 else None; t+=.072; i+=1
CC('trem',T(11.2),T(11.74)-T(11.2),'A4 D5 A5',100); SW('trem',T(11.2),T(11.74),60,126)
# nothing. then: behind him
CC('choir',T(12.48),T(12.9)-T(12.48),'D3 Eb3 A3',74); REN(T(12.50),('harp',),70,.34,('A4','D4')); CC('trem',T(12.6),T(12.92)-T(12.6),'D5 Eb5',84); PP(T(12.94),49,84); NN('timp',T(12.94),.4,'D2',100)
KT=T(13.42); CC('brass',KT,T(14.28)-KT,'D2 A2 D3 F3 A3',124); CC('choir',KT,T(14.28)-KT,'D4 F4 A4 D5',112); NN('timp',KT,1,'D2',127); PP(KT,49,120); REN(KT+.28,('horn','tpt','vln'),112,.34,('A4','D4'))
CC('brass',TS,1.0,'Bb1 F2 D3',116); NN('timp',TS,1,'Bb1',122); NN('taiko',TS,.6,'D2',122)
CC('slow',TS+.9,T(17.1)-TS-.9,'D3 F3 A3',50); KAEL(T(16.02),('piano',),56,.30,('D4','F4','A4'),.7); NN('cello',TS+1.0,1.4,'D2',52)
# a hand: his fifth, and Kael's three notes over it, for the first time in the same key
a0=T(17.25); CC('slow',a0,T(18.35)-a0,'Bb2 F3 D4',58); REN(a0+.15,('piano','harp'),66,.45); b0=T(18.36); CC('slow',b0,T(19.25)-b0,'C3 G3 E4',72); c0=T(19.28); CC('slow',c0,D-c0,'D3 A3 F#4',90); CC('choir',c0,D-c0,'D4 F#4 A4',66)
KAEL(b0+.25,('horn','piano'),70,.22,('D4','E4','G4'),.4); KAEL(c0+.10,('horn','piano','vln'),82,.22,('D5','F#5','A5'),1.6); REN(c0+.76,('harp','cello'),70,.42,('A4','D4')); NN('timp',c0,.9,'D2',78)
write('/tmp/duel4_score.wav'); N=_N; M,_=sf.read('/tmp/duel4_score.wav'); M=np.pad(M,((0,max(0,N-len(M))),(0,0)))[:N]
M=M/np.abs(M).max()*.62; q=int(.05*SR); env=np.sqrt(np.maximum(0,fftconvolve((M**2).mean(1),np.ones(int(.6*SR))/int(.6*SR),'same')))[::q]+1e-6; gn=np.clip((10**(-19/20)/env)**.5,.5,4); M=M*np.interp(np.arange(N),np.arange(len(gn))*q,gn)[:,None]
g=np.ones(N); gc=np.ones(N)
def mute(G,a,b,lo=0,fi=.02,fo=.05): i,j=int(a*SR),int(b*SR); G[i:j]*=lo; f=int(fi*SR); G[max(0,i-f):i]*=np.linspace(1,lo,f); f=int(fo*SR); G[j:j+f]*=np.linspace(lo,1,f)[:len(G[j:j+f])]
mute(g,T(1.0),T(1.05)); mute(g,T(3.62),T(3.83)); mute(gc,T(3.62),T(4.49),.12); mute(g,T(6.90),T(7.09)-.01); mute(g,T(7.70)+.02,T(7.70)+.19); mute(gc,T(9.6),T(10.88),.25); mute(g,T(11.75),T(12.47)); mute(gc,T(11.75),T(13.42),0); mute(g,T(13.0),T(13.415)); mute(g,KT+.02,KT+.24,.15)
M=hp(M,38)*g[:,None]; A=(A+wet(A)*.4)*gc[:,None]; X=hp(hp(X+wet(X)*.35,30),30); V=V+wet(V)*.25
x=M*1.05+np.tanh(X*.8)/.8*.42+A*.62+V*.62; x=np.tanh(x*1.1)/1.1; x[-int(.45*SR):]*=np.linspace(1,0,int(.45*SR))[:,None]; master(x,'/tmp/duel4.wav')
for nm,a in (('effects',X*.42),('crowd',A*.6),('music',M*1.05),('voice',V*.62)): print(nm,round(rms(a),1)); sf.write(f'/tmp/d4stem_{nm}.wav',a.astype(np.float32),SR)
