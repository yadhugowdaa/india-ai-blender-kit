# Laptop finishing step: build the final frame list for a block, then encode frames + mix wav to mp4 with Blender's VSE.
# usage: blender -b --python assemble.py -- <block> <out_mp4>
import bpy, os, sys, json, shutil
import numpy as np
RT=os.path.dirname(os.path.abspath(__file__))
a=sys.argv[sys.argv.index('--')+1:]; BL=int(a[0]); OUT=a[1]
# chain: start the next block's committed queue bat (runs on its own after this block), once
try:
    import subprocess
    _q=os.path.join(RT,f'b{BL+1}',f'queue{BL+1}.bat'); _f=os.path.join(RT,f'b{BL+1}','queued.flag')
    if os.path.exists(_q) and not os.path.exists(_f):
        open(_f,'w').write('queued by assemble %d\n'%BL); subprocess.Popen(['cmd','/c',_q],cwd=RT,creationflags=0x08000000)
except Exception as _e: print('QUEUE HOOK', _e)
J=lambda *p: os.path.join(RT,*p)
def frame_list(bl):
    if bl==14:
        L=[]
        for n in range(1,round(39.4*30)+1):
            t=(n-1)/30
            if n<61: L.append(('c',J('b13','fr14p',f'f{978+n:04d}.jpg')))
            elif n<=64: L.append(('mix',J('b13','fr14p',f'f{978+n:04d}.jpg'),J('b14','frA',f'f{n:04d}.jpg'),(n-60)/5))
            elif t<22.6: L.append(('c',J('b14','frA',f'f{n:04d}.jpg')))
            elif n<=715:
                k=min(max((t-22.6)/1.2,0),1); k=k*k*(3-2*k)
                L.append(('portal',J('b14','frA',f'f{n:04d}.jpg'),J('b14','frB',f'f{n:04d}.jpg') if n>=697 else None,J('b14','frM',f'f{n:04d}.jpg'),k))
            else: L.append(('c',J('b14','frB',f'f{n:04d}.jpg')))
        return L,J('b14','audio','mix14.wav')
    if bl==15: return [('c',J('b15','fr',f'f{n:04d}.jpg')) for n in range(1,1016)],J('b15','audio','mix15.wav')
    if bl==16: return [('c',J('b15','fr16L',f'f{1014+n:04d}.jpg') if n<=324 else J('b16','fr',f'f{n:04d}.jpg')) for n in range(1,992)],J('b16','audio','mix16.wav')
    S=json.load(open(J(f'b{bl}',f'assemble{bl}.json')))   # generic: {"segs":[[dir,first,count],...],"wav":...}
    L=[]
    for d,f0,c in S['segs']: L+= [('c',J(d,f'f{f0+i:04d}.jpg')) for i in range(c)]
    if S.get('overlay'): L=[('ov',e[1],J(S['overlay'])) for e in L]
    return L,J(S['wav'])
def load(p):
    im=bpy.data.images.load(p); w,h=im.size; px=np.empty(w*h*4,np.float32); im.pixels.foreach_get(px); bpy.data.images.remove(im); return px.reshape(h,w,4),w,h
def save(arr,w,h,p):
    im=bpy.data.images.new('o',w,h); im.pixels.foreach_set(arr.ravel()); im.filepath_raw=p; im.file_format='JPEG'
    bpy.context.scene.render.image_settings.quality=94; im.save_render(p); bpy.data.images.remove(im)
bpy.context.scene.view_settings.view_transform='Standard'; bpy.context.scene.view_settings.look='None'
L,WAV=frame_list(BL)
FD=J(f'b{BL}','final'); shutil.rmtree(FD,ignore_errors=True); os.makedirs(FD)
for i,e in enumerate(L):
    dst=os.path.join(FD,f'{i+1:04d}.jpg')
    if e[0]=='c': shutil.copyfile(e[1],dst)
    elif e[0]=='ov':
        A,w,h=load(e[1])
        if 'OV' not in globals(): globals()['OV']=load(e[2])[0]
        a=OV[:,:,3:4]; out=A.copy(); out[:,:,:3]=A[:,:,:3]*(1-a)+OV[:,:,:3]*a; save(out,w,h,dst)
    elif e[0]=='mix':
        A,w,h=load(e[1]); B,_,_=load(e[2]); save(A*(1-e[3])+B*e[3],w,h,dst)
    else:
        A,w,h=load(e[1])
        if e[2] is None: shutil.copyfile(e[1],dst); continue
        B,_,_=load(e[2]); M,_,_=load(e[3]); m=np.clip(M[:,:,:3].mean(axis=2,keepdims=True)*1.15,0,1)*e[4]
        out=A.copy(); out[:,:,:3]=A[:,:,:3]*(1-m)+B[:,:,:3]*m; save(out,w,h,dst)
S=bpy.data.scenes.new('asm')
S.render.fps=30; S.render.resolution_x=1920; S.render.resolution_y=1080; S.render.resolution_percentage=100
S.view_settings.view_transform='Standard'; S.view_settings.look='None'
S.sequence_editor_create(); ed=S.sequence_editor
st=ed.strips if hasattr(ed,'strips') else ed.sequences
files=sorted(os.listdir(FD))
im=st.new_image('v',os.path.join(FD,files[0]),1,1)
for f in files[1:]: im.elements.append(f)
st.new_sound('a',WAV,2,1)
S.frame_start=1; S.frame_end=len(files)
R=S.render
if hasattr(R.image_settings,'media_type'): R.image_settings.media_type='VIDEO'
R.image_settings.file_format='FFMPEG'; R.ffmpeg.format='MPEG4'; R.ffmpeg.codec='H264'; R.ffmpeg.constant_rate_factor='HIGH'
R.ffmpeg.audio_codec='AAC'; R.ffmpeg.audio_bitrate=192; R.ffmpeg.audio_mixrate=48000; R.ffmpeg.audio_channels='STEREO'
R.filepath=OUT; R.use_file_extension=False
with bpy.context.temp_override(scene=S): bpy.ops.render.render(animation=True)
shutil.rmtree(FD,ignore_errors=True)
print('ASSEMBLED',OUT)
