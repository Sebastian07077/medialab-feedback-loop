# Sound for a fight made with the combat engine. Impacts come from the engine's own cue list, so sound cannot drift from the picture.
import sys, json, random, subprocess; sys.path[:0]=['/root/hm','/root/hm/ep']; from au import *
from scipy.signal import butter,sosfilt,fftconvolve
SH=.25; C=json.load(open('/tmp/cues_full.json')); D=C['dur']; ST=dict((round(a,2),b) for a,b in C['story']); T=lambda s: ST[s]
N=int(D*SR); Z=lambda:np.zeros((N,2)); lp=lambda a,f:sosfilt(butter(2,f,'low',fs=SR,output='sos'),a,axis=0); hp=lambda a,f:sosfilt(butter(2,f,'high',fs=SR,output='sos'),a,axis=0)
rng=np.random.default_rng(3); IR=np.stack([lp(rng.normal(size=int(1.6*SR))*np.exp(-np.arange(int(1.6*SR))/SR*4.6),5000) for _ in 'LR'],1)*.03; wet=lambda x:np.stack([fftconvolve(x[:,k],IR[:,k])[:N] for k in (0,1)],1)
X,A,V=Z(),Z(),Z()
def hit(n,t,g,rate=1,dur=None,pan=0,fout=.2,B=None): a,q=peak(n,t,dur,rate); place(X if B is None else B,a,q,g,pan,0,fout)
def bed(B,n,t0,t1,g,fin=.3,fout=.5,rate=1,frm=0):
    a=cut(n,frm,None,rate); L=int((t1-t0)*SR); o=np.zeros(L); i=0; f=int(.25*SR); w=np.ones(len(a)); w[:f]=np.linspace(0,1,f); w[-f:]=np.linspace(1,0,f)
    while i<L: k=min(len(a),L-i); o[i:i+k]+=(a*w)[:k]; i+=len(a)-f
    place(B,o,t0,g,0,fin,fout)
def sub(t,g,f0=70,f1=34,d=.5): u=np.arange(int(d*SR))/SR; a=np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-u*14))/SR)*np.exp(-u*7); place(X,a,t,g)   # weight you feel more than hear
def crack(t,g,d=.03,f=1800): a=rng.normal(size=int(d*SR))*np.exp(-np.arange(int(d*SR))/SR*150); place(X,hp(a,f)*.5+lp(a,900)*1.1,t,g,0,0,.01)   # the hard edge of a hit, exactly on the contact frame
CRK={'block':.28,'light':.3,'medium':.42,'heavy':.55,'super':.7,'slam':.35}
LAY={'whiff':0,'block':.25,'light':.3,'medium':.6,'heavy':.9,'super':1.3,'slam':.8,'step':0,'ignite':.7,'dash':0}
for c in C['cues']:
    pan=max(-.5,min(.5,(c.get('x') or 0)*.12))
    for n,g,r in c['sfx']: hit(n,c['t'],g*.8,r,1.9 if n=='bolt_big' else None,pan,.5)
    if c['prof'] in CRK: crack(c['t'],CRK[c['prof']])
    if LAY[c['prof']]: sub(c['t'],LAY[c['prof']]*.75)
# movement: whooshes before each blow, cloth, feet, breath
for t,r,g in ((2.18,1.6,.22),(3.28,1.5,.22),(4.0,1.15,.34),(5.98,1.7,.2),(6.48,1.4,.26),(7.03,1.3,.32),(11.10,.9,.4)): hit('claw_swing',t,g,r)
for t in (1.86,2.06,2.62,6.2,6.36,6.52,7.3,7.5): hit('body_hit',t,.10,1.9,.14)
hit('rubble_settle',T(4.02)+.15,.22,1.4,1.0); bed(X,'quake',T(4.02)+.02,T(4.86)-.2,.16,.02,.4,1.9)                     # boots grinding across stone
for t in (.02,.52,4.95,5.45): hit('body_hit',t,.30,.42,.35); hit('body_hit',t+.17,.18,.40,.3)                                            # heartbeat
hit('stone_glitch',.36,.10,1.8,.3)
bed(X,'arc_loop',T(8.42)+.05,T(9.95),.16,.5,.05); bed(X,'arc_loop',T(9.1),T(9.95),.18,.02,.05,1.2); bed(X,'arc_loop',T(10.18)+.1,T(12.5),.13,.02,1.4); bed(X,'quake',T(8.42)+.3,T(9.1)+.3,.14,.4,.4,1.3)
hit('breath_scared',5.35,.14,1.0,.8); hit('breath_scared',13.47,.20,.95,1.2); hit('body_hit',T(14.24),.42,1.5,.2); hit('claw_swing',T(14.62)+.15,.10,1.3)
bed(X,'quake',T(10.98)+.35,T(10.98)+.95,.14,.02,.5,1.8)
# effort of the body: existing recordings of Kael's strain, no words
def voc(i,t,g,frm=0,dur=.5,rate=1): a=trim(load(f'/mnt/project-files/hollow-mark/ep01/audio_in/dialogue/kae_effort_{i}.mp3')); a=a/np.abs(a).max(); a=resamp(a,rate)[int(frm*SR):][:int(dur*SR)]; place(V,hp(a,90),t,g,0,.01,.12)
voc(1,2.10,.30,0,.42); voc(3,6.86,.42,0,.6)
# arena: the crowd murmurs, gasps, holds its breath, then breaks
bed(A,'crowd_laugh',0,T(6.76),.05,.3,.3,.8); bed(A,'crowd_cheer',4.15,5.6,.18,.05,.9); bed(A,'crowd_cheer',T(6.76)+.22,T(8.42),.34,.04,1.0,1.05); bed(A,'crowd_panic',T(9.1)+.05,T(9.95),.12,.05,.1); bed(A,'crowd_cheer',T(10.98)+.2,T(12.5),.12,.4,1.0,.9); bed(A,'crowd_cheer',T(14.62),D,.42,.9,.5)
# ---------- score, written as notes for this fight ----------
src=open('/root/hm/ep/score.py').read(); head=src[:src.index('# ---- S1')]; tail=src[src.index('def write'):src.index("if __name__")]; _N=N; exec(head+tail)
sh=lambda t: t+SH if t>=12 else t+.41 if t>9.9 else t+.143 if t>7 else t+.028 if t>3.3 else t
_n,_c,_p=n,chord,perc
def n(i,t,d,p,v=80): _n(i,sh(t),d,p,v)
def perc(t,p,v): _p(sh(t),p,v)
chord('trem',.02,1.0,'D3 A3 Eb4',60); swell('trem',.02,1.0,30,90); n('cello',.36,.65,'D2',70); n('timp',.36,.6,'D2',74)
n('harp',1.05,.5,'A5',52); n('harp',1.2,.5,'E5',50); n('harp',1.35,.6,'D5',52)                                              # Ren: two fingers, come on
def drive(a,b,root,v=84,s=.1125):
    k=0; t=a
    while t<b: n('bass',t,s*.9,root if k%8<6 else root[:-1]+str(int(root[-1])+1),v+(k%4==0)*22); n('vln',t,s*.8,['D5','F5','A5','F5','Eb5','F5','A5','Bb5'][k%8],v-10+(k%4==0)*14); (k%8 in (0,3,6)) and n('taiko',t,.3,'D2',v+24); (k%2==1) and perc(t,42,34); t+=s; k+=1
drive(1.72,3.36,'D2'); drive(3.48,4.10,'F2',90)
for t,p in ((1.72,'D3 A3 D4'),(2.30,'F3 A3 D4'),(3.387,'Bb2 F3 Bb3')): chord('brass',t,.34,p,88)
chord('brass',4.123,.9,'G2 D3 Bb3',104); perc(4.123,49,86); chord('slow',4.3,1.7,'D3 F3 A3',46); n('cello',5.0,1.1,'D2',52)
drive(5.90,6.98,'D2',96); chord('horn',5.90,.4,'A3',80); chord('horn',6.5,.42,'C4',90)
chord('brass',7.24,1.1,'D3 A3 D4 F4',112); chord('choir',7.24,1.2,'D4 F4 A4',88); n('timp',7.24,.8,'D2',116); perc(7.24,49,104)                       # he landed one
for t,p in ((7.30,'D4'),(7.52,'F4'),(7.74,'A4')): n('horn',t,.3 if p!='A4' else .7,p,100); n('tpt',t,.28 if p!='A4' else .6,p,74)
chord('slow',8.25,.9,'Bb2 F3 D4',44); n('harp',8.55,.6,'D5',50); n('harp',8.72,.6,'A5',54)
chord('trem',8.95,.75,'D4 Eb4 A4',80); swell('trem',8.95,9.66,30,120); n('timp',9.2,.5,'D2',70); n('timp',9.42,.3,'D2',90)
chord('brass',9.67,.85,'D3 A3 D4 A4',120); chord('choir',9.67,.85,'D4 A4 D5',104); n('timp',9.67,.8,'D2',124); perc(9.67,49,112); [n('vln',9.70+i*.075,.07,['D5','A5','D6','A5'][i%4],96) for i in range(10)]; [n('taiko',9.67+i*.225,.3,'D2',112) for i in range(4)]
chord('brass',10.96,1.3,'D2 A2 D3 F3',116); chord('choir',10.96,1.4,'D4 F4 A4',80); n('timp',10.96,1,'D2',124); perc(10.96,49,110); n('taiko',12.0,.6,'D2',118)
chord('slow',12.2,1.6,'D3 F3 A3',44); n('cello',12.5,1.2,'D2',48)
for t,p in ((13.62,'D4'),(13.95,'F4'),(14.25,'E4')): n('piano',t,.8,p,58)
chord('slow',14.36,1.3,'Bb2 F3 D4',56); chord('slow',15.68,.95,'C3 G3 E4',66); chord('slow',16.5,.9,'D3 A3 F#4',78); chord('choir',16.5,.9,'D4 F#4 A4',54)
for t,p in ((14.45,'A4'),(14.85,'G4'),(15.3,'Bb4'),(15.7,'A4'),(16.1,'C5'),(16.5,'D5')): n('piano',t,.9,p,66); n('horn',t,.42,p,46) if t>15.5 else None
n('harp',16.52,.8,'F#5',52); n('harp',16.66,.7,'A5',52); n('timp',16.5,.8,'D2',64)
write('/tmp/duel_score.wav'); N=_N; M,_=sf.read('/tmp/duel_score.wav'); M=np.pad(M,((0,max(0,N-len(M))),(0,0)))[:N]; M=M/np.abs(M).max()*.62; q=int(.05*SR); env=np.sqrt(np.maximum(0,fftconvolve((M**2).mean(1),np.ones(int(.6*SR))/int(.6*SR),'same')))[::q]+1e-6; gn=np.clip((10**(-19/20)/env)**.5,.5,5); M=M*np.interp(np.arange(N),np.arange(len(gn))*q,gn)[:,None]
g=np.ones(N)
for a,b in ((7.16,7.37),(10.95,11.38)): i,j=int(a*SR),int(b*SR); g[i:j]=0; f=int(.03*SR); g[max(0,i-f):i]=np.linspace(1,0,f)      # time stops, so does the music
M=hp(M,38)*g[:,None]; A=(A+wet(A)*.4)*(.35+.65*g[:,None]); X=X+wet(X)*.35; V=V+wet(V)*.25
x=M*.62+np.tanh(X*.8)/.8*.50+A*.6+V*.55; x=np.tanh(x*1.1)/1.1; x[-int(.35*SR):]*=np.linspace(1,0,int(.35*SR))[:,None]; master(x,'/tmp/duel.wav')
for nm,a in (('effects',X*.5),('crowd',A*.6),('music',M*.62),('voice',V*.55)): print(nm,round(rms(a),1)); sf.write(f'/tmp/dstem_{nm}.wav',a.astype(np.float32),SR)
# the plain test: only bodies, no score, no crowd, no lightning
