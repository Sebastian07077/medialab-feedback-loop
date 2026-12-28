import json,re,sys; sys.path[:0]=['/root/hm','/root/hm/ep']
from au import *
# ---- the cut: new start, old start, old end, new length (None = same speed)
C=[('ren_hand',0,.75,None),('bolt',1.15,2.65,None),('rankA',2.75,3.5,None),('watch',100,101.75,None),('ren_smile',3.75,4.65,None),('shoulder',5.62,6.35,None),('mira_wave',103,103.85,None),('to_stone',6.55,8.25,None),('flicker',8.25,9.1,None),('display',9.1,10.5,1.65),('instructor',10.5,11.5,None),('student',11.5,12.9,1.35),('laughter',13.1,14.0,None),('darius_joke',17.1,19.2,None),('mira_stops',15.25,15.8,.75),('fist',104,105.25,None),('voss',15.8,17.1,1.4),
('burst',19.2,20.75,None),('darius_laugh',20.8,21.5,None),('ren_bolt',21.5,22.6,None),('again',22.6,23.8,None),('darius_low',23.8,24.6,None),('shake',24.65,25.75,None),('wall',25.75,27.25,None),('remnant',27.25,29.05,None),
('guards',29.15,30.12,None),('barrier',30.12,31.15,None),('ren_strike',31.15,32.55,None),('standing',32.55,33.05,None),('mira_scream',33.6,34.5,None),('kael_sees',34.6,35.05,None),('run',35.05,35.95,None),('get_back',35.95,37.0,None),('vet_fight',37.2,38.62,None),('vet_down',38.62,39.6,None),('mark',39.7,41.15,None),('absorb',41.15,42.35,None),
('vision_a',106,106.5,None),('vision_b',107,107.5,None),('vision_c',108,108.5,None),('gasp_eyes',42.7,43.65,None),('between',43.65,44.75,None),('sister',44.75,46.6,None),('strike',46.6,47.42,None),('launch',47.42,48.75,None),('silence',48.75,50.25,None),('stares',50.3,51.2,None),('ren_asks',51.3,52.35,1.6),('hands',52.35,53.2,1.1),
('voss_1',54.2,57.0,2.7),('null',53.2,54.2,None),('voss_2',57.2,58.95,2.0),('silas_wide',109,110.6,None),('silas_close',111,113.0,None),('title',63.12,64.9,2.0)]
t=0;cuts=[]
for n,a,b,L in C:
    L=L or b-a; cuts.append(dict(n=n,a=round(t,3),b=round(t+L,3),o=a,r=(b-a)/L)); t+=L
at={c['n']:c['a'] for c in cuts}
D='/mnt/project-files/hollow-mark/ep01/audio_in/dialogue_v2/'
L=[('nar_power2',2,.30,'','At sixteen, everyone awakens a power.'),('nar_future',3,at['rankA']+.25,'','The stronger your rank, the greater your future.'),('ren_brother',1,at['ren_smile']+.12,'ren','Your turn, brother.'),
('ins_uncl2',1,at['instructor']+.08,'ins','Unclassified?'),('st1_even',4,at['student']+.04,'s1',"He couldn't even get F-rank!"),('dar_power',2,at['darius_joke']+.12,'darius',"What's your power? Disappointment?"),('vos_symbol2',1,at['voss']+.30,'voss','That symbol...'),
('ren_again2',2,at['again']+.15,'ren','Try that again.'),('mir_scream',3,at['mira_scream']+.12,'mira','Kael!'),('vet_back',2,at['get_back']+.32,'vet','Get back!'),('kae_gasp',2,at['absorb']+.12,'kael',''),('vet_protect2',3,at['vision_b']+.25,'','Protect them.'),
('kae_sister2',4,at['sister']+.40,'kael','Get away from my sister.'),('ren_since2',2,at['ren_asks']+.10,'ren','Since when can you use fire?'),('vos_fail',3,at['voss_1']+.25,'voss',"The stone didn't fail to find his power."),('vos_never2',4,at['voss_2']-.05,'voss','It was never designed to measure it.'),
('sol_orders',2,at['silas_wide']+.75,'sold','Your orders?'),('sil_execute',2,at['silas_close']+.55,'silas','Execute him.')]
o={'dur':round(t,2),'talk':{},'lines':[],'cuts':cuts}
for n,k,ts,w,c in L:
    a=trim(load(f'{D}{n}_{k}.mp3')); 
    if n=='kae_gasp': a=a[:int(1.3*SR)]
    o['lines'].append([n,round(ts,2),round(ts+len(a)/SR,2),w,c,k])
    if w:
        h=SR//30; e=np.array([np.sqrt((a[i:i+h]**2).mean()) for i in range(0,len(a),h)]); e=np.clip(e/np.percentile(e,90),0,1.2)**.8; o['talk'].setdefault(w,[]).append([round(ts,3),[round(float(x),2) for x in e]])
for a,b in zip(o['lines'],o['lines'][1:]):
    if b[1]<a[2]+.03: print('OVERLAP',a[0],b[0],round(b[1]-a[2],2))
json.dump(o,open('/root/hm/eng/timeline2.json','w'))
if __name__=='__main__':
    print(o['dur']); print(' '.join(f"{c['n']}={c['a']}" for c in cuts)); [print(l) for l in o['lines']]
