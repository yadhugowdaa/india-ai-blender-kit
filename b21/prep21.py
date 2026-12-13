# Block 21 textures: keyed audience + bag, banner, press cards, CAPITAL label, floor line
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, json
FD='/home/user/b7/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,int(s))
AB='ArchivoBlack-Regular.ttf'; IS='InstrumentSerif-Regular.ttf'; ISI='InstrumentSerif-Italic.ttf'; CP='CourierPrime-Bold.ttf'
def key_green(src):
    im=Image.open(src).convert('RGB'); a=np.asarray(im).astype(float)
    g=a[:,:,1]-np.maximum(a[:,:,0],a[:,:,2]); al=np.clip(1-(g-30)/60,0,1)
    b=a.copy(); sp=a[:,:,1]>np.maximum(a[:,:,0],a[:,:,2]); b[:,:,1]=np.where(sp,np.maximum(a[:,:,0],a[:,:,2]),a[:,:,1])
    o=Image.fromarray(b.astype(np.uint8)); o.putalpha(Image.fromarray((al*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)))
    bb=o.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox(); return o.crop(bb)
L={}
for s,d in (('100','aud'),('101','bag')):
    o=key_green(s+'.png'); o.save(d+'.png'); L[d]=o.size
def fit(d,t,fn,sz,maxw):
    while d.textlength(t,font=F(fn,sz))>maxw: sz-=2
    return F(fn,sz)
# banner
W,H=3000,300; b=Image.new('RGB',(W,H),(28,30,80)); d=ImageDraw.Draw(b)
d.rectangle([0,H-24,W,H],fill=(230,120,40))
t='STARTUP MAHAKUMBH  ·  NEW DELHI  ·  3 APR 2025'; d.text((W/2,H/2-8),t,font=fit(d,t,AB,140,W-160),fill=(250,248,240),anchor='mm'); b.save('banner.png')
# press cards
def press(lines,out):
    w,h=1400,700; im=Image.new('RGB',(w,h),(248,246,238)); d=ImageDraw.Draw(im); d.rectangle([10,10,w-11,h-11],outline=(40,40,40),width=6)
    y=90 if len(lines[0][0])<20 else 140
    for t,fn,sz,col in lines:
        f=fit(d,t,fn,sz,w-140); d.text((w/2,y+sz*0.5),t,font=f,fill=col,anchor='mm'); y+=sz*1.25
    im.save(out)
K_=(25,25,25); RED=(190,30,25); G=(90,90,90)
press([('“Where is the','InstrumentSerif-Regular.ttf',150,K_),('capital?”','InstrumentSerif-Regular.ttf',150,K_),('— MOHANDAS PAI, INVESTOR',AB,58,RED),('Business Today · 4 Apr 2025',CP,46,G)],'press_pai.png')
press([('AADIT PALICHA, ZEPTO FOUNDER',AB,60,RED),('Profit from ice cream today,','InstrumentSerif-Italic.ttf',110,K_),('invest in chips tomorrow.','InstrumentSerif-Italic.ttf',110,K_),('(paraphrased)',CP,46,G)],'press_palicha.png')
# CAPITAL label + TODAY tray label
for t,out in (('CAPITAL','lbl_capital.png'),('TODAY','lbl_today.png')):
    im=Image.new('RGB',(900,260),(246,243,234)); d=ImageDraw.Draw(im); d.rectangle([6,6,893,253],outline=(60,60,60),width=6)
    d.text((450,130),t,font=fit(d,t,AB,150,800),fill=K_,anchor='mm'); im.save(out)
# floor line: painted strip with TODAY ... arrow ... TOMORROW (RGBA)
W,H=4000,300; fl=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(fl); Y=(245,200,60,235)
d.rectangle([520,H/2-14,W-980,H/2+14],fill=Y); d.polygon([(W-980,H/2-60),(W-860,H/2),(W-980,H/2+60)],fill=Y)
d.text((260,H/2),'TODAY',font=F(AB,120),fill=Y,anchor='mm'); d.text((W-430,H/2),'TOMORROW',font=F(AB,105),fill=Y,anchor='mm')
fl=fl.filter(ImageFilter.GaussianBlur(1.2)); fl.save('floorline.png')
json.dump(L,open('layout21.json','w')); print(L)
