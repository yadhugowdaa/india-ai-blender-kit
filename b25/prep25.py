# Block 25 textures: calendar pages, quote note, month counter, Guardian printout, rack tag, monitor photo, Sarvam box faces, MADE IN INDIA mark
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, json
FD='/home/user/b7/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,int(s))
AB='ArchivoBlack-Regular.ttf'; CP='CourierPrime-Bold.ttf'; IS='InstrumentSerif-Italic.ttf'; KB='Kalam-Bold.ttf'
L={}; RED=(200,32,28)
base=Image.open('79.png').convert('RGB'); W,H=base.size; L['cal']=[W,H]
MON=['JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC']
def page(top,big,out,bigcol=(30,30,30)):
    p=base.copy(); d=ImageDraw.Draw(p)
    d.text((W/2,H*0.30),top,font=F(AB,W*0.15),fill=(40,40,40),anchor='mm')
    d.text((W/2,H*0.56),big,font=F(AB,W*(0.42 if len(big)<=2 else 0.26)),fill=bigcol,anchor='mm'); p.save(out)
# backwards flip pages (Oct 2026 -> Jan 2025) and forward month pages
back=[('SEP 2026','·'),('JUN 2026','·'),('MAR 2026','·'),('DEC 2025','·'),('SEP 2025','·'),('JUN 2025','·'),('MAR 2025','·')]
for i,(a,b) in enumerate(back): page(a,'',f'pb{i}.png')
page('JAN 2025','30','p_jan30.png',RED)
for m in range(1,13):
    y=2025+(m)//12; mo=MON[m%12]
    page(f'{mo} {y}','','pm%02d.png'%m)
page('FEB 2026','18','p_feb18.png',RED)
# quote note (paper)
w,h=1500,900; n=Image.new('RGB',(w,h),(252,247,226)); d=ImageDraw.Draw(n)
for y in range(170,h,92): d.line([40,y,w-40,y],fill=(180,200,225),width=3)
d.text((w/2,230),'“a world-class foundational',font=F(AB,92),fill=(25,25,25),anchor='mm')
d.text((w/2,345),'AI model in just',font=F(AB,92),fill=(25,25,25),anchor='mm')
d.text((w/2,460),'a few months”',font=F(AB,110),fill=RED,anchor='mm')
d.text((w/2,640),'Ashwini Vaishnaw, IT Minister',font=F(CP,66),fill=(40,40,40),anchor='mm')
d.text((w/2,730),'30 Jan 2025',font=F(CP,66),fill=(40,40,40),anchor='mm'); n.save('note_quote.png')
# month counter cards
for k in range(0,14):
    c=Image.new('RGB',(900,300),(30,30,32)); d=ImageDraw.Draw(c); d.rectangle([6,6,893,293],outline=(150,150,150),width=5)
    d.text((450,150),f'MONTHS: {k}',font=F(AB,120),fill=(240,200,90) if k<13 else (255,120,90),anchor='mm'); c.save('cnt%02d.png'%k)
# Guardian printout (real page crop) on paper
g=Image.open('T-guardian-deepseek-27jan2025.png').convert('RGB'); gc=g.crop((800,150,2750,1000)); L['gpr']=gc.size; gc.save('print_guardian.png')
# rack tag + slab label
def card(lines,out,w=1300,h=400,sizes=(84,84),accent=None):
    im=Image.new('RGB',(w,h),(246,243,234)); d=ImageDraw.Draw(im); d.rectangle([7,7,w-8,h-8],outline=(60,60,60),width=6)
    y=(h-sum(x*1.25 for x in sizes))/2
    for i,(l,sz) in enumerate(zip(lines,sizes)):
        d.text((w/2,y+sz*0.62),l,font=F(AB,sz),fill=accent if (accent and i>0) else (25,25,25),anchor='mm'); y+=sz*1.25
    im.save(out)
card(['SARVAM · 4,096 GPUs','Rs 98.68 CR SUBSIDY'],'tag_4096.png',sizes=(84,96),accent=RED)
# Sarvam box faces (110 cardboard + real logo)
cb=Image.open('110.png').convert('RGB').resize((1200,800)); lg=Image.open('W-sarvam-logo.png').convert('RGBA'); lg.thumbnail((420,420))
lg.thumbnail((300,300)); f=cb.copy(); f.paste(lg,(70,60),lg); d=ImageDraw.Draw(f)
d.text((400,95),'SARVAM',font=F(AB,128),fill=(30,40,90)); d.text((404,280),'30B · 105B MODELS',font=F(CP,52),fill=(50,50,60)); d.text((404,350),'FEB 2026',font=F(CP,52),fill=(50,50,60))
f.save('box_front.png'); cb.save('box_plain.png')
# MADE IN INDIA stamp mark (tricolour-ish ink, grungy)
S=1000; im=Image.new('RGBA',(S,420),(0,0,0,0)); d=ImageDraw.Draw(im); C=(225,110,20,255)
d.rounded_rectangle([12,12,S-12,408],40,outline=C,width=26); d.text((S/2,150),'MADE IN',font=F(AB,120),fill=C,anchor='mm'); d.text((S/2,290),'INDIA',font=F(AB,150),fill=(19,120,50,255),anchor='mm')
a=np.asarray(im.getchannel('A')).astype(float); a*=np.clip(np.random.default_rng(2).random(a.shape)*1.6,0,1)**0.5; im.putalpha(Image.fromarray(a.astype(np.uint8))); im=im.rotate(-6,expand=True,resample=Image.BICUBIC); im.save('mark_mii.png'); L['mii']=im.size
# monitor photo
Image.open('V-sarvam-launch-18feb2026-credit-sarvam.png').convert('RGB').save('mon_sarvam.png'); L['mon']=[1080,720]
json.dump(L,open('layout25.json','w')); print(L)
