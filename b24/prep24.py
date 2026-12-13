# Block 24 textures
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, json
FD='/home/user/b7/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,int(s))
AB='ArchivoBlack-Regular.ttf'; CP='CourierPrime-Bold.ttf'; KB='Kalam-Bold.ttf'; IS='InstrumentSerif-Italic.ttf'
L={}; RED=(200,32,28); GRN=(40,170,70)
s=Image.open('S-indiaai-compute-portal.png').convert('RGB'); s.crop((0,0,2560,520)).save('disp_portal.png'); L['disp']=[2560,520]
def card(lines,out,w=1200,h=400,sizes=(90,70),accent=None,bg=(246,243,234)):
    im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im); d.rectangle([7,7,w-8,h-8],outline=(60,60,60),width=6)
    y=(h-sum(x*1.25 for x in sizes))/2
    for i,(l,sz) in enumerate(zip(lines,sizes)):
        col=accent[i] if isinstance(accent,list) else (accent if (accent and i>0) else (25,25,25))
        d.text((w/2,y+sz*0.62),l,font=F(AB,sz),fill=col,anchor='mm'); y+=sz*1.25
    im.save(out)
# brass bezel plate under the wall display
w,h=1800,260; p=Image.new('RGB',(w,h)); d=ImageDraw.Draw(p)
for y in range(h): d.line([0,y,w,y],fill=(int(205-45*y/h),int(165-40*y/h),int(80-28*y/h)))
d.rectangle([5,5,w-6,h-6],outline=(90,62,22),width=6)
d.text((w/2,105),'38,000+ GPUs ON THE PORTAL',font=F(AB,104),fill=(48,30,8),anchor='mm')
d.text((w/2,205),'IndiaAI compute portal · Jul 2026',font=F(CP,54),fill=(70,48,16),anchor='mm'); p.save('plate_38k.png')
# terminal screen: AVAILABLE
w,h=1600,1000; t=Image.new('RGB',(w,h),(12,18,16)); d=ImageDraw.Draw(t)
d.text((80,90),'IndiaAI COMPUTE · NODE',font=F(CP,64),fill=(120,170,140))
d.rounded_rectangle([80,300,w-80,640],40,fill=(20,120,55)); d.text((w/2,470),'AVAILABLE',font=F(AB,190),fill=(225,255,230),anchor='mm')
d.text((80,760),'GPU 8 × H100   ·   QUEUE: 0   ·   USERS: 0',font=F(CP,58),fill=(120,170,140)); t.save('scr_avail.png')
# taped card on a monitor
w,h=1200,560; c=Image.new('RGB',(w,h),(250,248,240)); d=ImageDraw.Draw(c); d.rectangle([6,6,w-7,h-7],outline=(80,80,80),width=5)
d.text((w/2,215),'“not enough uptake”',font=F(AB,94),fill=RED,anchor='mm')
d.text((w/2,400),'— IndiaAI officials, Jul 2026',font=F(CP,62),fill=(40,40,40),anchor='mm'); c.save('card_uptake.png')
# jar label
card(['RELEASED · JUL 2026','~4% · ~Rs 400 CR','(one report)'],'lbl_jar.png',w=1100,h=560,sizes=(84,96,60),accent=[(25,25,25),RED,(80,80,80)])
# subsidy labels
card(['REST OF THE','COMPUTE SUBSIDY · 99.2%'],'lbl_rest.png',w=1300,h=400,sizes=(84,84))
card(['RESEARCHERS + STUDENTS','0.8% · Rs 10.14 CR'],'lbl_rs.png',w=1300,h=400,sizes=(74,96),accent=RED)
# spike tags
card(['RESEARCHERS + STUDENTS','39.7% PAID · OCT 2026'],'tag_res.png',w=1300,h=400,sizes=(72,88),accent=RED)
card(['MODEL BUILDERS','98.9% PAID · OCT 2026'],'tag_bld.png',w=1300,h=400,sizes=(88,88),accent=GRN)
# bills (paper 104) with invoice text + stamp
pb=Image.open('104.png').convert('RGB').resize((900,1200))
def bill(stamp,col,out,rot):
    b=pb.copy(); d=ImageDraw.Draw(b)
    d.text((80,90),'INVOICE',font=F(AB,96),fill=(30,30,30)); d.text((80,220),'IndiaAI COMPUTE SUBSIDY',font=F(CP,46),fill=(40,40,40))
    for i in range(6): d.line([80,360+i*90,820,360+i*90],fill=(150,150,150),width=4)
    st=Image.new('RGBA',(820,300),(0,0,0,0)); sd=ImageDraw.Draw(st); sd.rounded_rectangle([10,10,810,290],30,outline=col+(255,),width=22)
    sd.text((410,150),stamp,font=F(AB,170),fill=col+(255,),anchor='mm'); st=st.rotate(rot,expand=True,resample=Image.BICUBIC)
    a=np.asarray(st.getchannel('A')).astype(float); a*=np.clip(np.random.default_rng(5).random(a.shape)*1.7,0,1); st.putalpha(Image.fromarray(a.astype(np.uint8)))
    b.paste(st,((900-st.size[0])//2,560),st); b.save(out)
bill('UNPAID',RED,'bill_unpaid.png',12); bill('PAID',GRN,'bill_paid.png',-10)
# desk calendar page OCT 2026
cp=Image.open('79.png').convert('RGB'); W,H=cp.size; d=ImageDraw.Draw(cp)
d.text((W/2,H*0.42),'OCT',font=F(AB,W*0.30),fill=(30,30,30),anchor='mm'); d.text((W/2,H*0.70),'2026',font=F(AB,W*0.22),fill=RED,anchor='mm'); cp.save('cal_oct.png'); L['cal']=[W,H]
json.dump(L,open('layout24.json','w')); print(L)
