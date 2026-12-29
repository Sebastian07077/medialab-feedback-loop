from PIL import Image, ImageDraw, ImageFont, ImageFilter
im=Image.open('/tmp/gb/fin/01494.jpg').convert('RGB'); W,H=im.size
g=Image.new('L',(1,H)); [g.putpixel((0,y),int(max(0,min(1,(y-1150)/420))*215)) for y in range(H)]
im=Image.composite(Image.new('RGB',(W,H),(14,5,4)),im,g.resize((W,H)))
B='/usr/share/fonts/opentype/inter/Inter-Black.otf'
def tx(s,y,sz,col,glow=None,maxw=980):
    global im
    while ImageFont.truetype(B,sz).getlength(s)>maxw: sz-=2
    f=ImageFont.truetype(B,sz); x=(W-f.getlength(s))/2
    if glow:
        l=Image.new('RGB',(W,H)); ImageDraw.Draw(l).text((x,y),s,font=f,fill=glow); l=l.filter(ImageFilter.GaussianBlur(26)); from PIL import ImageChops; im=ImageChops.add(im,l)
    ImageDraw.Draw(im).text((x,y),s,font=f,fill=col,stroke_width=8,stroke_fill=(12,4,4))
tx('UNCLASSIFIED',1290,150,(255,255,255),(200,80,20)); tx('GRAVEMARK  EPISODE 1',1450,62,(255,216,40))
im.save('/tmp/gb/cover.png')
