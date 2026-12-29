import cv2,numpy as np,subprocess
c=cv2.VideoCapture('/tmp/hy/clean24.mp4'); F=[]
while 1:
    r,f=c.read()
    if not r: break
    F.append(f)
F=F[:120]
C1,C2=26,67                                   # frames where the forearm and the guard are met
seq=[]                                        # source frame for every output frame, blows held a little longer
for i in range(120): seq+=[i]*{C1:3,C2:5}.get(i,1)
out=lambda i: seq.index(i)
S=lambda u:u*u*(3-2*u)
def shot(i):                                  # zoom, centre x, centre y in source pixels
    if i<20: u=S(i/20); return 1.0+.10*u,540+10*u,960-10*u
    if i<31: return 1.12+.02*S(min(1,(i-20)/6)),545,955
    if i<39: u=(i-31)/8; return 1.62+.05*u,676,905          # Kael winds up, his face
    if i<48: return 1.12,535,960                             # hook over the crouch, both bodies
    if i<61: u=(i-48)/13; return 1.55+.08*u,352,960          # Ren low, loading
    if i<67: return 1.08,540,960
    if i<84: return 1.14+.10*S(min(1,(i-67)/12)),556+14*S(min(1,(i-67)/12)),935
    u=S(min(1,(i-84)/30)); return 1.24-.22*u,570-28*u,935+22*u
P=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 24 -i - -c:v libx264 -crf 15 -pix_fmt yuv420p /tmp/hy/cine_v.mp4',shell=True,stdin=subprocess.PIPE)
o1,o2=out(C1),out(C2)
for n,i in enumerate(seq):
    z,x,y=shot(i)
    for o,a in ((o1,5),(o2,13)):
        d=n-o
        if 0<=d<7: x+=-a*np.cos(d*2.6)*np.exp(-d*.55)*(1 if o==o1 else -1); y+=a*.5*np.sin(d*2.9)*np.exp(-d*.55); z*=1+.022*a/13*np.exp(-d*.5)
    w,h=1080/z,1920/z; x=np.clip(x,w/2,1080-w/2); y=np.clip(y,h/2,1920-h/2)
    M=np.float32([[z,0,540-z*x],[0,z,960-z*y]]); f=cv2.warpAffine(F[i],M,(1080,1920),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
    if z>1.2: b=cv2.GaussianBlur(f,(0,0),1.6); f=cv2.addWeighted(f,1.45,b,-.45,0)
    P.stdin.write(f.tobytes())
P.stdin.close(); P.wait(); print(len(seq)/24,'s contacts at',o1/24,o2/24,'marks',{k:round(out(k)/24,3) for k in (20,31,36,40,42,48,60,64,75,84,100)})
