import numpy as np, json, wave
from scipy.signal import lfilter
SR=48000; D=19.0; N=int(SR*D)
def rd(p):
    w=wave.open(p); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    if sr!=SR: x=np.interp(np.arange(0,len(x),sr/SR),np.arange(len(x)),x).astype(np.float32)
    return x
out=np.zeros(N,np.float32)
def put(x,t,g):
    i=int(t*SR); x=x[:max(0,N-i)]; out[i:i+len(x)]+=x*g
A='/tmp/dm/a/'
s=rd(A+'steps.wav'); env=np.convolve(np.abs(s),np.ones(240)/240,'same'); thr=env.max()*.35
on=[i for i in range(1,len(env)) if env[i]>thr and env[i-1]<=thr]; gr=[]
for i in on:
    if gr and i-gr[-1]<SR*.15: continue
    gr.append(i)
L=int(SR*.22); grains=[]
for i in gr:
    g=s[max(0,i-200):i+L]; g=g*np.hanning(len(g)); 
    if len(g)>1000: grains.append(g/np.abs(g).max())
rng=np.random.default_rng(5)
for k,(t,who,d) in enumerate(json.load(open('/tmp/dm2/steps.json'))):
    g=grains[k%len(grains)]; pitch={'Max':1.0,'Girlfriend':1.12}.get(who,1+.06*((hash(who)%7)-3)/3)*(1+rng.uniform(-.04,.04))
    g2=np.interp(np.arange(0,len(g)-1,pitch),np.arange(len(g)),g)
    put(g2,t-.01,.16*min(1,5.5/max(d,1))*rng.uniform(.8,1)*(.8 if who.startswith('Extra') else 1))
nz=rng.standard_normal(N).astype(np.float32); b=np.exp(-2*np.pi*180/SR); out+=lfilter([1-b],[1,-b],nz).astype(np.float32)*.02
tr=rd(A+'traffic.wav'); tr=np.tile(tr,int(N/len(tr))+1)[:N]; a=np.exp(-2*np.pi*900/SR); out+=lfilter([1-a],[1,-a],tr).astype(np.float32)*.10
def clink(f0):   # synthesized ceramic-on-wood tap: a few inharmonic damped partials plus a short knock
    n=int(SR*.35); tt=np.arange(n)/SR; x=np.zeros(n,np.float32)
    for m,amp,dec in [(1,1,28),(2.32,.55,40),(4.25,.3,60)]: x+=amp*np.sin(2*np.pi*f0*m*tt)*np.exp(-dec*tt)
    k=rng.standard_normal(n)*np.exp(-tt*300); x+=lfilter([.3],[1,-.6],k)*.8
    return x/np.abs(x).max()
put(clink(2350),3.95,.14); put(clink(2200),11.15,.16)
put(rd('/tmp/cl/wav/gf_where_2.wav'),6.6-.04,.9); put(rd('/tmp/cl/wav/max_atwork_2.wav'),8.5,.9)
fade=np.ones(N,np.float32); fade[:int(SR*.3)]=np.linspace(0,1,int(SR*.3)); fade[-int(SR*.6):]=np.linspace(1,0,int(SR*.6)); out*=fade
w=wave.open('/tmp/dm2/mix.wav','w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes()); w.close()
