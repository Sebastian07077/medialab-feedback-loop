import json, numpy as np, soundfile as sf
TAKE = {1:'',2:'_b',3:'_b',4:'',5:'',6:'',7:'_b',8:'',9:''}
GAP_BEFORE = {1:.15,2:.6,3:1.6,4:1.0,5:2.0,6:1.4,7:1.6,8:1.4,9:1.6}
TAIL = 4.4
A='/mnt/project-files/murkwell-shorts/sneeze_money/audio_in/narration/'
sr=48000; t=0; lines=[]; chunks=[]
for n in range(1,10):
    import subprocess
    x=subprocess.run(['ffmpeg','-loglevel','error','-i',f'{A}line_{n}{TAKE[n]}.mp3','-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(x,np.float32)
    al=json.load(open(f'{A}line_{n}{TAKE[n]}.alignment.json'))
    al=al.get('alignment',al)
    ch,cs,ce=al['characters'],al['character_start_times_seconds'],al['character_end_times_seconds']
    t+=GAP_BEFORE[n]; words=[]; cur=''; ws=None
    for c,s,e in zip(ch+[' '],cs+[cs[-1]],ce+[ce[-1]]):
        if c==' ':
            if cur: words.append({'w':cur,'s':round(t+ws,3),'e':round(t+we,3)}); cur=''
        else:
            if not cur: ws=s
            cur+=c; we=e
    chunks.append((int(t*sr),x)); lines.append({'n':n,'take':TAKE[n] or '_a','start':round(t,3),'end':round(t+len(x)/sr,3),'text':''.join(ch),'words':words})
    t+=len(x)/sr
dur=round(t+TAIL,3)
v=np.zeros(int(dur*sr)+1,np.float32)
for o,x in chunks: v[o:o+len(x)]+=x
sf.write('/tmp/sn/work/voice.wav',v,sr)
json.dump({'duration':dur,'lines':lines},open('/tmp/sn/work/timeline.json','w'),indent=1)
for l in lines: print(l['n'],l['start'],l['end'],' '.join(f"{w['w']}@{w['s']}" for w in l['words']))
print('dur',dur)
