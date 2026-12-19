import numpy as np, soundfile as sf, subprocess, json
SR=48000
tl=json.load(open('/tmp/ng/work/timeline.json')); K=tl['K']; DUR=K['end']; N=int(DUR*SR)
AI='/mnt/project-files/murkwell-shorts/name_growth/audio_in/'; B='/mnt/project-files/video-pipeline/assets/audiolab_bank/'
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
    e=min(N,s+len(x));
    if e>s: buf[s:e]+=x[:e-s]
def loop(x,length): r=int(np.ceil(length*SR/len(x)))+1; return np.concatenate([x]*r)[:int(length*SR)]
cache={}
def L(path,rate=None):
    k=(path,rate)
    if k not in cache: cache[k]=load(path,rate)
    return cache[k]
for c in tl['clips']:
    d={'nar':'narration/','dlg':'dialogue/','sfx':'sfx/','mus':'sfx/'}[c['kind']]
    x=L(AI+d+c['f']+'.mp3', 1.45 if c.get('fx')=='ff' else None)
    s=c['s']/(1.45 if c.get('fx')=='ff' else 1); e=c['e']/(1.45 if c.get('fx')=='ff' else 1)
    if c['kind']=='nar': put(voice,x,c['at'],2,length=e,off=s,fi=.01,fo=.04)
    elif c['kind']=='dlg': put(voice,x,c['at'],c.get('gain',0)-1,length=e-s,off=s,fo=.04)
    else: put(fx,x,c['at'],c.get('gain',0)-4,length=e-s,off=s,fo=.08)
# pilot on a loudspeaker: band-limit + a little drive (simple 1-pole filters)
def radio(seg):
    y=seg.copy(); a=np.exp(-2*np.pi*3200/SR); hp=np.exp(-2*np.pi*400/SR)
    for ch in range(2):
        z=0; o=np.empty(len(y)); 
        for i in range(len(y)): z=(1-a)*y[i,ch]+a*z; o[i]=z
        y[:,ch]=o
    y=y-np.concatenate([[0],box(y[:,0],int(SR/400))[:-1]])[:,None]*0 ; return np.tanh(y*2.2)/2.2*1.3
for key in ['pilot','pilot2']:
    s0=int(K[key]*SR); e0=int(K[key+'_end']*SR); voice[s0:e0]=radio(voice[s0:e0])
# growth sound: one per discrete mention; pitch drops as he grows, the last one returns small and high
gs=L(AI+'sfx/growth_small.mp3'); gb=L(AI+'sfx/growth_big.mp3')
def pitch(x,semi):
    f=2**(semi/12); idx=np.arange(0,len(x)-1,f); i=idx.astype(int); fr=(idx-i)[:,None]; return (x[i]*(1-fr)+x[i+1]*fr).astype(np.float32)
for te,n,*rest in tl['MEV']:
    if rest or te<=0: continue
    if 7<=n<=14: semi=4; g=-10
    elif n>1e9: semi=7; g=-6
    elif n>600000: semi=-7; g=-3
    elif n>60000: semi=-5; g=-4
    else: semi=max(-4, 3-n/15); g=-5
    put(fx,pitch(gs,semi),te-.02,g,fo=.15)
for r in tl['RAMP']:
    put(fx,gb,r[0],-6,fo=.3); 
    if r[1]-r[0]>2.5: put(fx,gb,(r[0]+r[1])/2,-7,fo=.3)
# beds
H=load(AI+'sfx/heli.mp3'); WD=load(AI+'sfx/wind_high.mp3')
put(amb,loop(H,K['s2']),0,-12,fi=.02,fo=.05); put(amb,loop(WD,K['s2']),0,-12,fo=.05)
put(amb,loop(H,K['s9']-K['heli2']),K['heli2'],-12,fo=.05); put(amb,loop(WD,K['s9']-K['heli2']),K['heli2'],-14,fo=.05)
for k,a,b,g in [('apartment','s2','s4',-22),('office','s4','s5',-16),('park','s5b','s7',-18),('office','s7','s8',-26)]:
    put(amb,loop(load(B+'amb/'+k+'.wav'),K[b]-K[a]),K[a],g,fi=.03,fo=.05)
put(amb,loop(load(AI+'sfx/space_hum.mp3'),K['end']-K['space']),K['space'],-10,fi=.2,fo=.05)
put(fx,load(AI+'sfx/crowd_cheer.mp3'),K['s9']+.2,-8,fo=.4)
put(fx,load(B+'sfx/cup.wav'),K['whoa']+1.5,-6,length=.5,fo=.1)
put(fx,load(B+'sfx/door_close.wav'),K['badge']+1.0,-12,length=.6,fo=.1)
M=lambda f: load(AI+'sfx/'+f+'.mp3')
put(music,M('mus_morning'),K['s2']+.1,-3,length=K['s3']-K['s2']-.1,fi=.2,fo=.1); put(music,M('mus_morning'),K['s3'],-3,length=K['s4']-K['s3'],off=6.03,fi=.05,fo=.1)
put(music,M('mus_viral'),K['s5'],-3,length=K['s6']-K['s5'],fi=.05,fo=.1)
put(music,M('mus_epic'),K['s6'],-2,length=K['s7']-K['s6'],off=6.0,fi=.05,fo=.1)
put(music,M('mus_gov'),K['s7'],-4,length=K['oops']+1.0-K['s7'],off=.43,fi=.05,fo=.08)   # music cuts out on the slip
put(music,M('mus_epic'),K['s8'],-2,length=K['ring']-K['s8'],off=6.0,fi=.05,fo=.15)
put(music,M('mus_viral'),K['s4'],-12,length=K['s5']-K['s4'],off=2,fi=.1,fo=.05)
put(music,M('mus_epic'),0,-8,length=K['s2'],off=6.0,fi=.01,fo=.05)
# room-tone floor so there is never dead air
fl=box(np.random.default_rng(11).standard_normal(N),24).astype(np.float32); fl=fl/np.sqrt((fl**2).mean())*db(-50); amb[:,0]+=fl; amb[:,1]+=np.roll(fl,977)
env=box(np.abs(voice).mean(1),int(.25*SR)); env=np.clip(env/0.02,0,1); duck=db(-14)*env+(1-env)
mix=voice*db(3)+music*duck[:,None]*db(-8)+fx*db(-2)*(.55+.45*(1-env))[:,None]+amb*duck[:,None]*db(3)
lim=lambda x: np.where(np.abs(x)>.6, np.sign(x)*(.6+.35*np.tanh((np.abs(x)-.6)/.35)), x)
sf.write('/tmp/ng/out/mix.wav',lim(mix).astype(np.float32),SR)
sf.write('/tmp/ng/out/mix_noVO.wav',lim(music*duck[:,None]*db(-8)+fx*db(-2)+amb*db(3)).astype(np.float32),SR)
r=lambda x,a,b: 20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9)
for a in range(0,int(DUR),4): print(a, 'voice %.0f music %.0f fx %.0f amb %.0f'%(r(voice*db(3),a,a+4),r(music*duck[:,None]*db(-8),a,a+4),r(fx*db(-2),a,a+4),r(amb,a,a+4)))
w=box(np.abs(mix).mean(1),int(.25*SR)); print('min 0.25s window dB', 20*np.log10(w[SR//4:-SR//4].min()+1e-9))
