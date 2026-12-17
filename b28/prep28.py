# Block 28 textures: model box faces (open Chinese models, Sarvam, Gemma), China flag pin, padlock plate,
# OPEN sign, Token Factory door sign, launch-page monitor crop, counter sign, token chip, 6-of-8 tag.
from PIL import Image, ImageDraw, ImageFont
import numpy as np, json, math
FD='/home/user/b7/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,int(s))
AB='ArchivoBlack-Regular.ttf'; CP='CourierPrime-Bold.ttf'; RED=(200,32,28); L={}
cb=Image.open('110.png').convert('RGB').resize((1200,800))
def boxface(name,out,logo,sub=''):
    f=cb.copy(); d=ImageDraw.Draw(f)
    lg=Image.open(logo).convert('RGBA'); lg.thumbnail((900,260)); f.paste(lg,((1200-lg.size[0])//2,150),lg)
    sz=96
    while d.textlength(name,font=F(AB,sz))>1080: sz-=4
    d.text((600,560),name,font=F(AB,sz),fill=(30,30,40),anchor='mm')
    if sub: d.text((600,680),sub,font=F(CP,52),fill=(70,70,80),anchor='mm')
    f.save(out)
M=[('GLM 5.3','LG-zhipu-glm.png','bx_glm53'),('GLM 5.3 FLASH','LG-zhipu-glm.png','bx_glm53f'),('DEEPSEEK V4.1 FLASH','LG-deepseek.png','bx_ds41'),
   ('DEEPSEEK V4 PRO','LG-deepseek.png','bx_ds4p'),('KIMI K3.1 PRO','LG-kimi.png','bx_kimi'),('QWEN 3.8 27B','LG-qwen.png','bx_qwen'),('GEMMA 4 31B','LG-gemma.png','bx_gemma')]
for n,lg,o in M: boxface(n,o+'.png',lg,'OPEN MODEL')
# open-shelf boxes (family names)
for n,lg,o in (('DEEPSEEK','LG-deepseek.png','ob_ds'),('QWEN','LG-qwen.png','ob_qwen'),('KIMI','LG-kimi.png','ob_kimi'),('GLM','LG-zhipu-glm.png','ob_glm')): boxface(n,o+'.png',lg,'OPEN MODEL')
cb.save('bx_plain.png')
# Sarvam 105B face (reuse Block 25 box art + label)
s=Image.open('../b25/box_front.png').convert('RGB'); s.save('bx_sarvam.png'); L['sv']=s.size
# China flag (red, big star + 4 small)
w,h=600,400; f=Image.new('RGB',(w,h),(222,41,16)); d=ImageDraw.Draw(f)
def star(cx,cy,r,rot=0):
    pts=[]
    for k in range(10):
        a=rot-math.pi/2+k*math.pi/5; rr=r if k%2==0 else r*0.382; pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)))
    d.polygon(pts,fill=(255,222,0))
star(100,100,60)
for cx,cy in ((200,40),(240,80),(240,140),(200,180)): star(cx,cy,20,math.atan2(100-cy,100-cx)+math.pi/2)
f.save('flag_cn.png')
Image.open('../b26/flag_in.png').save('flag_in.png'); Image.open('../b23/flag_us.png').save('flag_us.png')
def sign(t,out,w=2000,h=260,bg=(250,205,40),fg=(20,20,20),sub=None):
    im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im); d.rectangle([6,6,w-7,h-7],outline=(30,30,30),width=8)
    sz=h*0.5 if not sub else h*0.42
    while d.textlength(t,font=F(AB,sz))>w*0.92: sz-=4
    d.text((w/2,h*(0.5 if not sub else 0.38)),t,font=F(AB,sz),fill=fg,anchor='mm')
    if sub: d.text((w/2,h*0.76),sub,font=F(CP,h*0.2),fill=fg,anchor='mm')
    im.save(out)
sign('OPEN MODELS','sign_open.png',w=1800,h=380,sub='ANYONE CAN DOWNLOAD AND RUN THEM')
sign('SARVAM TOKEN FACTORY','sign_tf.png',w=2200,h=420,bg=(30,32,38),fg=(245,245,245),sub='OPENED 16 NOV 2026')
sign('TOKEN COUNTER','sign_counter.png',w=1400,h=260,bg=(245,243,236))
sign('6 OF 8 MODELS CHINESE','tag_6of8.png',w=2000,h=400,bg=(245,243,236),fg=RED,sub='ONLY 1 SARVAM\'S OWN · AIM, 18 NOV 2026')
sign('INDIAN COMPANY','lbl_inco.png',w=1200,h=220,bg=(245,243,236))
# launch page on the monitor: blog title + model list sentence
t=Image.open('TF-sarvam-token-factory-launch-16nov2026.png').convert('RGB'); tc=t.crop((700,380,2500,1440)); tc.save('mon_tf.png'); L['tf']=tc.size
# token chip face
c=Image.new('RGBA',(400,400),(0,0,0,0)); d=ImageDraw.Draw(c); d.ellipse([4,4,396,396],fill=(225,180,60,255),outline=(150,110,30,255),width=18); d.text((200,205),'T',font=F(AB,220),fill=(120,85,20,255),anchor='mm'); c.save('chip.png')
json.dump(L,open('layout28.json','w')); print(L)
