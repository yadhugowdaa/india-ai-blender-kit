# Block 27 textures: licence envelope, ThePrint headline print, calendar pages, MYTHOS/FABLE panel, error dashboard,
# clock face, Pax Silica plaque + name tiles, Carnegie headline print, Patil quote card, disclosure overlay.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, json, math, random
FD='/home/user/b7/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,int(s))
AB='ArchivoBlack-Regular.ttf'; CP='CourierPrime-Bold.ttf'; CR='CourierPrime-Regular.ttf'; IS='InstrumentSerif-Italic.ttf'; KB='Kalam-Bold.ttf'
L={}; RED=(200,32,28)
def key(f):
    im=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    r,g,b=im[...,0],im[...,1],im[...,2]
    a=np.clip(1-(g-np.maximum(r,b)-40)/60,0,1)
    im[...,1]=np.minimum(g,np.maximum(r,b)*1.05)  # despill
    out=np.dstack([im,a*255]).astype(np.uint8); o=Image.fromarray(out,'RGBA'); return o.crop(o.getbbox())
def inkstamp(img,text,cx,cy,size,ang,col=(185,25,25),lines=None):
    w,h=img.size; lay=Image.new('L',(w,h),0); d=ImageDraw.Draw(lay)
    tl=lines or [text]; fs=size; bw=max(d.textlength(t,font=F(AB,fs)) for t in tl)+fs; bh=len(tl)*fs*1.3+fs*0.6
    x0,y0=cx-bw/2,cy-bh/2; d.rectangle([x0,y0,x0+bw,y0+bh],outline=255,width=int(fs*0.12))
    for i,t in enumerate(tl): d.text((cx,y0+fs*0.55+fs*1.3*i+fs*0.6),t,font=F(AB,fs),fill=255,anchor='mm')
    lay=lay.rotate(ang,center=(cx,cy),resample=Image.BICUBIC)
    rng=np.random.default_rng(3); n=rng.random((h,w)); m=(np.asarray(lay)/255.0)*(n>0.18)*0.9
    m=Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    ink=Image.new('RGBA',(w,h),col+(0,)); ink.putalpha(m); img.alpha_composite(ink)
# envelope with stamp
env=key('113.png'); W,H=env.size
inkstamp(env,None,W*0.5,H*0.55,H*0.11,4,lines=['LICENCE NEEDED','ANY FOREIGN USER'])
d=ImageDraw.Draw(env); d.text((W*0.06,H*0.3),'U.S. DEPARTMENT OF COMMERCE',font=F(CP,H*0.055),fill=(70,55,40,255))
d.text((W*0.06,H*0.38),'12 JUNE 2026',font=F(CP,H*0.055),fill=(70,55,40,255))
d.text((W*0.94,H*0.3),'TO: ANTHROPIC',font=F(CP,H*0.06),fill=(50,40,30,255),anchor='ra')
env.save('env.png'); L['env']=env.size
# ThePrint headline print
z=Image.open('Z-theprint-13jun2026-headline.png').convert('RGB'); zc=z.crop((0,45,2200,500))
pg=Image.new('RGB',(zc.size[0]+80,zc.size[1]+170),(250,250,247)); pg.paste(zc,(40,40)); d=ImageDraw.Draw(pg)
d.text((pg.size[0]/2,zc.size[1]+100),'ThePrint · 13 June 2026',font=F(CP,58),fill=(50,50,50),anchor='mm'); pg.save('print_z.png'); L['z']=pg.size
# calendar pages on the Block 25 base
base=Image.open('79.png').convert('RGB'); bw_,bh_=base.size; L['cal']=[bw_,bh_]
def page(top,big,out,bigcol=(30,30,30)):
    p=base.copy(); d=ImageDraw.Draw(p)
    d.text((bw_/2,bh_*0.30),top,font=F(AB,bw_*0.15),fill=(40,40,40),anchor='mm')
    if big: d.text((bw_/2,bh_*0.56),big,font=F(AB,bw_*0.42),fill=bigcol,anchor='mm')
    p.save(out)
page('FEB 2026','18','c0.png'); page('MAR 2026','','c1.png'); page('APR 2026','','c2.png'); page('MAY 2026','','c3.png'); page('JUN 2026','12','c4.png',RED)
# control panel on the Anthropic box: two lamps + lever slot
w,h=1200,300; pn=Image.new('RGB',(w,h),(34,35,38)); d=ImageDraw.Draw(pn); d.rectangle([6,6,w-7,h-7],outline=(120,120,125),width=5)
for cx,t in ((170,'MYTHOS 5'),(520,'FABLE 5')):
    d.ellipse([cx-46,60,cx+46,152],fill=(20,20,20),outline=(150,150,150),width=4); d.text((cx,215),t,font=F(AB,46),fill=(235,235,235),anchor='mm')
d.rectangle([880,40,920,260],fill=(15,15,15)); d.text((990,70),'ON',font=F(AB,44),fill=(120,220,120),anchor='lm'); d.text((990,232),'OFF',font=F(AB,44),fill=(235,90,80),anchor='lm')
pn.save('panel.png')
# error dashboard (representational startup app screen)
w,h=1600,1000; e=Image.new('RGB',(w,h),(24,26,32)); d=ImageDraw.Draw(e)
d.rectangle([0,0,w,90],fill=(36,39,48)); d.text((40,45),'our-startup · AI assistant',font=F(CP,44),fill=(200,200,210),anchor='lm')
d.rounded_rectangle([140,230,w-140,760],22,fill=(60,22,24),outline=(220,60,55),width=6)
d.text((w/2,350),'ERROR 403',font=F(AB,120),fill=(255,90,80),anchor='mm')
d.text((w/2,500),'Model unavailable',font=F(AB,70),fill=(245,235,235),anchor='mm')
d.text((w/2,610),'Access to this model has been switched off',font=F(CP,48),fill=(230,200,200),anchor='mm')
d.text((w-40,45),'Representational',font=F(CP,36),fill=(150,150,160),anchor='rm'); e.save('err.png')
# clock face
s=800; c=Image.new('RGBA',(s,s),(0,0,0,0)); d=ImageDraw.Draw(c); d.ellipse([8,8,s-8,s-8],fill=(245,243,236,255),outline=(40,40,40,255),width=22)
for k in range(12):
    a=k*math.pi/6; r0,r1=(s/2-80,s/2-40)
    d.line([s/2+r0*math.sin(a),s/2-r0*math.cos(a),s/2+r1*math.sin(a),s/2-r1*math.cos(a)],fill=(30,30,30,255),width=18 if k%3==0 else 9)
c.save('clock.png')
# Pax Silica plaque + tiles (members named in Feb 2026 reports: Arab News, Free Press Journal; US leads)
pq=key('114.png'); W,H=pq.size; d=ImageDraw.Draw(pq)
def engrave(t,y,sz):
    d.text((W/2+3,y+3),t,font=F(AB,sz),fill=(250,225,150,160),anchor='mm'); d.text((W/2,y),t,font=F(AB,sz),fill=(60,42,12,255),anchor='mm')
engrave('PAX SILICA',H*0.36,H*0.24); engrave('TRUSTED TECH PARTNERS',H*0.66,H*0.11)
pq.save('plaque.png'); L['plaque']=pq.size
for n in ('USA','JAPAN','S. KOREA','UK','AUSTRALIA','ISRAEL','UAE','QATAR'):
    t=Image.new('RGB',(600,300),(236,232,220)); d=ImageDraw.Draw(t); d.rectangle([5,5,594,294],outline=(90,80,60),width=8)
    sz=110
    while d.textlength(n,font=F(AB,sz))>520: sz-=4
    d.text((300,150),n,font=F(AB,sz),fill=(35,35,40),anchor='mm'); t.save('tile_%s.png'%n.replace('. ','').replace(' ','').lower())
fl=Image.open('../b26/flag_in.png').convert('RGB').resize((210,138))
for nm,grey in (('india',False),('india_g',True)):
    t=Image.new('RGB',(600,300),(236,232,220)); d=ImageDraw.Draw(t); d.rectangle([5,5,594,294],outline=(90,80,60),width=8)
    t.paste(fl,(28,81)); d.text((415,115),'INDIA',font=F(AB,80),fill=(35,35,40),anchor='mm'); d.text((415,205),'FEB 2026',font=F(AB,50),fill=RED,anchor='mm')
    if grey: t=Image.fromarray((np.asarray(t.convert('L'))*0.55+40).astype(np.uint8)).convert('RGB')
    t.save('tile_%s.png'%nm)
# Carnegie India headline print
p=Image.open('PS-carnegie-india-signs-pax-silica.png').convert('RGB'); pc=p.crop((975,1385,2210,1880))
pg=Image.new('RGB',(pc.size[0]+60,pc.size[1]+130),(250,250,247)); pg.paste(pc,(30,30)); d=ImageDraw.Draw(pg)
d.text((pg.size[0]/2,pc.size[1]+75),'Carnegie India · Mar 2026',font=F(CP,44),fill=(50,50,50),anchor='mm'); pg.save('print_ps.png'); L['ps']=pg.size
# Patil quote card
w,h=1600,900; q=Image.new('RGB',(w,h),(247,244,236)); d=ImageDraw.Draw(q); d.rectangle([7,7,w-8,h-8],outline=(70,70,70),width=6)
ph=Image.open('PT-sameer-patil-orf.jpg').convert('RGB'); ph=ph.resize((int(ph.size[0]*520/ph.size[1]),520)); q.paste(ph,(60,90))
d.text((60+ph.size[0]/2,660),'Sameer Patil, ORF',font=F(AB,40),fill=(30,30,30),anchor='mm')
qx=60+ph.size[0]+70; lines=['“can be shut down','overnight and you will','be left in the lurch”']
for i,t in enumerate(lines): d.text((qx,170+i*125),t,font=F(AB,74),fill=(25,25,25))
ow=d.textlength('“can be shut down',font=F(AB,74)); L['ul']=[qx/w,(170+125+92)/h,d.textlength('overnight',font=F(AB,74))/w]
d.text((qx,640),'Nikkei Asia via KrASIA, 21 Jul 2026',font=F(CP,40),fill=(70,70,70)); q.save('card_patil.png')
# disclosure overlay (bottom-left, inside title-safe)
o=Image.new('RGBA',(1920,1080),(0,0,0,0)); d=ImageDraw.Draw(o); t='Anthropic makes Claude, an AI this channel uses for research.'
fnt=F(CP,22); tw=d.textlength(t,font=fnt); d.rounded_rectangle([110,975-14,110+tw+36,975+30],8,fill=(0,0,0,140)); d.text((128,975+8),t,font=fnt,fill=(240,240,240,235),anchor='lm')
o.save('disclose.png')
json.dump(L,open('layout27.json','w')); print(L)
