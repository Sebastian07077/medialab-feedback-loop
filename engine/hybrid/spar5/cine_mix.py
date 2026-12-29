import json,re
src=open('/home/user/medialab-feedback-loop/engine/audio/mix_benchmark2.py').read()
json.dump({'dur':5.25,'story':{'0':0,'5.25':5.25},'cues':[]},open('/tmp/cues5.json','w')); exec(src[:src.index("CRK=")])
vl=src[src.index('def voc('):]; exec(vl[:vl.index('\n')])
A1,HK,A3=1.083,1.875,2.875
bed(A,'crowd_cheer',0,5.25,.07,.4,.6,.9); noise(0,1.0,.05,300,420,A)
hit('body_hit',.45,.12,1.9,.15,.3); noise(.55,.30,.10,300,600,None,.4,.3)                                              # weight goes into the back foot
hit('body_hit',.96,.22,1.5,.15,.3); noise(.93,.16,.46,500,2600,None,.4,-.2); hit('claw_swing',1.03,.22,1.2); voc(1,.90,.40,0,.35)
hit('body_hit',A1,.42,1.35,.22,-.2); crack(A1,.20); sub(A1,.10); noise(A1+.03,.14,.22,2200,800,None,-.2,.1)              # fist on forearm guard: short and hard
noise(1.33,.26,.16,900,350,None,0,.3); hit('body_hit',1.42,.16,1.7,.13,.3); voc(2,1.72,.36,0,.35)
noise(1.76,.24,.62,300,1900,None,.4,-.5); hit('claw_swing',HK,.40,.75); hit('body_hit',1.83,.16,1.8,.12,-.4); noise(1.96,.30,.24,1200,300,None,-.4,.3)       # the hook finds air
hit('body_hit',2.12,.14,1.6,.15,.2); noise(2.22,.42,.10,220,520,None,-.4,-.3)
hit('body_hit',2.72,.30,1.3,.18,-.4); noise(2.70,.19,.60,320,2600,None,-.5,.2,.8)
hit('body_hit',A3,1.15,.72,.6,.15); hit('heavy_slam',A3,.62,1.15,.7,.1,.3); crack(A3,.55,.04); sub(A3,.95); noise(A3+.03,.22,.26,1800,400,None,.1,.4); voc(5,A3+.05,.42,0,.4,.95)
bed(X,'quake',3.02,3.42,.16,.02,.25,2.2); noise(3.02,.40,.20,1500,600,None,.2,.5); hit('body_hit',3.44,.22,1.5,.15,.5)                                      # boots dragged over stone
hit('body_hit',3.62,.10,2.0,.12,-.3); hit('breath_scared',3.95,.16,.9,.9,.4); hit('body_hit',4.45,.10,1.9,.12,.4)
x=wet(X)*.7+np.tanh(X*.8)/.8*.62+A*.6+V*.62; x=np.tanh(x*1.1)/1.1; x[-int(.35*SR):]*=np.linspace(1,0,int(.35*SR))[:,None]; master(x,'/tmp/hy/cine.wav')
