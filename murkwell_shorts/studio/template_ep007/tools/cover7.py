import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
src,out,zoom,cx,cy=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5])
im=Image.open(src).convert('RGB'); W,H=im.size
w,h=int(W/zoom),int(H/zoom); x0=int(min(max(cx*W-w/2,0),W-w)); y0=int(min(max(cy*H-h/2,0),H-h))
im=im.crop((x0,y0,x0+w,y0+h)).resize((W,H),Image.LANCZOS)
im=ImageEnhance.Contrast(im).enhance(1.06)
# bottom darkening for text
g=Image.new('L',(1,H)); 
for y in range(H): g.putpixel((0,y),int(max(0,(y-H*.6)/(H*.4))*150))
im.paste(Image.new('RGB',(W,H),(0,0,0)),(0,0),g.resize((W,H)))
d=ImageDraw.Draw(im); F=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf' if __import__('os').path.exists('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf') else '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf',104)
lines=[("THE RICHEST MAN",(255,255,255)),("ALIVE",(255,222,80)),("PART 2",(255,222,80))]
y=1330
for t,c in lines:
    tw=d.textlength(t,font=F); d.text(((W-tw)/2,y),t,font=F,fill=c,stroke_width=9,stroke_fill=(0,0,0)); y+=118
im.save(out,quality=93)
# phone badge in the empty ceiling (inside the 3:4 grid crop)
f=F.font_variant(size=62); t='47 MISSED CALLS'; tw=d.textlength(t,font=f); x0=(W-tw)/2-44
d.rounded_rectangle((x0,262,W-x0,378),radius=58,fill=(224,36,40),outline=(255,255,255),width=6); d.text((W/2,320),t,font=f,fill=(255,255,255),anchor='mm')
im.save(out,quality=93)
