# Block 30 textures: date sticker, two Nilekani quote cards, Valley tower logo panels + sign, flipped plot sign,
# Economic Survey cover / p.556 / chapter opener, highlight geometry.
from PIL import Image, ImageDraw, ImageFont, ImageOps
import json
FD='/home/user/b7/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,int(s))
AB='ArchivoBlack-Regular.ttf'; CP='CourierPrime-Bold.ttf'; RED=(200,32,28); L={}
def fit(d,t,font,sz,w):
    while d.textlength(t,font=F(font,sz))>w: sz-=2
    return sz
# date sticker
s=Image.new('RGB',(1000,220),(200,32,28)); d=ImageDraw.Draw(s); d.rectangle([8,8,991,211],outline=(250,245,235),width=8)
d.text((500,110),'OCT 2024 · BENGALURU',font=F(AB,fit(d,'OCT 2024 · BENGALURU',AB,90,900)),fill=(250,245,235),anchor='mm'); s.save('stk_date.png')
def qcard(lines,src,out,w=1400):
    h=120+len(lines)*110+90; c=Image.new('RGB',(w,h),(250,248,240)); d=ImageDraw.Draw(c); d.rectangle([6,6,w-7,h-7],outline=(30,30,30),width=6)
    sz=min(fit(d,l,AB,96,w-140) for l in lines); y=80
    for l in lines: d.text((w/2,y+sz/2),l,font=F(AB,sz),fill=(20,20,24),anchor='mm'); y+=sz*1.18
    d.text((w/2,h-60),src,font=F(CP,40),fill=(90,90,96),anchor='mm'); c.save(out); return c.size
L['q1']=qcard(['\u201cshould not be to build','one more LLM\u201d'],'Nilekani on India\u2019s goal · Bengaluru, Oct 2024','card_q1.png')
L['q2']=qcard(['\u201clet the big boys in the','Valley do it\u201d'],'Nilekani · Bengaluru, Oct 2024','card_q2.png')
# tower logo panels (white panel, logo centred)
def panel(logo,out,w=1200,h=900,text=None):
    p=Image.new('RGB',(w,h),(248,248,246)); lg=Image.open(logo).convert('RGBA'); lg=lg.crop(lg.getbbox()); lg.thumbnail((int(w*0.7),int(h*0.6)))
    p.paste(lg,((w-lg.size[0])//2,(h-lg.size[1])//2-(60 if text else 0)),lg); d=ImageDraw.Draw(p)
    if text: d.text((w/2,h-140),text,font=F(AB,110),fill=(30,30,35),anchor='mm')
    p.save(out)
panel('LG-google-g.png','pn_google.png',text='GOOGLE'); panel('LG-openai.png','pn_openai.png',w=1400,h=700); panel('LG-meta.png','pn_meta.png',text='META')
s=Image.new('RGB',(2000,360),(30,32,38)); d=ImageDraw.Draw(s); fl=Image.open('flag_us.png').convert('RGB').resize((300,200)); s.paste(fl,(60,80))
d.text((1180,180),'SILICON VALLEY',font=F(AB,fit(d,'SILICON VALLEY',AB,170,1500)),fill=(245,245,245),anchor='mm'); s.save('sign_valley.png')
# plot sign back side (same size as INDIA'S OWN AI?)
s=Image.new('RGB',(2200,560),(244,240,228)); d=ImageDraw.Draw(s); d.rectangle([14,14,2185,545],outline=(40,40,40),width=24)
t="WORLD'S CAPITAL FOR USING AI"; d.text((1100,250),t,font=F(AB,fit(d,t,AB,170,2200*0.86)),fill=(25,25,30),anchor='mm')
d.text((1100,450),"Nilekani's goal for India, paraphrased",font=F(CP,60),fill=(90,90,96),anchor='mm'); s.save('sign_capital.png')
# Survey: crop the cover's printer marks; pages
c=Image.open('ES-economic-survey-2025-26-cover.png').convert('RGB'); w,h=c.size
g=ImageOps.grayscale(c); px=g.load()
c=c.crop((0,int(h*0.035),int(w*0.965),int(h*0.965))); c.save('es_cover.png'); L['cover']=c.size
p=Image.open('ES2-survey-ch14-p556-prohibitive.png').convert('RGB'); p=p.point(lambda v: int(225*(v/255)**3.0)); p.save('es_p556.png'); L['p556']=p.size
o=Image.open('ES3-survey-ch14-opener.png').convert('RGB'); o=o.resize(p.size).point(lambda v: int(225*(v/255)**3.0)); o.save('es_open.png')
L['hl']=[669,440,1022,470]
json.dump(L,open('layout30.json','w')); print(L)
