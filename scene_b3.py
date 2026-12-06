import bpy, math, sys, os
D=os.environ.get('KIT_DIR',os.path.join(os.path.expanduser('~'),'Downloads','blender-kit'))
args=globals().get('KIT_ARGS') or (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
mode=args[0] if args else 'still'
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; FPS=30; S.render.fps=FPS; S.frame_start=1; S.frame_end=180
def img(n): return bpy.data.images.load(os.path.join(D,n))
def mat(name,imgname,alpha=True,world_map=None,grow=False,rough=0.9,spec=0.15):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links
    bs=N['Principled BSDF']; bs.inputs['Roughness'].default_value=rough
    bs.inputs['Specular IOR Level'].default_value=spec
    tx=N.new('ShaderNodeTexImage'); tx.image=img(imgname); tx.interpolation='Cubic'
    if world_map:
        geo=N.new('ShaderNodeNewGeometry'); sep=N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'],sep.inputs[0])
        x0,w,y0,h=world_map
        mx=N.new('ShaderNodeMath'); mx.operation='MULTIPLY_ADD'; mx.inputs[1].default_value=1/w; mx.inputs[2].default_value=-x0/w; L.new(sep.outputs[0],mx.inputs[0])
        my=N.new('ShaderNodeMath'); my.operation='MULTIPLY_ADD'; my.inputs[1].default_value=1/h; my.inputs[2].default_value=-y0/h; L.new(sep.outputs[1],my.inputs[0])
        cmb=N.new('ShaderNodeCombineXYZ'); L.new(mx.outputs[0],cmb.inputs[0]); L.new(my.outputs[0],cmb.inputs[1]); L.new(cmb.outputs[0],tx.inputs[0])
    L.new(tx.outputs['Color'],bs.inputs['Base Color'])
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3.0; nz.inputs['Detail'].default_value=4
    tc=N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object' if False else 'Generated'],nz.inputs['Vector']) if False else None
    gpos=N.new('ShaderNodeNewGeometry'); L.new(gpos.outputs['Position'],nz.inputs['Vector'])
    nz2=N.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value=60; nz2.inputs['Detail'].default_value=2; L.new(gpos.outputs['Position'],nz2.inputs['Vector'])
    mx_=N.new('ShaderNodeMath'); mx_.operation='MULTIPLY_ADD'; mx_.inputs[1].default_value=0.12; L.new(nz2.outputs['Fac'],mx_.inputs[0]); L.new(nz.outputs['Fac'],mx_.inputs[2])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.35; bp.inputs['Distance'].default_value=0.004
    L.new(mx_.outputs[0],bp.inputs['Height']); L.new(bp.outputs['Normal'],bs.inputs['Normal'])
    a_out=tx.outputs['Alpha']
    if grow:
        geo=N.new('ShaderNodeNewGeometry'); sep=N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'],sep.inputs[0])
        v=N.new('ShaderNodeValue'); v.name='grow'; v.outputs[0].default_value=0
        lt=N.new('ShaderNodeMath'); lt.operation='LESS_THAN'; L.new(sep.outputs[1],lt.inputs[0]); L.new(v.outputs[0],lt.inputs[1])
        mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L.new(a_out,mu.inputs[0]); L.new(lt.outputs[0],mu.inputs[1]); a_out=mu.outputs[0]
    fade=N.new('ShaderNodeValue'); fade.name='fade'; fade.outputs[0].default_value=1
    mu2=N.new('ShaderNodeMath'); mu2.operation='MULTIPLY'; L.new(a_out,mu2.inputs[0]); L.new(fade.outputs[0],mu2.inputs[1])
    if alpha: L.new(mu2.outputs[0],bs.inputs['Alpha'])
    return m
def plane(name,x,y,z,w,h,m,anchor='c'):
    bpy.ops.mesh.primitive_plane_add(size=1); o=bpy.context.object; o.name=name
    o.scale=(w,h,1); bpy.ops.object.transform_apply(scale=True)
    if anchor=='b':
        for v in o.data.vertices: v.co.y+=h/2
    if anchor=='l':
        for v in o.data.vertices: v.co.x+=w/2
    o.location=(x,y,z); o.data.materials.append(m); return o

from mathutils import Vector
pm=mat('paper','paper3.jpg',alpha=False,rough=0.95,spec=0.1)
plane('paper',0.4,0.1,0,2.4,1.2,pm)
bpy.ops.object.empty_add(location=(0.3,0.05,0)); aim=bpy.context.object
bpy.ops.object.light_add(type='AREA',location=(-1.1,1.3,1.6)); k1=bpy.context.object; k1.data.energy=95; k1.data.size=0.8; k1.data.color=(1,0.95,0.86)
c=k1.constraints.new('TRACK_TO'); c.target=aim; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; bg=W.node_tree.nodes['Background']; bg.inputs[0].default_value=(1.0,0.975,0.93,1); bg.inputs[1].default_value=0.42
T=lambda s:1+round(s*FPS)
def keyval(m,node,f,v):
    n=m.node_tree.nodes[node]; n.outputs[0].default_value=v; n.outputs[0].keyframe_insert('default_value',frame=f)
# --- stamp ink + physical rubber stamp ---
SI=(0.0,0.0); SW,SH=0.17,0.17*380/1200
ink=plane('ink',SI[0],SI[1],0.0003,SW,SH,mat('ink','stamp_june.png',rough=0.85)); ink.rotation_euler[2]=math.radians(-3)

bpy.ops.object.empty_add(); st=bpy.context.object; st.name='stamp'
def box(name,sx,sy,sz,z,col,rough):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name=name; o.scale=(sx,sy,sz); bpy.ops.object.transform_apply(scale=True); o.location=(0,0,z)
    bv=o.modifiers.new('b','BEVEL'); bv.width=min(sx,sy,sz)*0.15; bv.segments=3
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=col; b.inputs['Roughness'].default_value=rough
    o.data.materials.append(m); o.parent=st; bpy.ops.object.shade_smooth(); return o
box('rubber',SW+0.006,SH+0.006,0.008,0.004,(0.25,0.03,0.03,1),0.7)
box('block',SW+0.012,SH+0.012,0.03,0.023,(0.45,0.26,0.12,1),0.45)
bpy.ops.mesh.primitive_cylinder_add(radius=0.014,depth=0.07,vertices=32); hn=bpy.context.object; hn.location=(0,0,0.073); hn.parent=st; hn.data.materials.append(bpy.data.materials['block']); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.024,segments=32,ring_count=16); kb=bpy.context.object; kb.location=(0,0,0.115); kb.scale=(1,1,0.8); kb.parent=st; kb.data.materials.append(bpy.data.materials['block']); bpy.ops.object.shade_smooth()
st.rotation_euler[2]=math.radians(-3)
REST=(0.335,-0.02,0.0)
for t,x,y,z,r in [(0,SI[0],SI[1],0.30,-3),(0.25,SI[0],SI[1],0.12,-3),(0.42,SI[0],SI[1],0.0,-3),(0.6,SI[0],SI[1],0.0,-3),(0.95,SI[0],SI[1],0.30,-3),(1.7,REST[0],REST[1],0.06,14),(2.0,REST[0],REST[1],0.0,14)]:
    st.location=(x,y,z); st.rotation_euler[2]=math.radians(r); st.keyframe_insert('location',frame=T(t)); st.keyframe_insert('rotation_euler',frame=T(t))
# --- printed tweet (used in block 3) peeking in at the right, red marker on it ---
TWX,TWY=0.765,0.04; PW=0.26; PH=PW*2200/2460
pt=plane('tweet',TWX,TWY,0.0004,PW,PH,mat('tweet','tweet_print.png',alpha=False,rough=0.8,spec=0.2)); pt.rotation_euler[2]=math.radians(-2)
yp=plane('year',0,0,0,PW*150/2460,PH*66/2200,mat('year','year2023.png',alpha=False,rough=0.8)); yp.parent=pt; yp.location=((1369.5/2460-0.5)*PW,(0.5-192/2200)*PH,0.0002)
for (tx_,ty_,r) in [(-0.11,0.105,35),(0.11,0.105,-35)]:
    tp=plane('tape',0,0,0,0.065,0.02,mat('tape','tape.png',rough=0.6,spec=0.3)); tp.parent=pt; tp.location=(tx_,ty_,0.0008); tp.rotation_euler[2]=math.radians(r)
bpy.ops.object.empty_add(); mk=bpy.context.object; mk.name='marker'
def cyl(name,r,dep,x,col,rough):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=dep,vertices=32); o=bpy.context.object; o.name=name
    o.rotation_euler=(0,math.radians(90),0); o.location=(x,0,0); o.parent=mk
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=col; b.inputs['Roughness'].default_value=rough
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
cyl('mk_body',0.0075,0.10,0.0,(0.92,0.92,0.9,1),0.35)
cyl('mk_cap',0.0082,0.045,0.07,(0.62,0.04,0.05,1),0.3)
cyl('mk_end',0.0072,0.008,-0.054,(0.62,0.04,0.05,1),0.3)
mk.location=(0.695,-0.035,0.0075); mk.rotation_euler[2]=math.radians(68)
# --- phone with the paused clip on screen ---
PX,PY=0.55,0.06; SWs,SHs=0.0675,0.12
bpy.ops.mesh.primitive_cube_add(size=1); ph=bpy.context.object; ph.scale=(SWs+0.008,SHs+0.02,0.008); bpy.ops.object.transform_apply(scale=True)
ph.location=(PX,PY,0.004); bv=ph.modifiers.new('b','BEVEL'); bv.width=0.006; bv.segments=6; bpy.ops.object.shade_smooth()
pm2=bpy.data.materials.new('phone'); pm2.use_nodes=True; b=pm2.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0.015,0.015,0.018,1); b.inputs['Roughness'].default_value=0.25; b.inputs['Metallic'].default_value=0.3
ph.data.materials.append(pm2)
scr=bpy.data.materials.new('screen'); scr.use_nodes=True; N=scr.node_tree.nodes; L=scr.node_tree.links
bs=N['Principled BSDF']; bs.inputs['Base Color'].default_value=(0,0,0,1); bs.inputs['Roughness'].default_value=0.06; bs.inputs['Specular IOR Level'].default_value=0.6
tx=N.new('ShaderNodeTexImage'); tx.image=img('phone_paused.png')
gv=N.new('ShaderNodeValue'); gv.name='green'; gv.outputs[0].default_value=0
mv=bpy.data.images.load(os.path.join(D,'clip_33_48.mp4')); mv.source='MOVIE'
tx2=N.new('ShaderNodeTexImage'); tx2.image=mv; iu=tx2.image_user; iu.frame_duration=1; iu.frame_start=1; iu.frame_offset=381; iu.use_auto_refresh=True; iu.use_cyclic=False
pv=N.new('ShaderNodeValue'); pv.name='play'; pv.outputs[0].default_value=0
mp=N.new('ShaderNodeMix'); mp.data_type='RGBA'; L.new(pv.outputs[0],mp.inputs['Factor']); L.new(tx.outputs['Color'],mp.inputs['A']); L.new(tx2.outputs['Color'],mp.inputs['B'])
mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(gv.outputs[0],mx.inputs['Factor']); L.new(mp.outputs['Result'],mx.inputs['A']); mx.inputs['B'].default_value=(0,1,0,1)
L.new(mx.outputs['Result'],bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value=1.0
sp=plane('screen',PX,PY,0.0085,SWs,SHs,scr)
ph.rotation_euler[2]=math.radians(-4); sp.rotation_euler[2]=math.radians(-4)
pv.outputs[0].default_value=1
rb=N.new('ShaderNodeRGBToBW'); L.new(mx.outputs['Result'],rb.inputs[0])
dv=N.new('ShaderNodeValue'); dv.name='desat'; dv.outputs[0].default_value=0
md=N.new('ShaderNodeMix'); md.data_type='RGBA'; L.new(dv.outputs[0],md.inputs['Factor']); L.new(mx.outputs['Result'],md.inputs['A']); L.new(rb.outputs[0],md.inputs['B'])
L.new(md.outputs['Result'],bs.inputs['Emission Color'])
dv.outputs[0].default_value=0.55

# red marker underline under CHALLENGE ACCEPTED, revealed left to right
UX=(675/2460-0.5)*PW; UY=(0.5-700/2200)*PH; UW=(1060-330)/2460*PW; UH=UW*120/1600
um=bpy.data.materials.new('under'); um.use_nodes=True; N2=um.node_tree.nodes; L2=um.node_tree.links; b2=N2['Principled BSDF']; b2.inputs['Roughness'].default_value=0.5
t2=N2.new('ShaderNodeTexImage'); t2.image=img('marker_stroke.png'); L2.new(t2.outputs['Color'],b2.inputs['Base Color'])
uvn=N2.new('ShaderNodeUVMap'); sx=N2.new('ShaderNodeSeparateXYZ'); L2.new(uvn.outputs['UV'],sx.inputs[0])
rv=N2.new('ShaderNodeValue'); rv.name='rv'; rv.outputs[0].default_value=0
lt=N2.new('ShaderNodeMath'); lt.operation='LESS_THAN'; L2.new(sx.outputs[0],lt.inputs[0]); L2.new(rv.outputs[0],lt.inputs[1])
mu=N2.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L2.new(t2.outputs['Alpha'],mu.inputs[0]); L2.new(lt.outputs[0],mu.inputs[1]); L2.new(mu.outputs[0],b2.inputs['Alpha'])
up=plane('under',0,0,0,UW,UH,um); up.parent=pt; up.location=(UX,UY,0.0003)
for f_,v_ in [(1,0),(T(5.04),0),(T(6.5),1.0)]: keyval(um,'rv',f_,v_)
# India flag sticker slaps down on "national pride"
fl=plane('flag',0,0,0,0.034,0.034*440/640,mat('flag','flag_india.png',alpha=False,rough=0.7)); fl.parent=pt
FLX,FLY=(1760/2460-0.5)*PW,(0.5-610/2200)*PH
for t_,z_,r_ in [(0,0.25,-30),(9.5,0.25,-30),(9.76,0.0010,-8),(11.0,0.0010,-8)]:
    fl.location=(FLX,FLY,z_); fl.rotation_euler=(0,0,math.radians(r_)); fl.keyframe_insert('location',frame=T(t_)); fl.keyframe_insert('rotation_euler',frame=T(t_))
for f_,h_ in [(1,True),(T(9.5),False)]:
    fl.hide_render=h_; fl.keyframe_insert('hide_render',frame=f_)
    for c_ in [fl]: pass
bpy.context.view_layer.update()
from mathutils import Vector
TC=pt.matrix_world@Vector((0,0.07,0)); UC=pt.matrix_world@Vector((UX,UY,0)); FC=pt.matrix_world@Vector((FLX*0.5,0.03,0))
for fc in (scr.node_tree.animation_data.action.fcurves if (scr.node_tree.animation_data and hasattr(scr.node_tree.animation_data.action,'fcurves')) else []):
    for k in fc.keyframe_points: k.interpolation='CONSTANT'
# --- camera ---
bpy.ops.object.camera_add(); cam=bpy.context.object; S.camera=cam; cam.data.lens=85; cam.data.dof.use_dof=True
def camkey(t,tx,ty,d,tilt,fs):
    f=T(t); a=math.radians(tilt)
    cam.location=(tx,ty-d*math.sin(a),d*math.cos(a)); cam.rotation_euler=(a,0,0)
    cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f)
    cam.data.dof.focus_distance=d; cam.data.dof.aperture_fstop=fs
    cam.data.dof.keyframe_insert('focus_distance',frame=f); cam.data.dof.keyframe_insert('aperture_fstop',frame=f)
for t,x,y,d,tl,fs in [(0,0.275,0.03,1.55,6,2.0),(1.7,TC.x,TC.y,0.72,12,2.4),(4.6,TC.x,TC.y,0.64,8,2.8),(6.6,UC.x,UC.y,0.42,4,3.2),(8.6,UC.x,UC.y+0.01,0.44,4,3.2),(9.6,FC.x,FC.y,0.62,8,2.8),(11.0,FC.x,FC.y,0.6,8,2.8)]:
    camkey(t,x,y,d,tl,fs)
try:
    cp=bpy.context.preferences.addons['cycles'].preferences; cp.compute_device_type='OPTIX'; cp.refresh_devices()
    for dv in cp.devices: dv.use=(dv.type=='OPTIX')
    GPU=any(dv.use for dv in cp.devices)
except Exception as e: GPU=False
R=S.render; R.engine='CYCLES'; S.cycles.device='GPU' if GPU else 'CPU'; S.cycles.denoiser='OPTIX' if GPU else 'OPENIMAGEDENOISE'; R.use_persistent_data=True; S.cycles.samples=int(args[1]) if len(args)>1 else 24
S.cycles.use_denoising=True; S.cycles.max_bounces=4; S.cycles.diffuse_bounces=2; S.cycles.glossy_bounces=1; S.cycles.transparent_max_bounces=6
R.resolution_x=1920; R.resolution_y=1080; R.resolution_percentage=int(args[2]) if len(args)>2 else 100
R.use_motion_blur=True; R.motion_blur_shutter=0.5
S.view_settings.view_transform='Standard'; S.view_settings.look='None'; S.view_settings.exposure=0.12
S.view_settings.use_curve_mapping=True; cm=S.view_settings.curve_mapping; c0=cm.curves[3]
c0.points[0].location=(0,0.0); c0.points[1].location=(1,1); c0.points.new(0.25,0.215); c0.points.new(0.75,0.79); cm.update()
cm.white_level=(1.0,0.985,0.95)
R.image_settings.file_format='JPEG'; R.image_settings.quality=94
if mode=='green':
    scr.node_tree.nodes['green'].outputs[0].default_value=1
    S.frame_set(T(float(args[3]))); R.use_motion_blur=False; R.filepath=os.path.join(D,'b1_green.png'); R.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True)
elif mode=='still':
    for s in [float(x) for x in args[3].split(',')]:
        S.frame_set(T(s)); R.filepath=os.path.join(D,f'still_{s}.jpg'); bpy.ops.render.render(write_still=True)
else:
    a,b=int(args[3]),int(args[4]); S.frame_start=a; S.frame_end=b
    R.filepath=os.path.join(D,'frB3','f'); bpy.ops.render.render(animation=True)
    # --- assemble mp4 with sound ---
    V=bpy.data.scenes.new('assemble'); V.render.fps=FPS; V.frame_start=1; V.frame_end=b
    V.render.resolution_x=1920; V.render.resolution_y=1080; V.render.resolution_percentage=100
    se=V.sequence_editor_create(); col=se.strips if hasattr(se,'strips') else se.sequences
    fr=sorted(f for f in os.listdir(os.path.join(D,'frB3')) if f.endswith('.jpg'))
    im=col.new_image('frames',os.path.join(D,'frB3',fr[0]),1,1)
    for f in fr[1:]: im.elements.append(f)
    col.new_sound('mix',os.path.join(D,'mixb3.wav'),2,1)
    o=V.render.image_settings
    try: o.media_type='VIDEO'
    except Exception: pass
    o.file_format='FFMPEG'; V.render.ffmpeg.format='MPEG4'; V.render.ffmpeg.codec='H264'; V.render.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
    V.render.ffmpeg.audio_codec='AAC'; V.render.ffmpeg.audio_bitrate=256; V.render.ffmpeg.audio_mixrate=48000
    V.render.filepath=os.path.join(D,'102-block01.mp4'); V.render.use_sequencer=True
    bpy.context.window_manager.windows and None
    with bpy.context.temp_override(scene=V) if hasattr(bpy.context,'temp_override') else open(os.devnull) as _: bpy.ops.render.render(animation=True,scene=V.name)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D,'frB3.blend'))
