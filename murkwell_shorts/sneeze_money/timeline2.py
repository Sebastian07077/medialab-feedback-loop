import json, numpy as np, soundfile as sf, subprocess
CUTS=[[3.4,3.8],[17.0,17.2],[22.95,23.4],[30.95,31.3],[39.3,40.3],[48.8,49.0],[55.2,55.5]]; HOOK=3.3; RW=.55; OLD_END=63.9
def T(o):
    n=o
    for a,b in CUTS:
        if o>=b: n-=b-a
        elif o>a: n-=o-a
    return n+HOOK+RW
DUR=round(T(OLD_END),3)
A='/mnt/project-files/murkwell-shorts/sneeze_money/audio_in/narration/'; sr=48000
old=json.load(open('/tmp/sn/work/timeline.json'))
def dec(p): return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',p,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32)
v=np.zeros(int(DUR*sr)+sr,np.float32); lines=[]
h=dec(A+'hook_3.mp3'); al=json.load(open(A+'hook_3.alignment.json')); al=al.get('alignment',al)
o=.05; v[int(o*sr):int(o*sr)+len(h)]+=h
ws=[];cur='';st=None
for c,s,e in zip(al['characters']+[' '],al['character_start_times_seconds']+[0],al['character_end_times_seconds']+[0]):
    if c==' ':
        if cur: ws.append({'w':cur,'s':round(o+st,3),'e':round(o+en,3)}); cur=''
    else:
        if not cur: st=s
        cur+=c; en=e
lines.append({'n':0,'start':o,'end':o+len(h)/sr,'words':ws})
TAKE={1:'',2:'_b',3:'_b',4:'',5:'',6:'',7:'_b',8:'',9:''}
for L in old['lines']:
    x=dec(f"{A}line_{L['n']}{TAKE[L['n']]}.mp3"); s0=T(L['start']); i=int(s0*sr); v[i:i+len(x)]+=x
    lines.append({'n':L['n'],'start':round(s0,3),'end':round(s0+len(x)/sr,3),'words':[{'w':w['w'],'s':round(T(w['s']),3),'e':round(T(w['e']),3)} for w in L['words']]})
v=v[:int(DUR*sr)]
import os; os.makedirs('/tmp/sn/work2',exist_ok=True)
sf.write('/tmp/sn/work2/voice.wav',v,sr); json.dump({'duration':DUR,'lines':lines},open('/tmp/sn/work2/timeline.json','w'),indent=1)
print('dur',DUR); [print(l['n'],l['start'],l['end']) for l in lines]
