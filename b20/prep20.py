# Block 20 textures: keyed vehicles/scooter/cone, shop signs (real logos), plates, pallet + slab labels, India flag pin, TechCrunch print
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, json
FD='/home/user/b7/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,int(s))
AB='ArchivoBlack-Regular.ttf'
def key_green(src):
    im=Image.open(src).convert('RGB'); a=np.asarray(im).astype(float)
    g=a[:,:,1]-np.maximum(a[:,:,0],a[:,:,2]); al=np.clip(1-(g-30)/60,0,1)
    b=a.copy(); sp=a[:,:,1]>np.maximum(a[:,:,0],a[:,:,2]); b[:,:,1]=np.where(sp,np.maximum(a[:,:,0],a[:,:,2]),a[:,:,1])
    o=Image.fromarray(b.astype(np.uint8)); o.putalpha(Image.fromarray((al*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)))
    bb=o.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox(); return o.crop(bb)
L={}
for s,d in (('93','van'),('94','truck'),('95','scooter'),('96','cone')):
    o=key_green(s+'.png'); o.save(d+'.png'); L[d]=o.size
# delivery box bbox on the scooter (purple pixels in the left 40%)
a=np.asarray(Image.open('scooter.png')).astype(int); W,H=a.shape[1],a.shape[0]
pur=(a[:,:,2]>110)&(a[:,:,0]>70)&(a[:,:,1]<90)&(a[:,:,3]>200); pur[:,int(W*0.4):]=False
ys,xs=np.where(pur); L['box']=[int(xs.min()),int(ys.min()),int(xs.max()),int(np.percentile(ys,97))]
# logos
k=Image.open('L1-krutrim-logo.png').convert('RGB'); ka=np.asarray(k).astype(int); dark=(ka.sum(2)<200)
ys,xs=np.where(dark[:int(k.height*0.75)]); kb=(xs.min()-20,ys.min()-20,xs.max()+20,ys.max()+20)
klogo=Image.open('L1-krutrim-logo.png').convert('RGB').crop(kb)
def sign(logo,out,w=1600,h=420,bg=(250,250,248),pad=60):
    im=Image.new('RGB',(w,h),bg); lw,lh=logo.size; s=min((w-2*pad)/lw,(h-2*pad)/lh); r=logo.resize((int(lw*s),int(lh*s)),Image.LANCZOS)
    im.paste(r,((w-r.width)//2,(h-r.height)//2)); im.save(out)
sign(klogo,'sign_krutrim.png')
m=Image.open('L2-mistral-logo.png').convert('RGB'); ma=np.asarray(m).astype(int); ys,xs=np.where(ma.sum(2)<700); m=m.crop((xs.min()-10,ys.min()-10,xs.max()+10,ys.max()+10)); sign(m,'sign_mistral.png')
z=Image.open('L3-zepto-logo.png').convert('RGB'); za=np.asarray(z).astype(int); ys,xs=np.where(za.sum(2)<700); z=z.crop((xs.min()-10,ys.min()-10,xs.max()+10,ys.max()+10)); sign(z,'sticker_zepto.png',w=800,h=420)
def card(lines,out,w=1200,h=360,sizes=(90,70),cols=None,bg=(246,243,234)):
    im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im); d.rectangle([6,6,w-7,h-7],outline=(60,60,60),width=6)
    y=(h-sum(x*1.25 for x in sizes))/2
    for i,(l,sz) in enumerate(zip(lines,sizes)):
        fs=sz
        while d.textlength(l,font=F(AB,fs))>w-90: fs-=2
        d.text((w/2,y+sz*0.62),l,font=F(AB,fs),fill=(cols[i] if cols else (25,25,25)),anchor='mm'); y+=sz*1.25
    im.save(out)
RED=(200,32,28); K_=(25,25,25)
card(['KRUTRIM','FOUNDED 2023'],'plate_krutrim.png',sizes=(110,90),cols=[K_,K_])
card(['MISTRAL AI','FOUNDED 2023'],'plate_mistral.png',sizes=(110,90),cols=[K_,K_])
card(['$50 MILLION','JAN 2024'],'lbl_k50.png',sizes=(130,90),cols=[RED,K_])
card(['$640 MILLION','JUN 2024'],'lbl_m640.png',sizes=(130,90),cols=[RED,K_])
card(['ALL AI MONEY INVESTED IN THE WORLD','2025'],'lbl_world.png',w=2200,h=360,sizes=(110,90),cols=[K_,K_])
card(['INDIA','0.6% · 2025'],'lbl_india.png',w=900,h=360,sizes=(120,100),cols=[K_,RED])
card(['ALL INDIAN AI STARTUPS · 2025','$1.34 BN'],'lbl_indai.png',w=1600,h=360,sizes=(90,110),cols=[K_,RED])
card(['ZEPTO · 2024','~$1.35 BN'],'lbl_zepto.png',w=1600,h=360,sizes=(90,110),cols=[K_,RED])
# India flag
fl=Image.new('RGB',(900,600),(255,255,255)); d=ImageDraw.Draw(fl); d.rectangle([0,0,900,200],fill=(255,153,51)); d.rectangle([0,400,900,600],fill=(19,136,8))
d.ellipse([380,230,520,370],outline=(0,0,128),width=10)
for i in range(24):
    import math; an=i*math.pi/12; d.line([450,300,450+68*math.cos(an),300+68*math.sin(an)],fill=(0,0,128),width=3)
fl.save('flag_in.png')
json.dump(L,open('layout20.json','w')); print(L)
