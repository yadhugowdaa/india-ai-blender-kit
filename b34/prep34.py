# Block 34 textures: screen clip frames (clip/ from clip_33_48.mp4 7-15 s, pillarboxed), highlighted CHALLENGE ACCEPTED
# strip, aged tweet print, month pages JUN 2023 -> DEC 2026, pen tags, NEXT / AFTER THAT labels.
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import numpy as np, json
FD='/home/user/b7/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,int(s))
AB='ArchivoBlack-Regular.ttf'; CP='CourierPrime-Bold.ttf'; L={}
def fit(d,txt,fn,sz,maxw):
    f=F(fn,sz)
    while d.textlength(txt,font=f)>maxw: sz-=2; f=F(fn,sz)
    return f
tw=Image.open('../tweet_print.png').convert('RGB'); L['tweet']=tw.size
HB=[335,612,1022,678]; L['hl']=HB
reg=tw.crop(HB); g=np.asarray(ImageOps.grayscale(reg)).astype(np.float32)/255
ink=np.clip((g-0.35)/0.45,0,1)[...,None]
yel=np.array([250,226,70],np.float32); dark=np.array([30,28,20],np.float32)
Image.fromarray((yel*(1-ink)+dark*ink).astype(np.uint8)).save('hl.png')
a=np.asarray(tw).astype(np.float32); rng=np.random.default_rng(7)
H,W=a.shape[:2]; yy,xx=np.mgrid[0:H,0:W]
edge=np.clip(1-np.minimum(np.minimum(xx,W-xx),np.minimum(yy,H-yy))/260,0,1)
stain=np.asarray(Image.fromarray((rng.random((H//40,W//40))*255).astype(np.uint8)).resize((W,H),Image.BICUBIC)).astype(np.float32)/255
tint=np.array([1.0,0.9,0.66])
lum=a.mean(-1,keepdims=True)
aged=a*(1-0.35*(lum/255))+(lum/255)*0.35*a*tint
aged=aged*tint[None,None,:]**(0.6*(lum/255)) * (1-0.18*edge[...,None]) * (1-0.08*stain[...,None])
Image.fromarray(np.clip(aged,0,255).astype(np.uint8)).save('tweet_aged.png')
# month pages from the Block 15 calendar paper
base=Image.open('../b15/cal1.png').convert('RGB'); bw,bh=base.size
col=base.getpixel((bw//2,int(bh*0.15)))
months=['JUN 2023','DEC 2023','JUN 2024','DEC 2024','JUN 2025','DEC 2025','JUN 2026','DEC 2026']
for k,m in enumerate(months):
    p=base.copy(); d=ImageDraw.Draw(p); d.rectangle([60,int(bh*0.2),bw-60,int(bh*0.92)],fill=col)
    mo,yr=m.split()
    d.text((bw//2,int(bh*0.38)),mo,font=F(AB,230),fill=(30,30,32),anchor='mm')
    d.text((bw//2,int(bh*0.66)),yr,font=fit(d,yr,AB,300,bw-160),fill=(200,30,30) if k==len(months)-1 else (30,30,32),anchor='mm')
    p.save('mon%d.png'%k)
L['mon']=base.size
def tent(txt,out):
    im=Image.new('RGB',(900,260),(248,246,238)); d=ImageDraw.Draw(im); d.rectangle([6,6,893,253],outline=(30,30,30),width=8)
    d.text((450,130),txt,font=fit(d,txt,AB,130,820),fill=(24,24,28),anchor='mm'); im.save(out)
tent('COMPANIES','tag_co.png'); tent('GOVERNMENT','tag_gov.png'); tent('NEXT','lbl_next.png'); tent('AFTER THAT','lbl_after.png')
json.dump(L,open('layout34.json','w')); print(L)
