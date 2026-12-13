# Block 16: L (scene15 ext frames 1015..1338) for n<=324, then G frames n (325..991). out b16/out/v16.mp4
import subprocess, os, shutil
D=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(D)
L=os.path.join(R,'b15','fr16L'); G=os.path.join(D,'fr'); tmp=os.path.join(D,'seq'); os.makedirs(tmp,exist_ok=True); os.makedirs(os.path.join(D,'out'),exist_ok=True)
for n in range(1,992):
    src=os.path.join(L,f'f{1014+n:04d}.jpg') if n<=324 else os.path.join(G,f'f{n:04d}.jpg')
    dst=os.path.join(tmp,f'{n:04d}.jpg')
    if os.path.exists(dst): os.remove(dst)
    os.symlink(src,dst)
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',os.path.join(tmp,'%04d.jpg'),'-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p',os.path.join(D,'out','v16.mp4')],check=True)
print('ok')
