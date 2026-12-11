import sys, os, math, random, json
sys.path.insert(0,'/home/user/b8/comp'); sys.path.insert(0,'/home/user/b10')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
from comp8 import ease, eout, lin, lerp, keys, glow, finish, persp_coeffs, W, H, FPS
import comp8 as c8
B='/home/user/b11'; I=B+'/in/'; OUT=B+'/out'; os.makedirs(OUT,exist_ok=True)
FD='/home/user/b7/fonts/'
DUR=46.6; NF=int(round(DUR*FPS))
SAF=(255,150,45); RED=(190,30,30); WH=(250,246,236)
SAFE=(96,54,1824,1026)   # title-safe box (inner 90%)
TEXT_LOG=[]
def F(n,s,w=None):
    f=ImageFont.truetype(FD+n,int(s))
    if w:
        try: f.set_variation_by_name(w)
        except Exception: pass
    return f
OUTF='Outfit%5Bwght%5D.ttf'
def view(cv,sc,cx,cy,w): return c8.view(cv,sc,cx,cy,w)
def vrect(v,sc_canvas_w,rect):
    """plate rect -> screen rect for a view (cx,cy,w) in plate px"""
    cx,cy,w=v; s=W/w; x0,y0,x1,y1=rect
    return (960+(x0-cx)*s,540+(y0-cy)*s,960+(x1-cx)*s,540+(y1-cy)*s)
def note_text(t,name,r):
    TEXT_LOG.append((round(t,2),name,[round(x) for x in r]))
def key(path):
    a=np.asarray(Image.open(path).convert('RGB')).astype(np.int16)
    g=a[:,:,1]-np.maximum(a[:,:,0],a[:,:,2]); al=np.clip((90-g)/30*255,0,255).astype(np.uint8)
    b=a.copy(); b[:,:,1]=np.minimum(a[:,:,1],np.maximum(a[:,:,0],a[:,:,2])+6)
    o=Image.fromarray(np.clip(b,0,255).astype(np.uint8)); o.putalpha(Image.fromarray(al).filter(ImageFilter.GaussianBlur(0.8)))
    bb=Image.fromarray(al).point(lambda v:255 if v>40 else 0).getbbox(); return o.crop(bb)
def stamp(lines,size=60,col=RED,rot=-6,seed=4):
    f=F('ArchivoBlack-Regular.ttf',size)
    ws=[f.getbbox(l)[2]-f.getbbox(l)[0] for l in lines]; w=max(ws)+size*1.1; h=len(lines)*size*1.25+size*0.7
    L=Image.new('L',(int(w),int(h)),0); d=ImageDraw.Draw(L)
    d.rounded_rectangle([5,5,w-6,h-6],radius=size*0.25,outline=255,width=max(4,int(size*0.13)))
    for i,l in enumerate(lines): d.text((w/2,size*0.35+size*1.25*(i+0.5)+size*0.05),l,font=f,fill=255,anchor='mm')
    n=np.random.default_rng(seed).random(L.size[::-1]); a=np.asarray(L).astype(np.float32)*(0.62+0.38*(n>0.22))
    a=a  # keep
    L=Image.fromarray(a.astype(np.uint8)).rotate(rot,expand=True,resample=Image.BICUBIC)
    return L,col
def put_stamp(im,st,cx,cy,k,scale=1.0):
    if k<=0: return im
    L,col=st; sc=lerp(1.7,1.0,eout(min(1,k)))*scale
    L2=L.resize((max(2,int(L.width*sc)),max(2,int(L.height*sc))),Image.LANCZOS).point(lambda v:int(v*min(1,k*2.5)*0.92))
    im.paste(col,(int(cx-L2.width/2),int(cy-L2.height/2)),L2); return im
def flash(im,k): return Image.blend(im,Image.new('RGB',(W,H),(255,252,245)),k)
def whip(a,b,k,dx=520):
    return Image.blend(a.transform((W,H),Image.AFFINE,(1,0,int(dx*k),0,1,0)),b.transform((W,H),Image.AFFINE,(1,0,int(-dx*(1-k)),0,1,0)),k)
# ================= S1 airport boards: ARRIVING / LEAVING
P17=Image.open(I+'17.png').convert('RGB'); S17=2; c17=P17.resize((P17.width*S17,P17.height*S17),Image.LANCZOS)
ROWY=[(112,160),(165,208),(215,258),(262,306),(312,358),(360,406),(412,460)]
BOARDS={'L':(122,806),'R':(867,1560)}
NCOL=24
fb=F('CourierPrime-Bold.ttf',38*S17)
CH='ABCDEFGHIJKLMNOPRSTUVWXYZ0123456789'
random.seed(7)
def rows_at(t):
    """returns dict (board,row)->(text,settle_time)"""
    R={}
    if t<5.1:
        R[('L',2)]=('STANFORD',1.0); R[('L',3)]=('AI INDEX 2026',1.15)
        R[('R',2)]=('AI WORKERS',1.3); R[('R',3)]=('GAINED / LOST',1.45)
    else:
        R[('L',0)]=('ARRIVING',5.3); R[('R',0)]=('LEAVING',5.4)
        leave=[('AI ENGINEER','SEATTLE'),('ML RESEARCHER','LONDON'),('DATA SCIENTIST','TORONTO'),('AI RESEARCHER','BOSTON'),('PHD STUDENT','NEW YORK'),('ML ENGINEER','SINGAPORE')]
        for i,(a,b) in enumerate(leave): R[('R',i+1)]=(f'{a:<14}{b:>10}',6.6+i*0.42)
        R[('L',1)]=(f"{'AI ENGINEER':<14}{'LONDON':>10}",7.2)
    return R
def board_canvas(t,only=None):
    cv=c17.copy(); d=ImageDraw.Draw(cv)
    R=rows_at(t)
    for (bd,ri),(txt,st) in R.items():
        if only and bd!=only: continue
        x0,x1=BOARDS[bd]; y0,y1=ROWY[ri]; cw=(x1-x0)/NCOL
        txt=txt.center(NCOL) if ri==0 or t<5.1 else txt.ljust(NCOL)
        for c in range(NCOL):
            ch=txt[c]; sc_=st+c*0.018
            if t<sc_-0.4: continue
            if t<sc_:
                ch=CH[(int(t*FPS)*7+c*5+ri*3)%len(CH)]
            if ch==' ': continue
            col=(255,214,120) if (bd=='R' and ri>0 and t>=5.1) else (244,232,200)
            if ri==0 and t>=5.1: col=(255,255,255)
            cx=(x0+cw*(c+0.5))*S17; cy=(y0+y1)/2*S17
            d.text((cx,cy+2),ch,font=fb,fill=col,anchor='mm')
    return cv
STB=stamp(['BIGGEST NET LOSS','OF AI TALENT · 2025'],size=36*S17,rot=-4)
STB_C=(464,372)
KW=[(0.0,(841,300,1671)),(13.4,(841,290,1610))]     # wide: both boards inside safe
KR=[(13.2,(1240,292,1000)),(17.5,(1230,292,970))]    # leaving board only
KL=[(17.0,(464,296,830)),(18.8,(464,296,810))]       # arriving board only
def shot1v(t,v,only=None):
    cv=board_canvas(t,only)
    k=lin(t,11.1,11.25) if only!='R' else 0
    if k>0: cv=put_stamp(cv,STB,STB_C[0]*S17,STB_C[1]*S17,k)
    im=view(cv,S17,*v)
    if k>0:
        L=STB[0]; note_text(t,'loss stamp',vrect(v,0,(STB_C[0]-L.width/S17/2,STB_C[1]-L.height/S17/2,STB_C[0]+L.width/S17/2,STB_C[1]+L.height/S17/2)))
    R=rows_at(t)
    for (bd,ri),(txt,st) in R.items():
        if only and bd!=only: continue
        if t<st-0.4: continue
        x0,x1=BOARDS[bd]; y0,y1=ROWY[ri]; cw=(x1-x0)/NCOL
        tt=txt.center(NCOL) if ri==0 or t<5.1 else txt.ljust(NCOL)
        if t<st+NCOL*0.018: a,b=0,NCOL
        else:
            idx=[i for i,c in enumerate(tt) if c!=' ']; a,b=idx[0],idx[-1]+1
        r=vrect(v,0,(x0+cw*a,y0,x0+cw*b,y1)); cx0,cy0,w=v; vx0=cx0-w/2; vx1=cx0+w/2
        if x0+cw*b<vx0 or x0+cw*a>vx1: continue   # fully outside the view
        note_text(t,f'row {bd}{ri}',r)
    return im
def shot1(t):
    if t<13.2: return shot1v(t,keys(t,KW))
    if t<13.5: return Image.blend(shot1v(t,keys(t,KW)),shot1v(t,keys(t,KR),'R'),ease(lin(t,13.2,13.5)))
    if t<17.2: return shot1v(t,keys(t,KR),'R')
    if t<17.5: return Image.blend(shot1v(t,keys(t,KR),'R'),shot1v(t,keys(t,KL),'L'),ease(lin(t,17.2,17.5)))
    return shot1v(t,keys(t,KL),'L')
# ================= S2 Aravind's path on the map
MAP=Image.open('/home/user/b9/in/01-map.png').convert('RGB'); SM=2; cmap=MAP.resize((MAP.width*SM,MAP.height*SM),Image.LANCZOS)
CHENNAI=(1192,468); SF=(322,352)
P19=Image.open(I+'19.png').convert('RGB').crop((860,0,1672,941))
def make_print(im,w):
    h=round(im.height*w/im.width); im=im.resize((w,h),Image.LANCZOS); bw=int(w*0.05)
    pr=Image.new('RGB',(w+2*bw,h+2*bw),(240,236,226)); pr.paste(im,(bw,bw)); return pr
PA=make_print(P19,520)
def put_print(bg,pr,cx,cy,scale,rot,lift):
    w=max(2,int(pr.width*scale)); h=max(2,int(pr.height*scale))
    im=pr.resize((w,h),Image.LANCZOS).convert('RGBA').rotate(rot,expand=True,resample=Image.BICUBIC); a=im.split()[3]
    sh=a.filter(ImageFilter.GaussianBlur(8+28*lift)).point(lambda v:int(v*(0.35+0.3*lift)))
    out=bg.copy(); out.paste((0,0,0),(int(cx-im.width/2+10+35*lift),int(cy-im.height/2+12+45*lift)),sh)
    out.paste(im.convert('RGB'),(int(cx-im.width/2),int(cy-im.height/2)),a); return out
STAMPS=[('IIT MADRAS',['IIT MADRAS'],20.8,(1150,575)),
        ('BERKELEY',['BERKELEY · PhD'],22.32,(330,470)),
        ('OPENAI',['OPENAI'],24.12,(590,250)),
        ('PERPLEXITY',['PERPLEXITY','SAN FRANCISCO'],26.56,(640,420))]
STI={n:stamp(l,size=34*SM,rot=r,seed=i) for i,((n,l,_,_),r) in enumerate(zip(STAMPS,[-6,5,-4,-7]))}
def path_pt(u):
    x0,y0=CHENNAI; x1,y1=SF; cx,cy=(x0+x1)/2,min(y0,y1)-200
    return ((1-u)**2*x0+2*(1-u)*u*cx+u*u*x1,(1-u)**2*y0+2*(1-u)*u*cy+u*u*y1)
def map_canvas(t):
    cv=cmap.copy(); d=ImageDraw.Draw(cv)
    k=ease(lin(t,21.3,22.3)); n=120
    pts=[tuple(v*SM for v in path_pt(i/n)) for i in range(int(n*k)+1)]
    for i in range(0,len(pts)-1,2): d.line([pts[i],pts[i+1]],fill=(180,30,28),width=7)
    if lin(t,20.6,20.8)>0:
        x,y=CHENNAI; d.ellipse([(x-11)*SM,(y-11)*SM,(x+11)*SM,(y+11)*SM],outline=(180,30,28),width=8)
    for nm,lines,t0,(x,y) in STAMPS:
        kk=lin(t,t0,t0+0.15)
        if kk>0: cv=put_stamp(cv,STI[nm],x*SM,y*SM,kk)
    return cv
KM=[(18.4,(770,400,1480)),(28.9,(760,400,1400))]
def shot2(t):
    v=keys(t,KM); im=view(map_canvas(t),SM,*v); s=W/v[2]
    # print: rises in centre (18.5), shrinks onto Chennai (20.3), rides the path to SF (21.3-22.3)
    k1=eout(lin(t,18.45,19.1)); k2=ease(lin(t,19.8,20.4)); k3=ease(lin(t,21.3,22.3))
    px,py=path_pt(k3) if k3>0 else CHENNAI
    tx=960+(px-v[0])*s; ty=540+(py-v[1])*s-110*s
    cx=lerp(960,tx,k2); cy=lerp(540,ty,k2); sc=lerp(lerp(0.2,1.15,k1),0.36*s,k2); rot=lerp(-3,4,k2)
    im=put_print(im,PA,cx,cy,sc,rot,1-k2*0.8)
    for nm,lines,t0,(x,y) in STAMPS:
        if t>=t0:
            L=STI[nm][0]; w2=L.width/SM*s/2; h2=L.height/SM*s/2; X=960+(x-v[0])*s; Y=540+(y-v[1])*s
            note_text(t,'stamp '+nm,(X-w2,Y-h2,X+w2,Y+h2))
    return im
# ================= S3 IISc policy brief + building
P20=Image.open(I+'20.png').convert('RGB'); c20=P20.resize((P20.width*2,P20.height*2),Image.LANCZOS)
P21=Image.open(I+'21.png').convert('RGB'); c21=P21.resize((P21.width*2,P21.height*2),Image.LANCZOS)
QREP=[(483,144),(1040,64),(1184,807),(593,900)]
def cover_art():
    w,h=700,980; a=Image.new('RGB',(w,h),(244,242,236)); d=ImageDraw.Draw(a)
    d.rectangle([0,0,w,26],fill=(28,46,92))
    d.text((60,120),'POLICY BRIEF',font=F(OUTF,64,'Bold'),fill=(28,46,92))
    d.line([60,200,w-60,200],fill=(28,46,92),width=4)
    d.text((60,250),'Indian Institute of Science',font=F('InstrumentSerif-Regular.ttf',58),fill=(40,40,48))
    d.text((60,322),'Centre for Society and Policy',font=F('InstrumentSerif-Italic.ttf',46),fill=(70,70,80))
    d.text((60,h-110),'Bengaluru',font=F(OUTF,36,'SemiBold'),fill=(90,90,100))
    return a
COV=cover_art()
COVC=persp_coeffs([(0,0),(COV.width,0),(COV.width,COV.height),(0,COV.height)],[(x*2,y*2) for x,y in QREP])
covw=COV.transform(c21.size,Image.PERSPECTIVE,COVC,resample=Image.BICUBIC)
covm=Image.new('L',COV.size,255).transform(c21.size,Image.PERSPECTIVE,COVC,resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(1))
shade=np.asarray(c21.convert('L'),np.float32)/225
cw=np.asarray(covw,np.float32)*np.clip(shade,0.55,1.08)[:,:,None]
c21b=c21.copy(); c21b.paste(Image.fromarray(np.clip(cw,0,255).astype(np.uint8)),(0,0),covm)
_tm=Image.new('L',COV.size,0); ImageDraw.Draw(_tm).rectangle([50,100,COV.width-50,COV.height-60],fill=255)
COV_TXT=[v/2 for v in _tm.transform(c21.size,Image.PERSPECTIVE,COVC).getbbox()]
STJ=stamp(['JULY 2026'],size=58*2,rot=-8,seed=9)
def desk_canvas(t):
    cv=c21b.copy()
    k=lin(t,29.0,29.15)
    if k>0: cv=put_stamp(cv,STJ,840*2,640*2,k)
    return cv
KD=[(28.75,(836,500,1560)),(31.2,(836,492,1400)),(34.9,(836,500,1560)),(36.9,(870,500,1480))]
def shot3d(t):
    v=keys(t,KD); im=view(desk_canvas(t),2,*v); s=W/v[2]
    L=STJ[0]; X=960+(840-v[0])*s; Y=540+(640-v[1])*s; note_text(t,'july stamp',(X-L.width/4*s,Y-L.height/4*s,X+L.width/4*s,Y+L.height/4*s))
    note_text(t,'cover',vrect(v,0,COV_TXT))
    if t>35.3:  # "people like him": Aravind's print slides onto the desk
        k=eout(lin(t,35.4,36.0))
        im=put_print(im,PA,lerp(2200,1560,k),lerp(700,640,k),0.42*s,lerp(14,7,k),1-k)
    return im
def sky_text(im,items,v):
    cx,cy,w=v; s=W/w; a=np.asarray(im,np.float32)
    for tx,fn,sz,wt,col,x,y,al in items:
        if al<=0: continue
        L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L); f=F(fn,sz*s,wt)
        X,Y=960+(x-cx)*s,540+(y-cy)*s; d.text((X,Y),tx,font=f,fill=255,anchor='mm')
        note_text(0,'sky '+tx,L.getbbox() or (0,0,0,0))
        gl=np.asarray(L.filter(ImageFilter.GaussianBlur(12*s)),np.float32)/255; Lm=np.asarray(L.filter(ImageFilter.GaussianBlur(0.7)),np.float32)/255
        a=a*(1-Lm[:,:,None]*0.9*al)+np.array(col,np.float32)*Lm[:,:,None]*al+gl[:,:,None]*np.array(col,np.float32)*0.35*al
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def shot3i(t):
    v=keys(t,[(31.0,(836,470,1671)),(35.4,(836,430,1450))]); im=view(c20,2,*v)
    k=ease(lin(t,31.2,31.6))
    items=[('INDIAN',OUTF,64,'Bold',WH,640,215,k),('INSTITUTE',OUTF,64,'Bold',WH,1075,215,k),
           ('OF',OUTF,64,'Bold',WH,640,300,k),('SCIENCE',OUTF,64,'Bold',WH,1075,300,k)]
    return sky_text(im,items,v)
# ================= S4 compute: huge vs India's, imported crates
P22=Image.open(I+'22.png').convert('RGB'); c22=P22.resize((P22.width*2,P22.height*2),Image.LANCZOS)
P24=Image.open(I+'24.png').convert('RGB')
CR=key(I+'23.png')
STI3=stamp(['IMPORTED'],size=62,rot=-6,seed=12)
STI2=stamp(['IMPORTED'],size=84,rot=-6,seed=11)
CRS=CR.copy(); L,col=STI2; L2=L.resize((int(L.width*0.8),int(L.height*0.8)))
CRS.paste(col,(477-L2.width//2,600-L2.height//2),L2.point(lambda v:int(v*0.9)))
def card(img,w,label=None):
    h=round(img.height*w/img.width); im=img.resize((w,h),Image.LANCZOS); bw=max(6,int(w*0.03)); bb=bw if not label else int(w*0.2)
    c=Image.new('RGB',(w+2*bw,h+bw+bb),(236,232,222)); c.paste(im,(bw,bw))
    if label:
        d=ImageDraw.Draw(c); f=F(OUTF,int(bb*0.55),'Bold'); d.text((c.width/2,h+bw+bb/2),label,font=f,fill=(30,30,36),anchor='mm')
    return c
def shot4(t):
    if t<39.45:
        v=keys(t,[(36.75,(836,470,1671)),(39.45,(836,470,1250))]); return view(c22,2,*v)
    bg=Image.new('RGB',(W,H),(14,15,20))
    k=ease(lin(t,39.45,39.95))
    big=view(c22,2,836,470,1250)
    bw=int(lerp(W,1060,k)); bh=int(bw*H/W)
    bx=int(lerp(0,110,k)); by=int(lerp(0,250,k))
    bg.paste(big.resize((bw,bh),Image.LANCZOS),(bx,by))
    d=ImageDraw.Draw(bg)
    if k>=1:
        ka=lin(t,39.95,40.2); f=F(OUTF,44,'Bold'); col=tuple(int(c*ka) for c in WH)
        d.text((110+bw/2,by-40),'NEEDED TO TRAIN AI',font=f,fill=col,anchor='mm')
        note_text(t,'big label',d.textbbox((110+bw/2,by-40),'NEEDED TO TRAIN AI',font=f,anchor='mm'))
    ka=lin(t,40.0,40.35)
    if ka>0:
        ic=card(P24,360,'INDIA'); sc=0.3+0.7*eout(ka)
        ic2=ic.resize((int(ic.width*sc),int(ic.height*sc)),Image.LANCZOS)
        cx,cy=1460,330; x=int(cx-ic2.width/2); y=int(cy-ic2.height/2)
        sh=Image.new('L',ic2.size,160).filter(ImageFilter.GaussianBlur(4)); bg.paste((0,0,0),(x+12,y+14),sh); bg.paste(ic2,(x,y))
        note_text(t,'india card',(cx-ic.width/2,cy-ic.height/2,cx+ic.width/2,cy+ic.height/2))
    kc=lin(t,41.05,41.45)
    if kc>0:
        cs=0.5+0.5*eout(kc); base=CR
        cw_=int(base.width*0.52*cs); chh=int(base.height*0.52*cs); cr=base.resize((cw_,chh),Image.LANCZOS)
        x=int(1460-cw_/2); y=int(990-chh)
        bg.paste(cr.convert('RGB'),(x,y),cr.split()[3])
        ks=lin(t,41.76,41.9)
        if ks>0:
            bg=put_stamp(bg,STI3,x+cw_*0.5,y+chh*0.67,ks)
            L=STI3[0]; note_text(t,'imported',(x+cw_*0.5-L.width/2,y+chh*0.67-L.height/2,x+cw_*0.5+L.width/2,y+chh*0.67+L.height/2))
    return bg
# ================= S5 Blender: Diogenes squints at the one small rack
T5=42.75
LAN=json.load(open(B+'/b11_lantern.json')) if os.path.exists(B+'/b11_lantern.json') else {}
def shot5(t):
    f=min(121,max(1,1+round((t-T5)*FPS))); p=B+f'/fre/f{f:04d}.jpg'
    if os.path.exists(p):
        im=Image.open(p).convert('RGB'); lp=LAN.get(str(f))
        if lp:
            lx,ly,lz,lens=lp; flick=1+0.12*math.sin(23*t)+0.07*math.sin(37*t+1)
            im=glow(im,lx,ly,max(60,min(380,40*lens/max(lz,0.4))),(255,150,60),0.35*flick)
        return im
    im=Image.new('RGB',(W,H),(25,30,34)); ImageDraw.Draw(im).text((80,80),f'END SHOT (laptop render) f{f}',font=F('CourierPrime-Bold.ttf',48),fill=(200,200,200)); return im
# ================= assemble
b10=Image.open('/home/user/b10/out/f1128.jpg').convert('RGB')
def frame(t):
    if t<0.3: return Image.blend(b10,shot1(t),ease(lin(t,0,0.3)))
    if t<18.4: return shot1(t)
    if t<18.7: return Image.blend(shot1(t),shot2(t),ease(lin(t,18.4,18.7)))
    if t<28.75: return shot2(t)
    if t<29.0: return Image.blend(shot2(t),shot3d(t),ease(lin(t,28.75,29.0)))
    if t<31.0: return shot3d(t)
    if t<31.25: return Image.blend(shot3d(t),shot3i(t),ease(lin(t,31.0,31.25)))
    if t<34.9: return shot3i(t)
    if t<35.15: return Image.blend(shot3i(t),shot3d(t),ease(lin(t,34.9,35.15)))
    if t<36.75: return shot3d(t)
    if t<37.0: return Image.blend(shot3d(t),shot4(t),ease(lin(t,36.75,37.0)))
    if t<42.75: return shot4(t)
    if t<43.05: return Image.blend(shot4(t),shot5(t),ease(lin(t,42.75,43.05)))
    return shot5(t)
def check_safe(log):
    bad=[]
    for t,n,r in log:
        if n.startswith('board') : continue
        x0,y0,x1,y1=r
        if x1-x0<=0: continue
        if x0<SAFE[0] or y0<SAFE[1] or x1>SAFE[2] or y1>SAFE[3]: bad.append((t,n,r))
    return bad
if __name__=='__main__':
    args=sys.argv[1:]
    if args and args[0]=='still':
        for s in args[1:]:
            t=float(s); finish(frame(t),int(t*FPS)).save(B+f'/st_{s}.jpg',quality=90)
    elif args and args[0]=='safe':
        bad=[]
        for f in range(int(args[1]),int(args[2]),int(args[3])):
            TEXT_LOG.clear(); frame(f/FPS)
            for t_,n,r in TEXT_LOG:
                x0,y0,x1,y1=r
                if x1>x0 and not (x1<=0 or x0>=W or y1<=0 or y0>=H) and (x0<SAFE[0] or y0<SAFE[1] or x1>SAFE[2] or y1>SAFE[3]): bad.append((round(f/FPS,2),n,r))
        print(len(bad)); [print(b) for b in bad[:60]]
    else:
        a0,a1=(int(args[0]),int(args[1])) if args else (0,NF)
        allbad=[]
        for f in range(a0,a1):
            TEXT_LOG.clear(); im=frame(f/FPS)
            for t_,n,r in TEXT_LOG:
                
                x0,y0,x1,y1=r
                if x1>x0 and not (x1<=0 or x0>=W or y1<=0 or y0>=H) and (x0<SAFE[0] or y0<SAFE[1] or x1>SAFE[2] or y1>SAFE[3]): allbad.append((f,n,r))
            finish(im,f+13).save(OUT+f'/f{f+1:04d}.jpg',quality=93)
        json.dump(allbad,open(B+f'/unsafe_{a0}.json','w'))
