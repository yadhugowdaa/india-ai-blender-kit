import sys, os, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1920,1080; FPS=30; DUR=32.6
B='/home/user/b13'; K='/home/user/india-ai-blender-kit/b13'
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def lin(t,a,b): return min(1,max(0,(t-a)/(b-a)))
def lerp(a,b,x): return a+(b-a)*x
def lerpw(a,b,x): return math.exp(lerp(math.log(a),math.log(b),x))
def keysw(t,Kk):  # (t,cx,cy,w) eased, w interpolated in log space
    if t<=Kk[0][0]: return Kk[0][1:]
    for a,b in zip(Kk,Kk[1:]):
        if t<=b[0]:
            k=ease((t-a[0])/(b[0]-a[0])); return (lerp(a[1],b[1],k),lerp(a[2],b[2],k),lerpw(a[3],b[3],k))
    return Kk[-1][1:]
def place(img,cx,cy,w,bg):  # draw img so its point (cx,cy) is at screen centre and w img-px span the screen width
    s=W/w; a=1/s
    tr=img.transform((W,H),Image.AFFINE,(a,0,cx-960*a,0,a,cy-540*a),resample=Image.BICUBIC)
    if tr.mode=='RGBA': out=bg.copy(); out.paste(tr,(0,0),tr); return out
    return tr
def zoomblur(img,amt,n=5):
    if amt<0.01: return img
    acc=np.zeros((H,W,3),np.float32)
    for i in range(n):
        s=1+amt*i/(n-1); w2,h2=int(W*s),int(H*s)
        z=img.resize((w2,h2),Image.BILINEAR).crop(((w2-W)//2,(h2-H)//2,(w2-W)//2+W,(h2-H)//2+H)); acc+=np.asarray(z,np.float32)
    return Image.fromarray((acc/n).astype(np.uint8))
def mix(a,b,k): return Image.blend(a,b,max(0,min(1,k)))
def white(img,k):
    if k<=0: return img
    return Image.blend(img,Image.new('RGB',(W,H),(255,250,240)),min(1,k))
def key(p):
    a=np.array(Image.open(p).convert('RGB')).astype(np.float32); r,g,b=a[...,0],a[...,1],a[...,2]
    kk=g-np.maximum(r,b); al=np.clip(1-(kk-25)/60,0,1); a[...,1]=np.where(kk>0,np.minimum(g,np.maximum(r,b)),g)
    return Image.fromarray(np.dstack([a,al*255]).astype(np.uint8),'RGBA')
b12=Image.open(B+'/b12last.png').convert('RGB')
m37=key(B+'/in/37.png'); i38=Image.open(B+'/in/38.png').convert('RGB'); i41=Image.open(B+'/in/41.png').convert('RGB')
BLACK=Image.new('RGB',(W,H),(8,7,6))
def bl(dirn,t,lo,hi):
    f=min(hi,max(lo,1+round(t*FPS))); p=f'{K}/{dirn}/f{f:04d}.jpg'
    if os.path.exists(p): return Image.open(p).convert('RGB')
    im=Image.new('RGB',(W,H),(20,24,30)); ImageDraw.Draw(im).text((80,80),f'{dirn} f{f} (laptop render)',fill=(220,220,220),font=ImageFont.truetype('/home/user/b7/fonts/CourierPrime-Bold.ttf',48)); return im
FA=(1+round(3.0*FPS),1+round(7.7*FPS)); FG=(1+round(7.9*FPS),1+round(11.5*FPS)); FB=(1+round(11.4*FPS),1+round(32.6*FPS))
# model in 37: bbox centre ~ (843,469), width ~1455 px; on the b12 frame the model sits at (1470,550), ~460 px wide
K37=[(0.0,843-(1470-960)*1455/460,469-(550-540)*1455/460,1455*1920/460),(0.45,843-(1470-960)*1455/460,469-10*1455/460,1455*1920/460),
     (1.45,936,435,760),(2.35,936,435,70)]
def frame(t):
    if t<2.35:
        # scale frame dims away, model (37 top-down) lifts off the pan and the camera dives at its roof
        bgk=1-ease(lin(t,0.35,1.0)); bg=Image.blend(BLACK,b12,bgk)
        cx,cy,w=keysw(t,K37); im=place(m37,cx,cy,w,bg)
        im=mix(b12,im,ease(lin(t,0.12,0.45)))
        v=0 if t<1.4 else (t-1.4)/0.95
        im=zoomblur(im,0.25*v*v,6)
        return white(im,ease(lin(t,2.12,2.35))*0.85)
    if t<3.4:
        k=lin(t,2.35,3.4); w=lerpw(1672*0.62,1672*0.30,ease(k)); im=place(i38,836,470,w,BLACK)
        im=zoomblur(im,0.12*(1-lin(t,2.35,2.8)),5)
        im=white(im,0.85*(1-ease(lin(t,2.35,2.6))))
        if t>3.05: im=mix(im,bl('fr',t,*FA),ease(lin(t,3.05,3.4)))
        return im
    if t<7.6:
        im=bl('fr',t,*FA)
        if t>7.35: im=white(zoomblur(im,0.3*lin(t,7.35,7.6),5),0.7*ease(lin(t,7.4,7.6)))
        return im
    if t<8.3:
        k=lin(t,7.6,8.25); w=lerpw(330,1500,ease(k)); im=place(i41,903,402,w,BLACK)
        im=white(im,0.7*(1-ease(lin(t,7.6,7.8))))
        if t>7.95: im=mix(im,bl('frg',t,*FG),ease(lin(t,7.95,8.3)))
        return im
    if t<11.45:
        im=bl('frg',t,*FG)
        if t>11.3: im=white(im,0.8*ease(lin(t,11.3,11.45)))
        return im
    im=bl('fr',t,*FB)
    return white(im,0.8*(1-ease(lin(t,11.45,11.65))))
rng=np.random.default_rng(5); GR=[rng.normal(0,1,(H,W)).astype(np.float32) for _ in range(4)]
def finish(img,f,grain=4.5):
    a=np.asarray(img).astype(np.float32)+GR[f%4][:,:,None]*grain
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='still':
        for t in map(float,a[1:]): finish(frame(t),0).save(f'{B}/out/s{t:05.2f}.jpg',quality=90)
    else:
        a0,a1=int(a[0]),int(a[1])
        for f in range(a0,a1):
            finish(frame((f)/FPS),f).save(f'{B}/out/f{f:04d}.jpg',quality=94)
