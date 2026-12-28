# A painted Kael cut into parts and driven by the engine's skeleton
import cv2,numpy as np,json,subprocess,sys
P='/mnt/project-files/hollow-mark/ep01/paid/out/'; J=json.load(open('/tmp/hy/joints.json'))
def src(n,grade=False):
    im=cv2.imread(P+n+'.png').astype(np.float32); m=cv2.imread(f'/tmp/seg/{n}_m.png',0).astype(np.float32)/255
    if grade: im=im*np.array([.70,.88,1.16]); im[...]=np.clip(im,0,255)
    return np.dstack([im,np.where(m>.55,1,np.clip((m-.3)/.25,0,1))*255]).clip(0,255).astype(np.uint8)
S={'c':(src('flame_key_c1'),0),'a':(src('flame_key_a1'),768),'f':(src('key_fist',True),1536)}
def N(s,p): return np.array([[x*1.152-S[s][1],y*1.152] for x,y in p],np.float32)
def part(s,poly,a,b,feather=2):
    im=S[s][0]; m=np.zeros(im.shape[:2],np.uint8); q=N(s,poly); cv2.fillPoly(m,[q.astype(np.int32)],255,cv2.LINE_AA); o=im.copy(); o[...,3]=np.minimum(o[...,3],m); a,b=N(s,[a,b]); return o,a,b
Pt=dict(
 head=part('c',[(195,180),(505,180),(510,390),(450,400),(395,428),(345,465),(300,478),(272,455),(256,425),(195,300)],(375,440),(345,200)),
 torso=part('f',[(1595,335),(1690,378),(1785,318),(1845,350),(1870,420),(1845,560),(1835,690),(1865,868),(1730,875),(1565,866),(1580,812),(1614,800),(1612,700),(1592,640),(1590,600),(1568,430),(1560,385)],(1695,372),(1705,770)),
 uaR=part('f',[(1535,372),(1600,385),(1592,560),(1575,632),(1480,640),(1468,590),(1505,450)],(1568,410),(1505,600)),
 faR=part('f',[(1470,585),(1585,600),(1602,690),(1618,760),(1602,812),(1528,812),(1500,720),(1472,650)],(1520,612),(1562,770)),
 uaL=part('f',[(1838,350),(1890,358),(1912,430),(1935,620),(1848,645),(1845,500)],(1872,395),(1888,612)),
 faL=part('f',[(1845,585),(1936,585),(1952,760),(1946,842),(1858,838),(1850,700)],(1888,612),(1902,835)),
 haL=part('f',[(1505,700),(1600,705),(1618,760),(1602,812),(1528,812)],(1545,700),(1565,800)),
 thR=part('a',[(925,815),(1050,850),(1045,880),(938,1040),(930,1066),(833,1062),(838,975)],(985,850),(884,1035)),
 shR=part('a',[(830,1000),(938,1012),(926,1130),(934,1194),(822,1194),(836,1130)],(884,1035),(876,1190)),
 thL=part('a',[(1055,852),(1185,815),(1272,1060),(1162,1080)],(1115,850),(1218,1045)),
 shL=part('a',[(1152,1020),(1266,1010),(1302,1150),(1308,1194),(1200,1194),(1162,1060)],(1215,1045),(1254,1190)),
 tail=part('a',[(675,370),(940,370),(960,440),(845,445),(675,515)],(945,415),(690,460)))
W,H=1080,1920
def put(C,p,A,B,wk=1,sc=1,key=None):
    im,a,b=p; A=np.array(A[:2],np.float32); B=np.array(B[:2],np.float32); u=b-a; l=np.linalg.norm(u); v=B-A; L=max(np.linalg.norm(v),l*sc*.35); vd=v/(np.linalg.norm(v)+1e-6); u=u/l
    n0=np.array([-u[1],u[0]]); n1=np.array([-vd[1],vd[0]]); M=np.outer(vd*(L/l),u)+np.outer(n1*(sc*wk),n0); t=A-M@a; w=cv2.warpAffine(im,np.column_stack([M,t]).astype(np.float32),(W,H),flags=cv2.INTER_AREA if sc<.7 else cv2.INTER_LINEAR)
    al=w[...,3:4].astype(np.float32)/255; ys,xs=np.where(w[...,3]>0)
    if len(ys): y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; C[y0:y1,x0:x1]=(C[y0:y1,x0:x1]*(1-al[y0:y1,x0:x1])+w[y0:y1,x0:x1,:3]*al[y0:y1,x0:x1]).astype(np.uint8)
def boot(C,k,a,s):
    d=k-a; d=d/(np.linalg.norm(d)+1e-6); R=np.array([[-d[1],-d[0]],[d[0],-d[1]]]) # up the shin
    q=[(-.30,-.34),(.32,-.34),(.30,.05),(.34,.42),(-.62,.42),(-.86,.30),(-.80,.12),(-.34,-.02)]; pts=np.array([a+np.array([x,y])*s for x,y in q]); p=pts.astype(np.int32)
    cv2.fillPoly(C,[p],(52,70,96),cv2.LINE_AA); cv2.fillPoly(C,[np.array([a+np.array([x,y])*s for x,y in [(-.62,.33),(.34,.33),(.34,.42),(-.62,.42),(-.86,.30)]]).astype(np.int32)],(28,34,46),cv2.LINE_AA); cv2.polylines(C,[p],True,(16,14,18),3,cv2.LINE_AA)
def bg(): return cv2.imread('/tmp/hy/plate.jpg')
BG=bg(); sm={}
def draw(i):
    j={k:np.array(v) for k,v in J[i].items()}; C=BG.copy(); sc=.42
    foot=(j['ftL'][:2]+j['ftR'][:2])/2; cv2.ellipse(C,(int(foot[0]),int(max(j['ftL'][1],j['ftR'][1])+34)),(int(abs(j['ftL'][0]-j['ftR'][0])/2+110),24),0,0,360,(70,78,96),-1,cv2.LINE_AA)
    sh=abs(j['uaL'][0]-j['uaR'][0]); wk=float(np.clip(sh/118,.62,1.05)); nk=j['neck']
    pj=J[max(0,i-5)]; vel=nk[:2]-np.array(pj['neck'][:2]); tip=nk[:2]+np.array([95-vel[0]*1.6,60-min(80,abs(vel[0])*1.4)+8*np.sin(i*.35)]); put(C,Pt['tail'],nk+np.array([8,4,0]),np.append(tip,0),1,.36)
    for s in ('R','L'):
        k,a=j['sh'+s],j['ft'+s]; boot(C,k[:2],a[:2]+np.array([0,8]),78); put(C,Pt['sh'+s],k,a,1,.46); put(C,Pt['th'+s],j['th'+s]+np.array([0,-12,0]),k,1,.46)
    def arm(s): put(C,Pt['ua'+s],j['ua'+s],j['fa'+s],1,sc); (put(C,Pt['faR'],j['faR'],j['fistR'],1,sc) if s=='R' else (put(C,Pt['faL'],j['faL'],j['fistL'],1,sc),put(C,Pt['haL'],j['fistL'],j['fistL']+(j['fistL']-j['faL'])*.42,1,sc)))
    zc=j['chest'][2]; back=[s for s in 'RL' if j['fist'+s][2]>zc]; [arm(s) for s in back]
    put(C,Pt['torso'],nk,j['hips'],wk,sc); put(C,Pt['head'],nk+np.array([0,2,0]),nk+(j['top']-nk)/np.linalg.norm((j['top']-nk)[:2])*276*.46,1,.46); [arm(s) for s in 'RL' if s not in back]
    return C
if __name__=='__main__':
    if sys.argv[1]=='s': cv2.imwrite('/tmp/hy/pup.jpg',np.vstack([np.hstack([cv2.resize(draw(i),(270,480),interpolation=cv2.INTER_AREA)[130:] for i in r]) for r in ([3,30,43,54,62,69,74],[77,79,82,90,99,108,145])]))
    else:
        f=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p',sys.argv[1]],stdin=subprocess.PIPE)
        for i in range(150): f.stdin.write(draw(i)[...,::-1].tobytes())
        f.stdin.close(); f.wait()
