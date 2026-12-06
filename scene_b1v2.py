import bpy, math, sys, os
D=os.environ.get('KIT_DIR',os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else '.')
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'still'
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; FPS=30; S.render.fps=FPS; S.frame_start=1; S.frame_end=219
T=lambda s:1+round(s*FPS)
def img(n): return bpy.data.images.load(os.path.join(D,n))
def card(name,fn,x,y,z,h,alpha=True):
    im=img(fn); w=h*im.size[0]/im.size[1]
    bpy.ops.mesh.primitive_plane_add(size=1); o=bpy.context.object; o.name=name
    o.scale=(w,h,1); bpy.ops.object.transform_apply(scale=True); o.rotation_euler=(math.radians(90),0,0); o.location=(x,y,z)
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
    for k in list(N): N.remove(k)
    out=N.new('ShaderNodeOutputMaterial'); em=N.new('ShaderNodeEmission'); tr=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader')
    tx=N.new('ShaderNodeTexImage'); tx.image=im; tx.interpolation='Cubic'; tx.extension='CLIP'
    L.new(tx.outputs['Color'],em.inputs['Color']); em.inputs['Strength'].default_value=1.0
    L.new(tx.outputs['Alpha'] if alpha else tx.outputs['Alpha'],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(em.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs[0])
    o.data.materials.append(m); return o,m
hall,_=card('hall','hall.png',0,12,0.9,8.6,alpha=False)
crowd,_=card('crowd','crowd.png',0,6.2,-0.55,4.3)
mic,_=card('mic','micman.png',1.05,4.6,-0.95,2.0)
p1,_=card('p1','photog1.png',-1.0,2.3,-0.35,1.55)
p3,_=card('p3','photog3.png',1.02,2.25,-0.38,1.5)
# Sam Altman walks on from stage left and waves (bottom-anchored card)
al,_=card('altman','altman_walk.png',-4.4,11.85,0.75,2.8)
for v in al.data.vertices: v.co.y+=0  # plane is rotated; keep centre anchor
for t_,x_ in [(0,-4.6),(2.3,-4.6),(4.3,-2.75),(10,-2.75)]:
    al.location=(x_,11.85,0.75); al.keyframe_insert('location',frame=T(t_))
# step bob while walking
fc=[c for c in (al.animation_data.action.fcurves if hasattr(al.animation_data.action,'fcurves') else [])]
import math as _m
for f in range(T(2.3),T(4.3)+1):
    al.location=(-4.6+(-2.75+4.6)*((f-T(2.3))/(T(4.3)-T(2.3))),11.85,0.75+0.025*abs(_m.sin((f-T(2.3))/FPS*_m.pi*2.2)))
    al.keyframe_insert('location',frame=f)
# flash sprites near photographers' cameras + exposure pops
fl=[]
for i,(x,y,z) in enumerate([(-0.86,2.2,0.18),(1.05,2.15,0.17),(-0.2,5.5,0.0),(0.6,5.4,0.05)]):
    o,m=card(f'fl{i}','flash.png',x,y,z,0.22 if y<3 else 0.35); m.node_tree.nodes['Emission'].inputs['Strength'].default_value=3
    o.hide_render=True; o.keyframe_insert('hide_render',frame=1); fl.append(o)
def flash(o,t):
    f=T(t); o.hide_render=False; o.keyframe_insert('hide_render',frame=f); o.hide_render=True; o.keyframe_insert('hide_render',frame=f+2)
vs=S.view_settings; vs.view_transform='Standard'; vs.exposure=0; vs.keyframe_insert('exposure',frame=1)
def pop(t,amt):
    f=T(t)
    for ff,v in [(f-1,0),(f,amt),(f+1,amt*0.5),(f+4,0)]: vs.exposure=v; vs.keyframe_insert('exposure',frame=ff)
for o,t in [(fl[0],0.30),(fl[1],0.55),(fl[2],1.0),(fl[3],2.45),(fl[1],2.7),(fl[0],3.1)]: flash(o,t)
for t,a in [(0.30,0.7),(0.55,0.45),(2.45,0.5),(2.7,0.35)]: pop(t,a)
for ff,v in [(T(7.12),0),(T(7.25),1.0),(T(7.3),3.0)]: vs.exposure=v; vs.keyframe_insert('exposure',frame=ff)
# camera
bpy.ops.object.camera_add(); cam=bpy.context.object; S.camera=cam; cam.data.lens=35; cam.data.dof.use_dof=True
def ck(t,x,y,z,yaw=0,pitch=0,lens=35,fd=6,fs=2.8):
    f=T(t); cam.location=(x,y,z); cam.rotation_euler=(math.radians(90+pitch),0,math.radians(-yaw))
    cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f)
    cam.data.lens=lens; cam.data.keyframe_insert('lens',frame=f)
    cam.data.dof.focus_distance=fd; cam.data.dof.aperture_fstop=fs; cam.data.dof.keyframe_insert('focus_distance',frame=f); cam.data.dof.keyframe_insert('aperture_fstop',frame=f)
ck(0,0,-0.4,0.05,fd=12,fs=2.8)
ck(1.3,0,-0.15,0.08,fd=12,fs=2.8)
ck(2.4,0.05,0.4,0.1,fd=11,fs=2.8)
ck(4.4,0.25,2.6,0.0,yaw=-3,fd=9,fs=2.8)
ck(6.0,1.5,2.9,-0.42,yaw=-10,pitch=0,lens=40,fd=1.8,fs=2.0)
ck(7.3,1.95,3.45,-0.52,yaw=-20,pitch=0,lens=38,fd=1.25,fs=2.0)
# film grain plane in front of camera
bpy.ops.mesh.primitive_plane_add(size=1); gp=bpy.context.object; gp.name='grain'; gp.parent=cam; gp.location=(0,0,-0.12); gp.scale=(0.2,0.12,1)
gm=bpy.data.materials.new('grain'); gm.use_nodes=True; N=gm.node_tree.nodes; L=gm.node_tree.links
for k in list(N): N.remove(k)
out=N.new('ShaderNodeOutputMaterial'); em=N.new('ShaderNodeEmission'); tr=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader')
nz=N.new('ShaderNodeTexNoise'); nz.noise_dimensions='4D'; nz.inputs['Scale'].default_value=2600; nz.inputs['Detail'].default_value=0
fc=nz.inputs['W'].driver_add('default_value'); fc.driver.expression='frame*0.731'
L.new(nz.outputs['Fac'],em.inputs['Color']); em.inputs['Strength'].default_value=1.0
mx.inputs[0].default_value=0.13; L.new(tr.outputs[0],mx.inputs[1]); L.new(em.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs[0])
gp.data.materials.append(gm); gp.visible_shadow=False
# render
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
def assemble(nfr, total, outname, mixname, clipname, clip_off):
    V=bpy.data.scenes.new('assemble'); V.render.fps=FPS; V.frame_start=1; V.frame_end=total
    V.render.resolution_x=1920; V.render.resolution_y=1080; V.render.resolution_percentage=100
    se=V.sequence_editor_create(); col=se.strips if hasattr(se,'strips') else se.sequences
    fr=sorted(f for f in os.listdir(os.path.join(D,'frV1')) if f.endswith('.jpg'))[:nfr]
    im=col.new_image('frames',os.path.join(D,'frV1',fr[0]),1,1)
    for f in fr[1:]: im.elements.append(f)
    st=nfr+1
    bg=col.new_movie('clipbg',os.path.join(D,clipname),2,st-clip_off); bg.frame_offset_start=clip_off
    bg.frame_final_end=total+1; bg.transform.scale_x=bg.transform.scale_y=2.7; bg.color_multiply=0.55
    bl=col.new_effect('blur','GAUSSIAN_BLUR',3,frame_start=st,length=total+1-st,input1=bg)
    bl.size_x=bl.size_y=45
    fg=col.new_movie('clipfg',os.path.join(D,clipname),4,st-clip_off); fg.frame_offset_start=clip_off; fg.frame_final_end=total+1
    fg.transform.scale_x=fg.transform.scale_y=1080/1280
    wc=col.new_effect('white','COLOR',5,frame_start=st,length=8); wc.color=(1,1,1); wc.blend_type='ALPHA_OVER'
    for f,v in [(st,1.0),(st+8,0.0)]: wc.blend_alpha=v; wc.keyframe_insert('blend_alpha',frame=f)
    col.new_sound('mix',os.path.join(D,mixname),6,1)
    o=V.render.image_settings
    try: o.media_type='VIDEO'
    except Exception: pass
    o.file_format='FFMPEG'; V.render.ffmpeg.format='MPEG4'; V.render.ffmpeg.codec='H264'; V.render.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
    V.render.ffmpeg.audio_codec='AAC'; V.render.ffmpeg.audio_bitrate=256; V.render.ffmpeg.audio_mixrate=48000
    V.render.filepath=os.path.join(D,outname); V.render.use_sequencer=True
    bpy.ops.render.render(animation=True,scene=V.name)
if mode=='anim':
    a,b=int(args[3]),int(args[4]); S.frame_start=a; S.frame_end=b
    R.filepath=os.path.join(D,'frV1','f'); bpy.ops.render.render(animation=True)
if mode in ('anim','assemble'):
    assemble(T(7.3)-1, 300, '102-block01.mp4', 'mixb1v2.wav', 'clip_33_48.mp4', 12)
