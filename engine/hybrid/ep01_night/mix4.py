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
    if n in('kae_gasp','kae_breath'): place(V,lev(a,-24),t,1); continue
    if n=='kae_yell': a=lev(a,-17); place(b,a,t,1); V+=b*.8+wet(b,LONG)*.5; continue
    if n.startswith('wsp'):
        a=lev(a,-22); place(b,a,t,.8); place(b,resamp(a,.80),t+.02,.55,-.6); place(b,resamp(a,1.04),t+.035,.35,.7); V+=b+wet(b,LONG)*.5; continue
    if n=='vet_inside': a=lev(a,-22); place(b,a,t,1); V+=b+wet(b,LONG)*.7; continue
    a=lev(a,{'nar':-17.5,'dar':-17,'vos':-19.5,'mir':-18,'vet':-16.5,'sil':-18.5,'sol':-21}.get(n[:3],-19.5)); place(b,a,t,1); V+=b+wet(b,IR)*(0 if n.startswith('nar') else .22)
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
hit('wall_explode',AT['wall']+.03,1.15,raw=1); hit('heavy_slam',AT['wall']+.03,.9,.6,raw=1); hit('hollow_roar',AT['wall']+.35,.45,.7,1.1,raw=1); hit('heavy_slam',AT['remnant']+.72,.9,.6,raw=1); hit('giant_step',AT['remnant']+.72,.9,.7,raw=1); hit('claw_swing',AT['guards']+.2,.6,.65,raw=1); hit('shield_shatter',AT['guards']+.36,1.05,raw=1); hit('body_hit',AT['guards']+.4,.7,.7,raw=1); hit('claw_swing',AT['vet_fall']-.08,.9,.6,raw=1); hit('heavy_slam',AT['vet_fall']+.02,1.1,.7,raw=1); hit('shield_shatter',AT['vet_fall']+.05,.4,.6,raw=1); hit('heavy_slam',AT['vet_fall']+.55,.8,.8,raw=1); hit('body_hit',AT['vet_fall']+.55,1.0,.6,raw=1); hit('fire_shot',AT['cast']+.05,.6,1.1,raw=1); hit('fire_shot',AT['get_back']+1.6,.75,.8,raw=1);  hit('rubble_settle',27.0,.3); bed(CR,'crowd_panic',26.2,38.1,.26,.5,.15)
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
# the big one: whoosh, fist on fist, grinding stone, second shove, breath of nothing, eruption, wall
s0,h0,l0=AT['strike'],AT['hold'],AT['launch']; hit('claw_swing',h0-.10,.9,.5,**R); hit('body_hit',h0+.0,1.1,.6,.4,**R); hit('heavy_slam',h0+.0,1.0,.75,.5,**R); bed(X,'quake',h0+.05,l0-.10,.42,.05,.05,1.0,**R); bed(X,'flame_loop',s0,l0-.10,.28,.5,.03,**R)
c0=AT['clash']; hit('giant_step',c0+.0,.95,.7,.4,**R); hit('hollow_roar',c0+.1,.35,.6,.8,**R); hit('ignite_black',c0+.76,.9,1.1,.7,**R); hit('bolt_big',c0+.76,.5,.7,.5,**R)
hit('burst_black',l0+.02,1.35,**R); hit('wall_explode',l0+.03,.8,.8,**R); hit('heavy_slam',l0+.03,1.1,.5,**R); hit('hollow_roar',l0+.35,.5,1.15,.7,**R); hit('wall_explode',l0+.445,1.0,.75,**R); hit('heavy_slam',l0+.445,.8,.6,**R); hit('rubble_settle',l0+1.0,.35,**R); hit('rubble_settle',l0+2.4,.14,.8,**R)
for k in range(3): hit('body_hit',AT['silas_wide']+.12+k*.24,.10,1.3,.2,**R)
hit('heavy_slam',AT['title']+.31,.7,.6,**R)
if __name__=='__main__':
    score.write('/tmp/hy/score.wav'); M,_=sf.read('/tmp/hy/score.wav'); M=np.pad(M,((0,max(0,N-len(M))),(0,0)))[:N]; M=M/np.abs(M).max()*.62; q=int(.05*SR); env=np.sqrt(np.maximum(box((M**2).mean(1),int(.7*SR)),0))[::q]+1e-6; gn=np.clip((10**(-19/20)/env)**.55,.5,5.5); M=M*np.interp(np.arange(N),np.arange(len(gn))*q,gn)[:,None]
    # room for silence: the score is muted by hand where the picture goes quiet
    g=np.ones(N); 
    for a,b,k in ((near(7.72),near(7.9),0),(near(24.55),near(25.86),0),(near(38.62),near(38.95),.35),(AT['hold']-.03,AT['launch']-.0,.0),(AT['silence'],AT['stares'],0),(AT['null0']-.06,AT['null0']+.02,0),(AT['title'],AT['title']+.28,0)): i,j=int(a*SR),int(b*SR); g[i:j]=k; f=int(.12*SR); g[max(0,i-f):i]=np.minimum(g[max(0,i-f):i],np.linspace(1,k,f)); 
    e=np.abs(V).max(1); w=int(.05*SR); e=box(e,w); k=np.clip(e/.05,0,1); k=box(k,int(.18*SR)); duck=10**(-6.0*k/20); dx=10**(-9.0*k/20)
    M=hp(M,38)*(g*duck)[:,None]; CR2=(CR+wet(CR,IR)*.4)*10**(-8*k/20)[:,None]; X2=(X+wet(X,IR)*.35)*dx[:,None]
    cut_=int(AT['title']*SR); 
    for a in (CR2,X2): a[cut_:cut_+int(.28*SR)]*=0
    for nm,a in (('voice',V),('effects',X2),('crowd',CR2),('music',M)): print('%-8s %.1f dB'%(nm,rms(a)))
    X2=np.tanh(X2*.75)/.75; x=V*1.0+M*.80+X2*.36+CR2*.55; x=np.tanh(x*1.1)/1.1; x[-int(.25*SR):]*=np.linspace(1,0,int(.25*SR))[:,None]; master(x,'/tmp/hy/gm.wav')
    for nm,a in (('voice',V),('effects',X2*.36),('crowd',CR2*.55),('music',M*.8)): sf.write(f'/tmp/hy/stem_{nm}.wav',a.astype(np.float32),SR)
