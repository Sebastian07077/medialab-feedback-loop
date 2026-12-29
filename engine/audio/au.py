import numpy as np, subprocess, soundfile as sf
SR=48000
def load(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).astype(np.float64)
def trim(a,th=.012,pre=.02,post=.06):
    e=np.abs(a); m=e.max()+1e-9; i=np.where(e>th*m*1.5)[0]; return a[max(0,i[0]-int(pre*SR)):i[-1]+int(post*SR)]
def rms(a): return 20*np.log10(np.sqrt((a**2).mean())+1e-9)
S='/mnt/project-files/hollow-mark/ep01/audio_in/sfx/'; _c={}
def sfx(n):
    if n not in _c: a=load(S+n+'_1.mp3'); _c[n]=a/(np.abs(a).max()+1e-9)
    return _c[n]
def resamp(a,r):   # r>1 = higher and shorter
    i=np.arange(0,len(a)-1,r); return np.interp(i,np.arange(len(a)),a)
def place(buf,a,t,g=1.,pan=0.,fin=0.,fout=.04):
    a=a.copy(); f=int(fin*SR); 
    if f: a[:f]*=np.linspace(0,1,f)
    f=min(len(a),int(fout*SR)); a[len(a)-f:]*=np.linspace(1,0,f); i=int(round(t*SR))
    if i<0: a=a[-i:]; i=0
    a=a[:max(0,buf.shape[0]-i)]; l=np.cos((pan+1)*np.pi/4)*1.414; r=np.sin((pan+1)*np.pi/4)*1.414; buf[i:i+len(a),0]+=a*g*l; buf[i:i+len(a),1]+=a*g*r
def cut(n,frm=0.,dur=None,rate=1.):
    a=sfx(n); a=a[int(frm*SR):]; a=resamp(a,rate) if rate!=1 else a; return a[:int(dur*SR)] if dur else a
def peak(n,t,dur=None,rate=1.,lead=.06):  # returns (audio, start time) so that the loudest moment lands on t
    k=np.abs(sfx(n)).argmax()/SR; frm=max(0,k-lead*rate); return cut(n,frm,dur,rate),t-(k-frm)/rate
def master(x,out,I=-14,tp=-1.5):
    sf.write('/tmp/_m.wav',x.astype(np.float32),SR); import json,re
    r=subprocess.run(['ffmpeg','-hide_banner','-i','/tmp/_m.wav','-af',f'alimiter=limit=.7:level=0,loudnorm=I={I}:TP={tp}:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(re.search(r'\{[^{}]*\}\s*$',r).group(0))
    g=I-float(j['input_i']); subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/_m.wav','-af',f'volume={g:.2f}dB,aresample=192000,alimiter=limit={10**((tp-.3)/20):.4f}:attack=2:release=60:level=0,aresample=48000','-ar','48000',out],check=True)
    r=subprocess.run(['ffmpeg','-hide_banner','-i',out,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; print(out,re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1],'LUFS peak',re.findall(r'Peak:\s+(-?[\d.]+)',r)[-1])
