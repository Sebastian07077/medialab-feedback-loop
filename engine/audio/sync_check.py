import json,numpy as np,soundfile as sf
C=json.load(open('/tmp/cues5.json')); x,sr=sf.read('/tmp/d5stem_effects.wav'); x=x.mean(1); d=np.abs(np.diff(x,prepend=0)); h=int(.002*sr)
e=np.array([d[i:i+h].mean() for i in range(0,len(d)-h,h)])
for c in C['cues']:
    if c['prof'] in('catch','flame','lightning','stone','block','medium','heavy','super','slam'):
        i=int(c['t']/.002); w=e[i-60:i+60]; k=np.argmax(np.diff(w)); print(c['prof'],c['t'],'sharpest onset',(k+1-60)*2,'ms')
