from PIL import Image, ImageDraw, ImageFont
import json
FD='/home/user/b7/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,int(s))
AB='ArchivoBlack-Regular.ttf'; CP='CourierPrime-Bold.ttf'
K=Image.open('K-theprint-fast-rd-article.png').convert('RGB')
logo=K.crop((375,170,960,315)); head=K.crop((365,725,2440,1130)); K2=Image.open('K2-theprint-software-line.png').convert('RGB')
W,H=1600,900; pg=Image.new('RGB',(W,H),(255,255,255)); d=ImageDraw.Draw(pg)
pg.paste(logo.resize((585//1*1,145)),(80,70))
d.line([80,250,W-80,250],fill=(60,60,60),width=3)
hh=head.resize((W-160,int(head.height*(W-160)/head.width))); pg.paste(hh,(80,300))
y2=300+hh.height+120
d.text((80,y2-60),'...',font=F(CP,40),fill=(80,80,80))
kk=K2.resize((W-160,int(K2.height*(W-160)/K2.width))); pg.paste(kk,(80,y2))
pg.save('print_page.png')
s=(W-160)/K2.width
# highlight boxes in page px (software...companies, fared the poorest)
hl=[[80+215*s,y2+4*s,80+860*s,y2+60*s],[80+812*s,y2+62*s,80+1092*s,y2+120*s]]
json.dump({'W':W,'H':H,'hl':hl},open('print_layout.json','w')); print(hl, y2, kk.size)
def card(lines,out,w=900,h=330,sizes=(70,60),accent=None):
    im=Image.new('RGB',(w,h),(246,243,234)); d=ImageDraw.Draw(im); d.rectangle([6,6,w-7,h-7],outline=(60,60,60),width=5)
    y=(h-sum(x*1.25 for x in sizes))/2
    for i,(l,sz) in enumerate(zip(lines,sizes)):
        d.text((w/2,y+sz*0.62),l,font=F(AB,sz),fill=accent if (accent and i==1) else (25,25,25),anchor='mm'); y+=sz*1.25
    im.save(out)
RED=(200,32,28)
card(['TENCENT','R&D 10.7%','2024'],'lbl_tencent.png',sizes=(78,88,50),accent=RED)
card(['TCS','R&D ~1%'],'lbl_tcs.png',sizes=(90,88),accent=RED)
card(['INFOSYS','R&D ~0.7%'],'lbl_infy.png',sizes=(90,88),accent=RED)
pl=Image.new('RGB',(1000,220),(20,24,22)); d=ImageDraw.Draw(pl); d.text((500,110),'TENCENT  ·  WECHAT',font=F(AB,90),fill=(7,193,96),anchor='mm'); pl.save('plate_tencent.png')
