from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, random, math
FD='/home/user/b7/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,int(s))
AB='ArchivoBlack-Regular.ttf'; CP='CourierPrime-Bold.ttf'
random.seed(6)
# ChatGPT screen (representational): crop of phone screen centred on the 2022 dark-grey UI colour
D=Image.open('D-chatgpt-representational-ai.png').convert('RGB')
cr=D.crop((165,290,795,1000))  # header..answer
W,H=1600,1040; sc=Image.new('RGB',(W,H),(52,53,65))
k=900/cr.height; cr=cr.resize((int(cr.width*k),900)); sc.paste(cr,((W-cr.width)//2,30))
d=ImageDraw.Draw(sc)
# representational tag inside the visible/safe area (lower right)
tg='REPRESENTATIONAL IMAGE'; f=F(CP,30); tw=f.getlength(tg)
d.rectangle([W*0.90-tw-20,H*0.955-24,W*0.90,H*0.955+24],fill=(20,20,24)); d.text((W*0.90-10,H*0.955),tg,font=f,fill=(230,230,230),anchor='rm')
sc.save('chat16.png')
# bezel sticker
st=Image.new('RGB',(560,120),(246,242,228)); d=ImageDraw.Draw(st); d.rectangle([3,3,556,116],outline=(80,80,80),width=3)
d.text((280,60),'30 NOV 2022',font=F(AB,70),fill=(30,30,30),anchor='mm'); st.save('stk_date.png')
# NYT sheet: real masthead + real headline from the screenshot, on paper
E=Image.open('E-nyt-code-red.png').convert('RGB')
mast=E.crop((300,8,612,52)); head=E.crop((70,228,760,316))
sh=Image.new('RGB',(1100,440),(250,249,246)); 
sh.paste(mast.resize((mast.width*2,mast.height*2)),(550-mast.width,20))
d=ImageDraw.Draw(sh); d.line([60,125,1040,125],fill=(40,40,40),width=3)
hh=head.resize((int(head.width*1.45),int(head.height*1.45))).convert('L'); L=np.asarray(hh).astype(float)
bg=np.percentile(L,85,axis=1,keepdims=True); al=np.clip((bg-L-25)/90,0,1); base=np.array([250,249,246],float); ink=np.array([18,18,18],float)
rgb=(base*(1-al[...,None])+ink*al[...,None]).astype(np.uint8); sh.paste(Image.fromarray(rgb),(550-hh.width//2,170))
d.text((550,400),'Dec. 21, 2022',font=F(CP,34),fill=(60,60,60),anchor='mm')
sh.save('nyt_sheet.png')
# cash-stack labels
def label(lines,out,w,h,sizes,bg=(245,242,232),fg=(25,25,25),accent=None,border=True):
    im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im)
    if border: d.rectangle([4,4,w-5,h-5],outline=(70,70,70),width=4)
    y=(h-sum(s*1.2 for s in sizes))/2
    for i,(l,s) in enumerate(zip(lines,sizes)):
        d.text((w/2,y+s*0.6),l,font=F(AB,s),fill=accent if (accent and i==0) else fg,anchor='mm'); y+=s*1.2
    im.save(out)
label(['SEARCH','57%'],'band_search.png',1000,562,[170,200],bg=(214,40,36),fg=(255,255,255))
label(['ALPHABET','2022 REVENUE','$283 BILLION'],'lbl_alpha.png',900,420,[90,70,100])
# signed cheque (Block 15 style)
INK=(28,32,48); GRN=(30,70,52)
p=Image.open('62.png').convert('RGB').resize((2400,800)); d=ImageDraw.Draw(p)
d.rectangle([14,14,2385,785],outline=GRN,width=4)
d.text((40,40),'MICROSOFT  ·  PAY ORDER',font=F(CP,34),fill=GRN); d.text((2360,40),'2019 - 2023',font=F(CP,34),fill=GRN,anchor='ra')
d.text((40,150),'PAY',font=F(CP,44),fill=GRN); d.line([(140,195),(2360,195)],fill=GRN,width=3); d.text((150,120),'OpenAI',font=F(AB,64),fill=INK)
d.text((40,300),'THE SUM OF',font=F(CP,40),fill=GRN); d.rectangle([40,370,1488,560],outline=GRN,width=4); d.text((70,465),'$13 BILLION',font=F(AB,120),fill=INK,anchor='lm')
d.line([(1536,690),(2350,690)],fill=GRN,width=3); d.text((1536,705),'AUTHORISED SIGNATURE',font=F(CP,30),fill=GRN)
pts=[]; 
for i in range(50):
    t=i/49; pts.append((1580+620*t+random.uniform(-6,6),620+math.sin(t*21)*40*random.uniform(0.5,1)))
d.line(pts,fill=(20,30,110),width=6,joint='curve'); d.text((2350,740),'SIGNED',font=F(AB,40),fill=(170,30,28),anchor='ra')
p.save('chq_ms.png')
# meter panel with a window for the digits; digit strip 00..13 (amber LED)
PW,PH=1500,550; pn=Image.new('RGBA',(PW,PH),(18,18,20,255)); d=ImageDraw.Draw(pn)
d.rectangle([8,8,PW-9,PH-9],outline=(90,80,60,255),width=6)
d.text((PW/2,70),'MICROSOFT AI BUSINESS',font=F(AB,56),fill=(235,232,220,255),anchor='mm')
d.text((PW/2,130),'ANNUAL REVENUE RUN-RATE',font=F(CP,40),fill=(200,190,170,255),anchor='mm')
AMB=(255,176,60,255)
d.text((300,300),'$',font=F(AB,150),fill=AMB,anchor='mm')
WX0,WX1,WY0,WY1=360,700,200,400
d.rectangle([WX0,WY0,WX1,WY1],fill=(0,0,0,0))
d.text((1060,275),'BILLION',font=F(AB,92),fill=AMB,anchor='mm'); d.text((1060,360),'A YEAR',font=F(AB,72),fill=AMB,anchor='mm')
d.text((PW/2,480),'JAN 2025',font=F(AB,60),fill=(235,232,220,255),anchor='mm')
pn.save('meter_panel.png')
import json; json.dump({'PW':PW,'PH':PH,'win':[WX0,WX1,WY0,WY1]},open('meter_layout.json','w'))
cw,ch=340,200; n=14; s=Image.new('RGB',(cw,ch*n),(8,6,4)); d=ImageDraw.Draw(s)
for i in range(n): d.text((cw/2,ch*i+ch/2),f'{i:02d}',font=F(AB,170),fill=(255,176,60),anchor='mm')
s.save('meter_strip.png')
