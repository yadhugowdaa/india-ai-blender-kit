# Block 26 textures
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, json
FD='/home/user/b7/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,int(s))
AB='ArchivoBlack-Regular.ttf'; CP='CourierPrime-Bold.ttf'
L={}; RED=(200,32,28)
def strip(t,out,w=1600,h=220,bg=(250,205,40),fg=(20,20,20)):
    im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im); d.rectangle([5,5,w-6,h-6],outline=(30,30,30),width=6)
    d.text((w/2,h/2),t,font=F(AB,h*0.55),fill=fg,anchor='mm'); im.save(out)
strip('SMALL','row_small.png'); strip('MID-SIZE','row_mid.png'); strip('FRONTIER','row_front.png')
cb=Image.open('110.png').convert('RGB').resize((1200,800))
def boxface(name,out,logo=None,sub=''):
    f=cb.copy(); d=ImageDraw.Draw(f)
    if logo:
        lg=Image.open(logo).convert('RGBA'); lg.thumbnail((1000,330)); f.paste(lg,((1200-lg.size[0])//2,140),lg)
        if name: d.text((600,620),name,font=F(AB,90),fill=(30,30,40),anchor='mm')
    else:
        sz=130
        while d.textlength(name,font=F(AB,sz))>1080: sz-=4
        d.text((600,330),name,font=F(AB,sz),fill=(30,30,40),anchor='mm')
    if sub: d.text((600,700 if logo else 520),sub,font=F(CP,56),fill=(60,60,70),anchor='mm')
    f.save(out)
boxface('GPT-OSS-120B','bx_gptoss.png',sub='OPEN · MID-SIZE'); boxface('GLM-4.5-AIR','bx_glm.png',sub='OPEN · MID-SIZE')
boxface('','bx_openai.png',logo='LG-openai.png'); boxface('','bx_anthropic.png',logo='LG-anthropic.png'); boxface('Gemini','bx_google.png',logo='LG-google-g.png')
cb.save('bx_plain.png')
# benchmark print (top of the real table) + caption
x=Image.open('X-sarvam-105b-benchmark-table-6mar2026.png').convert('RGB'); W,H=x.size; xc=x.crop((0,0,W,int(H*0.46)))
pg=Image.new('RGB',(W,xc.size[1]+170),(250,250,248)); pg.paste(xc,(0,0)); d=ImageDraw.Draw(pg)
d.text((40,xc.size[1]+40),'Sarvam blog, 6 Mar 2026: Sarvam-105B vs mid-size open models',font=F(CP,54),fill=(40,40,40)); pg.save('print_bench.png'); L['bench']=pg.size
# capability card: two bars + quote
w,h=1600,900; c=Image.new('RGB',(w,h),(246,243,234)); d=ImageDraw.Draw(c); d.rectangle([7,7,w-8,h-8],outline=(60,60,60),width=6)
d.text((70,70),'HOW CAPABLE?',font=F(AB,70),fill=(25,25,25))
d.text((70,190),'BEST MODELS',font=F(AB,52),fill=(25,25,25)); d.rectangle([560,185,1500,255],fill=(40,40,45)); d.text((1480,220),'100%',font=F(AB,50),fill=(255,255,255),anchor='rm')
d.text((70,320),'INDIAN + OPEN',font=F(AB,52),fill=(25,25,25)); d.rectangle([560,315,560+940*0.6,385],fill=(232,120,30)); d.rectangle([560+940*0.6,315,560+940*0.8,385],fill=(245,180,110))
d.text((560+940*0.8+20,350),'60–80%',font=F(AB,52),fill=RED,anchor='lm')
d.text((w/2,560),'“some 60 to 80 per cent as capable”',font=F(AB,66),fill=RED,anchor='mm')
d.text((w/2,700),'MeitY official · ThePrint, 1 Jul 2026',font=F(CP,56),fill=(40,40,40),anchor='mm'); c.save('card_capable.png')
# podium labels, flags, sign
def card(lines,out,w=1300,h=400,sizes=(84,84),accent=None):
    im=Image.new('RGB',(w,h),(246,243,234)); d=ImageDraw.Draw(im); d.rectangle([7,7,w-8,h-8],outline=(60,60,60),width=6)
    y=(h-sum(x*1.25 for x in sizes))/2
    for i,(l,sz) in enumerate(zip(lines,sizes)):
        d.text((w/2,y+sz*0.62),l,font=F(AB,sz),fill=accent if (accent and i>0) else (25,25,25),anchor='mm'); y+=sz*1.25
    im.save(out)
card(['#2 INDIA','100 MILLION A WEEK · FEB 2026'],'lbl_in2.png',sizes=(110,66),accent=RED)
card(['#1 USA'],'lbl_us1.png',w=800,h=300,sizes=(120,))
card(['INDIAN COMPANIES'],'sign_inco.png',w=1400,h=300,sizes=(110,))
fw,fh=760,500; f=Image.new('RGB',(fw,fh),(255,255,255)); d=ImageDraw.Draw(f)
d.rectangle([0,0,fw,fh/3],fill=(255,153,51)); d.rectangle([0,2*fh/3,fw,fh],fill=(19,136,8))
cx,cy,r=fw/2,fh/2,fh/6-8; d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(0,0,128),width=6)
import math
for k in range(24): a=k*math.pi/12; d.line([cx,cy,cx+r*math.cos(a),cy+r*math.sin(a)],fill=(0,0,128),width=2)
f.save('flag_in.png')
# TechCrunch print + Altman photo with credit
y_=Image.open('Y-techcrunch-altman-100m-15feb2026.png').convert('RGB'); yc=y_.crop((1380,630,3200,1990)); yc.save('print_tc.png'); L['tc']=yc.size
a=Image.open('AL-sam-altman-CC-BY-2.0-TechCrunch.jpg').convert('RGB'); a.thumbnail((1200,1200)); ph=Image.new('RGB',(a.size[0]+60,a.size[1]+170),(250,250,248)); ph.paste(a,(30,30)); d=ImageDraw.Draw(ph)
d.text((ph.size[0]/2,a.size[1]+100),'Sam Altman · Photo: TechCrunch, CC BY 2.0',font=F(CP,44),fill=(40,40,40),anchor='mm'); ph.save('print_altman.png'); L['alt']=ph.size
json.dump(L,open('layout26.json','w')); print(L)
