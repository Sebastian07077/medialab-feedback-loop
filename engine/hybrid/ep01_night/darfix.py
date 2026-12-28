# Takes the black slabs off the column behind Darius and replaces three broken in-between drawings.
import cv2,numpy as np,subprocess
S='/mnt/project-files/hollow-mark/ep01/night/'; c=cv2.VideoCapture(S+'out/m_darius.mp4'); r=c.get(5); w,h=int(c.get(3)),int(c.get(4)); F=[]
while 1:
    ok,f=c.read()
    if not ok: break
    F.append(f)
P=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {w}x{h} -r {r} -i - -c:v libx264 -crf 10 -pix_fmt yuv420p {S}fix/m_darius.mp4',shell=True,stdin=subprocess.PIPE); X=np.indices((h,w))[1]; O=[]
for f in F:
    m=np.zeros((h,w),np.uint8)
    for x0,y0,x1,y1 in ((382,122,415,250),(340,165,358,285),(488,142,508,268),(382,328,412,470),(490,342,512,472)):
        q=((f[y0:y1,x0:x1].max(2)<62)*255).astype(np.uint8); q=cv2.morphologyEx(q,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
        if y0==328:                              # the slab starts high up; what starts lower is his mouth
            n,l,s,_=cv2.connectedComponentsWithStats(q)
            for j in range(1,n):
                if s[j,1]>25: q[l==j]=0
        m[y0:y1,x0:x1]=q
    m=cv2.dilate(m,np.ones((9,9),np.uint8)); i=f.astype(int); o=((i[...,2]-i[...,0]>90)).astype(np.uint8); o=cv2.morphologyEx(o,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); m[cv2.dilate(o,np.ones((9,9),np.uint8))>0]=0
    y0,y1,x0,x1=100,500,320,530; q=f.copy(); q[y0:y1,x0:x1]=cv2.inpaint(f[y0:y1,x0:x1],m[y0:y1,x0:x1],5,cv2.INPAINT_TELEA)
    near=(m>0)&(cv2.dilate(o,np.ones((41,41),np.uint8))>0)&(X>362)&(X<480); q[near]=np.median(f[300:320,430:470].reshape(-1,3),0); O.append(q)
for a,b in ((68,67),(69,71),(70,71)): O[a]=O[b]
for q in O: P.stdin.write(q.tobytes())
P.stdin.close();P.wait(); cv2.imwrite('/tmp/hy/rv/new.jpg',cv2.resize(np.vstack([np.hstack([O[i][250:620,150:520] for i in range(a,a+7)]) for a in(8,30,67)]),None,fx=.7,fy=.7))
