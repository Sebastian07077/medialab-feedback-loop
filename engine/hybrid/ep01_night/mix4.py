# Mix: voices, effects and score in separate layers, so any one can be changed alone.
import sys; sys.path[:0]=['/root/hm','/root/hm/ep']; from au import *; sys.path.insert(0,'/tmp/hy/a4'); import score2 as score, json; TLN=json.load(open('/root/hm/eng/timeline2.json')); mp,near=score.mp,score.near; AT={c['n']:c['a'] for c in TLN['cuts']}; DLG='/mnt/project-files/hollow-mark/ep01/audio_in/dialogue_v2/'
from scipy.signal import butter,sosfilt,fftconvolve
N=int(TLN['dur']*SR); Z=lambda:np.zeros((N,2)); bp=lambda a,lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),a,axis=0); hp=lambda a,f:sosfilt(butter(2,f,'high',fs=SR,output='sos'),a,axis=0); lp=lambda a,f:sosfilt(butter(2,f,'low',fs=SR,output='sos'),a,axis=0)
from scipy.ndimage import uniform_filter1d
box=lambda a,k:uniform_filter1d(a,k,mode='constant')
rng=np.random.default_rng(3); ir=lambda s:np.stack([lp(rng.normal(size=int(s*SR))*np.exp(-np.arange(int(s*SR))/SR*6.9/s),5200) for _ in 'LR'],1)*.03
IR=ir(1.5); LONG=ir(3.2); wet=lambda x,I:np.stack([fftconvolve(x[:,k],I[:,k])[:N] for k in (0,1)],1)
V,X,CR=Z(),Z(),Z(); lev=lambda a,db:a*10**((db-rms(a[np.abs(a)>.02*np.abs(a).max()]))/20)
for n,t,_e,w,c,kk in TLN['lines']:
    a=load(f'/tmp/hy/v4/{n}.wav')
    a=hp(a,85); b=Z(); 
    if n in('kae_gasp','kae_breath'): place(V,lev(a,-20.5 if n=='kae_gasp' else -24),t,1); continue
    if n=='kae_yell': a=lev(a,-17); place(b,a,t,1); V+=b*.8+wet(b,LONG)*.5; continue
    if n.startswith('wsp'):
        a=lev(a,-22); place(b,a,t,.8); place(b,resamp(a,.80),t+.02,.55,-.6); place(b,resamp(a,1.04),t+.035,.35,.7); V+=b+wet(b,LONG)*.5; continue
    if n=='vet_inside': a=lev(a,-22); place(b,a,t,1); V+=b+wet(b,LONG)*.7; continue
    a=lev(a,{'nar':-17.5,'dar':-17,'vos':-19.5,'mir':-18,'vet':-14,'sil':-18.5,'sol':-21}.get(n[:3],-19.5)); place(b,a,t,1); V+=b+wet(b,IR)*(0 if n.startswith('nar') else .22)
def hit(n,t,g,rate=1,dur=None,pan=0,fout=.15,raw=0):
    t=t if raw else mp(t)
    if t is None: return
    a,q=peak(n,t,dur,rate); place(X,a,q,g,pan,0,fout)
def bed(B,n,t0,t1,g,fin=.2,fout=.4,frm=0,rate=1,raw=0):
    if not raw: t0,t1=near(t0),near(t1)
    if t1-t0<.3: return
    a=cut(n,frm,None,rate); L=int((t1-t0)*SR); o=np.zeros(L); i=0; f=int(.25*SR); w=np.ones(len(a)); w[:f]=np.linspace(0,1,f); w[-f:]=np.linspace(1,0,f)
    while i<L: k=min(len(a),L-i); o[i:i+k]+=(a*w)[:k]; i+=len(a)-f
    place(B,o,t0,g,0,fin,fout)
# scene 1
hit('stone_charge',.13,.35,1.2); hit('bolt_big',.16,.55); hit('heavy_slam',.14,.4,.9); hit('bolt_big',1.2,.85); hit('thunderstep',1.22,.4); bed(X,'arc_loop',.1,3.0,.14)
for k in range(4): hit('shield_shatter',1.36+k*.12,.07,1.7,.4)
bed(CR,'crowd_cheer',1.3,6.4,.42,.4,1.6); hit('stone_glitch',2.72,.16,1.5,.6)
# scene 2
hit('body_hit',7.7,.14,1.5,.3); hit('stone_glitch',8.32,.5); hit('stone_glitch',9.0,.35,.8); hit('stone_glitch',9.86,.6,.7); hit('heavy_slam',9.86,.5,.7)
bed(CR,'crowd_laugh',12.75,15.7,.40,.25,.9); bed(CR,'crowd_laugh',14.5,15.8,.25,.2,.8,1.2)
# scene 3
hit('ignite_black',17.78,.55,1.25,1.4); bed(X,'flame_loop',17.7,21.4,.16,.3,.2); hit('fire_shot',19.46,.85); hit('heavy_slam',19.5,.5,1.1); hit('body_hit',19.97,.45,.9); bed(CR,'crowd_laugh',19.95,21.55,.42,.2,.08,.4)
hit('ignite_black',21.2,.4,1.4,.6); hit('bolt_big',21.6,1.0); hit('thunderstep',21.58,.6); hit('rubble_settle',22.1,.12,1,1.4); bed(X,'arc_loop',21.8,23.9,.10); 
bed(X,'quake',24.42,25.9,.55,.35,.1); hit('giant_step',25.25,.35,.8); hit('giant_step',25.62,.55,.75)
# scene 4
hit('wall_explode',AT['wall']+.03,1.15,raw=1); hit('heavy_slam',AT['wall']+.03,.9,.6,raw=1); hit('hollow_roar',AT['wall']+.35,.45,.7,1.1,raw=1); hit('shield_shatter',AT['remnant']+.25,.35,.45,raw=1); hit('heavy_slam',AT['remnant']+.5,.45,.8,raw=1); hit('giant_step',AT['x_foot']+.17,1.2,.6,raw=1); hit('heavy_slam',AT['x_foot']+.17,1.1,.5,raw=1); hit('wall_explode',AT['x_foot']+.19,.45,.6,raw=1); hit('rubble_settle',AT['x_foot']+.4,.3,raw=1); hit('heavy_slam',AT['wall']+.35,.6,.7,raw=1); hit('claw_swing',AT['guards']+.2,.6,.65,raw=1); hit('shield_shatter',AT['guards']+.36,1.05,raw=1); hit('body_hit',AT['guards']+.4,.7,.7,raw=1); hit('claw_swing',AT['vet_fall']-.08,.9,.6,raw=1); hit('heavy_slam',AT['vet_fall']+.02,1.1,.7,raw=1); hit('shield_shatter',AT['vet_fall']+.05,.4,.6,raw=1); hit('heavy_slam',AT['vet_fall']+.55,.8,.8,raw=1); hit('body_hit',AT['vet_fall']+.55,1.0,.6,raw=1); hit('fire_shot',AT['cast']+.05,.6,1.1,raw=1); hit('fire_shot',AT['get_back']+1.6,.75,.8,raw=1);  hit('rubble_settle',27.0,.3); bed(CR,'crowd_panic',26.2,38.1,.26,.5,.15)
hit('hollow_roar',28.35,1.0); hit('stone_glitch',28.0,.2,1.4,.5)
for t,p in ((29.36,-.4),(29.46,.4)): hit('fire_shot',t,.7,1,None,p)
hit('fire_shot',29.6,.6,.7);  hit('body_hit',30.95,.4,.9)
hit('thunderstep',31.5,.8); hit('bolt_big',31.53,1.05); hit('heavy_slam',31.55,.5,.8); hit('hollow_roar',32.75,.30,.6,1.1)
for k in range(5): hit('body_hit',35.08+k*.19,.16,1.5,.2)
hit('giant_step',35.6,.5,.85); hit('claw_swing',36.05,.4,.8); hit('heavy_slam',36.17,.9,.95); hit('fire_shot',36.2,.7,.85); bed(X,'flame_loop',36.3,37.6,.14)
hit('claw_swing',37.58,.5,1.1); hit('fire_shot',37.66,1.0,.8); hit('hollow_roar',37.8,.35,1.2,.5);  bed(CR,'crowd_panic',38.5,44.2,.05,.6,.8,2)
hit('hollow_roar',26.9,.30,.5,1.3)
# scene 5
hit('stone_glitch',AT['null2']+.01,.6,.7,raw=1); hit('mark_absorb',40.0,.35,.8); hit('mark_absorb',41.3,.8); hit('ignite_black',41.42,.5,1.2,1.2); hit('body_hit',41.95,.35,.8); hit('giant_step',43.8,.5,.8); hit('claw_swing',44.35,.25,.5); hit('thunderstep',44.5,.45,.7); hit('fire_shot',44.5,.6,.7); hit('heavy_slam',44.53,.5,1)
hit('ignite_black',44.95,.9,1,2.2); bed(X,'flame_loop',44.6,47.1,.20,.4,.03); 
bed(X,'flame_loop',48.6,50.3,.05,.3,.5)
# scene 6
hit('breath_scared',50.7,.16,1,.9); bed(X,'flame_loop',51.2,53.2,.07,.2,.2); hit('stone_glitch',53.32,.55,.75); hit('stone_glitch',53.6,.25)
hit('ignite_black',59.05,.55,.8,1.6); hit('heavy_slam',58.97,.45,.5); bed(X,'flame_loop',58.95,60.3,.10,.1,.1)
hit('breath_scared',60.45,.05,.9,.6); 
for t in (60.55,61.6,62.15): hit('body_hit',t,.22,.45,.35); hit('body_hit',t+.22,.14,.42,.3)
hit('heavy_slam',63.43,.7,.6)
# new moments
R=dict(raw=1); bed(CR,'crowd_cheer',AT['watch'],AT['to_stone']+.6,.30,.1,1.2,**R); bed(CR,'crowd_laugh',AT['student']+.9,AT['voss']+.2,.42,.5,.6,**R)
hit('stone_glitch',AT['null0']+.04,.75,.6,**R); hit('heavy_slam',AT['null0']+.03,.55,.55,**R); hit('body_hit',AT['fist']+.45,.14,1.6,.25,**R)
for t,g in ((AT['threat']+.35,.5),(AT['tower']+.2 if 'tower' in AT else AT['between']+.2,.4)): hit('giant_step',t,g,.7,**R)
hit('hollow_roar',AT['threat']+.55,.35,.62,1.0,**R); hit('hollow_roar',AT['between']+.15,.5,.8,1.1,**R)
for k,x in enumerate(('vision_a','vision_b')): hit('mark_absorb',AT[x]+.05,.30,1.0+.2*k,.45,**R)
hit('stone_glitch',AT['null']+.05,.4,.75,**R)
XW=.41
# the big one: whoosh, fist on fist, grinding stone, second shove, breath of nothing, eruption, wall
s0,h0,l0=AT['strike'],AT['hold'],AT['impact']; hit('claw_swing',h0-.10,.9,.5,**R); hit('body_hit',h0+.0,1.1,.6,.4,**R); hit('heavy_slam',h0+.0,1.0,.75,.5,**R); bed(X,'quake',h0+.05,l0-.10,.42,.05,.05,1.0,**R); bed(X,'flame_loop',s0,l0-.10,.28,.5,.03,**R)
c0=AT['clash']; hit('giant_step',c0+.0,.95,.7,.4,**R); hit('hollow_roar',c0+.1,.35,.6,.8,**R); hit('ignite_black',c0+.6,.9,1.1,.7,**R); hit('bolt_big',c0+.6,.5,.7,.5,**R)
hit('burst_black',l0+.02,1.35,**R); hit('wall_explode',l0+.03,.8,.8,**R); hit('heavy_slam',l0+.03,1.1,.5,**R); hit('hollow_roar',AT['x_recoil']+.12,.75,1.1,.7,**R); hit('shield_shatter',AT['x_recoil']+.05,.6,.6,**R); hit('claw_swing',AT['launch'],.7,.5,**R); hit('wall_explode',AT['x_wall'],1.25,.75,**R); hit('heavy_slam',AT['x_wall']+XW,1.1,.5,**R); hit('giant_step',AT['x_wall']+XW,.8,.6,**R); hit('rubble_settle',AT['x_wall']+.55,.4,**R); hit('rubble_settle',AT['silence']+.5,.16,.8,**R)
for k in range(3): hit('body_hit',AT['silas_wide']+.12+k*.24,.10,1.3,.2,**R)
hit('heavy_slam',AT['title']+.31,.7,.6,**R)
# --- accents: every cut that means something has its own sound, and the world is never empty ---
nz=np.random.default_rng(11)
def air(L,lo,hi,seed_g=1.): return bp(nz.normal(size=int(L*SR)),lo,hi)*.25*seed_g
def whoosh(t,g=.3,L=.34,lo=350,hi=2600,pan=0):            # peaks on the cut
    a=air(L,lo,hi); q=np.linspace(0,1,len(a)); a*=np.where(q<.62,(q/.62)**2.2,((1-q)/.38)**1.6); a/=np.abs(a).max()+1e-9; place(X,a,t-.62*L,g,pan)
def sub(t,g=.6,f0=74,f1=34,L=.9):
    q=np.arange(int(L*SR))/SR; f=f1+(f0-f1)*np.exp(-q*7); place(X,np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-q*3.6),t,g)
def tick(t,g=.10,f=1900): q=np.arange(int(.05*SR))/SR; place(X,np.sin(2*np.pi*f*q)*np.exp(-q*90),t,g)
def heart(t,g=.55): sub(t,g,64,42,.30); sub(t+.17,g*.7,58,40,.28)
def step(t,g=.16,pan=0): hit('body_hit',t,g,.62,.16,pan,**R); a=air(.09,900,4200); a*=np.linspace(1,0,len(a))**2; place(X,a/np.abs(a).max(),t,g*.35,pan)
def flap(t,g=.14):
    for q,z in ((0,1),(.11,.7),(.2,.45)): a=air(.1,250,1500); a*=np.sin(np.linspace(0,np.pi,len(a)))**2; place(X,a/np.abs(a).max(),t+q,g*z)
W=bp(nz.normal(size=N),140,900); W/=np.abs(W).max(); lf=.6+.4*np.sin(2*np.pi*np.arange(N)/SR*.13+1)*np.sin(2*np.pi*np.arange(N)/SR*.047); mute=np.ones(N); mute[int(AT['title']*SR):]=0
X+=np.stack([W*lf,np.roll(W,997)*lf],1)*(.085*mute)[:,None]          # wind over the arena
whoosh(AT['bolt'],.35); whoosh(AT['rankA'],.22); sub(AT['null0'],.75); whoosh(AT['watch'],.16)
hit('bolt_big',AT['watch']+1.35,.16,.8,**R); whoosh(AT['ren_smile'],.14); flap(AT['ren_smile']+1.35,.10)
for q in (.12,.52,.92): step(AT['to_stone']+q,.22)
flap(AT['to_stone']+.6,.10); whoosh(AT['flicker'],.18,lo=120,hi=900); heart(AT['flicker']+.45,.5)
for q in range(6): tick(AT['display']+q*.1,.13,900+q*170)
sub(AT['display']+.72,1.0,90,30,1.3); hit('stone_glitch',AT['display']+.72,.55,.55,**R)
for q in (.2,.95): step(AT['instructor']+q*.3,.06)
flap(AT['laughter']+.1,.07); whoosh(AT['darius_joke'],.20); hit('fire_shot',AT['darius_joke']+.06,.30,1.3,.5,**R); bed(X,'flame_loop',AT['darius_joke'],AT['mira_stops'],.10,.1,.1,**R); step(AT['darius_joke']+2.32,.25)
whoosh(AT['mira_stops'],.10,lo=200,hi=1200)
heart(AT['kael_face']+.10,.7); heart(AT['kael_face']+.85,.85); heart(AT['fist']+.12,1.0); a=air(.4,500,2400); a*=np.sin(np.linspace(0,np.pi,len(a))); place(X,a/np.abs(a).max(),AT['fist']+.15,.13)
sub(AT['voss'],.45); flap(AT['voss']+.35,.16); whoosh(AT['cast'],.35); hit('fire_shot',AT['cast']+.12,.6,1.1,**R); step(AT['burst']+.72,.4)
whoosh(AT['x_shield'],.45); step(AT['x_shield']+.1,.4); flap(AT['x_shield']+.12,.2); step(AT['x_shield']+.42,.7); hit('heavy_slam',AT['x_shield']+.42,.5,.8,**R); sub(AT['x_shield']+.42,1.1,90,36,1.0); whoosh(AT['x_darius'],.18); step(AT['x_darius']+.12,.35); step(AT['x_darius']+.5,.28); hit('breath_scared',AT['x_darius']+.15,.16,.85,.6,**R)
for q in (.05,.55,1.05,1.55): step(AT['again']+q,.34)                 # Ren comes on, one step at a time
bed(X,'arc_loop',AT['x_shield']+.45,AT['wall'],.20,.1,.15,**R)
sub(AT['shake']+.05,.7,46,30,1.0); whoosh(AT['remnant'],.3); step(AT['remnant']+.9,.2); whoosh(AT['threat'],.3); sub(AT['threat']+.42,.7); tick(AT['threat']+.42,.14,700); whoosh(AT['guards'],.4)
whoosh(AT['ren_strike'],.3); hit('bolt_big',AT['ren_strike']+.05,.45,1.4,.5,**R); whoosh(AT['mira_scream'],.18)
for q in (.02,.22,.42,.62,.80): step(AT['run']+q,.38)
whoosh(AT['get_back'],.5); step(AT['get_back']+.05,.5); hit('ignite_black',AT['get_back']+.12,.2,1.5,.8,**R); whoosh(AT['get_back']+1.62,.3,.4)
sub(AT['null2'],1.0,80,30,1.4); heart(AT['mark']+.35,.6); heart(AT['mark']+1.1,.75); whoosh(AT['absorb'],.5,.5,200,1800); sub(AT['absorb']+.05,.8); heart(AT['x_mark']+.15,.9); heart(AT['x_mark']+.8,1.05); whoosh(AT['x_mark'],.25); hit('mark_absorb',AT['x_mark']+.05,.6,.7,.9,**R); bed(X,'flame_loop',AT['x_mark'],AT['vision_a'],.14,.1,.1,**R); hit('stone_glitch',AT['x_mark']+.78,.3,.6,.5,**R); whoosh(AT['x_trap'],.25,.5,120,800); heart(AT['x_trap']+.2,.8); hit('hollow_roar',AT['x_trap']+.05,.22,.55,.8,**R); hit('breath_scared',AT['x_trap']+.35,.20,1.25,.5,**R); whoosh(AT['x_launch']+.05,.7,.4); hit('wall_explode',AT['x_launch']+.05,.55,1.2,.7,**R); hit('ignite_black',AT['x_launch']+.1,.7,.9,.9,**R); [step(AT['x_launch']+q,.55) for q in (.05,.36,.62,.84)]; bed(X,'flame_loop',AT['x_launch'],AT['strike'],.3,.1,.05,**R); whoosh(AT['x_launch']+.95,.8,.35); whoosh(AT['vision_a'],.35,.4); whoosh(AT['vision_b'],.25,.3)
hit('claw_swing',AT['between']+.35,.35,.5,.6,**R); step(AT['between']+.1,.3); heart(AT['sister']+.15,.7); heart(AT['sister']+.72,.85); flap(AT['sister']+.95,.18); step(AT['strike']+.30,.6); whoosh(AT['strike']+.42,.7,.3)
for q in (.35,.62,.95): step(AT['silence']+q,.10,(-.5,.4,-.2)[int(q*3)%3])        # last stones
a=air(1.2,2600,7000); a*=np.exp(-np.linspace(0,5,len(a))); place(X,a/np.abs(a).max(),AT['hand']+.05,.10)      # the hand still sizzles
flap(AT['ren_asks']+2.4,.05); sub(AT['null'],.6); flap(AT['voss_2']+.3,.08); whoosh(AT['embrace'],.08,.5,150,800); flap(AT['silas_wide']+.25,.12); sub(AT['silas_close'],.5,50,34,1.2)
if __name__=='__main__':
    score.write('/tmp/hy/score.wav'); M,_=sf.read('/tmp/hy/score.wav'); M=np.pad(M,((0,max(0,N-len(M))),(0,0)))[:N]; M=M/np.abs(M).max()*.62; q=int(.05*SR); env=np.sqrt(np.maximum(box((M**2).mean(1),int(.7*SR)),0))[::q]+1e-6; gn=np.clip((10**(-19/20)/env)**.55,.5,5.5); M=M*np.interp(np.arange(N),np.arange(len(gn))*q,gn)[:,None]
    # room for silence: the score is muted by hand where the picture goes quiet
    g=np.ones(N); 
    for a,b,k in ((near(7.72),near(7.9),0),(near(24.55),near(25.86),0),(near(38.62),near(38.95),.35),(AT['hold']-.03,AT['impact']-.0,.0),(AT['silence'],AT['stares'],0),(AT['null0']-.06,AT['null0']+.02,0),(AT['title'],AT['title']+.28,0)): i,j=int(a*SR),int(b*SR); g[i:j]=k; f=int(.12*SR); g[max(0,i-f):i]=np.minimum(g[max(0,i-f):i],np.linspace(1,k,f)); 
    e=np.abs(V).max(1); w=int(.05*SR); e=box(e,w); k=np.clip(e/.05,0,1); k=box(k,int(.18*SR)); duck=10**(-6.0*k/20); dx=10**(-9.0*k/20)
    M=hp(M,38)*(g*duck)[:,None]; CR2=(CR+wet(CR,IR)*.4)*10**(-8*k/20)[:,None]; X2=(X+wet(X,IR)*.35)*dx[:,None]
    cut_=int(AT['title']*SR); 
    for a in (CR2,X2): a[cut_:cut_+int(.28*SR)]*=0
    for nm,a in (('voice',V),('effects',X2),('crowd',CR2),('music',M)): print('%-8s %.1f dB'%(nm,rms(a)))
    X2=np.tanh(X2*.75)/.75; x=V*1.0+M*.80+X2*.36+CR2*.55; x=np.tanh(x*1.1)/1.1; x[-int(.25*SR):]*=np.linspace(1,0,int(.25*SR))[:,None]; master(x,'/tmp/hy/gm.wav')
    for nm,a in (('voice',V),('effects',X2*.36),('crowd',CR2*.55),('music',M*.8)): sf.write(f'/tmp/hy/stem_{nm}.wav',a.astype(np.float32),SR)
