import bpy, math, sys, os
D=os.path.dirname(os.path.abspath(__file__))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'still'
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; FPS=30; S.render.fps=FPS; S.frame_start=1
T=lambda s:1+round(s*FPS)
import json
E=json.load(open(os.path.join(D,'timing.json')))
DUR=E['DUR']; NF=round(DUR*FPS); S.frame_end=NF

def mat(name,im,alpha=True,strength=1.0,grain=True,seq=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
    for k in list(N): N.remove(k)
    out=N.new('ShaderNodeOutputMaterial'); em=N.new('ShaderNodeEmission'); tr=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader')
    tx=N.new('ShaderNodeTexImage'); tx.name='tex'; tx.image=im; tx.interpolation='Cubic'; tx.extension='CLIP'
    if seq:
        tx.image_user.frame_duration=FREEZE; tx.image_user.frame_start=1; tx.image_user.frame_offset=0
        tx.image_user.use_auto_refresh=True; tx.image_user.use_cyclic=False
    hs=N.new('ShaderNodeHueSaturation'); hs.name='hs'; L.new(tx.outputs['Color'],hs.inputs['Color'])
    tc=N.new('ShaderNodeTexCoord'); nz=N.new('ShaderNodeTexNoise'); nz.noise_dimensions='4D'; nz.inputs['Scale'].default_value=900; nz.inputs['Detail'].default_value=0
    L.new(tc.outputs['Window'],nz.inputs['Vector']); dr=nz.inputs['W'].driver_add('default_value'); dr.driver.expression='frame*0.731'
    g=N.new('ShaderNodeMath'); g.operation='MULTIPLY_ADD'; g.inputs[1].default_value=0.22; g.inputs[2].default_value=0.89; L.new(nz.outputs['Fac'],g.inputs[0])
    mul=N.new('ShaderNodeMix'); mul.name='grain'; mul.data_type='RGBA'; mul.blend_type='MULTIPLY'; mul.inputs['Factor'].default_value=1.0 if grain else 0.0
    L.new(hs.outputs['Color'],mul.inputs['A']); L.new(g.outputs[0],mul.inputs['B'])
    L.new(mul.outputs['Result'],em.inputs['Color']); em.inputs['Strength'].default_value=strength
    if alpha: L.new(tx.outputs['Alpha'],mx.inputs[0])
    else: mx.inputs[0].default_value=1.0
    L.new(tr.outputs[0],mx.inputs[1]); L.new(em.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs[0])
    return m
def plane(name,w,h,x,y,z,m):
    bpy.ops.mesh.primitive_plane_add(size=1); o=bpy.context.object; o.name=name
    o.scale=(w,h,1); bpy.ops.object.transform_apply(scale=True); o.rotation_euler=(math.radians(90),0,0); o.location=(x,y,z)
    o.data.materials.append(m); return o
def img(n): return bpy.data.images.load(os.path.join(D,n))
def card(name,fn,x,y,z,h,**k):
    im=img(fn); w=h*im.size[0]/im.size[1]; m=mat(name,im,**k); return plane(name,w,h,x,y,z,m),m
def vis(o,show_from=None,hide_from=None):
    if show_from:
        o.hide_render=True; o.keyframe_insert('hide_render',frame=1); o.hide_render=False; o.keyframe_insert('hide_render',frame=show_from)
    if hide_from:
        o.hide_render=False; o.keyframe_insert('hide_render',frame=1 if not show_from else show_from); o.hide_render=True; o.keyframe_insert('hide_render',frame=hide_from)

def drop(o,t,dur=0.35,dz=0.0,rot=0.0,start_rot=None,from_xyz=None,scale_from=1.12):
    """card arrives: slides/drops into place over dur, hidden before t"""
    f0,f1=T(t),T(t+dur); L0=o.location.copy(); R0=o.rotation_euler.copy()
    o.hide_render=True; o.keyframe_insert('hide_render',frame=1); o.hide_render=False; o.keyframe_insert('hide_render',frame=f0)
    sx,sy,sz=from_xyz if from_xyz else (L0.x,L0.y-0.25,L0.z+dz)
    o.location=(sx,sy,sz); o.scale=(scale_from,scale_from,scale_from); o.rotation_euler=(R0.x,(start_rot if start_rot is not None else R0.y),R0.z)
    o.keyframe_insert('location',frame=f0); o.keyframe_insert('scale',frame=f0); o.keyframe_insert('rotation_euler',frame=f0)
    o.location=L0; o.scale=(1,1,1); o.rotation_euler=R0
    o.keyframe_insert('location',frame=f1); o.keyframe_insert('scale',frame=f1); o.keyframe_insert('rotation_euler',frame=f1)
def rot(o,deg): o.rotation_euler=(math.radians(90),math.radians(deg),0)
def shadow_for(o,w,h,dx=0.05,dz=-0.06):
    sh,_=card(o.name+'_sh','shadow.png',o.location.x+dx,0.03,o.location.z+dz,h*1.12); sh.scale=(w*1.12/(h*1.12),1,1); rot(sh,math.degrees(o.rotation_euler.y)); return sh
paper,_=card('paper','paper3.jpg',0.2,0.04,0,6.0,alpha=False)
# card 1: Krutrim print (block 4's last frame), full frame at start
K1H=1.0; k1,_=card('k1','krutrim_print.png',-2.45,0.0,0.5,K1H)
wm=mat('white',img('flash.png'),alpha=False); n=wm.node_tree.nodes
for l in list(wm.node_tree.links):
    if l.to_node==n['hs'] and l.to_socket.name=='Color': wm.node_tree.links.remove(l)
n['hs'].inputs['Color'].default_value=(0.93,0.91,0.86,1)
k1b=plane('k1b',K1H*16/9+0.07,K1H+0.07,-2.45,0.002,0.5,wm)
for o in (k1,k1b):
    for ff,r in [(1,0),(T(E['print']),0),(T(E['print']+0.9),3.0)]: rot(o,r); o.keyframe_insert('rotation_euler',frame=ff)
k1sh=shadow_for(k1,1.85,1.07); k1sh.hide_render=True; k1sh.keyframe_insert('hide_render',frame=1); k1sh.hide_render=False; k1sh.keyframe_insert('hide_render',frame=T(E['print'])); rot(k1sh,3)
s1,_=card('s1','st_krutrim.png',-2.15,-0.004,-0.07,0.12); rot(s1,-4); drop(s1,E['print']+0.6,0.22)
# card 2: AIM Project Indus cutting
C2H=1.5; c2,_=card('c2','aim_cutting.png',-0.05,-0.002,-0.12,C2H); rot(c2,-1.5)
c2sh=shadow_for(c2,C2H*1980/1633,C2H); drop(c2,E['indus'],0.4,from_xyz=(1.15,-0.3,0.23),start_rot=-14); drop(c2sh,E['indus'],0.4,from_xyz=(1.2,0.03,0.17))
lg2,_=card('lg2','lg_techm.png',-0.57,-0.008,0.55,0.2); rot(lg2,3); drop(lg2,E['techm'],0.22)
s2,_=card('s2','st_indus.png',0.4,-0.008,-0.95,0.12); rot(s2,2); drop(s2,E['hindi'],0.22)
pt,_=card('pt','pricetag.png',0.67,-0.012,-0.49,0.42); rot(pt,-8); drop(pt,E['five'],0.3,from_xyz=(0.85,-0.2,0.03),start_rot=-40)
# card 3: BT Sarvam cutting
C3H=1.5; c3,_=card('c3','bt_sarvam_cutting.png',2.3,-0.002,0.3,C3H); rot(c3,2.0)
c3sh=shadow_for(c3,C3H*1922/1670,C3H); drop(c3,E['sarvam'],0.38,from_xyz=(3.5,-0.3,0.65),start_rot=12); drop(c3sh,E['sarvam'],0.38,from_xyz=(3.55,0.03,0.59))
lg3,_=card('lg3','lg_sarvam.png',1.82,-0.008,0.98,0.17); rot(lg3,-2); drop(lg3,E['sarvlogo'],0.22)
s3,_=card('s3','st_sarvam.png',2.85,-0.008,-0.51,0.13); rot(s3,-3); drop(s3,E['feb'],0.22)
pin,_=card('pin','flagpin.png',3.05,-0.014,0.0,0.55); rot(pin,6); drop(pin,E['india'],0.18,from_xyz=(3.05,-0.45,0.1),scale_from=1.4)
# flash at the freeze
vs=S.view_settings; vs.view_transform='Standard'; vs.exposure=0; vs.keyframe_insert('exposure',frame=1)
fp=T(E['print'])
for ff,v in [(fp-1,0),(fp,2.2),(fp+1,2.5),(fp+4,0.6),(fp+9,0)]: vs.exposure=v; vs.keyframe_insert('exposure',frame=ff)
# camera
bpy.ops.object.camera_add(); cam=bpy.context.object; S.camera=cam; cam.data.lens=35; cam.data.sensor_width=36
def ck(t,x,z,w,f=None):
    fr=f or T(t); d=w*35/36; cam.location=(x,-d,z); cam.rotation_euler=(math.radians(90),0,0)
    cam.keyframe_insert('location',frame=fr); cam.keyframe_insert('rotation_euler',frame=fr)
ck(0,-2.45,0.5,K1H*16/9)
ck(0,-2.45,0.5,K1H*16/9,f=T(E['print'])+2)
ck(E['indus']-0.1,-1.3,0.25,3.6)
ck(E['techm']+0.3,-0.4,-0.05,3.0)
ck(E['five']+0.6,0.1,-0.15,2.9)
ck(E['sarvam']-0.15,1.1,0.15,3.7)
ck(E['india']+0.2,2.2,0.25,2.8)
ck(DUR,-0.12,0.12,6.85)
# ---- render settings ----
try:
    cp=bpy.context.preferences.addons['cycles'].preferences; cp.compute_device_type='OPTIX'; cp.refresh_devices()
    for dv in cp.devices: dv.use=(dv.type=='OPTIX')
    GPU=any(dv.use for dv in cp.devices)
except Exception: GPU=False
R=S.render; R.engine='CYCLES'; S.cycles.device='GPU' if GPU else 'CPU'; S.cycles.samples=int(args[1]) if len(args)>1 else 16
S.cycles.use_denoising=False; S.cycles.max_bounces=2; S.cycles.transparent_max_bounces=16
R.resolution_x=1920; R.resolution_y=1080; R.resolution_percentage=int(args[2]) if len(args)>2 else 100
R.use_motion_blur=True; R.motion_blur_shutter=0.5; R.use_persistent_data=True
R.image_settings.file_format='JPEG'; R.image_settings.quality=94
if mode=='still':
    for s in [float(x) for x in args[3].split(',')]:
        S.frame_set(T(s)); R.filepath=os.path.join(D,f'still_{s}.jpg'); bpy.ops.render.render(write_still=True)
def assemble(nfr,outname,mixname):
    V=bpy.data.scenes.new('assemble'); V.view_settings.view_transform='Standard'; V.view_settings.look='None'; V.render.fps=FPS; V.frame_start=1; V.frame_end=nfr
    V.render.resolution_x=1920; V.render.resolution_y=1080; V.render.resolution_percentage=100
    se=V.sequence_editor_create(); col=se.strips if hasattr(se,'strips') else se.sequences
    fr=sorted(f for f in os.listdir(os.path.join(D,'frB5')) if f.endswith('.jpg'))[:nfr]
    im=col.new_image('frames',os.path.join(D,'frB5',fr[0]),1,1)
    for f in fr[1:]: im.elements.append(f)
    col.new_sound('mix',os.path.join(D,mixname),2,1)
    o=V.render.image_settings
    try: o.media_type='VIDEO'
    except Exception: pass
    o.file_format='FFMPEG'; V.render.ffmpeg.format='MPEG4'; V.render.ffmpeg.codec='H264'; V.render.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
    V.render.ffmpeg.audio_codec='AAC'; V.render.ffmpeg.audio_bitrate=256; V.render.ffmpeg.audio_mixrate=48000
    V.render.filepath=os.path.join(D,outname); V.render.use_sequencer=True
    bpy.ops.render.render(animation=True,scene=V.name)
if mode=='anim':
    a,b=int(args[3]),int(args[4]); S.frame_start=a; S.frame_end=b
    R.filepath=os.path.join(D,'frB5','f'); bpy.ops.render.render(animation=True)
if mode in ('anim','assemble'):
    assemble(NF,'102-block05.mp4','mixb5.wav')
