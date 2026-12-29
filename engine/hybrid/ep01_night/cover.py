import cv2,numpy as np,json; import edit4 as e
c=next(x for x in e.T['cuts'] if x['n']=='sister'); u=2.45; f=e.frame(c,u,round((c['a']+u)*30))
g=np.clip((np.arange(1920)-1050)/520,0,1)[:,None,None]*.8; f=(f*(1-g)).astype(np.uint8)
f=e.text(f,[('UNCLASSIFIED',e.teko(190))],540,1255,(255,236,214),1,26); f=e.text(f,[('GRAVEMARK   EPISODE 1',e.teko(74))],540,1450,(255,160,70),1,16)
cv2.imwrite('/tmp/hy/cover.png',f)
