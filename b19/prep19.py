# Block 19 textures: SHAREHOLDERS door (85 + big brass plate), keyed shelf objects (86-88), tags (72), labels, dividend plate + year strip
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, json
FD='/home/user/b7/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,int(s))
AB='ArchivoBlack-Regular.ttf'; CP='CourierPrime-Bold.ttf'
def key_green(src):
    im=Image.open(src).convert('RGB'); a=np.asarray(im).astype(float)
    g=a[:,:,1]-np.maximum(a[:,:,0],a[:,:,2]); al=np.clip(1-(g-30)/60,0,1)
    b=a.copy(); sp=a[:,:,1]>np.maximum(a[:,:,0],a[:,:,2]); b[:,:,1]=np.where(sp,np.maximum(a[:,:,0],a[:,:,2]),a[:,:,1])
    o=Image.fromarray(b.astype(np.uint8)); o.putalpha(Image.fromarray((al*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)))
    bb=o.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox(); return o.crop(bb)
L={}
for s,d in (('86','obj_waymo'),('87','obj_tpu'),('88','obj_android')):
    o=key_green(s+'.png'); o.save(d+'.png'); L[d]=o.size
# door with a big engraved brass plate
dr=Image.open('85.png').convert('RGB'); W,H=dr.size; d=ImageDraw.Draw(dr)
px0,py0,px1,py1=140,365,W-140,525
g=Image.new('RGB',(px1-px0,py1-py0)); gd=ImageDraw.Draw(g)
for y in range(py1-py0):
    f=y/(py1-py0); c=(int(205-50*f),int(165-45*f),int(80-30*f)); gd.line([0,y,px1-px0,y],fill=c)
g=g.filter(ImageFilter.GaussianBlur(1)); dr.paste(g,(px0,py0))
d.rectangle([px0,py0,px1,py1],outline=(90,62,22),width=6)
for sx,sy in ((px0+22,py0+22),(px1-22,py0+22),(px0+22,py1-22),(px1-22,py1-22)): d.ellipse([sx-8,sy-8,sx+8,sy+8],fill=(120,90,40))
d.text(((px0+px1)/2+2,(py0+py1)/2+3),'SHAREHOLDERS',font=F(AB,60),fill=(240,215,140),anchor='mm')
d.text(((px0+px1)/2,(py0+py1)/2),'SHAREHOLDERS',font=F(AB,60),fill=(55,36,12),anchor='mm')
dr.save('door_sh.png'); L['door_sh']=[W,H]
# tags (keyed 72) with black printed names
t=key_green('72.png'); W3,H3=t.size
for nm in ('WAYMO','TPU','ANDROID'):
    ta=t.copy(); dd=ImageDraw.Draw(ta); sz=H3*0.26 if len(nm)<6 else H3*0.2
    dd.text((W3*0.6,H3*0.5),nm,font=F(AB,sz),fill=(20,20,20,255),anchor='mm'); ta.save('tag_'+nm.lower()+'.png')
L['tag']=[W3,H3]
# label cards (same style as Block 18 labels)
def card(lines,out,w=900,h=330,sizes=(70,60),accent=None):
    im=Image.new('RGB',(w,h),(246,243,234)); d=ImageDraw.Draw(im); d.rectangle([6,6,w-7,h-7],outline=(60,60,60),width=5)
    y=(h-sum(x*1.25 for x in sizes))/2
    for i,(l,sz) in enumerate(zip(lines,sizes)):
        d.text((w/2,y+sz*0.62),l,font=F(AB,sz),fill=accent if (accent and i>0) else (25,25,25),anchor='mm'); y+=sz*1.25
    im.save(out)
RED=(200,32,28)
card(['INFOSYS','~85% OF SPARE CASH','→ SHAREHOLDERS'],'lbl_infy85.png',sizes=(78,62,62),accent=RED)
# dividend plate: brass, 'DIVIDENDS PAID: 0', year window
PW,PH=900,420; pl=Image.new('RGB',(PW,PH)); d=ImageDraw.Draw(pl)
for y in range(PH):
    f=y/PH; d.line([0,y,PW,y],fill=(int(200-45*f),int(160-40*f),int(78-28*f)))
d.rectangle([4,4,PW-5,PH-5],outline=(90,62,22),width=8)
d.text((PW/2,95),'DIVIDENDS PAID',font=F(AB,70),fill=(55,36,12),anchor='mm')
d.text((PW/2,205),'0',font=F(AB,120),fill=(150,20,15),anchor='mm')
d.text((250,335),'YEAR',font=F(AB,56),fill=(55,36,12),anchor='mm')
win=[400,290,760,385]; d.rectangle(win,fill=(15,15,15))
pl.save('div_plate.png'); L['div_plate']=[PW,PH]; L['div_win']=win
# year strip 2004..2023 (20 cells, top = 2004)
N=20; CW,CHh=360,95; s=Image.new('RGB',(CW,CHh*N),(15,15,15)); d=ImageDraw.Draw(s)
for i in range(N): d.text((CW/2,CHh*i+CHh/2),str(2004+i),font=F(CP,80),fill=(255,190,60),anchor='mm')
s.save('year_strip.png'); L['year_n']=N
json.dump(L,open('layout19.json','w')); print(L)
for nm in ('WAYMO','TPU','ANDROID'):
    card([nm],'lbl_'+nm.lower()+'.png',w=900,h=230,sizes=(120,))
