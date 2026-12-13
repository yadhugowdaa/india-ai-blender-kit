# Block 22 textures
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, json
FD='/home/user/b7/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,int(s))
AB='ArchivoBlack-Regular.ttf'; CP='CourierPrime-Bold.ttf'; IS='InstrumentSerif-Regular.ttf'
def fit(d,t,fn,sz,maxw):
    while d.textlength(t,font=F(fn,sz))>maxw: sz-=2
    return F(fn,sz)
def key_green(src):
    im=Image.open(src).convert('RGB'); a=np.asarray(im).astype(float)
    g=a[:,:,1]-np.maximum(a[:,:,0],a[:,:,2]); al=np.clip(1-(g-30)/60,0,1)
    b=a.copy(); sp=a[:,:,1]>np.maximum(a[:,:,0],a[:,:,2]); b[:,:,1]=np.where(sp,np.maximum(a[:,:,0],a[:,:,2]),a[:,:,1])
    o=Image.fromarray(b.astype(np.uint8)); o.putalpha(Image.fromarray((al*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)))
    bb=o.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox(); return o.crop(bb)
L={}
# Krutrim shopfront with see-through glass
im=Image.open('91.png').convert('RGB'); a=np.asarray(im).astype(int); H,W=a.shape[:2]
al=np.full((H,W),255,np.uint8); x0,x1,y0,y1=int(.170*W),int(.837*W),int(.326*H),int(.874*H)
reg=a[y0:y1,x0:x1]; dark=reg.sum(2)<110
alr=np.where(dark,255,40).astype(np.uint8); alr[int(.28*(y1-y0)):int(.40*(y1-y0))]=np.maximum(alr[int(.28*(y1-y0)):int(.40*(y1-y0))],90)
al[y0:y1,x0:x1]=alr; o=im.copy(); o.putalpha(Image.fromarray(al)); o.save('k_shop91.png'); L['glass']=[x0/W,x1/W,y0/H,y1/H]
# government facade: sky + door cut out
im=Image.open('105.png').convert('RGB'); a=np.asarray(im).astype(int); H,W=a.shape[:2]
sky=(a[:,:,2]>a[:,:,0]+8)&(a.sum(2)>480); sky[int(.6*H):]=False
al=np.where(sky,0,255).astype(np.uint8)
dx0,dx1,dy0,dy1=int(.471*W),int(.530*W),int(.62*H),int(.885*H); al[dy0:dy1,dx0:dx1]=0
o=im.copy(); o.putalpha(Image.fromarray(al).filter(ImageFilter.GaussianBlur(1.0))); o.save('gov105.png'); L['door']=[.471,.530,.62,.885]
# brass plaque
w,h=1400,420; p=Image.new('RGB',(w,h)); d=ImageDraw.Draw(p)
for y in range(h): f=y/h; d.line([0,y,w,y],fill=(int(205-50*f),int(165-45*f),int(80-30*f)))
d.rectangle([5,5,w-6,h-6],outline=(90,62,22),width=10)
for t,y,sz in (("INDIA'S FIRST AI UNICORN",150,96),('JAN 2024',300,90)): d.text((w/2,y),t,font=fit(d,t,AB,sz,w-120),fill=(55,36,12),anchor='mm')
p.save('plaque_unicorn.png')
# hanging signs on board 55
bd=Image.open('55.png').convert('RGB')
def board(t,out,w=2400,h=420,col=(250,248,240)):
    b=Image.new('RGB',(w,h),(24,52,48)); d=ImageDraw.Draw(b)
    for yy in range(0,h,6): d.line([0,yy,w,yy],fill=(26+(yy*7)%9,55+(yy*5)%7,50),width=3)
    d.rectangle([10,10,w-11,h-11],outline=(200,190,160),width=14); d.text((w/2,h/2),t,font=fit(d,t,AB,170,w-160),fill=col,anchor='mm'); b.save(out)
board("BUILDING INDIA'S OWN AI MODEL",'sign_ownmodel.png'); board('CLOUD FOR RENT','sign_cloud.png',w=2000,col=(255,214,70))
# FOR RENT tags, empty chair
t=key_green('72.png'); W3,H3=t.size; d=ImageDraw.Draw(t); d.text((W3*0.66,H3*0.5),'FOR RENT',font=fit(d,'FOR RENT',AB,H3*0.22,W3*0.5),fill=(20,20,20,255),anchor='mm'); t.save('tag_rent.png'); L['tag']=[W3,H3]
c=key_green('103.png'); c.save('chair.png'); L['chair']=c.size
# staff counter: panel, number strip (9 cells), dates
pw,ph=1600,700; pn=Image.new('RGB',(pw,ph),(30,32,36)); d=ImageDraw.Draw(pn); d.rectangle([8,8,pw-9,ph-9],outline=(160,160,160),width=8)
d.text((pw/2,110),'KRUTRIM STAFF',font=F(AB,96),fill=(235,235,235),anchor='mm'); win=[250,200,1350,500]; d.rectangle(win,fill=(8,8,8))
pn.save('counter_panel.png'); L['cwin']=win; L['cpanel']=[pw,ph]
vals=['550+','500','450','400','350','300','250','200','~150']; CW,CH=1100,300
s=Image.new('RGB',(CW,CH*len(vals)),(8,8,8)); d=ImageDraw.Draw(s)
for i,v in enumerate(vals): d.text((CW/2,CH*i+CH/2),v,font=F(CP,250),fill=(255,190,60) if i<8 else (255,70,50),anchor='mm')
s.save('count_strip.png'); L['nvals']=len(vals)
for t,out in (('AUG 2025','date_aug25.png'),('MAR 2026','date_mar26.png')):
    im=Image.new('RGB',(1100,170),(30,32,36)); d=ImageDraw.Draw(im); d.text((550,85),t,font=F(AB,110),fill=(235,235,235),anchor='mm'); im.save(out)
# the bill
pp=Image.open('104.png').convert('RGB').resize((1055,1491)); d=ImageDraw.Draw(pp)
d.text((527,170),'BILL',font=F(AB,170),fill=(25,25,25),anchor='mm')
d.text((527,330),'TO: GOVERNMENT OF INDIA',font=fit(d,'TO: GOVERNMENT OF INDIA',AB,60,900),fill=(150,25,20),anchor='mm')
for i,(a_,b_) in enumerate((('AI compute','?'),('Own models','?'),('R&D','?'),('Talent','?'))):
    y=520+i*150; d.text((140,y),a_,font=F(CP,64),fill=(40,40,40),anchor='lm'); d.text((915,y),b_,font=F(CP,64),fill=(40,40,40),anchor='rm'); d.line([140,y+50,915,y+50],fill=(160,160,160),width=3)
d.text((140,1180),'TOTAL',font=F(AB,80),fill=(25,25,25),anchor='lm'); d.text((915,1180),'DUE',font=F(AB,80),fill=(150,25,20),anchor='rm')
pp.save('bill.png')
# book cover with the real IndiaAI logo
cw_,ch_=1200,1600; cv=Image.new('RGB',(cw_,ch_),(18,32,70)); d=ImageDraw.Draw(cv)
lg=Image.open('P-indiaai-logo.png').convert('RGB'); pad=Image.new('RGB',(900,470),(255,255,255)); lr=lg.resize((840,int(840*lg.height/lg.width)),Image.LANCZOS); pad.paste(lr,(30,(470-lr.height)//2)); cv.paste(pad,(150,260))
d.text((600,900),'INDIA AI',font=F(AB,150),fill=(245,240,225),anchor='mm'); d.text((600,1060),'MISSION',font=F(AB,150),fill=(245,240,225),anchor='mm')
d.line([200,1200,1000,1200],fill=(230,150,40),width=8); d.text((600,1300),'Government of India',font=F(IS,80),fill=(220,220,210),anchor='mm')
cv.save('cover_indiaai.png')
json.dump(L,open('layout22.json','w')); print(L)
