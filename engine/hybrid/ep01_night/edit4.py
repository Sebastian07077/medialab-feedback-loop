# The edit: painted clips to 1080x1920 at 30 frames, with the camera, the light and the lettering of the show on top.
import cv2,numpy as np,json,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
T=json.load(open('/tmp/hy/tl4.json')); N='/mnt/project-files/hollow-mark/ep01/night/'; W,H=1080,1920
FN='/usr/share/fonts/'; bc=lambda s:ImageFont.truetype(FN+'BarlowCondensed-Bold.ttf',s); tk=ImageFont.truetype('/root/hm/fonts/Teko.ttf',10)
def teko(s):
    f=ImageFont.truetype('/root/hm/fonts/Teko.ttf',s)
    try: f.set_variation_by_axes([700])
    except Exception: pass
    return f
_v={}
def clip(p):
    if p not in _v:
        _v.clear(); f=N+'fix/'+p+'.mp4'; import os
        f=f if os.path.exists(f) else N+'out/'+p+'.mp4'
        if p=='flame': f='/mnt/project-files/hollow-mark/ep01/paid/out/flame_motion_1.mp4'
        if p=='fight': f=N+'fix/fight.mp4' if os.path.exists(N+'fix/fight.mp4') else (N+'out/fight_1.mp4' if os.path.exists(N+'out/fight_1.mp4') else '/tmp/hy/rem5g.mp4')
        if p=='title': f='/tmp/hy/gm.mp4'
        c=cv2.VideoCapture(f); r=c.get(5); L=[]
        while 1:
            ok,x=c.read()
            if not ok: break
            L.append(x)
        _v[p]=(L,r)
    return _v[p]
def still(p):
    if p not in _v: _v.clear(); _v[p]=cv2.imread(N+'out/'+p[2:]+'.png')
    return _v[p]
def fit(f,z=1.,cx=.5,cy=.5,dx=0,dy=0):
    h,w=f.shape[:2]; s=max(W/w,H/h)*z; hw,hh=W/2/s,H/2/s; x=np.clip(cx*w+dx/s,hw,w-hw); y=np.clip(cy*h+dy/s,hh,h-hh)
    o=cv2.warpAffine(f,np.float32([[s,0,W/2-s*x],[0,s,H/2-s*y]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if s>1.2: b=cv2.GaussianBlur(o,(0,0),1.8); o=cv2.addWeighted(o,1.4,b,-.4,0)
    return o
ss=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u)))
# zoom from, zoom to, centre x from/to, centre y from/to
CAM={'again':(1.12,1.36,.5,.5,.40,.30),'display':(1.0,1.10,.5,.5,.42,.36),'sister':(1,1,.5,.5,.5,.5),'darius_joke':(1.35,1.6,.5,.52,.33,.31),'ren_hand':(1.22,1.12,.62,.62,.40,.40),'x_shield':(1.0,1.22,.5,.62,.6,.58),'x_darius':(1.2,1.32,.6,.62,.42,.40),'x_foot':(1.0,1.05,.5,.5,.55,.55),'x_mark':(1.0,1.35,.5,.5,.45,.36),'x_trap':(1.1,1.32,.5,.52,.42,.36),'x_launch':(1.0,1.0,.5,.5,.5,.5),'x_recoil':(1.12,1.0,.5,.5,.45,.45),'x_wall':(1.0,1.0,.5,.5,.5,.5),'impact':(1.5,1.5,.4,.4,.44,.44),'rankA':(1.0,1.05,.5,.5,.4,.36),'null0':(1.0,1.14,.5,.5,.5,.5),'null2':(1.6,1.75,.5,.5,.45,.45),'null':(1.25,1.4,.42,.42,.48,.48),'watch':(1.0,1.10,.45,.32,.45,.34),'to_stone':(1,1,.5,.5,.5,.5),'laughter':(1.0,1.05,.5,.5,.5,.5),'mira_stops':(1.02,1.10,.5,.55,.5,.5),'fist':(1.0,1.08,.45,.42,.5,.5),
 'shake':(1.34,1.40,.5,.5,.30,.28),'threat':(1.25,1.5,.5,.5,.36,.30),'mira2':(1.95,2.15,.58,.58,.30,.30),'stares':(1.05,1.15,.55,.58,.35,.33),'voss_1':(1.05,1.34,.5,.5,.38,.33),'voss_2':(1.5,1.85,.5,.5,.31,.31),'silas_wide':(1.0,1.08,.5,.55,.45,.48),'silas_close':(1.15,1.75,.5,.5,.36,.31),'embrace':(1.12,1.02,.5,.5,.55,.5),'vision_a':(1.32,1.42,.5,.5,.47,.45),'vision_b':(1.0,1.12,.5,.52,.55,.52),
 'strike':(1.2,1.4,.52,.60,.42,.42),'hold':(1.75,1.95,.62,.62,.46,.46),'clash':(1.0,1.14,.5,.5,.5,.48),'vet_fall':(1.0,1.08,.5,.5,.5,.5),'cast':(1.45,1.9,.5,.5,.32,.33),'hand2':(1.05,1.12,.55,.6,.5,.5),'launch':(1.18,1.12,.5,.5,.43,.43),'silence':(1.12,1.24,.5,.62,.44,.46)}
# impacts: shot, seconds in, strength, white flash
HIT=[('ren_hand',.35,8,.25),('bolt',.10,14,.35),('burst',.12,20,.3),('x_shield',.42,18,.2),('wall',.0,30,.2),('wall',.35,26,0),('remnant',.55,18,0),('x_foot',.17,48,.12),('x_launch',.05,16,0),('x_recoil',.0,40,.2),('x_wall',.0,30,.2),('x_wall',.41,44,.1),('x_wall',.97,22,0),('x_mark',.12,14,.1),('guards',.36,24,.15),('ren_strike',.0,12,.45),('get_back',.12,14,0),('vet_fight',.55,18,0),('strike',.47,20,0),('hold',.0,30,.15),('clash',.0,30,.25),('clash',.76,34,.2),('vet_fall',.0,40,.3),('vet_fall',.55,34,0),('cast',.0,8,0),('impact',.11,46,.18),('launch',.28,42,.3),('student',.0,0,0),('absorb',.15,12,.2),('between',.2,12,0)]
QK=[('shake',0,1.0,8),('hold',0,.17,6),('clash',0,1.3,5),('again',1.5,1.85,3),('x_launch',0,1.05,5),('x_mark',.1,1.2,3)]
def text(img,lines,cx,cy,col,alpha=1,glow=18,angle=0):
    L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L); y=cy
    for s,f in lines: b=d.textbbox((0,0),s,font=f); d.text((cx-(b[0]+b[2])/2,y),s,font=f,fill=col+(255,)); y+=b[3]+6
    a=np.asarray(L).astype(np.float32); g=cv2.GaussianBlur(a[...,3],(0,0),glow); al=np.clip(a[...,3:]/255,0,1)*alpha; c=np.array(col[::-1],np.float32); o=img.astype(np.float32); o+=g[...,None]/255*c*.75*alpha; o=o*(1-al)+c*al*1.0+(255-c)*al*.55; return np.clip(o,0,255).astype(np.uint8)
def nullsign(img,cx,cy,r,col,alpha):
    m=np.zeros((H,W),np.uint8); cv2.circle(m,(cx,cy),r,255,int(r*.2),cv2.LINE_AA); k=int(r*1.35*.7071); cv2.line(m,(cx-k,cy+k),(cx+k,cy-k),255,int(r*.2),cv2.LINE_AA)
    g=cv2.GaussianBlur(m,(0,0),22).astype(np.float32)/255; a=m.astype(np.float32)[...,None]/255*alpha; c=np.array(col[::-1],np.float32); o=img.astype(np.float32)+g[...,None]*c*1.1*alpha; o=o*(1-a)+(c*.4+153)*a; return np.clip(o,0,255).astype(np.uint8)
# mouths follow the recorded voice: while it sounds the picture runs inside the talking part of the clip, in the pauses it stays on closed lips
import soundfile as sf
TALK={'voss_1':('vos_fail',(.83,1.5),(.05,.78)),'voss_2':('vos_never',(4.0,5.3),(5.42,5.95)),'null_':0,'ren_asks':('ren_since',(.62,2.15),(2.25,2.85)),'silas_close':('sil_execute',(1.79,2.64),(.9,1.7)),'sister':('kae_sister',(2.28,3.15),(3.45,3.62))}
LEAD={'sister':(.6,2.15,1.0)}
# light, blue green red: dusk falls before the wall breaks, the dead knight lies in the same red evening
GRADE={'again':(.42,.42,.78),'watch':(.74,1.02,1.26),'to_stone':(.92,.66,.52),'instructor':(.80,1.0,1.10),'kael_face':(.86,1.0,1.12),'embrace':(.70,.85,1.10),'voss':(.95,1.08,1.28),'voss_1':(.78,.80,1.10),'voss_2':(.78,.80,1.10),'silas_wide':(.80,.84,1.10),'shake':(.42,.42,.78),'mark':(.72,.82,1.05),'absorb':(.68,.80,1.06),'threat':(.86,.94,1.04),'clash':(.74,.92,1.06),'x_launch':(.80,.92,1.06),'x_mark':(.72,.84,1.05),'silas_close':(.80,.80,1.0)}
_tm={}; GH={}
LAD='FEDCBA'
def ladder(f,y,lit,col,alpha=1.):          # the scale everyone is measured on: F to A
    for q,ch in enumerate(LAD):
        on=q==lit; f=text(f,[(ch,teko(66 if on else 54))],540+(q-2.5)*82,y-(6 if on else 0),col if on else (118,128,150),alpha*(1 if on else .55),16 if on else 1)
    return f
def pp(a,b,t): w=b-a; x=t%(2*w); return a+(x if x<w else 2*w-x)
def talkmap(c):
    n=c['n']
    if n in _tm: return _tm[n]
    ln,(a,b),(ca,cb)=TALK[n]; l=next(x for x in T['lines'] if x[0]==ln); x,sr=sf.read(f'/tmp/hy/v4/{ln}.wav'); h=sr//30; e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x),h)]); on=e>e.max()*.10
    for i in range(1,len(on)-3):
        if on[i-1] and not on[i] and on[i:i+4].any(): on[i]=True          # breaths between words are not pauses
    out=[]; tt=tc=0; N0=round(c['a']*30)
    for k in range(round((c['b']-c['a'])*30)):
        t=(N0+k)/30; j=int((t-l[1])*30); u=k/30
        if n in LEAD and u<LEAD[n][2]: q0,q1,ue=LEAD[n]; out.append(q0+(q1-q0)*u/ue); continue
        if n in LEAD and tt==0 and not(0<=j<len(on) and on[j]): out.append(LEAD[n][1]); continue      # no jump before the first word
        if 0<=j<len(on) and on[j]: out.append(pp(a,b,tt)); tt+=1/30
        else: out.append(pp(ca,cb,tc)); tc+=1/30
    _tm[n]=out; return out
def frame(c,u,k):
    n,p=c['n'],c['p']; L=c['b']-c['a']; v=u/L
    if p[:2]=='s_': f=still(p)
    else:
        F,r=clip(p); q=(c['i']+u*c['s'])
        if n=='again': q=1.45+.38*u/.35 if u<.35 else 1.83+(u-.35)*.65
        if n=='impact': q=2.57+u*.5
        if n=='x_foot': q=2.72-u*3.2 if u<.17 else (u-.17)*1.1      # the step comes down, then the floor answers
        if n=='launch': q=2.91+u*2.5 if u<.28 else 3.61+(u-.28)*.75      # thrown, not floating
        if n in TALK: m=talkmap(c); q=m[min(len(m)-1,int(round(u*30)))]
        if p=='title': q=63.36+q+ (0 if q<.2 else .15) if 0 else min(len(F)/r-.05, len(F)/r-1.55+q)
        f=F[min(len(F)-1,int(q*r+.5))]
    if n in('watch','student'):                 # the far crowd stays behind the acting: softer and darker
        h=f.shape[0]; y1=int(h*.205); b=cv2.GaussianBlur(f[:y1+40],(0,0),4.5).astype(np.float32)*np.float32([.86,.78,.74]); m=np.clip((y1-np.arange(y1+40))/30+.5,0,1)[:,None,None].astype(np.float32); f=f.copy(); f[:y1+40]=(b*m+f[:y1+40]*(1-m)).astype(np.uint8)
    g=GRADE.get(n)
    if g: w=.3+.7*ss(v) if n=='shake' else 0. if n=='again' else ss((u-.85)/.45) if n=='to_stone' else 1.; f=np.clip(f.astype(np.float32)*(1+(np.float32(g)-1)*w),0,255).astype(np.uint8)
    a=CAM.get(n,(1.0,1.035,.5,.5,.5,.5)); e=v if n!='null0' else ss(v); z=a[0]+(a[1]-a[0])*e; x=a[2]+(a[3]-a[2])*e; y=a[4]+(a[5]-a[4])*e; dx=dy=0; fl=0
    if n=='launch': w=ss(u/.3); z=1.5-.34*w; x=.40+.10*w; y=.44
    if n=='title': z=1;x=y=.5
    for hn,ht,s,w in HIT:
        d=(u-ht)*30
        if hn==n and -.01<=d<10: dx+=-s*np.cos(d*2.6)*np.exp(-d*.42); dy+=s*.7*np.sin(d*2.9+.6)*np.exp(-d*.42); z*=1+.0016*s*np.exp(-d*.45); fl=max(fl,w*np.exp(-d*.8))
    for hn,t0,t1,s in QK:
        if hn==n and t0<=u<t1: dx+=s*np.sin(k*2.4); dy+=s*np.cos(k*3.1)
    f=fit(f,max(z,1.0+(.02 if (dx or dy) else 0)),x,y,dx,dy)
    if n=='rankA': al=ss(u/.12); f=text(f,[('RANK',teko(62)),('A',teko(200)),('LIGHTNING',teko(84))],int(W*.5+(.5-x)*0),TXT['rankA'][1],(150,245,255),al); f=ladder(f,548,min(5,int(u/.05)),(150,245,255),al)
    if n=='display':
        cx,cy=TXT['display']; 
        if u<.72: 
            f=ladder(f,570,int(u/.1)%6 if u<.6 else -1,(200,150,255),.95 if u<.6 else .5)
            if int(u*14)%3: f=text(f,[('ANALYZING...',teko(74))],cx,cy-40,(200,150,255),.9)
        else:
            f=ladder(f,570,-1,(200,150,255),.45); al=1 if u>.9 else (.4+.6*(k%2)); f=nullsign(f,cx,cy-70,108,(178,110,255),al); f=text(f,[('UNCLASSIFIED',teko(92))],cx,cy+115,(214,170,255),al)
    if n=='threat' and u>.42:
        al=ss((u-.42)/.1); o=f.copy(); y0=1330; cv2.rectangle(o,(200,y0),(880,y0+130),(18,8,14),-1); cv2.rectangle(o,(200,y0),(880,y0+130),(60,60,235),5); f=cv2.addWeighted(o,al*.9,f,1-al*.9,0); f=text(f,[('THREAT LEVEL: B',teko(88))],540,y0+26,(255,92,80),al,12)
    if n.startswith('vision'):
        pass
        if u<.07 and n=='vision_a': fl=.6
    if n=='x_mark' and u>.75:                    # the dead man looks out of the living one, in and out like a bad signal
        g=GH.setdefault(0,cv2.GaussianBlur(fit(cv2.imread(N+'out/mem_war.png'),1.9,.545,.52),(0,0),1.2)).astype(np.float32); al=ss((u-.75)/.4)*(.62 if (k//2)%3 else .22); o=f.astype(np.float32); f=np.clip(o*(1-al*.75)+g*al*np.float32([.7,.95,1.25]),0,255).astype(np.uint8)
    if n=='launch' and u<.28: b=31; K=np.zeros((b,b),np.float32); cv2.line(K,(0,b//2-6),(b-1,b//2+6),1,1); y=(f.shape[0]*0+np.clip((1180-np.arange(H))/160,0,1))[:,None,None].astype(np.float32); f=(cv2.filter2D(f,-1,K/K.sum())*y+f*(1-y)).astype(np.uint8)   # speed, only up where the body flies
    if n=='vet_fall' and u<.066: m=(cv2.cvtColor(cv2.GaussianBlur(f,(0,0),2),cv2.COLOR_BGR2GRAY)>88)[...,None]; f=np.where(m,np.uint8([225,240,250]),np.uint8([14,8,60])) if u<.03 else np.where(m,np.uint8([20,10,14]),np.uint8([60,120,255])); fl=0
    if n=='impact':                    # the impact drawing: three frames of pure black, bone white and ember
        g=cv2.cvtColor(cv2.GaussianBlur(f,(0,0),2.2),cv2.COLOR_BGR2GRAY); m=(g>78)[...,None]; j=int(int(u*30+.5)/1.7); A,B=[((8,6,10),(225,240,250)),((225,240,250),(8,6,10)),((10,6,14),(30,120,255))][min(2,j)]; f=np.where(m,np.array(B,np.uint8),np.array(A,np.uint8)); fl=0
        yy,xx=np.mgrid[0:H,0:W]; an=np.arctan2(yy-1010,xx-820); rr=np.hypot(yy-1010,xx-820); ry=((np.sin(an*37+j)+np.sin(an*61+2*j))>1.35)&(rr>520); f[ry]=B if j!=1 else A
    if fl: f=np.clip(f.astype(np.float32)+255*fl,0,255).astype(np.uint8)
    return f
TXT=json.load(open('/tmp/hy/txt.json'))
def render(cuts,out,crf=14):
    P=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset fast -crf {crf} -pix_fmt yuv420p {out}',shell=True,stdin=subprocess.PIPE)
    for c in cuts:
        a,b=round(c['a']*30),round(c['b']*30)
        for k in range(a,b): P.stdin.write(frame(c,(k-a)/30,k).tobytes())
    P.stdin.close(); P.wait()
if __name__=='__main__':
    if sys.argv[1]=='seg':
        i,m=int(sys.argv[2]),int(sys.argv[3]); C=T['cuts']; tot=C[-1]['b']; mine=[c for c in C if i*tot/m<=c['a']<(i+1)*tot/m]; render(mine,f'/tmp/hy/seg_{i}.mp4')
    else:                                         # stills: shot names with optional :seconds
        for j,s in enumerate(sys.argv[2:]): n,_,u=s.partition(':'); c=next(x for x in T['cuts'] if x['n']==n); u=float(u or .5); cv2.imwrite(f'/tmp/hy/st_{j:02d}.jpg',cv2.resize(frame(c,u,round((c["a"]+u)*30)),(360,640),interpolation=cv2.INTER_AREA))
