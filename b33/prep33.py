# Block 33 textures: ET hall set (drape crop from Block 1's hall.png, banner, house wall), Sarvam founders real photo
# print, "~15 ENGINEERS" tag, MADE IN INDIA sticker reused (b25 mark_mii.png).
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, json
FD='/home/user/b7/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,int(s))
AB='ArchivoBlack-Regular.ttf'; CP='CourierPrime-Bold.ttf'; IS='InstrumentSerif-Regular.ttf'; L={}
def fit(d,txt,fn,sz,maxw):
    f=F(fn,sz)
    while d.textlength(txt,font=f)>maxw: sz-=2; f=F(fn,sz)
    return f
# purple stage drape with vertical folds (Block 1's hall colours)
W_,H_=2048,1024; x=np.arange(W_)[None,:]; rng=np.random.default_rng(4)
fold=0.5+0.5*np.sin(x/W_*2*np.pi*28+np.sin(x/W_*2*np.pi*5)*1.4)
shade=0.55+0.45*fold**1.6; n=rng.normal(0,0.035,(H_,W_))
base=np.array([96,40,92],np.float32)
a=base[None,None,:]*(shade+n)[...,None]; a=np.repeat(a,1,0) if a.shape[0]==H_ else np.broadcast_to(a,(H_,W_,3))
Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save('drape.png')
# banner like Block 1's, own lettering
im=Image.new('RGB',(2600,620),(238,228,206)); d=ImageDraw.Draw(im)
d.rectangle([0,0,2599,619],outline=(190,175,150),width=10)
d.text((1300,250),'CONVERSATIONS WITH SAM ALTMAN',font=fit(d,'CONVERSATIONS WITH SAM ALTMAN','Oswald-Medium.ttf' if False else AB,170,2350),fill=(70,50,40),anchor='mm')
d.text((1300,470),'NEW DELHI  ·  JUNE 2023',font=F(CP,110),fill=(90,70,55),anchor='mm')
a=np.asarray(im).astype(np.float32)+np.random.default_rng(1).normal(0,5,(620,2600,1)); Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save('banner.png')
# founders photo print
p=Image.open('ST-sarvam-founders-outlookbusiness.jpg').convert('RGB').crop((80,40,920,667))
o=Image.new('RGB',(p.width+60,p.height+200),(246,244,238)); o.paste(p,(30,30)); d=ImageDraw.Draw(o)
d.text((o.width//2,p.height+100),'SARVAM AI CO-FOUNDERS',font=fit(d,'SARVAM AI CO-FOUNDERS',AB,62,o.width-90),fill=(28,28,32),anchor='mm')
d.text((o.width//2,p.height+165),'photo: Outlook Business',font=F(CP,34),fill=(110,110,112),anchor='mm')
o.save('photo_st.png'); L['photo']=o.size
# tag
im=Image.new('RGB',(1600,620),(250,248,240)); d=ImageDraw.Draw(im); d.rectangle([8,8,1591,611],outline=(30,30,30),width=10)
d.text((800,160),'~15 ENGINEERS',font=fit(d,'~15 ENGINEERS',AB,190,1450),fill=(215,100,20),anchor='mm')
d.text((800,330),'SARVAM-105B',font=F(AB,96),fill=(24,24,28),anchor='mm')
d.text((800,450),'TRAINED FROM SCRATCH IN INDIA',font=fit(d,'TRAINED FROM SCRATCH IN INDIA',AB,80,1450),fill=(24,24,28),anchor='mm')
d.text((800,555),'Sarvam blog, Mar 2026',font=F(CP,46),fill=(110,110,112),anchor='mm')
im.save('tag15.png'); L['tag']=im.size
json.dump(L,open('layout33.json','w')); print(L)
