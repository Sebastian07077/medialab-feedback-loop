import numpy as np, json, wave, subprocess
SR=48000; D=20.0; N=int(SR*D)
def rd(p):
    w=wave.open(p); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768; return x
out=np.zeros(N,np.float32)
def put(x,t,g):
    i=int(t*SR); x=x[:max(0,N-i)]; out[i:i+len(x)]+=x*g
A='/tmp/dm/a/'
# footstep grains: onsets in the wood bank
s=rd(A+'steps.wav'); env=np.convolve(np.abs(s),np.ones(240)/240,'same'); thr=env.max()*.35
on=[i for i in range(1,len(env)) if env[i]>thr and env[i-1]<=thr]
gr=[]; 
for i in on:
    if gr and i-gr[-1]<SR*.15: continue
    gr.append(i)
grains=[s[max(0,i-200):i+int(SR*.22)]*np.hanning(int(SR*.22)+200 if i>=200 else i+int(SR*.22))[:len(s[max(0,i-200):i+int(SR*.22)])] for i in gr]
grains=[g/np.abs(g).max() for g in grains if len(g)>1000]
print('grains',len(grains))
rng=np.random.default_rng(3)
for k,(t,who,d) in enumerate(json.load(open('/tmp/dm/steps.json'))):
    g=grains[k%len(grains)]; pitch={'Max':1.0,'Clone':1.04,'Girlfriend':1.12}[who]*(1+rng.uniform(-.04,.04))
    idx=np.arange(0,len(g)-1,pitch); g2=np.interp(idx,np.arange(len(g)),g)
    put(g2,t-.01,.16*min(1,5.5/max(d,1))*rng.uniform(.8,1))
# room tone + city through the window
nz=rng.standard_normal(N).astype(np.float32); b=np.exp(-2*np.pi*180/SR); rt=np.zeros(N,np.float32); acc=0
from scipy.signal import lfilter
rt=lfilter([1-b],[1,-b],nz)*.02
out+=rt
tr=rd(A+'traffic.wav'); tr=np.tile(tr,int(N/len(tr))+1)[:N]; tr=lfilter([1-np.exp(-2*np.pi*900/SR)],[1,-np.exp(-2*np.pi*900/SR)],tr); out+=tr*.10
put(rd(A+'couch_creak.wav'),0.95,.35); put(rd(A+'couch_creak.wav'),15.7,.35)
put(rd(A+'gf_where_1.wav'),7.56,.9); put(rd(A+'max_atwork_1.wav'),9.46,.9)
put(rd(A+'clone_pop.wav'),10.08,.6); put(rd(A+'fridge_open.wav'),16.9,.6)
fade=np.ones(N,np.float32); fade[:int(SR*.3)]=np.linspace(0,1,int(SR*.3)); fade[-int(SR*.6):]=np.linspace(1,0,int(SR*.6)); out*=fade
w=wave.open('/tmp/dm/mix.wav','w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes()); w.close()
