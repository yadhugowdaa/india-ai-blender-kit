import bpy, math, sys, os
D=os.path.dirname(os.path.abspath(__file__))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'still'
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; FPS=30; S.render.fps=FPS; S.frame_start=1; S.frame_end=375
T=lambda s:1+round(s*FPS)
FREEZE=290   # last clip frame (clip 45.7 s, "hopeless")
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
SW=FREEZE+2   # swap frame, hidden under the flash
# ---- live hall + clip (continues Block 1's last frame) ----
hall,hm=card('hall','hall.png',0,3.0,0,4.856,alpha=False,strength=0.5); vis(hall,hide_from=SW)
em=hm.node_tree.nodes['Emission'].inputs['Strength']
for t,a in [(1.2,0.85),(3.0,0.75),(5.4,0.9),(7.7,0.8)]:
    f=T(t)
    for ff,v in [(f-1,0.5),(f,a),(f+2,0.62),(f+6,0.5)]: em.default_value=v; em.keyframe_insert('default_value',frame=ff)
fl=[]
for i,(x,z) in enumerate([(-1.85,0.25),(1.9,0.1),(-1.6,-0.35),(1.7,0.45)]):
    o,m=card(f'fl{i}','flash.png',x,2.9,z,0.45); m.node_tree.nodes['Emission'].inputs['Strength'].default_value=3
    o.hide_render=True; o.keyframe_insert('hide_render',frame=1); fl.append(o)
for o,t in zip(fl,[1.2,3.0,5.4,7.7]):
    f=T(t); o.hide_render=False; o.keyframe_insert('hide_render',frame=f); o.hide_render=True; o.keyframe_insert('hide_render',frame=f+2)
cim=bpy.data.images.load(os.path.join(D,'clipb2','c0001.jpg')); cim.source='SEQUENCE'
cm=mat('clip',cim,alpha=False,grain=True,seq=True); clip=plane('clip',1.125,2.0,0,0,0,cm)
gr=cm.node_tree.nodes['grain'].inputs['Factor']; sat=cm.node_tree.nodes['hs'].inputs['Saturation']
for ff,v in [(1,0.0),(FREEZE,0.0),(SW,1.0)]: gr.default_value=v; gr.keyframe_insert('default_value',frame=ff)
for ff,v in [(1,1.0),(FREEZE,1.0),(SW,0.62)]: sat.default_value=v; sat.keyframe_insert('default_value',frame=ff)
# ---- paper world (appears under the flash) ----
paper,_=card('paper','paper3.jpg',0.9,0.04,0,4.0,alpha=False); vis(paper,show_from=SW)
wm=mat('white',img('flash.png'),alpha=False,grain=True); n=wm.node_tree.nodes
for l in list(wm.node_tree.links):
    if l.to_node==n['hs'] and l.to_socket.name=='Color': wm.node_tree.links.remove(l)
n['hs'].inputs['Color'].default_value=(0.93,0.91,0.86,1)
border=plane('border',1.125+0.09,2.0+0.09,0,0.002,-0.012,wm); vis(border,show_from=SW)
psh,_=card('pshadow','shadow.png',0.06,0.02,-0.07,2.4); psh.scale=(1.42/2.4,1,1); vis(psh,show_from=SW)
cut,_=card('cutting','bt_cutting.png',1.98,0.008,0.06,2.3); vis(cut,show_from=SW)
cut.rotation_euler=(math.radians(90),math.radians(-1.8),0)
csh,_=card('cshadow','shadow.png',2.03,0.03,-0.0,2.6); csh.scale=(1.04,1,1); vis(csh,show_from=SW)
# red marker underline under 'hopeless' (cutting px 670-945, y 342)
cw=2.3*1922/1856
u0,u1,vy=670/1922,948/1922,344/1856
ul,um=card('underline','marker_stroke.png',0,0,0,0.11)
ul.scale=((u1-u0)*cw/ (0.11*1600/120),1,1); ul.parent=cut; ul.matrix_parent_inverse.identity()
ul.rotation_euler=(0,0,0); ul.location=(((u0+u1)/2-0.5)*cw,(0.5-vy)*2.3,0.004)
N=um.node_tree.nodes; Lk=um.node_tree.links
tc2=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); Lk.new(tc2.outputs['Generated'],sx.inputs[0])
rv=N.new('ShaderNodeValue'); rv.name='reveal'; sub=N.new('ShaderNodeMath'); sub.operation='SUBTRACT'; Lk.new(rv.outputs[0],sub.inputs[0]); Lk.new(sx.outputs['X'],sub.inputs[1])
cl=N.new('ShaderNodeMath'); cl.operation='MULTIPLY'; cl.use_clamp=True; cl.inputs[1].default_value=60; Lk.new(sub.outputs[0],cl.inputs[0])
ma=N.new('ShaderNodeMath'); ma.operation='MULTIPLY'; Lk.new(N['tex'].outputs['Alpha'],ma.inputs[0]); Lk.new(cl.outputs[0],ma.inputs[1])
Lk.new(ma.outputs[0],N['Mix Shader'].inputs[0])
for ff,v in [(1,-0.05),(T(11.15),-0.05),(T(11.6),1.05)]: rv.outputs[0].default_value=v; rv.outputs[0].keyframe_insert('default_value',frame=ff)
vis(ul,show_from=SW)
# the frozen frame settles into a slightly tilted print
for o in (clip,border):
    for ff,r in [(SW,0.0),(T(10.9),-3.0)]:
        o.rotation_euler=(math.radians(90),math.radians(r),0); o.keyframe_insert('rotation_euler',frame=ff)
# ---- flash + exposure ----
vs=S.view_settings; vs.view_transform='Standard'; vs.exposure=0; vs.keyframe_insert('exposure',frame=1)
for ff,v in [(FREEZE,0),(FREEZE+1,2.2),(SW,2.6),(SW+3,0.6),(SW+8,0)]: vs.exposure=v; vs.keyframe_insert('exposure',frame=ff)
# ---- camera ----
bpy.ops.object.camera_add(); cam=bpy.context.object; S.camera=cam; cam.data.lens=35; cam.data.sensor_width=36
def ck(t,x,y,z,yaw=0,f=None):
    fr=f if f else T(t); cam.location=(x,y,z); cam.rotation_euler=(math.radians(90),0,math.radians(yaw))
    cam.keyframe_insert('location',frame=fr); cam.keyframe_insert('rotation_euler',frame=fr)
ck(0,0,-3.457,0)
ck(0,0,-3.22,0.01,f=FREEZE)
ck(0,0,-3.22,0.01,f=SW+2)
ck(12.0,0.98,-5.25,0.04)
ck(12.5,0.99,-5.3,0.04)
for c in cam.animation_data.action.fcurves if hasattr(cam.animation_data.action,'fcurves') else []:
    for k in c.keyframe_points: k.interpolation='BEZIER'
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
    V=bpy.data.scenes.new('assemble'); V.render.fps=FPS; V.frame_start=1; V.frame_end=nfr
    V.render.resolution_x=1920; V.render.resolution_y=1080; V.render.resolution_percentage=100
    se=V.sequence_editor_create(); col=se.strips if hasattr(se,'strips') else se.sequences
    fr=sorted(f for f in os.listdir(os.path.join(D,'frB2')) if f.endswith('.jpg'))[:nfr]
    im=col.new_image('frames',os.path.join(D,'frB2',fr[0]),1,1)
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
    R.filepath=os.path.join(D,'frB2','f'); bpy.ops.render.render(animation=True)
if mode in ('anim','assemble'):
    assemble(375,'102-block02.mp4','mixb2v2.wav')
