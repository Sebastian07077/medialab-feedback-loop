import cv2,numpy as np
D='/mnt/project-files/hollow-mark/spar5/out/'
a=cv2.imread(D+'spar_first_a.png'); b=cv2.imread(D+'spar_first_b.png'); b=cv2.resize(b,(a.shape[1],a.shape[0]))
m=np.zeros(a.shape[:2],np.float32); m[655:775,540:650]=1; m=cv2.GaussianBlur(m,(0,0),3)[...,None]   # waist from the first drawing
o=(a*m+b*(1-m)).astype(np.uint8)
S=4; X0,Y0,X1,Y1=530,600,680,780; c=cv2.resize(o[Y0:Y1,X0:X1],None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
p0,p1,p2=np.array([576,642.]),np.array([600,682.]),np.array([634,712.]); t=np.linspace(0,1,40)[:,None]; q=(1-t)**2*p0+2*t*(1-t)*p1+t*t*p2; q=q[q[:,1]>671]; d=np.gradient(q,axis=0); n=np.stack([-d[:,1],d[:,0]],1)/np.linalg.norm(d,axis=1)[:,None]; w=4.6
P=lambda k:np.round(((q+n*k)-[X0,Y0])*S).astype(np.int32)
poly=np.vstack([P(w),P(-w)[::-1]]); cv2.fillPoly(c,[poly],(48,84,128),cv2.LINE_AA); sh=np.vstack([P(w),P(1.2)[::-1]]); cv2.fillPoly(c,[sh],(34,58,92),cv2.LINE_AA)
for k in (w,-w): cv2.polylines(c,[P(k)],False,(18,20,26),6,cv2.LINE_AA)
o[Y0:Y1,X0:X1]=cv2.resize(c,None,fx=1/S,fy=1/S,interpolation=cv2.INTER_AREA)
cv2.imwrite(D+'spar_first_c.png',o); cv2.imwrite('/tmp/hy/z.jpg',cv2.resize(o[500:1040,440:760],None,fx=2.5,fy=2.5,interpolation=cv2.INTER_CUBIC))
