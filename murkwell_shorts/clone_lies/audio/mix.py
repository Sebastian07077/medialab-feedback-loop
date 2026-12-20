import numpy as np, soundfile as sf, subprocess, json
from scipy.signal import butter, sosfilt
SR=48000
tl=json.load(open('/tmp/cl/work/timeline.json')); K=tl['K']; DUR=K['end']; N=int(DUR*SR)
AI='/mnt/project-files/murkwell-shorts/clone_lies/audio_in/'; B='/mnt/project-files/video-pipeline/assets/audiolab_bank/'
def load(p, rate=None):
    af=['-af',f'asetrate={int(44100*rate)},aresample={SR}'] if rate else []
    x=subprocess.run(['ffmpeg','-loglevel','error','-i',p]+af+['-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(x,np.float32).reshape(-1,2).copy()
def db(d): return 10**(d/20)
def box(m,k):
    c=np.concatenate([[0],np.cumsum(m)]); h=k//2; i=np.arange(len(m)); a=np.clip(i-h,0,len(m)); b=np.clip(i+h,0,len(m)); return (c[b]-c[a])/k
voice=np.zeros((N,2),np.float32); music=np.zeros((N,2),np.float32); fx=np.zeros((N,2),np.float32); amb=np.zeros((N,2),np.float32)
def put(buf,x,t,gain=0,fi=0.005,fo=0.015,length=None,off=0):
    x=x[int(off*SR):]
    if length: x=x[:int(length*SR)]
    x=x*db(gain); n=len(x)
    if n==0: return
    env=np.ones(n,np.float32); a=min(int(fi*SR),n); b=min(int(fo*SR),n)
    if a: env[:a]=np.linspace(0,1,a)
    if b: env[-b:]*=np.linspace(1,0,b)
    x=x*env[:,None]; s=int(t*SR)
    if s<0: x=x[-s:]; s=0
    e=min(N,s+len(x))
    if e>s: buf[s:e]+=x[:e-s]
def loop(x,length): r=int(np.ceil(length*SR/len(x)))+1; return np.concatenate([x]*r)[:int(length*SR)]
cache={}
def L(path,rate=None):
    k=(path,rate)
    if k not in cache: cache[k]=load(path,rate)
    return cache[k]
def mega(x):
    y=sosfilt(butter(4,[450,3400],'bandpass',fs=SR,output='sos'),x,axis=0); y=np.tanh(y*3.0)/3.0*2.2
    return (y+0.18*np.roll(y,int(.11*SR),axis=0)).astype(np.float32)
D={'nar':'narration/','dlg':'dialogue/'}
for c in tl['clips']:
    ff=c.get('fx')=='ff'; x=L(AI+D[c['kind']]+c['f']+'.mp3', 1.45 if ff else None)
    if c['kind']=='nar': put(voice,x,c['at'],2,length=c['e']-c['s'],off=c['s'],fi=.01,fo=.04)
    else:
        if c.get('fx')=='mega': x=mega(x)
        put(voice,x,c['at'],c.get('gain',0)-1,length=c['e']-c['s']+.05,off=c['s'],fi=.03 if ff else .005,fo=.04)
S=lambda f: L(AI+'sfx/'+f+'.mp3')
# the signature pop on every discrete clone; mass pops on ramps and on YES
pop=S('clone_pop')
for te,n,*rest in tl['MEV']:
    if rest or te<=0.05: continue
    if te>=K['yes_pop']-.05 and te<K['yes_pop']+.1: continue
    small = K['mont']-.5 < te < K['king']; put(fx,pop,te-.03,-9 if small else -3,fo=.1)
mass=S('clone_pop_mass')
for r in tl['RAMP']:
    for k in range(int(max(1,(r[1]-r[0])/1.6))): put(fx,mass,r[0]+k*1.6,-6,fo=.3)
put(fx,mass,K['yes_pop']-.05,0,fo=.4); put(fx,pop,K['yes_pop']-.05,-2,fo=.1)
put(fx,S('rewind'),K['rw']-.05,-3,fo=.1)
put(fx,S('game_bleeps'),K['s2'],-12,length=K['s3']-K['s2']+1.2,fo=.2)
put(fx,S('vacuum'),K['mont'],-12,length=K['king']-K['mont'],fo=.1); put(fx,S('dishes'),K['mont']+.2,-12,length=K['king']-K['mont']-.2,fo=.1)
put(fx,S('couch_creak'),K['king'],-8,length=.8,fo=.2); put(fx,S('paper_shuffle'),K['ofc_pop']+.2,-8,fo=.2); put(fx,S('paper_shuffle'),K['fin_pop']+.2,-8,fo=.2)
put(fx,S('couch_creak'),K['cln_pop']+.4,-6,length=.8,fo=.2)
put(fx,S('fridge_open'),K['s5']+.4,-6,fo=.2); put(fx,S('card_declined'),K['card']-.6,-6,fo=.2); put(fx,S('cart_rattle'),K['mkt'],-14,length=K['card']-K['mkt'],fo=.3)
put(fx,S('megaphone_feedback'),K['raise']-.6,-8,fo=.2); put(fx,S('crowd_gasp'),K['oops']-.2,-6,fo=.4)
put(fx,S('sting_comedy'),K['look2']-.05,-4,fo=.3)
# beds
mur=S('crowd_murmur'); tr=S('traffic')
for a,b,g in [(0,K['rw'],-16),(K['bus']-.1,K['s7'],-12),(K['s7'],K['s8'],-18),(K['s8'],K['yes'],-12),(K['yes_pop'],K['s9'],-10),(K['s9'],K['nev']-.25,-20)]:
    put(amb,loop(mur,b-a),a,g,fi=.03,fo=.05); put(amb,loop(tr,b-a),a,g-4,fi=.03,fo=.05)
for k,a,b,g in [('apartment','s2','s4',-20),('office','s4','home',-14),('apartment','home','mkt',-20)]:
    put(amb,loop(load(B+'amb/'+k+'.wav'),K[b]-K[a]),K[a],g,fi=.03,fo=.05)
M=S
put(music,M('mus_street_tension'),0,-4,length=K['rw'],fi=.01,fo=.05)
put(music,loop(M('mus_lifehack'),K['s5']-K['s3']),K['s3'],-3,length=K['s5']-K['s3'],fi=.1,fo=.1)
put(music,loop(M('mus_chaos'),K['s7']-K['s5']),K['s5'],-2,length=K['s7']-K['s5'],fi=.03,fo=.15)
put(music,M('mus_street_tension'),K['s7'],-5,length=K['s8']-K['s7'],fi=.2,fo=.1)
put(music,M('mus_crescendo'),K['s8'],-2,length=K['oops']+.4-K['s8'],fi=.05,fo=.08)   # cuts out on the hard truth
put(music,M('mus_street_tension'),K['s9'],-9,length=K['nev']-.3-K['s9'],fi=.2,fo=.2)  # silence before "Never."
fl=box(np.random.default_rng(11).standard_normal(N),24).astype(np.float32); fl=fl/np.sqrt((fl**2).mean())*db(-50); amb[:,0]+=fl; amb[:,1]+=np.roll(fl,977)
env=box(np.abs(voice).mean(1),int(.25*SR)); env=np.clip(env/0.02,0,1); duck=db(-14)*env+(1-env)
mix=voice*db(3)+music*duck[:,None]*db(-8)+fx*db(-2)*(.55+.45*(1-env))[:,None]+amb*duck[:,None]*db(3)
lim=lambda x: np.where(np.abs(x)>.6, np.sign(x)*(.6+.35*np.tanh((np.abs(x)-.6)/.35)), x)
sf.write('/tmp/cl/out/mix.wav',lim(mix).astype(np.float32),SR)
r=lambda x,a,b: 20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9)
for a in range(0,int(DUR),5): print(a, 'voice %.0f music %.0f fx %.0f amb %.0f'%(r(voice*db(3),a,a+5),r(music*duck[:,None]*db(-8),a,a+5),r(fx*db(-2),a,a+5),r(amb,a,a+5)))
