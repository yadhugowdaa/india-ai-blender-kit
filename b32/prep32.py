# Block 32 textures: High-Flyer facade (118 cropped: trading floor only, Shanghai skyline cut out), DEEPSEEK door plate,
# crate stencils on 121 plywood, US EXPORT BAN stamp, team wall (119 cards REPRESENTATIONAL, 120 pennants w/ university
# names, Liang Wenfeng real photo), team card + exact 2024 quote, counter boards, rack fronts.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, json, random
FD='/home/user/b7/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,int(s))
AB='ArchivoBlack-Regular.ttf'; CP='CourierPrime-Bold.ttf'; L={}
def fit(d,txt,fn,sz,maxw):
    f=F(fn,sz)
    while d.textlength(txt,font=f)>maxw: sz-=2; f=F(fn,sz)
    return f
def key(f):
    im=np.asarray(Image.open(f).convert('RGB')).astype(np.float32); r,g,b=im[...,0],im[...,1],im[...,2]
    a=np.clip(1-(g-np.maximum(r,b)-40)/60,0,1); im[...,1]=np.minimum(g,np.maximum(r,b)*1.05)
    o=Image.fromarray(np.dstack([im,a*255]).astype(np.uint8),'RGBA'); return o.crop(o.getbbox())
# window: trading floor, left part only (no skyline)
Image.open('118.png').convert('RGB').crop((0,300,830,790)).save('win_trade.png')
# facade sign + door plate
im=Image.new('RGB',(2000,360),(28,30,34)); d=ImageDraw.Draw(im)
d.text((1000,150),'HIGH-FLYER',font=fit(d,'HIGH-FLYER',AB,200,1700),fill=(236,232,222),anchor='mm')
d.text((1000,300),'幻方量化  ·  HEDGE FUND  ·  HANGZHOU',font=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',62),fill=(200,170,110),anchor='mm')
im.save('sign_hf.png')
im=Image.new('RGB',(900,300),(212,214,216)); d=ImageDraw.Draw(im); d.rectangle([8,8,891,291],outline=(60,60,64),width=8)
d.text((450,125),'DEEPSEEK',font=fit(d,'DEEPSEEK',AB,150,780),fill=(30,60,160),anchor='mm')
d.text((450,235),'AI LAB · 2023',font=F(CP,56),fill=(40,40,44),anchor='mm'); im.save('plate_ds.png')
# crates: plywood + stencil
ply=Image.open('121.png').convert('RGB').resize((1000,700))
def stencil(txt2,out,big=False):
    c=ply.copy(); d=ImageDraw.Draw(c)
    if big:
        d.text((500,250),'10,000',font=fit(d,'10,000',AB,260,900),fill=(25,22,20),anchor='mm')
        d.text((500,500),'NVIDIA CHIPS',font=fit(d,'NVIDIA CHIPS',AB,160,900),fill=(25,22,20),anchor='mm')
    else:
        d.text((500,300),'NVIDIA',font=F(AB,150),fill=(30,26,22),anchor='mm')
        d.text((500,470),txt2,font=F(CP,90),fill=(30,26,22),anchor='mm')
    a=np.asarray(c).astype(np.float32); n=np.random.default_rng(3).normal(0,10,a.shape[:2])[...,None]
    Image.fromarray(np.clip(a+n,0,255).astype(np.uint8)).save(out)
stencil('A100 · FRAGILE','crate_a.png'); stencil('',
'crate_big.png',big=True); ply.save('crate_p.png')
# stamp
st=Image.new('RGBA',(1400,420),(0,0,0,0)); d=ImageDraw.Draw(st); RC=(196,28,28,235)
d.rounded_rectangle([14,14,1386,406],radius=30,outline=RC,width=22)
d.text((700,150),'US EXPORT BAN',font=fit(d,'US EXPORT BAN',AB,170,1240),fill=RC,anchor='mm')
d.text((700,310),'OCT 2022',font=F(AB,120),fill=RC,anchor='mm')
a=np.asarray(st).copy(); m=np.random.default_rng(5).random(a.shape[:2])<0.16; a[m,3]=0
Image.fromarray(a).filter(ImageFilter.GaussianBlur(1.2)).save('stamp_ban.png')
# team cards from 119 (3 rows x 4)
g=Image.open('119.png').convert('RGB'); W,H=g.size
cw,ch=W/4,H/3
for k in range(12):
    r,c=divmod(k,4); cr=g.crop((int(c*cw+12),int(r*ch+12),int((c+1)*cw-12),int((r+1)*ch-12)))
    o=Image.new('RGB',(cr.width+40,cr.height+40),(246,244,238)); o.paste(cr,(20,20)); o.save('face%02d.png'%k)
L['face']=o.size
rep=Image.new('RGB',(900,120),(246,244,238)); d=ImageDraw.Draw(rep)
d.text((450,60),'REPRESENTATIONAL PORTRAITS',font=fit(d,'REPRESENTATIONAL PORTRAITS',CP,64,840),fill=(60,60,60),anchor='mm'); rep.save('rep.png')
# pennants
pk=key('120.png'); pw,ph=pk.size
for k,nm in enumerate(('TSINGHUA','PEKING UNIV.','ZHEJIANG UNIV.')):
    p=pk.copy(); d=ImageDraw.Draw(p)
    f=fit(d,nm,AB,ph*0.16,pw*0.5); d.text((pw*0.40,ph*0.47),nm,font=f,fill=(246,236,214,255),anchor='mm'); p.save('pen%d.png'%k)
L['pen']=pk.size
# Liang photo print
lw=Image.open('LW-liang-wenfeng-podium.jpg').convert('RGB').crop((190,0,560,340)).resize((740,680),Image.LANCZOS)
o=Image.new('RGB',(800,860),(246,244,238)); o.paste(lw,(30,30)); d=ImageDraw.Draw(o)
d.text((400,775),'LIANG WENFENG',font=F(AB,64),fill=(30,30,34),anchor='mm'); o.save('liang.png'); L['liang']=o.size
# team card
im=Image.new('RGB',(1600,420),(250,248,240)); d=ImageDraw.Draw(im); d.rectangle([8,8,1591,411],outline=(30,30,30),width=8)
d.text((800,150),'TEAM: NOBODY BACK FROM ABROAD',font=fit(d,'TEAM: NOBODY BACK FROM ABROAD',AB,110,1480),fill=(20,20,24),anchor='mm')
d.text((800,310),'— Liang Wenfeng, 2024 interview',font=F(CP,66),fill=(70,70,74),anchor='mm'); im.save('card_team.png'); L['team']=im.size
# quote paper
QW,QH=1800,1100; q=Image.new('RGB',(QW,QH),(248,246,238)); d=ImageDraw.Draw(q)
fq=F(CP,92); lines=['"Money has never been the','problem for us; bans on','shipments of advanced chips','are the problem."']
y=150; pos=[]
for ln in lines:
    d.text((120,y),ln,font=fq,fill=(24,24,28)); pos.append((ln,y)); y+=150
d.text((120,y+60),'— Liang Wenfeng, DeepSeek founder',font=F(CP,62),fill=(70,70,74))
d.text((120,y+150),'2024 interview (36Kr; English: ChinaTalk)',font=F(CP,52),fill=(100,100,104))
q.save('quote.png'); L['quote']=[QW,QH]
# underline: "bans on" (line 2), "shipments of advanced chips" (line 3)
def seg(li,a,b):
    ln,y=pos[li]; x0=120+d.textlength(ln[:a],font=fq); x1=120+d.textlength(ln[:b],font=fq); return [x0,x1,y+108]
l2=lines[1]; l3=lines[2]
L['ul']=[seg(1,l2.index('bans'),len(l2)),seg(2,0,len(l3))]
# boards
def board(out,l1,l2,l3,col):
    im=Image.new('RGB',(2400,1000),(16,18,22)); d=ImageDraw.Draw(im); d.rectangle([10,10,2389,989],outline=col,width=14)
    d.text((1200,190),l1,font=fit(d,l1,AB,150,2150),fill=(236,234,228),anchor='mm')
    d.text((1200,520),l2,font=fit(d,l2,AB,330,2150),fill=col,anchor='mm')
    d.text((1200,830),l3,font=fit(d,l3,CP,90,2150),fill=(200,200,196),anchor='mm'); im.save(out)
board('board_ds.png','DEEPSEEK','~50,000 GPUs','EARLY 2025 · SemiAnalysis estimate',(90,170,255))
board('board_in.png','INDIA (WHOLE COUNTRY)','38,000+ GPUs','national IndiaAI pool, 2025',(255,153,51))
im=Image.new('RGB',(1400,240),(240,238,230)); d=ImageDraw.Draw(im); d.rectangle([6,6,1393,233],outline=(30,30,30),width=8)
d.text((700,120),'1 RACK = 1,000 GPUs',font=F(AB,120),fill=(20,20,24),anchor='mm'); im.save('note_rack.png')
# rack front
rf=Image.new('RGB',(400,1300),(26,28,32)); d=ImageDraw.Draw(rf); rnd=random.Random(2)
for k in range(16):
    y=40+k*76; d.rectangle([24,y,376,y+64],fill=(40,43,48),outline=(70,74,80),width=3)
    for j in range(5): d.ellipse([40+j*18,y+26,50+j*18,y+36],fill=(60,230,120) if rnd.random()<0.7 else (60,140,255))
    for j in range(10): d.rectangle([170+j*19,y+12,180+j*19,y+52],fill=(18,19,22))
rf.save('rack_front.png')
json.dump(L,open('layout32.json','w')); print(L)
