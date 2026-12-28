import json as _j
_C=_j.load(open('/root/hm/eng/timeline2.json'))['cuts']
def mp(t):
    "old second -> new second, None if that moment was cut"
    for c in _C:
        L=(c['b']-c['a'])*c['r']
        if c['o']-.02<=t<c['o']+L: return c['a']+(t-c['o'])/c['r']
    return None
def near(t):
    r=mp(t)
    if r is not None: return r
    best=min((c for c in _C if c['o']<100),key=lambda c:min(abs(t-c['o']),abs(t-c['o']-(c['b']-c['a'])*c['r'])))
    return best['a'] if t<best['o'] else best['b']
RAW=False
# Original score for Episode 1. Everything is written here as notes, in seconds. Themes: KAEL (uncertain, then whole), REN, REMNANT, VOSS, LOSS.
import mido, subprocess, sys, random
random.seed(4)
P={'piano':0,'vln':40,'cello':42,'trem':44,'pizz':45,'harp':46,'timp':47,'slow':49,'choir':52,'tbn':57,'horn':60,'brass':61,'bass':43,'taiko':116,'bell':14,'pad':95,'revcym':119,'tpt':56}
CH={}; ev=[]
N={n:i for i,n in enumerate(['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'])}
def m(s): return 12*(int(s[-1])+1)+N[s[:-1].replace('Bb','A#').replace('Eb','D#').replace('Ab','G#').replace('Gb','F#').replace('Db','C#')]
def ch(i):
    if i not in CH: c=len(CH); c=c+1 if c>=9 else c; CH[i]=c; assert c<16,i
    return CH[i]
def n(i,t,d,p,v=80):
    t=t if RAW else mp(t)
    if t is None: return
    c=ch(i); p=m(p) if isinstance(p,str) else p; t+=random.uniform(-.006,.006) if t>.05 else 0; ev.append((t,1,c,p,v)); ev.append((t+d,0,c,p,0))
def chord(i,t,d,ps,v=80):
    for p in ps.split(): n(i,t,d,p,v)
def swell(i,t0,t1,a,b,k=20):
    t0,t1=(t0,t1) if RAW else (near(t0),near(t1))
    if t1<=t0: return
    for q in range(k+1): ev.append((t0+(t1-t0)*q/k,2,ch(i),11,int(a+(b-a)*q/k)))
def vol(i,t,v):
    t=t if RAW else near(t); ev.append((t,2,ch(i),11,v))
def perc(t,p,v):
    t=t if RAW else mp(t)
    if t is None: return
    ev.append((t,1,9,p,v)); ev.append((t+.3,0,9,p,0))
KA=['D4','F4','E4','A4','G4','Bb4','A4','D5']       # Kael: climbs, stops short of home until the end
# ---- S1: the awakening. Ren theme, bright and exact
chord('brass',.13,1.0,'D3 A3 D4 F4',112); chord('timp',.13,.8,'D2',120); perc(.13,49,110)
for k in range(28):
    t=.30+k*.1375; n('vln',t,.12,['D5','A5','F5','A5','E5','A5','G5','A5'][k%8],78+(k%4==0)*18); n('bass',t,.12,'D2' if k<14 else 'Bb1',72+(k%4==0)*20)
for t,p,d in [(1.18,'D4',.5),(1.70,'A4',.35),(2.05,'C5',.35),(2.40,'D5',.9),(3.35,'C5',.3),(3.65,'A4',.9)]: n('horn',t,d,p,92); n('tpt',t,d,p,56)
chord('choir',1.18,1.2,'D4 F4 A4',88); chord('choir',2.4,1.9,'Bb3 D4 F4',84); chord('slow',1.18,1.2,'D3 A3 F4',80); chord('slow',2.4,2.0,'Bb2 F3 D4',76)
for t in (1.18,1.70,2.4,2.95): n('taiko',t,.6,'D2',105)
perc(2.72,49,84)
# ---- warm step down, Kael's question
chord('slow',4.5,2.9,'F3 A3 C4',50); n('harp',4.75,.8,'F4',50); n('harp',5.1,.8,'A4',48); n('harp',5.45,.8,'C5',50)
for t,p in zip((6.35,6.75,7.1,7.42),KA[:4]): n('piano',t,.9,p,54)
# ---- 7.7 contact: music leaves. One held low note until the verdict
swell('bass',7.9,9.8,18,70); n('bass',7.9,2.0,'D1',70); vol('bass',9.95,100)
n('timp',9.86,1.2,'D2',118); n('piano',9.86,2.0,'D1',100); n('piano',9.86,2.0,'Eb1',90)
# ---- the laughing: small and unkind, plucked
for k,p in enumerate(['D3','A3','Eb4','A3','D3','Ab3','Eb4','Ab3']*2):
    t=11.55+k*.2; 
    if t<14.6: n('harp',t,.2,p,54)
n('piano',14.85,1.1,'E4',46); n('piano',15.3,1.2,'D4',40)
# ---- Voss: two notes a semitone apart, very low
def voss(t,v=70,d=1.0): n('cello',t,d,'D2',v); n('cello',t+d*.8,d*1.3,'Eb2',v); chord('choir',t,d*2,'D3 A3',int(v*.7))
voss(15.85,78,.62)
# ---- Darius
for k in range(17):
    t=17.15+k*.25
    if t<21.5: n('bass',t,.2,['D2','D2','F2','D2','Eb2','D2','C2','D2'][k%8],82+(k%4==0)*18); 
    if k%4==0 and t<21.4: n('taiko',t,.4,'D2',86)
chord('horn',17.8,1.0,'A3 D4',66); chord('horn',18.9,.5,'Bb3 Eb4',74); chord('brass',19.48,.5,'D3 A3 D4',96); n('timp',19.48,.6,'D2',110); swell('trem',20.7,21.5,30,110); chord('trem',20.7,.8,'A4 Bb4',80); vol('trem',21.6,100)
# ---- Ren steps in: his theme, four notes only
for t,p,d in [(22.2,'D4',.35),(22.55,'A4',.35),(23.65,'C5',.25),(23.9,'D5',.7)]: n('horn',t,d,p,70)
chord('slow',22.1,2.3,'D3 A3',48)
# 24.5 to 25.86: nothing but the ground
# ---- S4: the Remnant. Tritone, 150 bpm
B=.2
n('tbn',25.88,1.3,'D2',118); n('tbn',25.88,1.3,'Ab2',112); n('timp',25.88,1.4,'D2',125); perc(25.88,49,115); perc(25.88,57,100)
for t in (27.35,27.8): n('taiko',t,.7,'D2',98); n('tbn',t,.4,'D2',90)
chord('tbn',28.16,.95,'D2 Ab2 Eb3',122); chord('choir',28.16,.95,'D4 Eb4 Ab4',104)
OS=['D2','D2','Ab2','D2','Eb2','D2','A2','Ab2']
t=29.15; k=0
while t<37.55:
    if not (32.5<t<33.62):
        n('bass',t,.17,OS[k%8],96+(k%4==0)*20); n('cello',t,.17,m(OS[k%8])+12,82+(k%4==0)*16)
        if k%8 in (0,3,6): n('taiko',t,.3,'D2',110)
        if k%8==4: perc(t,38,70)
        if t>35: n('vln',t,.17,['D5','Eb5','D5','A4','Bb4','A4','G4','A4'][k%8],84)
    t+=B; k+=1
for t,c,d in [(29.4,'D3 A3 D4',.35),(29.8,'Eb3 Bb3 Eb4',.35),(30.46,'D3 Ab3 D4',.9),(31.52,'D3 A3 D4 F4',.8)]: chord('brass',t,d,c,110)
for t in (30.46,31.52): n('timp',t,.9,'D2',122); perc(t,49,104)
n('tbn',32.55,1.0,'D2',84); n('tbn',32.55,1.0,'Ab2',74)                       # it is still standing
chord('trem',33.6,1.4,'A4 D5',64); n('vln',33.75,1.1,'F5',74)                  # Mira
for t,p,d in zip((35.1,35.5,35.9,36.2),KA[:4],(.4,.4,.3,.9)): n('horn',t,d,p,96); n('tpt',t,d,p,60)
chord('brass',36.18,.9,'Bb2 F3 Bb3 D4',104); n('timp',36.18,.7,'Bb1',112); chord('choir',36.2,1.3,'D4 F4 Bb4',84)
chord('brass',37.64,.45,'C3 G3 C4 E4',116); perc(37.64,49,104); n('timp',37.64,.5,'C2',116)
n('timp',38.12,2.0,'D2',127); chord('tbn',38.12,.4,'D2 Ab2',124)
# ---- 38.7: loss. One cello, a lot of air
for t,d,p,v in [(38.95,1.0,'A3',66),(39.75,.8,'G3',62),(40.4,.9,'F3',70),(41.1,.35,'E3',66)]: n('cello',t,d,p,v)
swell('choir',39.7,41.3,20,100); chord('choir',39.75,1.6,'D4 A4',66); chord('harp',40.3,1.2,'D5 A5',44); swell('pad',39.6,41.3,20,96); chord('pad',39.6,1.8,'D3 A3 D4',64); vol('choir',41.4,100)
n('timp',41.32,1.2,'D2',116); chord('slow',41.32,.8,'D3 Eb3 A3',88); chord('piano',41.32,1.6,'D1 A1',96)
chord('slow',42.35,1.5,'Bb2 F3 D4',54); n('cello',42.45,.9,'D4',62); n('cello',43.3,.6,'F4',64)
# ---- the answer builds under his line
n('tbn',43.75,.7,'D2',88); n('tbn',43.75,.7,'Ab2',80); n('taiko',44.52,.7,'D2',112); chord('brass',44.52,.4,'D3 A3',90)
for k in range(5): n('taiko',44.9+k*.42,.25,'D2',58+k*9); n('taiko',45.05+k*.42,.25,'D2',44+k*9)
swell('trem',44.8,47.0,20,122); chord('trem',44.8,2.25,'D4 A4 D5',84); swell('choir',45.0,47.05,20,120); chord('choir',45.0,2.05,'D3 A3 D4 F4',90)
for t,p in zip((46.45,46.62,46.79,46.94),('A3','Bb3','C4','C#4')): n('horn',t,.17,p,100); n('brass',t,.17,p,96)
vol('trem',47.08,0); vol('choir',47.08,0); vol('trem',47.3,110); vol('choir',47.3,127)
# ---- 47.10 to 47.42 hit stop, no music. Then Kael's theme, whole for the first time
# ---- 48.8 to 51.3: silence. Then the same question on the same piano
for t,p in zip((51.35,52.1,52.85),KA[:3]): n('piano',t,1.3,p,44)
n('piano',53.28,1.8,'D1',92); n('piano',53.28,1.8,'Eb1',80)
# ---- Voss knows
voss(54.25,66,1.3); vol('slow',54.2,40); swell('slow',54.4,60.2,40,112); chord('slow',54.4,2.8,'D3 A3',50); chord('slow',57.25,3.05,'D3 A3 Eb4',56); n('cello',57.3,1.4,'D2',74); n('cello',58.6,1.6,'Eb2',80); chord('choir',57.4,2.8,'D3 Ab3',60)
n('timp',57.3,.8,'D2',64)
vol('slow',60.3,0)
chord('choir',58.95,1.35,'D4 Eb4 A4',92); n('timp',58.95,1.2,'D2',96)
# ---- 60.35: air. A single high note after the second whisper
swell('trem',61.6,63.1,10,96); chord('trem',61.6,1.5,'Eb5 D5',60); swell('bass',60.5,63.1,20,110); n('bass',60.5,2.6,'D1',84)
# ---- black. Title
n('timp',63.42,1.4,'D2',122); chord('piano',63.42,1.4,'D1 D2',110); chord('tbn',63.42,1.1,'D2 A2',96); chord('choir',63.42,1.3,'D3 A3 D4',84)
# ==== new material, written on the new clock ====
RAW=True; A={c['n']:c['a'] for c in _C}
def nullmotif(t,v=80): # the sign of the O: a bell and its shadow a tritone and a semitone away
    n('harp',t,1.6,'D5',v); n('piano',t+.34,1.6,'Ab4',v-10); n('harp',t+.68,2.0,'Eb5',v-14); n('bass',t,1.8,'D1',v)
nullmotif(A['null0']+.05,92); nullmotif(A['display']+.86,86); nullmotif(A['null']+.05,80)
t=A['threat']; n('tbn',t+.1,1.1,'D2',96); n('tbn',t+.1,1.1,'Ab2',88); n('taiko',t+.1,.7,'D2',100)
t=A['kael_face']; n('piano',t+.2,1.2,'A4',44); n('cello',t+.3,1.8,'D3',46)
t=A['embrace']; chord('slow',t,1.5,'Bb2 F3 D4 A4',66); n('piano',t+.1,1.0,'F4',56); n('piano',t+.7,1.0,'A4',54); n('cello',t,1.4,'D4',58)
t=A['watch']; chord('slow',t,1.7,'F3 A3 C4 F4',62)
for k,p in enumerate(('C5','F5','A5')): n('harp',A['watch']+.3+.08+k*.16,.6,p,58)
t=A['fist']; n('piano',t+.1,1.1,'F4',52); n('piano',t+.65,1.1,'E4',46)
t=A['vision_a']; chord('choir',t,1.5,'D4 F4 A4',70); n('cello',t,1.4,'A3',72)
t=A['silas_wide']; swell('pad',t,t+3.3,30,90); chord('pad',t,3.4,'D3 Ab3',58); n('cello',t+.05,1.5,'D2',66); n('cello',t+1.6,1.5,'Eb2',72)
t=A['title']+.30; n('timp',t,1.4,'D2',122); chord('piano',t,1.4,'D1 D2',110); chord('tbn',t,1.1,'D2 A2',96); chord('choir',t,1.3,'D3 A3 D4',84)
# the answer: Kael's theme, whole for the first time, one phrase over the hit, the flight and the wall
T=A['impact']+.02; chord('brass',T,.8,'D3 A3 D4 F4',127); chord('choir',T,2.4,'D4 F4 A4 D5',124); chord('slow',T,2.3,'D3 A3 D4 A4',112); n('timp',T,1.5,'D2',127); chord('tbn',T,1.6,'D2 A2',120); perc(T,49,122); perc(T,57,112); n('taiko',T,.8,'D2',127)
for t,p,d in ((T,'D5',.36),(T+.38,'F5',.34),(T+.74,'E5',.3),(T+1.06,'A5',.42),(A['x_wall']+.06,'D5',1.1)): n('horn',t,d,m(p)-12,122); n('tpt',t,d,p,104); n('vln',t,d,p,104)
W0=A['x_wall']; chord('brass',W0+.05,.9,'Bb2 F3 Bb3 D4',122); n('timp',W0+.05,1.3,'Bb1',124); perc(W0+.05,49,116); n('taiko',W0+.45,.7,'D2',124)
for t in (T+.38,T+.74): n('taiko',t,.4,'D2',112)
# he goes: drums and a climbing line under the run
t=A['x_launch']
for k in range(8): n('taiko',t+k*.13,.12,'D2',84+k*5); n('cello',t+k*.13,.12,['D3','Eb3','F3','G3','A3','Bb3','C4','C#4'][k],90+k*4); n('horn',t+k*.13,.13,['D3','Eb3','F3','G3','A3','Bb3','C4','C#4'][k],84+k*5)
chord('trem',t,1.3,'D4 A4',96); perc(t,49,90)
t=A['x_foot']+.17; n('timp',t,1.2,'D2',127); n('tbn',t,.7,'D2',118); n('tbn',t,.7,'Ab2',112)
t=A['x_mark']; chord('trem',t+.1,1.4,'Eb4 A4',62); n('cello',t+.1,1.4,'Eb2',84); chord('choir',t+.7,.9,'D4 Eb4 Ab4',72)
t=A['x_trap']; n('vln',t+.05,.9,'Eb5',58); n('cello',t+.05,.95,'D2',74)
t=A['x_shield']+.42; chord('brass',t,.8,'D3 A3 D4',116); n('timp',t,1,'D2',122); perc(t,49,96)
def write(out):
    mf=mido.MidiFile(ticks_per_beat=480); tr=mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=500000))
    for i,c in CH.items(): tr.append(mido.Message('program_change',channel=c,program=P[i],time=0)); tr.append(mido.Message('control_change',channel=c,control=91,value=78,time=0))
    last=0
    for t,k,c,p,v in sorted(ev,key=lambda e:(e[0],e[1]!=0)):
        q=int(max(0,t)*960); msg=mido.Message('note_on',channel=c,note=p,velocity=min(127,v)) if k==1 else mido.Message('note_off',channel=c,note=p) if k==0 else mido.Message('control_change',channel=c,control=p,value=v); msg.time=max(0,q-last); last=max(q,last); tr.append(msg)
    mf.save('/tmp/score.mid'); subprocess.run(['fluidsynth','-ni','-g','.55','-R','1','-C','0','-o','synth.reverb.room-size=.82','-o','synth.reverb.level=.7','-o','synth.reverb.width=1','-r','48000','-F',out,'/usr/share/sounds/sf2/FluidR3_GM.sf2','/tmp/score.mid'],check=True,capture_output=True)
if __name__=='__main__': write('/tmp/score.wav'); print(len(CH),'instruments',len(ev),'events')
