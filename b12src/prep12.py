import numpy as np, sys
from PIL import Image, ImageFilter, ImageDraw
from scipy import ndimage
I='/home/user/b12/in/'; A='/home/user/b12/a/'
def keyarr(path):
    a=np.asarray(Image.open(path).convert('RGB')).astype(np.int16)
    g=a[:,:,1]-np.maximum(a[:,:,0],a[:,:,2]); al=np.clip((90-g)/30*255,0,255).astype(np.uint8)
    b=a.copy(); b[:,:,1]=np.minimum(a[:,:,1],np.maximum(a[:,:,0],a[:,:,2])+6)
    o=Image.fromarray(np.clip(b,0,255).astype(np.uint8)); o.putalpha(Image.fromarray(al).filter(ImageFilter.GaussianBlur(0.7)))
    return o,al
def pieces(path,prefix,minarea):
    o,al=keyarr(path); lab,n=ndimage.label(ndimage.binary_dilation(al>60,iterations=3))
    out=[]
    for i,sl in enumerate(ndimage.find_objects(lab)):
        area=(lab[sl]==i+1).sum()
        if area<minarea: continue
        y0,y1,x0,x1=sl[0].start,sl[0].stop,sl[1].start,sl[1].stop
        pc=o.crop((x0,y0,x1,y1)); m=Image.fromarray(((lab[sl]==i+1)*255).astype(np.uint8))
        pc.putalpha(Image.fromarray(np.minimum(np.asarray(pc.split()[3]),np.asarray(m))))
        out.append(((x0+x1)/2,(y0+y1)/2,pc))
    out.sort(key=lambda p:(round(p[1]/250),p[0]))
    for j,(_,_,pc) in enumerate(out): pc.save(A+f'{prefix}{j:02d}.png')
    print(prefix,len(out))
if 0: o,al=keyarr(I+'36.png'); o.crop(Image.fromarray(al).point(lambda v:255 if v>40 else 0).getbbox()).save(A+'memphis.png')
# ---- meter: remove needle
im=Image.open(I+'31.png').convert('RGB'); a=np.asarray(im).astype(np.float32); L=a.mean(2)
yy,xx=np.mgrid[0:im.height,0:im.width]; px,py=680,432
tx,ty=822,256; t0x,t0y=622,488
def segd(ax,ay,bx,by):
    vx,vy=bx-ax,by-ay; u=np.clip(((xx-ax)*vx+(yy-ay)*vy)/(vx*vx+vy*vy),0,1)
    return np.hypot(xx-(ax+u*vx),yy-(ay+u*vy))
d=np.minimum(segd(px,py,tx,ty),segd(px,py,t0x,t0y))
hub=np.hypot(xx-px,yy-py)<36
m=(d<24)&(L<188)&~hub
m=ndimage.binary_dilation(m,iterations=3)&(d<30)&~hub
Image.fromarray((m*255).astype(np.uint8)).save(A+'needle_mask.png')
fill=a.copy(); known=~m&((L>170)|(yy>440))
for sg in [24,12,6,3]:
    bl=np.stack([ndimage.gaussian_filter(fill[:,:,c]*known,sg) for c in range(3)],2); w=ndimage.gaussian_filter(known.astype(np.float32),sg)
    est=bl/np.maximum(w,1e-4)[:,:,None]; u=m&(w>0.15); fill[u]=est[u]
fill[m]+=np.random.default_rng(1).normal(0,2.5,(m.sum(),1))
Image.fromarray(np.clip(fill,0,255).astype(np.uint8)).save(A+'meter_clean.png')
