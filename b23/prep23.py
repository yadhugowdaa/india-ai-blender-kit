# Block 23 textures: PIB page, US cover + flag, score slips, red ink, gold A+, labels, stamp wood
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, json
FD='/home/user/b7/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,int(s))
AB='ArchivoBlack-Regular.ttf'; CP='CourierPrime-Bold.ttf'; KB='Kalam-Bold.ttf'; IS='InstrumentSerif-Regular.ttf'
L={}
rng=np.random.default_rng(3)
# PIB page: drop the browser print header/footer, put on off-white paper
r=Image.open('R-page-1.png').convert('RGB'); W,H=r.size
a=np.asarray(r).astype(int); rows=np.where((a.sum(2)<600).any(1))[0]
print('ink rows',rows[:5],rows[-5:])
pg=r.crop((0,int(0.03*H),W,int(0.965*H)))
pa=np.asarray(pg).astype(float); paper=np.array([236,231,218.])
pa=(pa/255)**2.2*paper; pa+=rng.normal(0,2.5,pa.shape[:2])[...,None]
Image.fromarray(np.clip(pa,0,255).astype(np.uint8)).save('pib_page.png'); L['pib']=pg.size
# US cover (108) with gold title
c=Image.open('108.png').convert('RGB').resize((1200,1600)); d=ImageDraw.Draw(c)
for dy,col in ((3,(40,30,10)),(0,(214,178,96))):
    d.text((600,560+dy),'UNITED STATES',font=F(AB,118),fill=col,anchor='mm')
    d.text((600,720+dy),'GOVERNMENT AI POLICY',font=F(AB,62),fill=col,anchor='mm')
d.line([330,820,870,820],fill=(214,178,96),width=6)
c.save('cover_us.png')
# US flag tab
fw,fh=760,400; f=Image.new('RGB',(fw,fh),(255,255,255)); d=ImageDraw.Draw(f)
for i in range(13): d.rectangle([0,i*fh/13,fw,(i+1)*fh/13],fill=(178,34,52) if i%2==0 else (250,250,250))
d.rectangle([0,0,fw*0.4,fh*7/13],fill=(60,59,110))
for i in range(9):
    for j in range(6 if i%2==0 else 5):
        x=fw*0.4*(j+ (0.5 if i%2==0 else 1.0))/6.0; y=fh*7/13*(i+0.5)/9; d.ellipse([x-6,y-6,x+6,y+6],fill=(255,255,255))
f.save('flag_us.png')
# score slip (white paper, printed header) + ink layers
def slip(out):
    w,h=1100,430; s=Image.new('RGB',(w,h),(248,246,240)); d=ImageDraw.Draw(s)
    d.rectangle([8,8,w-9,h-9],outline=(70,70,70),width=4)
    d.text((w/2,58),'OXFORD INSIGHTS · AI READINESS 2025',font=F(CP,44),fill=(40,40,40),anchor='mm')
    d.text((w/2,108),'POLICY SCORE (OUT OF 100)',font=F(CP,38),fill=(90,90,90),anchor='mm')
    d.line([60,140,w-60,140],fill=(120,120,120),width=3)
    s.save(out)
slip('slip.png'); L['slip']=[1100,430]
RED=(196,22,26)
def ink(txt,out,sz=250,w=1100,h=430,yc=290):
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.text((w/2,yc),txt,font=F(KB,sz),fill=RED+(255,),anchor='mm')
    im=im.filter(ImageFilter.GaussianBlur(1.2)); im.save(out); return im.getchannel('A').getbbox()
L['ink96']=ink('96','ink96.png'); L['ink925']=ink('92.5','ink925.png')
# hand-drawn ring around 96
im=Image.new('RGBA',(1100,430),(0,0,0,0)); d=ImageDraw.Draw(im); cx,cy,rx,ry=550,288,250,128
pts=[]
for k in range(0,400):
    t=k/400*2*np.pi*1.08-0.5; wob=1+0.03*np.sin(3*t)
    pts.append((cx+rx*wob*np.cos(t),cy+ry*wob*np.sin(t)))
d.line(pts,fill=RED+(255,),width=16,joint='curve'); im.filter(ImageFilter.GaussianBlur(1.2)).save('ring.png')
# gold A+ stamp mark (grungy)
S=800; im=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); G=(212,166,52,255)
d.ellipse([30,30,S-30,S-30],outline=G,width=34); d.ellipse([86,86,S-86,S-86],outline=G,width=10)
d.text((S/2,S/2+10),'A+',font=F(AB,330),fill=G,anchor='mm')
al=np.asarray(im.getchannel('A')).astype(float)/255
n=rng.random((S//8,S//8)); n=np.asarray(Image.fromarray((n*255).astype(np.uint8)).resize((S,S),Image.BILINEAR)).astype(float)/255
al=al*np.clip((n-0.12)*2.2,0,1)*np.clip(rng.random((S,S))*1.6,0,1)**0.3
im.putalpha(Image.fromarray((al*255).astype(np.uint8))); im.save('aplus.png')
# labels
def card(lines,out,w=1200,h=400,sizes=(90,70),accent=None):
    im=Image.new('RGB',(w,h),(246,243,234)); d=ImageDraw.Draw(im); d.rectangle([7,7,w-8,h-8],outline=(60,60,60),width=6)
    y=(h-sum(x*1.25 for x in sizes))/2
    for i,(l,sz) in enumerate(zip(lines,sizes)):
        d.text((w/2,y+sz*0.62),l,font=F(AB,sz),fill=accent if (accent and i>0) else (25,25,25),anchor='mm'); y+=sz*1.25
    im.save(out)
card(['Rs 10,372 CRORE','5 YEARS · CABINET, MAR 2024'],'lbl_budget.png',sizes=(120,62))
card(['IndiaAI MISSION · 5 YEARS','< 3% OF COLOSSUS 2'],'lbl_lt3.png',sizes=(70,84),accent=(200,32,28))
card(['COLOSSUS 2 · MEMPHIS','~$47 BN'],'lbl_colossus.png',sizes=(78,120))
# RELEASED tag (brass)
w,h=520,170; t=Image.new('RGB',(w,h)); d=ImageDraw.Draw(t)
for y in range(h): d.line([0,y,w,y],fill=(int(200-40*y/h),int(160-35*y/h),int(80-25*y/h)))
d.rectangle([4,4,w-5,h-5],outline=(90,62,22),width=5); d.text((w/2,h/2),'RELEASED',font=F(AB,84),fill=(50,32,10),anchor='mm'); t.save('tag_released.png')
# stamp wood + knob textures cut from 109
s=Image.open('109.png').convert('RGB'); W,H=s.size
s.crop((int(.40*W),int(.78*H),int(.55*W),int(.90*H))).resize((512,512)).save('stamp_wood.png')
s.crop((int(.43*W),int(.12*H),int(.55*W),int(.28*H))).resize((512,512)).save('stamp_knob.png')
json.dump(L,open('layout23.json','w')); print(L)
