import cv2,numpy as np,subprocess
D='/mnt/project-files/hollow-mark/spar5/out/'
F=[cv2.imread(f'/tmp/hy/f/{i+1:03d}.jpg') for i in range(121)]
PL=np.median(np.stack([f[400:1480] for f in F[::4]]),0).astype(np.uint8)
for k in (25,41,65,66):
    b=cv2.resize(cv2.imread(D+f'fix_{k}.png'),(1080,1080),interpolation=cv2.INTER_LANCZOS4); a=F[k][400:1480]
    ga,gb=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in (a,b)]
    mask=np.zeros((1080,1080),np.uint8); mask[:190]=1; mask[960:]=1
    M=np.eye(2,3,dtype=np.float32); cc,M=cv2.findTransformECC(ga,gb,M,cv2.MOTION_AFFINE,(3,100,1e-6),mask,5)
    b=cv2.warpAffine(b,M,(1080,1080),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    m3=mask.astype(bool); 
    print('raw', (b.astype(int)-a)[m3].mean(0).round(1), (b.astype(int)-a)[m3].std().round(1))
    for c in range(3):
        x,y=b[...,c][m3].astype(float),a[...,c][m3].astype(float); b[...,c]=np.clip((b[...,c]-x.mean())*y.std()/x.std()+y.mean(),0,255)
    d=np.abs(cv2.GaussianBlur(b,(0,0),1.5).astype(int)-cv2.GaussianBlur(PL,(0,0),1.5)).max(2); w=((d>26)*255).astype(np.uint8); w=cv2.morphologyEx(w,cv2.MORPH_OPEN,np.ones((3,3))); w=cv2.dilate(w,np.ones((19,19))); w=cv2.GaussianBlur(w.astype(np.float32)/255,(0,0),4)[...,None]; w[:150]=0
    a=PL.copy()
    o=F[k].copy(); o[400:1480]=(a*(1-w)+b*w).astype(np.uint8); F[k]=o
    print(k,round(cc,4),M.round(3).tolist(),'mask',w.mean().round(3))
F[42]=F[43].copy()
p=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 24 -i - -c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p /tmp/hy/clean24.mp4',shell=True,stdin=subprocess.PIPE)
for f in F: p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
R=[np.hstack([F[i][650:1330,40:920] for i in q]) for q in ((24,25,26),(40,41,42),(64,65,66))]
cv2.imwrite('/tmp/hy/z.jpg',cv2.resize(np.vstack(R),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))
