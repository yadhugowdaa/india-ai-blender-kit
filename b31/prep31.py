# Block 31 textures: CHENNAI -> PERPLEXITY luggage tag (117 keyed), Srinivas X post print (+underline geometry),
# Business Today 13 Jun 2026 headline print (+red circle on "one more LLM"), Chinmay Singh X post print, table signs.
from PIL import Image, ImageDraw, ImageFont
import numpy as np, json
FD='/home/user/b7/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,int(s))
AB='ArchivoBlack-Regular.ttf'; CP='CourierPrime-Bold.ttf'; L={}
def key(f):
    im=np.asarray(Image.open(f).convert('RGB')).astype(np.float32); r,g,b=im[...,0],im[...,1],im[...,2]
    a=np.clip(1-(g-np.maximum(r,b)-40)/60,0,1); im[...,1]=np.minimum(g,np.maximum(r,b)*1.05)
    o=Image.fromarray(np.dstack([im,a*255]).astype(np.uint8),'RGBA'); return o.crop(o.getbbox())
t=key('117.png'); w,h=t.size; d=ImageDraw.Draw(t)
cx=int(w*0.6)
for txt,y,sz in (('CHENNAI',0.30,0.15),('\u2192 PERPLEXITY (USA)',0.52,0.11),('CEO',0.74,0.15)):
    f=F(AB,h*sz)
    while d.textlength(txt,font=f)>w*0.62: sz-=0.005; f=F(AB,h*sz)
    d.text((cx,h*y),txt,font=f,fill=(40,28,18,255),anchor='mm')
t.save('tag_chennai.png'); L['tag']=t.size
s=Image.open('SR-srinivas-x-post-21jan2025.png').convert('RGB').crop((0,0,1644,700)); s.save('print_sr.png'); L['sr']=s.size
L['ul']=[[1125,1535,574],[50,190,659]]
b=Image.open('BL-businesstoday-nilekani-social-media-heat-13jun2026.png').convert('RGB').crop((350,440,2210,900)); b.save('print_bt.png'); L['bt']=b.size
L['circ']=[1398,262,1688,320]
c=Image.new('RGBA',(700,240),(0,0,0,0)); d=ImageDraw.Draw(c)
for k in range(3): d.ellipse([10+k*3,10+k*2,690-k*2,230-k*3],outline=(205,30,30,235),width=10)
c.save('circle.png')
p=Image.open('BL2-x-post-chinmay-13jun2026-indians-blaming-nandan.png').convert('RGB').crop((0,0,1644,880)); p.save('print_cs.png'); L['cs']=p.size
for txt,out in (('USE AI','tb_use.png'),('BUILD AI','tb_build.png')):
    im=Image.new('RGB',(1000,300),(245,243,236)); d=ImageDraw.Draw(im); d.rectangle([6,6,993,293],outline=(30,30,30),width=10)
    d.text((500,150),txt,font=F(AB,150),fill=(20,20,24),anchor='mm'); im.save(out)
json.dump(L,open('layout31.json','w')); print(L)
