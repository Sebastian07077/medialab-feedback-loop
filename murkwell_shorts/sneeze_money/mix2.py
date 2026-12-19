import numpy as np, soundfile as sf, subprocess, json
SR=48000
exec(open('/tmp/sn/timeline2.py').read().split('DUR=round')[0].split('A=')[0]) if False else None
CUTS=[[3.4,3.8],[17.0,17.2],[22.95,23.4],[30.95,31.3],[39.3,40.3],[48.8,49.0],[55.2,55.5]]; HOOK=3.3; RW=.55
def T(o):
    n=o
    for a,b in CUTS:
        if o>=b: n-=b-a
        elif o>a: n-=o-a
    return n+HOOK+RW
DUR=64.85
A='/mnt/project-files/murkwell-shorts/sneeze_money/audio_in/sfx/'; B='/mnt/project-files/video-pipeline/assets/audiolab_bank/'
def load(p):
    x=subprocess.run(['ffmpeg','-loglevel','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(x,np.float32).reshape(-1,2).copy()
def db(d): return 10**(d/20)
N=int(DUR*SR); music=np.zeros((N,2),np.float32); fx=np.zeros((N,2),np.float32); amb=np.zeros((N,2),np.float32)
def put(buf,x,t,gain=0,fi=0.005,fo=0.01,length=None,off=0,raw=False,bed=False):
    if bed and length: length=T(t+length)-T(t)
    if not raw: t=T(t)
    x=x[int(off*SR):]
    if length: x=x[:int(length*SR)]
    x=x*db(gain); n=len(x)
    if n==0: return
    a=int(fi*SR); b=int(fo*SR)
    env=np.ones(n,np.float32)
    if a: env[:a]=np.linspace(0,1,min(a,n))[:a] if a<=n else env[:a]
    if b and b<n: env[-b:]*=np.linspace(1,0,b)
    x=x*env[:,None]; s=int(t*SR)
    if s<0: x=x[-s:]; s=0
    e=min(N,s+len(x)); buf[s:e]+=x[:e-s]
def box(m,k):
    c=np.concatenate([[0],np.cumsum(m)]); h=k//2; i=np.arange(len(m)); a=np.clip(i-h,0,len(m)); b=np.clip(i+h,0,len(m)); return (c[b]-c[a])/k
def peak(x):
    m=np.abs(x).mean(1); r=box(m,int(.02*SR)); return np.argmax(r)/SR
def pitch(x,semi):  # resample-based pitch shift (changes length; fine for dings)
    f=2**(semi/12); idx=np.arange(0,len(x)-1,f); i=idx.astype(int); fr=(idx-i)[:,None]; return (x[i]*(1-fr)+x[i+1]*fr).astype(np.float32)
S={k:load(A+k+'.mp3') for k in ['calculator_drop','cash_ding','cash_register','cereal_crunch','jet_engine','mus_crisis','mus_luxury','mus_upbeat','news_sting','office_mumble','orchestral_hit','pollen_wind','sneeze_big','sneeze_epic','sneeze_small']}
for k in ['phone_buzz','thud','car_pass','paper','door_open']: S[k]=load(B+'sfx/'+k+'.wav')
for k in ['apartment','office','park','corridor','diner']: S['amb_'+k]=load(B+'amb/'+k+'.wav')
def loop(x,length): r=int(np.ceil(length*SR/len(x)))+1; return np.concatenate([x]*r)[:int(length*SR)]
# --- ambience beds per scene
for k,a,b,g in [('apartment',0,10.9,-20),('diner',10.9,11.9,-24),('park',11.9,13.1,-22),('diner',13.1,14.0,-26),('apartment',14.0,17.2,-24),('office',17.2,23.4,-16),('park',23.4,28.1,-22),('corridor',28.1,31.3,-24),('corridor',31.3,40.3,-24),('corridor',47.6,49.0,-26),('park',49.0,50.4,-22),('corridor',50.4,62.6,-30)]:
    put(amb,loop(S['amb_'+k],T(b)-T(a)),a,g,fi=.02,fo=.03)
# --- music
put(music,S['orchestral_hit'],8.95,-4,fo=.3)
put(music,S['mus_upbeat'],10.55,-6,fi=.05,length=12.85,bed=True,fo=.12)
put(music,S['mus_luxury'],23.4,-5,fi=.02,length=6.5,bed=True,fo=.04)
put(music,S['mus_luxury'],31.3,-6,fi=.15,length=7.4,bed=True,off=6.5,fo=.25)
put(music,S['news_sting'],40.25,-4,fo=.2)
put(music,S['mus_crisis'],40.6,-6,fi=.1,length=7.0,bed=True,fo=.02)
put(music,S['mus_crisis'],49.0,-9,fi=.3,length=5.7,bed=True,off=7.3,fo=1.2)
# --- sneezes aligned on the burst
snz=[(1.45,'sneeze_big',-10),(7.55,'sneeze_big',-11),(12.6,'sneeze_small',-13),(22.0,'sneeze_big',-11),(31.55,'sneeze_big',-11),(62.5,'sneeze_epic',-5)]
for t0,k,g in snz:
    x=S[k]; p=peak(x); put(fx,x,t0-p,g,length=p+(0.9 if k!='sneeze_epic' else 1.4),fo=.25)
xs=S['sneeze_small']; p=peak(xs)
for i,t0 in enumerate([14.25,14.65,15.05,15.45,15.85]):
    put(fx,pitch(xs,i*.7),t0-p*(2**(-i*.7/12))-0.0,-5,length=None,off=max(0,p-.18),fo=.05) if False else put(fx,xs[int(max(0,p-.15)*SR):int((p+.32)*SR)],t0-.15,-13,fi=.01,fo=.05)
# --- bank dings: evolve (pitch + layers) as wealth grows
d=S['cash_ding']; reg=S['cash_register']
for t,semi,g in [(1.62,0,-6),(7.85,0,-6),(14.3,1,-9),(14.7,2,-9),(15.1,3,-9),(15.5,4,-9),(15.9,5,-6),(16.9,3,-6),(22.08,3,-7),(24.8,4,-6),(31.7,5,-6),(40.75,7,-6),(62.55,0,0)]:
    put(fx,pitch(d,semi),t,g,fo=.2)
for t,g in [(15.9,-7),(16.9,-6),(24.8,-6),(31.7,-6),(40.75,-6),(62.55,-1)]: put(fx,reg,t,g,fo=.2)
put(fx,S['orchestral_hit'],62.55,-2,fo=.4)
put(fx,pitch(d,-5),62.95,-4,fo=.4)   # final notification on black
# --- scene foley
put(fx,S['door_open'],10.95,-10,fo=.1)
put(fx,S['office_mumble'],19.65,-15,length=.8,fo=.15); put(fx,S['office_mumble'],21.5,-14,length=.6,fo=.1)
put(fx,S['paper'],20.3,-6,length=.5,fo=.1)
put(fx,S['jet_engine'],27.6,-12,length=1.2,fi=.3,fo=.4)
put(fx,S['calculator_drop'],34.95-peak(S['calculator_drop'])+0.1,-4,fo=.1)
put(fx,S['phone_buzz'],47.65,-6,length=.6,fo=.05)
cr=S['cereal_crunch']; [put(fx,cr,t,-8,length=.5,fo=.08) for t in [47.75,48.6]]
put(fx,S['car_pass'],49.0,-8,length=1.4,fo=.3)
put(fx,S['thud'],50.55,-3,length=.6,fo=.1)
put(fx,S['pollen_wind'],59.6,-11,fi=.2,fo=.6)
# --- v2 gags + hook
es=S['sneeze_small']; put(fx,pitch(es,4),13.45-peak(es)*2**(-4/12),-13,fo=.1)   # florist sneezes: nothing happens
put(fx,S['paper'],22.05,-4,length=.8,fo=.2)                                     # paper tower blows over
put(fx,S['thud'],35.82,-8,length=.4,fo=.1); put(fx,S['thud'],46.62,-6,length=.5,fo=.1)
nz=np.random.default_rng(5).standard_normal(int(.25*SR)).astype(np.float32); nz*=np.exp(-np.arange(len(nz))/(.05*SR)); put(fx,np.stack([nz,nz],1)*.5,30.5,-6)   # airbag
put(music,S['mus_crisis'],0.0,-14,raw=True,length=3.3,off=11.0,fi=.01,fo=.05)
put(amb,loop(S['amb_corridor'],3.3),0,-28,raw=True)
put(fx,S['pollen_wind'],0.0,-16,raw=True,length=3.3,fo=.1)
rw=np.random.default_rng(9).standard_normal(int(RW*SR)).astype(np.float32); tt2=np.arange(len(rw))/SR; rw=rw*0.15+0.25*np.sin(2*np.pi*np.cumsum(np.linspace(1800,300,len(rw)))/SR)
rw*=np.minimum(1,np.minimum(tt2/.03,(RW-tt2)/.05)); put(fx,np.stack([rw,rw],1),HOOK,-8,raw=True)
for tb in [0.3,0.52,1.15,1.37,2.0,2.22,2.75,2.97]:
    n=int(.18*SR); s0=int(tb*SR); xx=np.arange(n)/SR; th=np.sin(2*np.pi*55*xx)*np.exp(-xx/.05)*.3; fx[s0:s0+n]+=th[:,None]
# --- synth: notification chimes in the office/bank (alarm), purifier hum, clock tick, heartbeat
t=np.arange(N)/SR
def win(a,b,f=.02,raw=False):
    if not raw: a,b=T(a),T(b)
    return np.clip(np.minimum((t-a)/f,(b-t)/f),0,1)
alarm=(np.sign(np.sin(2*np.pi*(np.where((t*2.5)%1<.5,880,660))*t))*.06)*win(43.6,45.1)
fx[:,0]+=alarm; fx[:,1]+=alarm
rng=np.random.default_rng(3); hum=box(rng.standard_normal(N),60).astype(np.float32)*.25+.012*np.sin(2*np.pi*120*t)
hum=hum*win(51.4,62.45,.3)*db(-14); fx[:,0]+=hum; fx[:,1]+=hum
for k in range(int((54.7-51.4)/.5)):
    tc=T(51.4+k*.5); n=int(.012*SR); s=int(tc*SR); click=np.sin(2*np.pi*(3200 if k%2 else 2600)*np.arange(n)/SR)*np.exp(-np.arange(n)/(.002*SR))*.12
    fx[s:s+n]+=click[:,None]
hb=[]; tb=53.9
while tb<61.2: hb+= [tb, tb+.22]; tb+= .85 if tb<58 else .65
for tc in hb:
    n=int(.18*SR); s=int((tc if tc<5 else T(tc))*SR); x=np.arange(n)/SR; th=np.sin(2*np.pi*55*x)*np.exp(-x/.05)*.35
    fx[s:s+n]+=th[:,None]
fl=box(np.random.default_rng(11).standard_normal(N),24).astype(np.float32); fl=fl/np.sqrt((fl**2).mean())*db(-50); amb[:,0]+=fl; amb[:,1]+=np.roll(fl,977)
# --- narration + ducking
v=load('/tmp/sn/work2/voice.wav'); v=v[:N]; vv=np.zeros((N,2),np.float32); vv[:len(v)]=v
env=np.abs(vv).mean(1); k=int(.25*SR); env=box(env,k); env=np.clip(env/0.02,0,1)
duck=db(-15)*env+1*(1-env)
fxr=[20*np.log10(np.sqrt((fx[i*SR:(i+1)*SR]**2).mean())+1e-9) for i in range(64)]; print(' '.join(f'{i}:{v:.0f}' for i,v in enumerate(fxr) if v>-22))
for nm,x in [('music',music),('fx',fx),('amb',amb),('voice',vv)]: print(nm, 20*np.log10(np.sqrt((x[int(4*SR):int(30*SR)]**2).mean())+1e-9))
mix=vv*db(4)+music*duck[:,None]*db(-7)+fx*db(-3)+amb*db(6)
mix[int(63.32*SR):int(63.4*SR)]*=np.linspace(1,0.05,int(.08*SR))[:,None] if False else 1
pk=np.abs(mix).max(); print('peak',pk)
lim=lambda x: np.where(np.abs(x)>.6, np.sign(x)*(.6+.35*np.tanh((np.abs(x)-.6)/.35)), x)
mix=lim(mix).astype(np.float32)
sf.write('/tmp/sn/work2/mix.wav',mix,SR)
bed=lim(music*duck[:,None]*db(-7)+fx*db(-3)+amb*db(6)); sf.write('/tmp/sn/work2/mix_noVO.wav',bed,SR)
for a,b in [(4,8.9),(11,15.8),(24,29.8),(41,47.4)]:
    s0,e0=int(a*SR),int(b*SR); print(a, 'bed %.1f voice %.1f'%(20*np.log10(np.sqrt((bed[s0:e0]**2).mean())), 20*np.log10(np.sqrt(((vv*db(4))[s0:e0]**2).mean()))))
