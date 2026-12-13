from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, json
FD='/home/user/b7/fonts/'; DJ='/usr/share/fonts/truetype/dejavu/'
def F(n,s): return ImageFont.truetype((DJ if n.startswith('DejaVu') else FD)+n,int(s))
AB='ArchivoBlack-Regular.ttf'; CP='CourierPrime-Bold.ttf'; DB='DejaVuSans-Bold.ttf'
def key_green(src):
    im=Image.open(src).convert('RGB'); a=np.asarray(im).astype(float)
    g=a[:,:,1]-np.maximum(a[:,:,0],a[:,:,2]); al=np.clip(1-(g-30)/60,0,1)
    b=a.copy(); sp=a[:,:,1]>np.maximum(a[:,:,0],a[:,:,2]); b[:,:,1]=np.where(sp,np.maximum(a[:,:,0],a[:,:,2]),a[:,:,1])
    o=Image.fromarray(b.astype(np.uint8)); o.putalpha(Image.fromarray((al*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)))
    bb=o.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox(); return o.crop(bb),bb
L={}
for s,d in (('80','eng_a'),('81','eng_b'),('82','eng_c')):
    o,bb=key_green(s+'.png'); o.save(d+'.png'); L[d]=o.size
o,bb=key_green('83.png'); o.save('meter_face.png'); L['meter_face']=o.size
L['meter_win']=[420-bb[0],980-bb[0],440-bb[1],610-bb[1]]
json.dump(L,open('layout17.json','w')); print(L)
def rtxt(d,xy,s,size,fill,anchor='mm',font=AB):
    # text with rupee sign via DejaVu
    x,y=xy; f=F(font,size); fr=F(DB,size*0.95)
    parts=s.split('₹'); tot=sum(f.getlength(p) for p in parts)+fr.getlength('₹')*(len(parts)-1)
    x-=tot/2 if anchor[0]=='m' else 0
    for i,p in enumerate(parts):
        if i: d.text((x,y),'₹',font=fr,fill=fill,anchor='l'+anchor[1]); x+=fr.getlength('₹')
        d.text((x,y),p,font=f,fill=fill,anchor='l'+anchor[1]); x+=f.getlength(p)
# brass plate
W,H=1400,520; a=np.zeros((H,W,3)); yy,xx=np.mgrid[0:H,0:W]
base=np.array([181,140,62]); a[:]=base; a+=(np.sin(xx/3.0+np.random.rand(H,W)*2)*6)[...,None]+((xx/W-0.5)*30)[...,None]
im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
d.rectangle([14,14,W-15,H-15],outline=(110,80,30),width=8)
for cx,cy in ((50,50),(W-50,50),(50,H-50),(W-50,H-50)): d.ellipse([cx-16,cy-16,cx+16,cy+16],fill=(120,90,40))
INKB=(40,26,8)
d.text((W/2,110),'TCS  ·  PROFIT',font=F(AB,96),fill=INKB,anchor='mm')
d.text((W/2,215),'APR 2024 – MAR 2025',font=F(CP,72),fill=INKB,anchor='mm')
rtxt(d,(W/2,370),'₹48,553 CRORE',150,INKB)
im.save('plate_tcs.png')
# calendar pages
pg=Image.open('79.png').convert('RGB'); PW,PH=pg.size
for i in range(12):
    c=pg.copy(); d=ImageDraw.Draw(c)
    rtxt(d,(PW/2,PH*0.20),'₹130+ CRORE',118,(180,30,28))
    d.text((PW/2,PH*0.30),'A DAY',font=F(AB,118),fill=(180,30,28),anchor='mm')
    d.line([PW*0.12,PH*0.37,PW*0.88,PH*0.37],fill=(60,60,60),width=5)
    d.text((PW/2,PH*0.60),str(i+1),font=F(AB,420),fill=(30,30,30),anchor='mm')
    d.text((PW/2,PH*0.85),'APR 2024',font=F(AB,110),fill=(40,40,40),anchor='mm')
    c.save(f'cal_{i:02d}.png')
print('pg',PW,PH)
# meter digit strips (amber + red), cells of billed hours
cells=[f'{412+i:05d}' for i in range(16)]
for nm,col in (('mstrip_amb',(255,178,60)),('mstrip_red',(240,40,30))):
    cw,ch=560,170; s=Image.new('RGB',(cw,ch*len(cells)),(10,8,6)); d=ImageDraw.Draw(s)
    for i,t in enumerate(cells): d.text((cw/2,ch*i+ch/2),t,font=F(CP,150),fill=col,anchor='mm')
    s.save(nm+'.png')
# billed hours label
lb=Image.new('RGB',(800,140),(20,20,20)); d=ImageDraw.Draw(lb); d.text((400,70),'BILLED HOURS',font=F(AB,80),fill=(240,236,220),anchor='mm'); lb.save('lbl_billed.png')
# flags
def us():
    w,h=760,400; f=Image.new('RGB',(w,h),'white'); d=ImageDraw.Draw(f)
    for i in range(13):
        if i%2==0: d.rectangle([0,i*h/13,w,(i+1)*h/13],fill=(178,34,52))
    d.rectangle([0,0,w*0.4,h*7/13],fill=(60,59,110))
    for r in range(9):
        for c_ in range(11 if r%2==0 else 10):
            if (r%2==0 and c_%2==0) or (r%2==1 and c_%2==1):
                x=(c_+0.5)*w*0.4/11+ (0 if r%2==0 else 0); y=(r+0.6)*h*7/13/9.6
                d.ellipse([x-5,y-5,x+5,y+5],fill='white')
    return f
def uk():
    w,h=760,380; f=Image.new('RGB',(w,h),(1,33,105)); d=ImageDraw.Draw(f)
    d.line([0,0,w,h],fill='white',width=76); d.line([0,h,w,0],fill='white',width=76)
    d.line([0,0,w,h],fill=(200,16,46),width=25); d.line([0,h,w,0],fill=(200,16,46),width=25)
    d.rectangle([w/2-63,0,w/2+63,h],fill='white'); d.rectangle([0,h/2-63,w,h/2+63],fill='white')
    d.rectangle([w/2-38,0,w/2+38,h],fill=(200,16,46)); d.rectangle([0,h/2-38,w,h/2+38],fill=(200,16,46))
    return f
def de():
    w,h=760,456; f=Image.new('RGB',(w,h)); d=ImageDraw.Draw(f)
    for i,c in enumerate([(0,0,0),(221,0,0),(255,206,0)]): d.rectangle([0,i*h/3,w,(i+1)*h/3],fill=c)
    return f
us().save('flag_us.png'); uk().save('flag_uk.png'); de().save('flag_de.png')
# training sign
sg=Image.new('RGB',(2400,360),(250,248,240)); d=ImageDraw.Draw(sg); d.rectangle([10,10,2389,349],outline=(30,30,30),width=10)
d.text((1200,180),'TRAINING:  AI TOOLS',font=F(AB,190),fill=(30,30,30),anchor='mm'); sg.save('sign_training.png')
