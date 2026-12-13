# Block 14 composite: P0 (scene13 ext) -> A (dissolve 2.0-2.1) -> wafer-mask portal A->B (22.6-23.8) -> B. out: b14/out/v14.mp4 (silent)
import numpy as np, subprocess, os, sys
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(D)
P0=os.path.join(R,'b13','fr14p'); FA=os.path.join(D,'frA'); FB=os.path.join(D,'frB'); FM=os.path.join(D,'frM')
END=39.4; N=round(END*30)
def ld(d,f): return np.asarray(Image.open(os.path.join(d,f'f{f:04d}.jpg')).convert('RGB'),dtype=np.float32)
def sm(x): x=min(max(x,0),1); return x*x*(3-2*x)
os.makedirs(os.path.join(D,'out'),exist_ok=True)
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-',
   '-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p',os.path.join(D,'out','v14.mp4')],stdin=subprocess.PIPE)
for n in range(1,N+1):
    t=(n-1)/30
    if n<61: im=ld(P0,978+n)
    elif n<=64:
        a=(n-60)/5; im=ld(P0,978+n)*(1-a)+ld(FA,n)*a
    elif t<22.6: im=ld(FA,n)
    elif n<=715:
        m=ld(FM,n).mean(axis=2,keepdims=True)/255.0; k=sm((t-22.6)/1.2)
        w=np.clip(m*1.15,0,1)*k
        im=ld(FA,n)*(1-w)+ld(FB,n)*w if n>=697 else ld(FA,n)
    else: im=ld(FB,n)
    ff.stdin.write(np.clip(im,0,255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait(); print('ok',N)
