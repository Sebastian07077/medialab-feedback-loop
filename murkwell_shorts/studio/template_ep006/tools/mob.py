import subprocess, sys
from PIL import Image, ImageDraw, ImageFont
F='/tmp/e6/out/ep006_final.mp4'; T=[1.0,5.4,12.5,33.2,39.0,53.3,68.8,77.6]
W,H=390,693; tiles=[]
fnt=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf',16)
for t in T:
    subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',str(t),'-i',F,'-frames:v','1','-vf',f'scale={W}:{H}','/tmp/e6/_m.png'],check=True)
    im=Image.open('/tmp/e6/_m.png').convert('RGBA'); ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    d.rectangle([0,int(H*.8),W,H],fill=(255,0,0,60)); d.rectangle([int(W*.88),int(H*.35),W,int(H*.8)],fill=(255,0,0,60)); d.rectangle([0,0,W,int(H*.08)],fill=(255,0,0,40))
    im=Image.alpha_composite(im,ov); ImageDraw.Draw(im).text((6,int(H*.08)+4),f'{t:.1f}s',font=fnt,fill=(255,255,0,255)); tiles.append(im.convert('RGB'))
out=Image.new('RGB',(W*4+30,H*2+10),(30,30,30))
for i,im in enumerate(tiles): out.paste(im,((i%4)*(W+10),(i//4)*(H+10)))
out.save('/tmp/e6/mobile_check.jpg',quality=90); print('ok')
