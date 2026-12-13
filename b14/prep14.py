# Block 14 texture prep: cut-outs, stencils, board/tag artwork
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np, random
FD='/home/user/b7/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,int(s))
AB='ArchivoBlack-Regular.ttf'; CP='CourierPrime-Bold.ttf'
random.seed(4); np.random.seed(4)
def key_white(src,out,thr=238,crop=None):
    im=Image.open(src).convert('RGB')
    if crop: im=im.crop(crop)
    a=np.asarray(im).astype(int); m=(a.min(axis=2)<thr).astype(np.uint8)*255
    M=Image.fromarray(m).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1))
    # fill holes: flood from border
    from scipy import ndimage
    mm=np.asarray(M)>128; mm=ndimage.binary_fill_holes(mm)
    M=Image.fromarray((mm*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    im.putalpha(M); bb=M.getbbox(); im.crop(bb).save(out); print(out,im.crop(bb).size)
def key_green(src,out):
    im=Image.open(src).convert('RGB'); a=np.asarray(im).astype(float)
    g=a[:,:,1]-np.maximum(a[:,:,0],a[:,:,2]); al=np.clip(1-(g-30)/60,0,1)
    b=a.copy(); sp=a[:,:,1]>np.maximum(a[:,:,0],a[:,:,2]); b[:,:,1]=np.where(sp,np.maximum(a[:,:,0],a[:,:,2]),a[:,:,1])
    o=Image.fromarray(b.astype(np.uint8)); o.putalpha(Image.fromarray((al*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)))
    bb=o.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox(); o.crop(bb).save(out); print(out,o.crop(bb).size)
# phones: split front/back where useful
key_white('B-huawei-mate60pro.png','ph_mate.png',thr=246)
key_white('C-iphone17pro-orange.png','ph_ip17.png',thr=246)
key_white('A2-iphone2007-board.png','ph_ip1board.png',thr=240,crop=(0,0,400,600))
key_green('60.png','glove.png')
# spray stencil text helper
def stencil(text,font,size,out,col=(240,240,236),pad=40,spray=True,bridges=True):
    f=F(font,size); w=int(f.getlength(text))+2*pad; h=int(size*1.35)+2*pad
    L=Image.new('L',(w,h),0); d=ImageDraw.Draw(L); d.text((pad,pad),text,font=f,fill=255)
    if bridges:
        for x in range(pad,w-pad,int(size*0.62)): d.rectangle([x,0,x+max(3,size//22),h],fill=0)
        d.rectangle([0,pad+int(size*0.55),w,pad+int(size*0.55)+max(3,size//24)],fill=0)
    if spray:
        n=np.asarray(L).astype(float)/255; bl=np.asarray(L.filter(ImageFilter.GaussianBlur(size/40))).astype(float)/255
        noise=np.random.rand(*n.shape); over=(bl>0.05)&(noise<bl*0.35)
        a=np.clip(n*0.92+over*0.5,0,1)*(0.75+0.25*np.random.rand(*n.shape))
        L=Image.fromarray((a*255).astype(np.uint8))
    im=Image.new('RGBA',(w,h),col+(0,)); im.putalpha(L); im.save(out); print(out,im.size)
stencil('90-95% IMPORTED',AB,180,'t_imported.png')
stencil('CHIPS',AB,140,'t_chips.png')
# printed tag cards (white card, black type, thin border)
def card(lines,out,w=900,h=420,bg=(244,240,230),ink=(22,22,24),accent=None,sizes=None,fonts=None):
    im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im)
    n=np.random.rand(h,w)*14-7; im=Image.fromarray(np.clip(np.asarray(im).astype(float)+n[...,None],0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
    d.rectangle([10,10,w-11,h-11],outline=(60,60,60),width=3)
    y=h*0.1; sizes=sizes or [60]*len(lines); fonts=fonts or [AB]*len(lines)
    tot=sum(s*1.18 for s in sizes); y=(h-tot)/2
    for i,(l,s,fn) in enumerate(zip(lines,sizes,fonts)):
        c=accent if (accent and i==len(lines)-1) else ink
        d.text((w/2,y+s*0.59),l,font=F(fn,s),fill=c,anchor='mm'); y+=s*1.18
    im.save(out); print(out)
RED=(196,32,30); SAF=(232,120,20)
card(['FIRST iPHONE','2007','90 nm'],'tag_ip1.png',sizes=[62,54,118],fonts=[AB,CP,AB])
card(['INDIA · DHOLERA','FIRST CHIP 2028','90 nm'],'tag_india.png',sizes=[56,50,118],fonts=[AB,CP,AB],accent=SAF)
card(['HUAWEI MATE 60 PRO','CHINA · 2023','7 nm'],'tag_mate.png',sizes=[50,54,118],fonts=[AB,CP,AB])
card(['iPHONE 17 PRO','2025','3 nm'],'tag_ip17.png',sizes=[62,54,118],fonts=[AB,CP,AB])
card(['90 nm'],'tag_wafer.png',w=700,h=300,sizes=[150])
# red sanction tape
w,h=1800,190; im=Image.new('RGB',(w,h),(200,30,28)); d=ImageDraw.Draw(im)
for x in range(0,w,900): d.text((x+450,h/2),'US SANCTIONS',font=F(AB,96),fill=(250,246,238),anchor='mm')
a=np.asarray(im).astype(float)+np.random.rand(h,w,1)*18-9; im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); im.save('tape_us.png')
# site board artwork (printed on board 55's white area): heading + fixed parts; date digits live on 3D wheels
B=Image.open('55.png').convert('RGB').crop((30,58,1645,880)); W_,H_=B.size; d=ImageDraw.Draw(B)
NAVY=(24,42,92)
d.text((W_/2,H_*0.20),'DHOLERA SEMICONDUCTOR FAB',font=F(AB,74),fill=NAVY,anchor='mm')
d.text((W_/2,H_*0.36),'FIRST CHIP:',font=F(AB,120),fill=(30,30,32),anchor='mm')
d.line([W_*0.12,H_*0.47,W_*0.88,H_*0.47],fill=NAVY,width=6)
B.save('board_art.png'); print('board',B.size)
# year/month wheel strips: digit wheel 0-9 vertical strip, and word strip END/MID
def strip(items,out,cell=(260,300),font=AB,size=250,bg=(248,246,240),ink=(30,30,32)):
    cw,ch=cell; im=Image.new('RGB',(cw,ch*len(items)),bg); d=ImageDraw.Draw(im)
    for i,t in enumerate(items):
        d.text((cw/2,ch*i+ch/2),t,font=F(font,size),fill=ink,anchor='mm'); d.line([0,ch*i,cw,ch*i],fill=(200,198,190),width=3)
    im.save(out); print(out,im.size)
strip([str(i) for i in range(10)],'wheel_digits.png')
strip(['END','MID'],'wheel_word.png',cell=(620,300),size=230)
