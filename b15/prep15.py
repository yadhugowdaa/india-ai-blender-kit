# Block 15 texture prep: cheques (printed), blank cheque halves (torn), door cut, R&D glass paint, labels, calendar pages, FAILED tags, cut-outs
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, random
FD='/home/user/b7/fonts/'; DJ='/usr/share/fonts/truetype/dejavu/'
def F(n,s): return ImageFont.truetype((DJ if n.startswith('DejaVu') else FD)+n,int(s))
AB='ArchivoBlack-Regular.ttf'; CP='CourierPrime-Bold.ttf'; CR='CourierPrime-Regular.ttf'; SR='InstrumentSerif-Italic.ttf'; DB='DejaVuSans-Bold.ttf'
random.seed(5); np.random.seed(5)
INK=(28,32,48); GRN=(30,70,52); RED=(190,30,28)
paper=Image.open('62.png').convert('RGB')
def txt(d,xy,s,font,size,fill=INK,anchor='la'):
    # renders text; rupee sign via DejaVu
    x,y=xy
    if '₹' in s:
        parts=s.split('₹'); f=F(font,size); fr=F(DB,size*0.95)
        tot=sum(f.getlength(p) for p in parts)+fr.getlength('₹')*(len(parts)-1)
        if anchor[0]=='m': x-=tot/2
        elif anchor[0]=='r': x-=tot
        a='l'+anchor[1]
        for i,p in enumerate(parts):
            if i>0: d.text((x,y),'₹',font=fr,fill=fill,anchor=a); x+=fr.getlength('₹')
            d.text((x,y),p,font=f,fill=fill,anchor=a); x+=f.getlength(p)
    else: d.text(xy,s,font=F(font,size),fill=fill,anchor=anchor)
def scribble(d,x0,y0,w,h,col=(20,30,90)):
    pts=[]; n=40
    for i in range(n):
        t=i/(n-1); pts.append((x0+w*t+random.uniform(-6,6), y0+h*0.5+math.sin(t*19)*h*0.4*random.uniform(0.5,1)))
    d.line(pts,fill=col,width=5,joint='curve')
import math
def cheque(W,H,fields,out,signed=True,amount_box=True):
    im=paper.resize((W,H)) if W/H>2 else paper.crop((0,0,int(paper.height*W/H),paper.height)).resize((W,H))
    d=ImageDraw.Draw(im)
    d.rectangle([14,14,W-15,H-15],outline=GRN,width=4)
    for f in fields: f(d,W,H)
    if signed: scribble(d,int(W*0.66),int(H*0.70),int(W*0.26),int(H*0.13))
    im.save(out); print(out,im.size)
W,H=2400,800
def common(payee,amount,small,bank='PAY ORDER'):
    def f(d,W,H):
        txt(d,(40,40),bank,CP,34,GRN)
        txt(d,(W-40,40),'DATE  __ / __ / ____',CP,34,GRN,'ra')
        txt(d,(40,150),'PAY',CP,44,GRN); d.line([(140,195),(W-40,195)],fill=GRN,width=3)
        txt(d,(150,120),payee,AB,64,INK)
        txt(d,(40,300),'THE SUM OF',CP,40,GRN)
        d.rectangle([40,370,W*0.62,560],outline=GRN,width=4); txt(d,(70,465),amount,AB,120,INK,'lm')
        txt(d,(40,640),small,CP,40,INK)
        d.line([(W*0.64,H-110),(W-50,H-110)],fill=GRN,width=3); txt(d,(W*0.64,H-95),'AUTHORISED SIGNATURE',CP,30,GRN)
    return f
cheque(W,H,[common('COLOSSUS 2  ·  xAI','$47 BILLION','one AI supercomputer')],'chq1.png')
cheque(W,H,[common("CHINA'S BIG FUND III",'$47.5 BILLION','¥344 billion  ·  chip fund  ·  May 2024')],'chq2.png')
# India slip: 1/5 length (H same). layout stacked
def slip(d,W,H):
    d.rectangle([12,12,W-13,H-13],outline=GRN,width=4)
    txt(d,(W/2,60),'PAY',CP,40,GRN,'mm')
    for i,l in enumerate(['INDIA','SEMICONDUCTOR','MISSION']): txt(d,(W/2,120+i*58),l,AB,46,INK,'mm')
    txt(d,(W/2,380),'₹76,000',AB,92,INK,'mm'); txt(d,(W/2,470),'CRORE',AB,64,INK,'mm')
    d.line([(40,530),(W-40,530)],fill=GRN,width=3)
    txt(d,(W/2,600),'≈ $9 BILLION',AB,56,RED,'mm')
    scribble(d,int(W*0.2),int(H*0.82),int(W*0.6),int(H*0.1))
im=paper.crop((0,0,560,724)).resize((520,800)); d=ImageDraw.Draw(im); slip(d,*im.size); im.save('chq3.png'); print('chq3',im.size)
# blank cheque: same size as 1; payee + amount empty, signature line empty with an X
def blank(d,W,H):
    txt(d,(40,40),'INDIA INC.  ·  PAY ORDER',CP,34,GRN)
    txt(d,(W-40,40),'DATE  __ / __ / ____',CP,34,GRN,'ra')
    txt(d,(40,150),'PAY',CP,44,GRN); d.line([(140,195),(W-40,195)],fill=GRN,width=3)
    txt(d,(40,300),'THE SUM OF',CP,40,GRN)
    d.rectangle([40,370,W*0.62,560],outline=GRN,width=4); txt(d,(70,465),'$',AB,120,INK,'lm')
    d.line([(W*0.64,H-110),(W-50,H-110)],fill=GRN,width=4); txt(d,(W*0.64,H-95),'AUTHORISED SIGNATURE',CP,30,GRN)
    txt(d,(W*0.64-10,H-120),'X',AB,70,INK,'rb')
im=paper.resize((W,H)); d=ImageDraw.Draw(im); d.rectangle([14,14,W-15,H-15],outline=GRN,width=4); blank(d,W,H); im.save('chq4.png')
# torn halves along y=TY (pixels) with jagged edge: top half & bottom half, alpha
TY=H-112
a=np.asarray(im.convert('RGBA')).copy()
xs=np.arange(W); edge=TY+np.cumsum(np.random.randn(W))*0.9; edge=edge-np.convolve(edge-TY,np.ones(200)/200,'same')*0+0
edge=TY+ (np.convolve(np.random.randn(W),np.ones(9)/9,'same')*14)
yy=np.arange(H)[:,None]
top=a.copy(); top[...,3]=np.where(yy<edge[None,:],255,0).astype(np.uint8)
bot=a.copy(); bot[...,3]=np.where(yy>=edge[None,:]-14,255,0).astype(np.uint8)
# fibre white on torn edge
Image.fromarray(top).save('chq4_top.png'); Image.fromarray(bot).save('chq4_bot.png'); print('TY frac',TY/H)
# door: cut glass area
dr=Image.open('63.png').convert('RGBA'); da=np.asarray(dr).copy(); da[156:861,129:764,3]=0; Image.fromarray(da).save('door_cut.png')
# R&D painted on glass (white with soft edge) + small subline
g=Image.new('RGBA',(1270,1410),(0,0,0,0)); d=ImageDraw.Draw(g)
d.text((635,560),'R&D',font=F(AB,330),fill=(32,40,60,235),anchor='mm')
d.text((635,820),'RESEARCH & DEVELOPMENT',font=F(CP,62),fill=(32,40,60,220),anchor='mm')
g.save('glass_rd.png')
# labels
def label(t,out,w=900,h=260,size=130,bg=(235,232,222),fg=(30,30,30)):
    im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im); d.rectangle([6,6,w-7,h-7],outline=(80,80,80),width=4)
    d.text((w/2,h/2),t,font=F(AB,size),fill=fg,anchor='mm'); im.save(out)
label('RETURNS','lbl_returns.png')
# calendar pages
cal=Image.open('70.png').convert('RGB')
for i in range(1,5):
    c=cal.copy(); d=ImageDraw.Draw(c); W2,H2=c.size
    d.text((W2/2,H2*0.38),'YEAR',font=F(AB,170),fill=(30,30,30),anchor='mm')
    d.text((W2/2,H2*0.66),str(i),font=F(AB,520),fill=RED if i==4 else (30,30,30),anchor='mm')
    c.save(f'cal{i}.png')
# FAILED tag (keyed green 72) with red stamp
def key_green(src):
    im=Image.open(src).convert('RGB'); a=np.asarray(im).astype(float)
    g=a[:,:,1]-np.maximum(a[:,:,0],a[:,:,2]); al=np.clip(1-(g-30)/60,0,1)
    b=a.copy(); sp=a[:,:,1]>np.maximum(a[:,:,0],a[:,:,2]); b[:,:,1]=np.where(sp,np.maximum(a[:,:,0],a[:,:,2]),a[:,:,1])
    o=Image.fromarray(b.astype(np.uint8)); o.putalpha(Image.fromarray((al*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)))
    bb=o.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox(); return o.crop(bb)
t=key_green('72.png'); W3,H3=t.size
st=Image.new('RGBA',(W3,H3),(0,0,0,0)); d=ImageDraw.Draw(st)
cx=W3*0.6; d.text((cx,H3*0.5),'FAILED',font=F(AB,H3*0.26),fill=RED+(235,),anchor='mm')
d.rectangle([cx-W3*0.3,H3*0.32,cx+W3*0.3,H3*0.68],outline=RED+(235,),width=10)
st=st.rotate(-8,resample=Image.BICUBIC,center=(cx,H3*0.5))
ta=t.copy(); ta.alpha_composite(Image.fromarray(np.dstack([np.asarray(st)[...,:3],np.minimum(np.asarray(st)[...,3],np.asarray(t)[...,3])]).astype(np.uint8)))
ta.save('tag_failed.png'); print('tag',ta.size)
key_green('68.png').save('eng1.png'); key_green('69.png').save('eng2.png')
