import sys, os, math, random, json
sys.path.insert(0,'/home/user/b8/comp')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
from comp8 import ease, eout, lin, lerp, keys, glow, finish, persp_coeffs, W, H, FPS
import comp8 as c8
B='/home/user/b12'; I=B+'/in/'; A=B+'/a/'; OUT=B+'/out'; os.makedirs(OUT,exist_ok=True)
FD='/home/user/b7/fonts/'
DUR=40.0; NF=int(round(DUR*FPS))
RED=(190,30,30); WH=(250,246,236)
SAFE=(96,54,1824,1026); TEXT_LOG=[]
OUTF='Outfit%5Bwght%5D.ttf'
def F(n,s,w=None):
    f=ImageFont.truetype(FD+n,int(s))
    if w:
        try: f.set_variation_by_name(w)
        except Exception: pass
    return f
def view(cv,sc,cx,cy,w): return c8.view(cv,sc,cx,cy,w)
def p2s(v,x,y):
    cx,cy,w=v; s=W/w; return (960+(x-cx)*s,540+(y-cy)*s)
def vrect(v,r):
    a=p2s(v,r[0],r[1]); b=p2s(v,r[2],r[3]); return (a[0],a[1],b[0],b[1])
def note_text(t,name,r): TEXT_LOG.append((round(t,2),name,[round(x) for x in r]))
def up(path,k=2):
    im=Image.open(path).convert('RGB'); return im.resize((im.width*k,im.height*k),Image.LANCZOS)
def stamp(lines,size=60,col=RED,rot=-6,seed=4):
    f=F('ArchivoBlack-Regular.ttf',size)
    ws=[f.getbbox(l)[2]-f.getbbox(l)[0] for l in lines]; w=max(ws)+size*1.1; h=len(lines)*size*1.25+size*0.7
    L=Image.new('L',(int(w),int(h)),0); d=ImageDraw.Draw(L)
    d.rounded_rectangle([5,5,w-6,h-6],radius=size*0.25,outline=255,width=max(4,int(size*0.13)))
    for i,l in enumerate(lines): d.text((w/2,size*0.35+size*1.25*(i+0.5)+size*0.05),l,font=f,fill=255,anchor='mm')
    n=np.random.default_rng(seed).random(L.size[::-1]); a=np.asarray(L).astype(np.float32)*(0.62+0.38*(n>0.22))
    return Image.fromarray(a.astype(np.uint8)).rotate(rot,expand=True,resample=Image.BICUBIC),col
def put_stamp(im,st,cx,cy,k):
    if k<=0: return im
    L,col=st; sc=lerp(1.7,1.0,eout(min(1,k)))
    L2=L.resize((max(2,int(L.width*sc)),max(2,int(L.height*sc))),Image.LANCZOS).point(lambda v:int(v*min(1,k*2.5)*0.92))
    im.paste(col,(int(cx-L2.width/2),int(cy-L2.height/2)),L2); return im
def warp_onto(im,src,quad):
    """paste RGBA src onto im with its corners at screen quad TL,TR,BR,BL"""
    co=persp_coeffs([(0,0),(src.width,0),(src.width,src.height),(0,src.height)],quad)
    s2=src.transform((W,H),Image.PERSPECTIVE,co,resample=Image.BICUBIC)
    im.paste(s2.convert('RGB'),(0,0),s2.split()[3]); return im
def text_layer(t,name,txt,font,x,y,col=WH,alpha=1.0,anchor='mm',shadow=True):
    L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L); d.text((x,y),txt,font=font,fill=255,anchor=anchor)
    bb=L.getbbox()
    if bb: note_text(t,name,bb)
    return L,col,alpha,shadow
def apply_text(im,layers):
    a=np.asarray(im,np.float32)
    for L,col,al,sh in layers:
        if al<=0: continue
        m=np.asarray(L,np.float32)/255
        if sh:
            s=ndimage.gaussian_filter(m,6)*0.75; a=a*(1-s[:,:,None]*al)
        a=a*(1-m[:,:,None]*al)+np.array(col,np.float32)*m[:,:,None]*al
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
# ================= S1 library -> robot reads, pages fly in, push into monitor
c26=up(I+'26.png'); c27=up(I+'27.png')
PAGES=[Image.open(A+f'page{i:02d}.png') for i in range(17)]
HEAD=(655,470)
rnd=random.Random(5); FL=[]
for i in range(46):
    t0=3.95+i*0.05+rnd.uniform(0,0.05); side=rnd.random()
    if side<0.4: sx,sy=rnd.uniform(-100,450),rnd.uniform(0,700)
    elif side<0.8: sx,sy=rnd.uniform(1200,1800),rnd.uniform(0,600)
    else: sx,sy=rnd.uniform(850,1100),rnd.uniform(-150,120)
    FL.append((t0,rnd.uniform(0.75,1.0),sx,sy,PAGES[i%17],rnd.uniform(-200,200),rnd.uniform(0.9,1.3)))
SCREEN=[(1051.7,526.7),(1218.3,507.3),(1194,701.7),(1030.7,675.7)]
KLIB=[(0.0,(836,470,1671)),(4.0,(820,480,1420)),(6.55,(800,490,1300)),(7.25,(1124,606,400)),(16.8,(1124,606,380))]
def screen_content(t):
    w,h=600,700; c=Image.new('RGBA',(w,h),(250,241,224,255)); d=ImageDraw.Draw(c)
    ink=(34,38,52)
    if t<10.55:
        f=F('CourierPrime-Bold.ttf',60)
        s1='The cat sat'; s2='on the '
        n=int(max(0,(t-6.95)/0.035))
        d.text((60,150),s1[:n],font=f,fill=ink); d.text((60,235),s2[:max(0,n-len(s1))],font=f,fill=ink)
        if n>=len(s1)+len(s2):
            x0=60+f.getlength(s2);
            guesses=['mat','hat','dog','sofa','mat','roof','mat','box','mat','car','mat']
            if t<7.75:
                if int(t*3)%2==0: d.text((x0,235),'___',font=f,fill=ink)
            else:
                g=guesses[int((t-7.75)/0.11)%len(guesses)]; col=(30,140,60) if g=='mat' else (175,40,40)
                d.text((x0,235),g,font=f,fill=col); d.line([x0,305,x0+f.getlength('____'),305],fill=ink,width=4)
        if t>=8.0:
            fl=F(OUTF,40,'SemiBold'); d.text((60,430),'GUESSES SO FAR',font=fl,fill=(95,95,105))
            k=lin(t,8.0,10.45); val=int(10**(1+k*12.3)) if k<1 else 2_000_000_000_000
            fn=F('CourierPrime-Bold.ttf',50 if val<1e12 else 46); d.text((60,490),f'{val:,}',font=fn,fill=ink)
    else:
        fl=F(OUTF,46,'Bold'); d.text((300,95),"SARVAM'S BIGGEST",font=fl,fill=(28,46,92),anchor='mm')
        d.text((300,150),'MODEL READ ABOUT',font=fl,fill=(28,46,92),anchor='mm')
        k=eout(lin(t,11.2,13.76)); n=int(round(12*k))
        d.text((300,335),str(n),font=F('ArchivoBlack-Regular.ttf',210),fill=ink,anchor='mm')
        d.text((300,480),'TRILLION',font=F('ArchivoBlack-Regular.ttf',78),fill=ink,anchor='mm')
        if t>=13.9:
            a=int(255*lin(t,13.9,14.2)); d.text((300,565),'PIECES OF TEXT',font=F(OUTF,44,'SemiBold'),fill=(60,60,70,a),anchor='mm')
        if t>=15.28:
            a=int(255*lin(t,15.28,15.6)); d.text((300,635),"(Sarvam's own figure)",font=F('InstrumentSerif-Italic.ttf',44),fill=(90,90,100,a),anchor='mm')
    return c
def shot1(t):
    v=keys(t,KLIB)
    if t<1.9: im=view(c26,2,*v)
    elif t<2.35: im=Image.blend(view(c26,2,*v),view(c27,2,*v),ease(lin(t,1.9,2.35)))
    else: im=view(c27,2,*v)
    s=W/v[2]
    lx,ly=p2s(v,912,520); im=glow(im,lx,ly,90*s,(255,170,80),0.25+0.9*math.exp(-((t-2.1)/0.18)**2))
    # pages stream into the robot's head
    if 3.9<t<7.0:
        hx,hy=p2s(v,*HEAD)
        for t0,dur,sx,sy,pg,spin,sz in FL:
            k=lin(t,t0,t0+dur)
            if k<=0 or k>=1: continue
            e=ease(k); X0,Y0=p2s(v,sx,sy)
            x=lerp(X0,hx,e); y=lerp(Y0,hy,e)-math.sin(e*math.pi)*90*s
            sc=s*0.85*sz*lerp(1.0,0.06,e**1.3)
            p=pg.resize((max(2,int(pg.width*sc)),max(2,int(pg.height*sc))),Image.LANCZOS).rotate(spin*k,expand=True,resample=Image.BICUBIC)
            al=p.split()[3].point(lambda a:int(a*min(1,k*6)*min(1,(1-k)*5)))
            im.paste(p.convert('RGB'),(int(x-p.width/2),int(y-p.height/2)),al)
        im=glow(im,hx,hy,60*s,(120,190,255),0.35*math.sin(lin(t,4.0,6.6)*math.pi))
    if t>6.9:
        q=[p2s(v,*p) for p in SCREEN]
        sc_=screen_content(t); im=warp_onto(im,sc_,q)
        xs=[p[0] for p in q]; ys=[p[1] for p in q]
        im=glow(im,sum(xs)/4,sum(ys)/4,(max(xs)-min(xs))*0.7,(255,220,170),0.12)
        note_text(t,'screen',(min(xs)+20,min(ys)+20,max(xs)-20,max(ys)-20))
    return im
# ================= S2 GPU chip, rack, hall
c29=up(I+'29.png'); c30=up(I+'30.png'); c22=up('/home/user/b11/in/22.png')
LID=[(572,330),(921,233),(1150,402),(771,516)]
def lid_text(t):
    w=600; c=Image.new('RGBA',(w,w),(0,0,0,0)); d=ImageDraw.Draw(c)
    k=lin(t,18.1,18.6); f=F('ArchivoBlack-Regular.ttf',190)
    d.text((300,300),'GPU',font=f,fill=(225,232,240,int(150*k)),anchor='mm')
    # laser glint
    if 18.05<t<18.75:
        gx=lerp(40,560,lin(t,18.05,18.6)); d.ellipse([gx-18,282,gx+18,318],fill=(255,240,200,220))
    return c
def shot2a(t):
    v=keys(t,[(16.6,(836,470,1671)),(19.4,(860,390,1150))]); im=view(c29,2,*v)
    if t>18.05:
        q=[p2s(v,*p) for p in LID]; im=warp_onto(im,lid_text(t),q)
        xs=[p[0] for p in q]; ys=[p[1] for p in q]; note_text(t,'gpu',(min(xs)+60,min(ys)+60,max(xs)-60,max(ys)-60))
    return im
LEDS=[(random.Random(i).uniform(150,700),random.Random(i+99).uniform(250,900),random.Random(i+7).random()) for i in range(26)]
def shot2b(t):
    v=keys(t,[(19.2,(700,470,1000)),(22.2,(836,470,1640))]); im=view(c30,2,*v)
    for x,y,ph in LEDS:
        on=(math.sin(t*17*ph+ph*30)>0.55)
        if on:
            X,Y=p2s(v,x,y)
            if 0<X<W and 0<Y<H: im=glow(im,X,Y,14,(90,200,255),0.5)
    return im
def shot2c(t):
    v=keys(t,[(21.8,(836,470,1671)),(25.6,(836,470,1300))]); return view(c22,2,*v)
# ================= S3 meter: needle swings up
c31=up(A+'meter_clean.png')
PIV=(680,432)
def needle_angle(t):
    k=lin(t,25.5,26.6); a=lerp(-152,-30,eout(k))
    a+=6*math.sin(t*23)*k*math.exp(-(t-26.6)*1.5 if t>26.6 else 0) if k>0 else 0.4*math.sin(t*9)
    return a
def shot3(t):
    v=keys(t,[(25.1,(700,420,1250)),(27.3,(690,400,1100))]); im=view(c31,2,*v); s=W/v[2]
    a=math.radians(needle_angle(t)); px,py=p2s(v,*PIV)
    ux,uy=math.cos(a),math.sin(a); nx,ny=-uy,ux
    L1,L0=200*s,58*s; w1,w0=2.0*s,6.0*s
    poly=[(px+ux*L1+nx*w1,py+uy*L1+ny*w1),(px+ux*L1-nx*w1,py+uy*L1-ny*w1),(px-nx*w0,py-ny*w0),(px-ux*L0-nx*w0*1.3,py-uy*L0-ny*w0*1.3),(px-ux*L0+nx*w0*1.3,py-uy*L0+ny*w0*1.3),(px+nx*w0,py+ny*w0)]
    sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).polygon([(x+7*s,y+9*s) for x,y in poly],fill=110); sh=sh.filter(ImageFilter.GaussianBlur(4*s))
    im.paste((0,0,0),(0,0),sh)
    nd=Image.new('L',(W,H),0); ImageDraw.Draw(nd).polygon(poly,fill=255); nd=nd.filter(ImageFilter.GaussianBlur(0.8))
    im.paste((22,22,26),(0,0),nd)
    r=24*s; d=ImageDraw.Draw(im); d.ellipse([px-r,py-r,px+r,py+r],fill=(20,22,26)); r2=9*s; d.ellipse([px-r2,py-r2,px+r2,py+r2],fill=(120,124,130))
    return im
# ================= S4 Memphis: Colossus 2
c32=up(I+'32.png')
WALL=[(178,456),(1000,577),(1000,722),(178,543)]
def wall_letters(t):
    w,h=1600,240; c=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(c); f=F('ArchivoBlack-Regular.ttf',128)
    txt='COLOSSUS 2'; tw=f.getlength(txt); x=(w-tw)/2
    for i,ch in enumerate(txt):
        k=lin(t,31.36+i*0.09,31.36+i*0.09+0.12)
        if k>0: d.text((x,122),ch,font=f,fill=(236,244,255,int(250*k)),anchor='lm')
        x+=f.getlength(ch)
    return c
KM=[(27.0,(836,470,1671)),(33.4,(900,439,1560))]
def shot4(t):
    v=keys(t,KM); im=view(c32,2,*v)
    if t>31.3:
        q=[p2s(v,*p) for p in WALL]; wl=wall_letters(t)
        gl=wl.copy(); gl.putalpha(wl.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda a:int(a*0.9)))
        gl2=Image.new('RGBA',wl.size,(120,180,255,0)); gl2.putalpha(gl.split()[3])
        im=warp_onto(im,gl2,q); im=warp_onto(im,wl,q)
        note_text(t,'colossus',(lerp(q[0][0],q[1][0],0.12),min(q[0][1],q[1][1]),lerp(q[0][0],q[1][0],0.9),max(q[2][1],q[3][1])))
    lay=[]; s=W/v[2]
    if t>27.1:
        x,y=p2s(v,520,72); lay.append(text_layer(t,'memphis',"MEMPHIS, USA",F(OUTF,int(46*s/1.15),'Bold'),x,y,alpha=ease(lin(t,27.1,27.45))))
    if t>28.45:
        x,y=p2s(v,1200,72); lay.append(text_layer(t,'xai',"ELON MUSK'S xAI",F(OUTF,int(46*s/1.15),'Bold'),x,y,alpha=ease(lin(t,28.45,28.8))))
    return apply_text(im,lay) if lay else im
# ================= S5 scale: all of India's data centres vs one building in Memphis
P34=Image.open(I+'34.png').convert('RGB'); SM=np.asarray(Image.open(A+'scale_mask.png'),np.float32)/255
PIVS=(855,183); HL=(410,190); HR=(1275,188)
yy,xx=np.mgrid[0:P34.height,0:P34.width]
def regmask(x0,y0,x1,y1): return ((xx>=x0)&(xx<x1)&(yy>=y0)&(yy<y1)).astype(np.float32)
mb=SM*np.maximum(regmask(385,150,1310,222),0)
ml=SM*regmask(190,222,665,680); mr=SM*regmask(1050,222,1505,640)
pa=np.asarray(P34,np.float32)
def layer(m):
    a=np.dstack([pa,m*255]).astype(np.uint8); return Image.fromarray(a,'RGBA')
LB,LL,LR=layer(mb),layer(ml),layer(mr)
# clean plate behind the moving parts
hole=ndimage.binary_dilation((mb+ml+mr)>0.08,iterations=5)
post=regmask(805,0,905,941)>0; hole=hole&~(post&(SM>0.3))
known=~hole; fill=pa.copy()
for sg in [40,20,10,5]:
    bl=np.stack([ndimage.gaussian_filter(fill[:,:,c]*known,sg) for c in range(3)],2); w=ndimage.gaussian_filter(known.astype(np.float32),sg)
    u=hole&(w>0.12); fill[u]=(bl/np.maximum(w,1e-4)[:,:,None])[u]
fill[hole]+=np.random.default_rng(2).normal(0,2.0,(hole.sum(),1))
CLEAN=Image.fromarray(np.clip(fill,0,255).astype(np.uint8))
BLD=[Image.open(A+f'bld{i:02d}.png') for i in range(11)]
SLOTS=[(-150,0),(-75,0),(0,0),(75,0),(150,0),(-112,-38),(-37,-38),(38,-38),(112,-38),(-60,-76),(20,-76)]
MEM=Image.open(A+'memphis.png')
def tilt(t):
    n=sum(1 for i in range(11) if t>=33.45+i*0.16+0.18)
    a=12.0*n/11
    # smooth the steps with a spring
    a_s=0
    for i in range(11):
        tl=33.45+i*0.16+0.18
        if t>tl: a_s+=12/11*(1-math.exp(-(t-tl)*7)*math.cos((t-tl)*16))
    tm=36.0
    if t>tm: a_s-=9.0*(1-math.exp(-(t-tm)*2.6)*math.cos((t-tm)*7.5))
    return a_s
def rot_pt(p,ang):
    a=math.radians(ang); x,y=p[0]-PIVS[0],p[1]-PIVS[1]
    return (PIVS[0]+x*math.cos(a)+y*math.sin(a), PIVS[1]-x*math.sin(a)+y*math.cos(a))
def scale_plate(t):
    ang=tilt(t); cv=CLEAN.copy()
    cv.paste(LB.rotate(ang,center=PIVS,resample=Image.BICUBIC),(0,0),LB.rotate(ang,center=PIVS,resample=Image.BICUBIC))
    nl=rot_pt(HL,ang); nr=rot_pt(HR,ang)
    dl=(int(round(nl[0]-HL[0])),int(round(nl[1]-HL[1]))); dr=(int(round(nr[0]-HR[0])),int(round(nr[1]-HR[1])))
    cv.paste(LL,dl,LL); cv.paste(LR,dr,LR)
    # buildings drop into the left pan
    base=(428+dl[0],592+dl[1])
    for i in range(11):
        t0=33.45+i*0.16; k=lin(t,t0,t0+0.18)
        if k<=0: continue
        b=BLD[i]; sc=88/b.width; bi=b.resize((88,max(2,int(b.height*sc))),Image.LANCZOS)
        ox,oy=SLOTS[i]; x=base[0]+ox-bi.width/2; y=base[1]+oy-bi.height-lerp(420,0,k*k)
        cv.paste(bi,(int(x),int(y)),bi)
    k=lin(t,35.7,36.0)
    if k>0:
        sc=340/MEM.width; mi=MEM.resize((340,int(MEM.height*sc)),Image.LANCZOS)
        x=1278+dr[0]-170; y=585+dr[1]-mi.height+8-lerp(520,0,k*k); cv.paste(mi,(int(x),int(y)),mi)
    return cv,dl,dr
SCV=(850,470,1640)
def shot5(t):
    cv,dl,dr=scale_plate(t); v=keys(t,[(33.2,SCV),(40.0,(850,480,1580))])
    im=view(cv,1,*v); s=W/v[2]; lay=[]
    if t>33.4:
        x,y=p2s(v,330,100); lay.append(text_layer(t,'title','ELECTRICITY USED',F(OUTF,int(50*s/1.17),'Bold'),x,y,col=(245,225,190),alpha=ease(lin(t,33.4,33.7))))
    if t>33.7:
        x,y=p2s(v,428+dl[0],695+dl[1]); lay.append(text_layer(t,'india',"ALL OF INDIA'S",F(OUTF,int(48*s/1.17),'Bold'),x,y,alpha=ease(lin(t,33.7,34.0))))
        x,y=p2s(v,428+dl[0],750+dl[1]); lay.append(text_layer(t,'india2',"DATA CENTRES",F(OUTF,int(48*s/1.17),'Bold'),x,y,alpha=ease(lin(t,33.7,34.0))))
    if t>35.9:
        x,y=p2s(v,1278+dr[0],695+dr[1]); lay.append(text_layer(t,'col',"COLOSSUS 2",F(OUTF,int(48*s/1.17),'Bold'),x,y,alpha=ease(lin(t,35.9,36.2))))
        x,y=p2s(v,1278+dr[0],750+dr[1]); lay.append(text_layer(t,'col2',"ONE BUILDING",F(OUTF,int(48*s/1.17),'Bold'),x,y,alpha=ease(lin(t,35.9,36.2))))
    im=apply_text(im,lay) if lay else im
    k=lin(t,38.08,38.22)
    if k>0:
        x,y=p2s(v,1000,400); im=put_stamp(im,STQ,x,y,k); L=STQ[0]
        note_text(t,'stamp',(x-L.width/2,y-L.height/2,x+L.width/2,y+L.height/2))
    return im
STQ=stamp(['NEARLY ¾','AS MUCH'],size=62,rot=-6,seed=7)
# ================= assemble
b11=Image.open('/home/user/b11/out/f1398.jpg').convert('RGB')
def X(a,b,t,t0,t1): return Image.blend(a(t),b(t),ease(lin(t,t0,t1)))
def frame(t):
    if t<0.4: return Image.blend(b11,shot1(t),ease(lin(t,0,0.4)))
    if t<16.6: return shot1(t)
    if t<16.95: return X(shot1,shot2a,t,16.6,16.95)
    if t<19.2: return shot2a(t)
    if t<19.45: return X(shot2a,shot2b,t,19.2,19.45)
    if t<21.85: return shot2b(t)
    if t<22.15: return X(shot2b,shot2c,t,21.85,22.15)
    if t<25.2: return shot2c(t)
    if t<25.45: return X(shot2c,shot3,t,25.2,25.45)
    if t<27.0: return shot3(t)
    if t<27.25: return X(shot3,shot4,t,27.0,27.25)
    if t<33.2: return shot4(t)
    if t<33.45: return X(shot4,shot5,t,33.2,33.45)
    return shot5(t)
def bad_of(log):
    out=[]
    for t_,n,r in log:
        x0,y0,x1,y1=r
        if x1>x0 and not (x1<=0 or x0>=W or y1<=0 or y0>=H) and (x0<SAFE[0] or y0<SAFE[1] or x1>SAFE[2] or y1>SAFE[3]): out.append((t_,n,r))
    return out
if __name__=='__main__':
    args=sys.argv[1:]
    if args and args[0]=='still':
        for s in args[1:]:
            t=float(s); TEXT_LOG.clear(); finish(frame(t),int(t*FPS)).save(B+f'/st_{s}.jpg',quality=90); print(s,bad_of(TEXT_LOG))
    elif args and args[0]=='safe':
        bad=[]
        for f in range(int(args[1]),int(args[2]),int(args[3])):
            TEXT_LOG.clear(); frame(f/FPS); bad+=bad_of(TEXT_LOG)
        print(len(bad)); [print(b) for b in bad[:60]]
    else:
        a0,a1=(int(args[0]),int(args[1])) if args else (0,NF)
        allbad=[]
        for f in range(a0,a1):
            TEXT_LOG.clear(); im=frame(f/FPS); allbad+=[(f,)+b for b in bad_of(TEXT_LOG)]
            finish(im,f+29).save(OUT+f'/f{f+1:04d}.jpg',quality=93)
        json.dump(allbad,open(B+f'/unsafe_{a0}.json','w'))
