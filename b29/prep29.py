# Block 29 textures: COMPANY DATA folder, NO OFF SWITCH tag + empty lever socket, Anthropic-OFF photo print,
# next-version boxes v2-v4, chute plate, split-flap tiles, INDIA'S OWN AI? plot sign, Nilekani / Srinivas boards, VS stamp.
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import numpy as np, json, math, random
FD='/home/user/b7/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,int(s))
AB='ArchivoBlack-Regular.ttf'; CP='CourierPrime-Bold.ttf'; RED=(200,32,28); L={}
def key(f):
    im=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    r,g,b=im[...,0],im[...,1],im[...,2]
    a=np.clip(1-(g-np.maximum(r,b)-40)/60,0,1); im[...,1]=np.minimum(g,np.maximum(r,b)*1.05)
    o=Image.fromarray(np.dstack([im,a*255]).astype(np.uint8),'RGBA'); return o.crop(o.getbbox())
# folder: keyed 116 + printed label
fo=key('116.png'); w,h=fo.size; d=ImageDraw.Draw(fo)
lw,lh=int(w*0.66),int(h*0.2); x0,y0=int(w*0.24),int(h*0.38)
d.rectangle([x0,y0,x0+lw,y0+lh],fill=(246,243,232,255),outline=(40,40,40,255),width=6)
sz=lh*0.42
while d.textlength('COMPANY',font=F(AB,sz))>lw*0.86: sz-=2
d.text((x0+lw/2,y0+lh*0.33),'COMPANY',font=F(AB,sz),fill=(25,25,30,255),anchor='mm'); d.text((x0+lw/2,y0+lh*0.72),'DATA',font=F(AB,sz),fill=(25,25,30,255),anchor='mm')
fo.save('folder.png'); L['folder']=fo.size
def sign(t,out,w=2000,h=260,bg=(250,205,40),fg=(20,20,20),sub=None,font=AB,border=True):
    im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im)
    if border: d.rectangle([6,6,w-7,h-7],outline=(30,30,30),width=8)
    sz=h*0.5 if not sub else h*0.42
    while d.textlength(t,font=F(font,sz))>w*0.9: sz-=4
    d.text((w/2,h*(0.5 if not sub else 0.38)),t,font=F(font,sz),fill=fg,anchor='mm')
    if sub:
        s2=h*0.2
        while d.textlength(sub,font=F(CP,s2))>w*0.9: s2-=2
        d.text((w/2,h*0.76),sub,font=F(CP,s2),fill=fg,anchor='mm')
    im.save(out)
sign('NO OFF SWITCH','tag_nooff.png',w=1400,h=300,bg=(245,243,236),fg=RED)
# empty lever socket plate
p=Image.new('RGB',(800,600),(150,152,156)); d=ImageDraw.Draw(p)
d.rectangle([4,4,795,595],outline=(90,90,95),width=8)
for cx,cy in ((60,60),(740,60),(60,540),(740,540)): d.ellipse([cx-22,cy-22,cx+22,cy+22],fill=(110,110,115)); d.line([cx-14,cy,cx+14,cy],fill=(60,60,64),width=6)
d.rounded_rectangle([340,120,460,480],radius=50,fill=(18,18,20),outline=(70,70,74),width=6)
for y in range(150,460,40): d.line([300,y,318,y],fill=(60,60,64),width=6); d.line([482,y,500,y],fill=(60,60,64),width=6)
d.text((400,540),'(empty)',font=F(CP,40),fill=(60,60,64),anchor='mm')
p.save('socket.png')
# Anthropic OFF photo print (render of Block 27 panel, white border, caption)
ph=Image.open('anth_off.jpg').convert('RGB'); pw,phh=ph.size; c=ph.crop((int(pw*0.12),int(phh*0.15),int(pw*0.88),int(phh*0.95)))
c=ImageOps.autocontrast(c,cutoff=1); c=c.resize((1000,int(1000*c.size[1]/c.size[0])))
pr=Image.new('RGB',(1080,c.size[1]+190),(248,246,240)); pr.paste(c,(40,40)); d=ImageDraw.Draw(pr)
d.text((540,c.size[1]+110),'ANTHROPIC · SWITCHED OFF · 12 JUN 2026',font=F(CP,40),fill=(40,40,45),anchor='mm')
pr.save('print_anth.png'); L['pa']=pr.size
# next-version boxes (made in China, newer each time)
cb=Image.open('110.png').convert('RGB').resize((1200,800)); fl=Image.open('flag_cn.png').convert('RGB').resize((210,140))
for v in ('v2','v3','v4'):
    f=cb.copy(); d=ImageDraw.Draw(f); f.paste(fl,(80,70))
    d.text((680,150),'NEXT VERSION',font=F(CP,64),fill=(60,60,70),anchor='mm')
    d.text((600,450),v,font=F(AB,300),fill=(30,30,40),anchor='mm')
    d.text((600,690),'FROM CHINA',font=F(CP,60),fill=(170,30,25),anchor='mm')
    f.save('bx_%s.png'%v)
sign('FROM CHINA','chute_plate.png',w=1200,h=260,bg=(222,41,16),fg=(255,222,0))
# split-flap tiles
for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ':
    t=Image.new('RGB',(200,280),(26,26,28)); d=ImageDraw.Draw(t); d.rounded_rectangle([3,3,196,276],radius=14,fill=(36,36,40))
    if ch!=' ': d.text((100,146),ch,font=F(AB,190),fill=(242,240,232),anchor='mm')
    d.line([3,140,196,140],fill=(10,10,12),width=5)
    t.save('flap_%s.png'%('_' if ch==' ' else ch))
sign('WAITING ON:','flap_head.png',w=1500,h=280,bg=(26,26,28),fg=(242,240,232),border=False)
# plot sign: hand-painted board
s=Image.new('RGB',(2200,560),(244,240,228)); d=ImageDraw.Draw(s)
d.rectangle([14,14,2185,545],outline=(40,40,40),width=24)
t1="INDIA'S OWN AI"; sz=230
while d.textlength(t1+'?',font=F(AB,sz))>2200*0.84: sz-=4
f1=F(AB,sz); w1=d.textlength(t1,font=f1); wq=d.textlength('?',font=f1)
x0=1100-(w1+wq)/2; d.text((x0,280),t1,font=f1,fill=(25,25,30),anchor='lm'); d.text((x0+w1,280),'?',font=f1,fill=(232,120,20),anchor='lm')
s=s.filter(ImageFilter.GaussianBlur(0.8)); s.save('sign_ownai.png')
# person boards
def board(photo,name,role,line,src,out,bw=False):
    W,H=1200,1500; b=Image.new('RGB',(W,H),(246,244,238)); d=ImageDraw.Draw(b); d.rectangle([10,10,W-11,H-11],outline=(30,30,30),width=14)
    im=Image.open(photo).convert('RGB')
    if bw: im=ImageOps.grayscale(im).convert('RGB')
    tw,th=1080,640; r=max(tw/im.size[0],th/im.size[1]); im=im.resize((int(im.size[0]*r),int(im.size[1]*r)))
    ox=(im.size[0]-tw)//2; oy=0 if im.size[1]>th*1.2 else (im.size[1]-th)//2
    b.paste(im.crop((ox,oy,ox+tw,oy+th)),(60,60))
    d.text((W/2,790),name,font=F(AB,78),fill=(20,20,24),anchor='mm'); d.text((W/2,870),role,font=F(CP,46),fill=(70,70,78),anchor='mm')
    d.line([200,925,1000,925],fill=(180,180,180),width=4)
    sz=100; words=line.split(); lines=[]
    while True:
        lines=[]; cur=''
        for wd in words:
            t=(cur+' '+wd).strip()
            if d.textlength(t,font=F(AB,sz))>1020: lines.append(cur); cur=wd
            else: cur=t
        lines.append(cur)
        if len(lines)*sz*1.15<380: break
        sz-=4
    y=1130-len(lines)*sz*1.15/2+sz*0.55
    for ln in lines: d.text((W/2,y),ln,font=F(AB,sz),fill=(20,20,24),anchor='mm'); y+=sz*1.15
    d.text((W/2,1420),src,font=F(CP,38),fill=(90,90,96),anchor='mm')
    b.save(out)
board('NN-nandan-nilekani-yourstory.jpg','NANDAN NILEKANI','Infosys co-founder',"India shouldn't chase the biggest models",'his view, paraphrased · Business Today, Jan 2025','board_nn.png')
board('AS-aravind-srinivas-stanford-gsb.jpg','ARAVIND SRINIVAS','CEO, Perplexity','Nilekani is wrong','his view, paraphrased · Business Today, Jan 2025','board_as.png',bw=True)
# VS stamp
v=Image.new('RGBA',(700,700),(0,0,0,0)); d=ImageDraw.Draw(v); d.ellipse([20,20,680,680],outline=(200,32,28,235),width=46)
d.text((350,360),'VS',font=F(AB,300),fill=(200,32,28,235),anchor='mm')
a=np.asarray(v).copy(); rng=np.random.default_rng(3); m=rng.random(a.shape[:2])<0.12; a[...,3][m]=(a[...,3][m]*0.3).astype(np.uint8)
Image.fromarray(a).save('vs.png')
json.dump(L,open('layout29.json','w')); print(L)
