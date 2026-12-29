# The painted cut. A shot lasts as long as its performance needs. Pauses inside a take are shortened, never the words.
import json,sys,subprocess,os; sys.path[:0]=['/root/hm','/root/hm/ep']
from au import *
B='/mnt/project-files/hollow-mark/ep01/audio_in/dialogue_v'
# shot, old start, old end (for score and effects cues), new length, picture, in-point, speed
C=[('ren_hand',0,.75,.85,'m_x_hand',.42,1),('bolt',1.15,2.65,.85,'m_bolt',1.2,1),('rankA',2.75,3.5,.9,'m_rankA',.3,1),('null0',200,201.7,1.5,'m_null',.95,1),('watch',100,102.2,2.2,'m_watch',.7,1),
('ren_smile',3.75,4.65,1.75,'m_ren_smile',.3,1),('to_stone',6.55,8.25,1.1,'m_to_stone',.5,1),('flicker',8.25,9.1,1.0,'m_touch',1.35,1),('display',9.1,10.5,1.9,'m_display',.4,1),('instructor',10.5,11.5,1.1,'m_ins',0,1),('student',11.5,12.9,1.75,'m_student',.3,1),('laughter',115,117.2,.75,'m_laugh',1.4,1),
('darius_joke',17.1,19.2,2.7,'m_darius',.3,1),('mira_stops',15.25,15.8,.8,'m_ren_mira',.8,1),('kael_face',104,105.25,1.35,'m_kael_face',.95,1),('fist',300,301,.65,'m_fist',2.05,1),('voss',15.8,17.1,1.6,'m_voss',.85,1),
('cast',700,700.4,.37,'m_darius',2.95,1),('burst',19.2,20.75,1.05,'m_burst',.1,1.25),('x_shield',21.2,22.1,1.15,'m_x_shield',.35,1),('again',22.1,23.8,1.85,'m_again',.4,1),('x_darius',710,711,.75,'m_x_darius',.1,1.6),('shake',24.65,25.75,.85,'m_again',2.62,.37),('wall',25.75,27.25,1.1,'m_x_claw',.42,1.15),('remnant',27.25,29.05,1.15,'m_x_enter',.62,1),('x_foot',711,712,.8,'m_x_foot',0,1),('threat',400,401,1.25,'m_threat',1.2,1),
('guards',29.15,31.1,1.05,'m_guards',1.1,1),('ren_strike',31.15,32.55,.9,'m_ren_strike',0,1),('mira_scream',33.6,34.5,1.25,'m_mira_call',1.75,1),('run',35.05,35.95,.75,'m_run',.4,1.25),('get_back',35.95,37.0,2.4,'m_vet_stand',.05,1),('vet_fall',701,702,1.0,'m_vet_fall',.7,2.2),('vet_fight',37.2,38.62,.7,'m_vet_blow',1.1,1),
('null2',707,707.2,.2,'m_null',.95,1),('mark',39.7,41.15,1.5,'m_mark',.1,1),('absorb',41.15,42.35,1.2,'m_absorb',.2,1.2),('x_mark',712,713,1.6,'m_x_mark',0,1.2),('vision_a',106,106.5,.85,'s_mem_wife',0,1),('vision_b',107,107.5,.75,'s_mem_war',0,1),('between',43.65,44.75,.95,'m_tower',1.1,1),('x_trap',713,714,.95,'m_x_trap',.75,1.6),('sister',44.75,46.6,3.45,'flame',.35,1),
('x_launch',714,715,1.05,'m_x_launch',.1,2.05),('strike',46.6,47.11,.4,'fight',1.1,1),('hold',47.11,47.42,.17,'fight',1.50,1),('clash',702,703,1.1,'m_clash',1.4,1),('impact',47.42,47.6,.1667,'fight',2.57,1),('x_recoil',715,716,.8,'m_x_recoil',1.0,2.2),('launch',47.6,48.75,.45,'fight',2.91,1),('x_wall',716,717,1.15,'m_x_wall',.05,2.0),('silence',48.75,49.6,.6,'fight',3.9,1),('hand',49.6,50.25,1.0,'m_hand',.5,1),('stares',50.3,51.2,.55,'m_fear',.6,1),('ren_asks',51.3,52.35,3.1,'m_ren_ask',.3,1),
('hand2',704,705,.95,'m_hand',1.7,1),('voss_1',54.2,57.0,2.5,'m_voss2',.2,1),('null',53.2,54.2,.45,'m_null',1.25,1),('voss_2',57.2,58.95,2.4,'m_voss2',3.4,1),('embrace',600,601,1.4,'m_embrace',.4,1),('silas_wide',109,110.6,.85,'m_silas_wide',.4,1),('silas_close',111,113.0,2.0,'m_silas',.9,1),('title',63.12,64.9,1.2,'title',0,1)]
t=0;cuts=[]
for n,a,b,L,p,i,sp in C: L=round(L*30)/30; cuts.append(dict(n=n,a=round(t,4),b=round(t+L,4),o=a,r=(b-a)/L,p=p,i=i,s=sp)); t+=L
at={c['n']:c['a'] for c in cuts}
HB='4/nar_hook_b_3'
# id, take, slices kept [(from,to,gap after)], start, speaker, caption, tempo
L=[('nar_1',HB,[(.04,1.0,.10),(1.25,3.12,0)],.05,'','In this world, your rank determines everything.',1.15),('nar_2',HB,[(3.75,5.17,0)],at['null0']+.02,'','But in 800 years,',1.06),('nar_3',HB,[(5.65,7.72,0)],at['watch']+.05,'','nobody had ever received his.',1.04),
('ren_brother','3/ren_brother_a_3',[(2.12,2.95,.12),(3.34,3.95,0)],at['ren_smile']+.32,'ren','Your turn, brother.',1),('ins_uncl','3/ins_uncl_a_1',[(.60,1.75,0)],at['instructor']+.0,'ins','Unclassified?',1.05),('st1_even','3/st1_even_a_1',[(.85,3.05,0)],at['student']+.04,'s1',"He couldn't even get F-rank!",1.03),
('dar_quiet','4/dar_quiet_a_2',[(0,1.95,.13),(2.55,3.5,0)],at['darius_joke']+.06,'darius',"So what's your power?|Disappointment?",1.04),('vos_symbol','4/vos_symbol_b_2',[(.15,.55,.12),(.85,1.85,0)],at['voss']+.1,'voss','That symbol...',1),('ren_again','3/ren_again_b_2',[(.05,1.4,0)],at['again']+.35,'ren','Try that again.',1),
('mir_scream','3/mir_scream_a_2',[(0,1.0,0)],at['mira_scream']+.28,'mira','Kael!',1),('vet_stand','4/vet_stand_a_3',[(.45,.85,.2),(1.35,3.1,0)],at['get_back']+.1,'vet','Not one more step.',1.03),('kae_gasp','3/kae_gasp_a_2',[(.05,1.6,0)],at['absorb']+.08,'kael','',1),('vet_inside','4/vet_inside_a_1',[(.05,1.45,0)],at['vision_a']+.02,'','Protect them.',1),
('kae_sister','3/kae_sister_a_5',[(.2,.95,.30),(1.6,2.9,0)],at['sister']+1.0,'kael','Get away|from my sister!',1),('kae_yell','3/kae_yell_a_2',[(.12,1.45,0)],at['impact']-.12,'kael','',1),('kae_breath','3/kae_breath_a_1',[(.05,1.6,0)],at['silence']+.2,'kael','',1),
('ren_since','3/ren_since_a_1',[(.12,1.3,.12),(1.75,3.25,.08),(3.4,4.25,0)],at['ren_asks']-.36,'ren','Kael...|since when can you use fire?',1.06),('vos_fail','3/vos_fail_a_2',[(0,1.8,.25),(2.2,3.65,0)],at['hand2']+.05,'voss',"The stone didn't fail|to find his power.",1.04),('vos_never','3/vos_never_a_1',[(.2,3.02,0)],at['voss_2']-.48,'voss','It was never designed|to measure it.',1),
('sol_orders','3/sol_orders_a_1',[(.15,1.2,0)],at['embrace']+.32,'sold','Your orders?',1),('sil_execute','4/sil_execute_b_2',[(1.48,2.5,0)],at['silas_close']+.78,'silas','Execute him.',1)]
def take(src,sl,tempo):
    v,n=src.split('/'); x=load(f'{B}{v}/{n}.mp3'); o=[]
    for a,b,g in sl:
        s=x[int(a*SR):int(b*SR)].copy(); q=int(.015*SR); s[:q]*=np.linspace(0,1,q); f=int(.05*SR); s[-f:]*=np.linspace(1,0,f); o+=[s,np.zeros(int(g*SR))]
    x=np.concatenate(o)
    if tempo!=1:
        sf.write('/tmp/hy/_t.wav',x.astype(np.float32),SR); subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/hy/_t.wav','-af',f'atempo={tempo}','/tmp/hy/_u.wav']); x=sf.read('/tmp/hy/_u.wav')[0]
    return x,(sl[0][1]-sl[0][0]+sl[0][2])/tempo
if __name__=='__main__':
    os.makedirs('/tmp/hy/v4',exist_ok=True); o=dict(dur=round(t,3),lines=[],cuts=cuts)
    for n,src,sl,ts,w,c,tm in L: x,sp=take(src,sl,tm); sf.write(f'/tmp/hy/v4/{n}.wav',x.astype(np.float32),SR); o['lines'].append([n,round(ts,3),round(ts+len(x)/SR,3),w,c,round(sp,3)])
    json.dump(o,open('/root/hm/eng/timeline2.json','w')); json.dump(o,open('/tmp/hy/tl4.json','w')); print(o['dur'])
    for a,b in zip(o['lines'],o['lines'][1:]):
        if b[1]<a[2]+.02: print('OVERLAP',a[0],b[0],round(b[1]-a[2],2))
    for l in o['lines']: print(l[0],l[1],l[2],[x['n']+f"({x['b']-l[2]:+.2f})" for x in cuts if x['a']<l[2]-.02 and x['b']>l[1]])
