# S001 chunk 2 builder (10.7-22.3 s). Run inside Blender 5.3. Builds scene "S001_C2" and optionally renders.
import bpy, os, math, random
from mathutils import Vector
BASE=os.path.join(os.path.expanduser('~'),'OneDrive','Desktop','Sokratesgonemad','S001 brain vs AI')
IMG=os.path.join(BASE,'images'); SFX=os.path.join(BASE,'sfx'); FONTS=os.path.join(BASE,'fonts')
MUSIC=os.path.join(os.path.expanduser('~'),'Downloads','Your brain vs AI. Not even close.AI needs a whole power plant to run. Your brain does it on abou (1).mp4')
FPS=30; START=int(10.7*FPS)+1; END=int(22.3*FPS)+1
def F(t): return int(round(t*FPS))+1
random.seed(7)
# ---------- scene ----------
for s in list(bpy.data.scenes):
    if s.name.startswith('S001_C2'): bpy.data.scenes.remove(s)
sc=bpy.data.scenes.new('S001_C2'); bpy.context.window.scene=sc
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.fps=FPS
sc.frame_start=START; sc.frame_end=END
sc.render.engine='BLENDER_EEVEE'
try:
    sc.eevee.taa_render_samples=16
    sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=0.4
except Exception: pass
sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('S001_black'); w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1); sc.world=w
col=sc.collection
def link(o): col.objects.link(o); return o
# camera
cd=bpy.data.cameras.new('cam'); cd.type='ORTHO'; cd.ortho_scale=16
cam=link(bpy.data.objects.new('cam',cd)); cam.location=(0,0,30); sc.camera=cam
rig=link(bpy.data.objects.new('shake',None)); cam.parent=rig
# ---------- materials ----------
def img_mat(name,path,key_black=False,flow=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial'); tex=nt.nodes.new('ShaderNodeTexImage')
    if os.path.exists(path): tex.image=bpy.data.images.load(path,check_existing=True)
    em=nt.nodes.new('ShaderNodeEmission'); nt.links.new(tex.outputs[0],em.inputs[0])
    if flow:
        amt,mv,sc_,spd=flow
        tc=nt.nodes.new('ShaderNodeTexCoord'); sep=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['UV'],sep.inputs[0])
        tm=nt.nodes.new('ShaderNodeValue'); tm.name='time'
        tm.outputs[0].default_value=0; tm.outputs[0].keyframe_insert('default_value',frame=1)
        tm.outputs[0].default_value=12*spd; tm.outputs[0].keyframe_insert('default_value',frame=361)
        try:
            for fc in m.node_tree.animation_data.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation='LINEAR'
        except Exception: pass
        sub=nt.nodes.new('ShaderNodeMath'); sub.operation='SUBTRACT'; nt.links.new(sep.outputs[1],sub.inputs[0]); nt.links.new(tm.outputs[0],sub.inputs[1])
        cmb=nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(sep.outputs[0],cmb.inputs[0]); nt.links.new(sub.outputs[0],cmb.inputs[1])
        nz=nt.nodes.new('ShaderNodeTexNoise'); nz.noise_dimensions='4D'; nz.inputs['Scale'].default_value=sc_; nz.inputs['Detail'].default_value=3
        nt.links.new(cmb.outputs[0],nz.inputs['Vector']); nt.links.new(tm.outputs[0],nz.inputs['W'])
        cen=nt.nodes.new('ShaderNodeVectorMath'); cen.operation='SUBTRACT'; cen.inputs[1].default_value=(0.5,0.5,0.5)
        nt.links.new(nz.outputs['Color'],cen.inputs[0])
        mk=nt.nodes.new('ShaderNodeMapRange'); mk.inputs[1].default_value=mv; mk.inputs[2].default_value=mv+0.2
        nt.links.new(sep.outputs[1],mk.inputs[0])
        am=nt.nodes.new('ShaderNodeMath'); am.operation='MULTIPLY'; am.inputs[1].default_value=amt; nt.links.new(mk.outputs[0],am.inputs[0])
        sca=nt.nodes.new('ShaderNodeVectorMath'); sca.operation='SCALE'; nt.links.new(cen.outputs[0],sca.inputs[0]); nt.links.new(am.outputs[0],sca.inputs['Scale'])
        add=nt.nodes.new('ShaderNodeVectorMath'); add.operation='ADD'; nt.links.new(tc.outputs['UV'],add.inputs[0]); nt.links.new(sca.outputs[0],add.inputs[1])
        nt.links.new(add.outputs[0],tex.inputs['Vector']); tex.extension='EXTEND'
    mul=nt.nodes.new('ShaderNodeValue'); mul.name='bright'; mul.outputs[0].default_value=1.0
    nt.links.new(mul.outputs[0],em.inputs[1])
    tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mix=nt.nodes.new('ShaderNodeMixShader')
    fac=nt.nodes.new('ShaderNodeMath'); fac.operation='MULTIPLY'; fac.name='alpha'
    op=nt.nodes.new('ShaderNodeValue'); op.name='opacity'; op.outputs[0].default_value=1.0
    if key_black:
        bw=nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(tex.outputs[0],bw.inputs[0])
        k=nt.nodes.new('ShaderNodeMapRange'); k.inputs[1].default_value=0.02; k.inputs[2].default_value=0.25
        nt.links.new(bw.outputs[0],k.inputs[0]); nt.links.new(k.outputs[0],fac.inputs[0])
    else: fac.inputs[0].default_value=1.0
    nt.links.new(op.outputs[0],fac.inputs[1])
    nt.links.new(fac.outputs[0],mix.inputs[0]); nt.links.new(tr.outputs[0],mix.inputs[1]); nt.links.new(em.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],out.inputs[0])
    m.blend_method='BLEND' if hasattr(m,'blend_method') else None
    try: m.surface_render_method='BLENDED'
    except Exception: pass
    return m
def color_mat(name,rgb,strength=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(*rgb,1); em.inputs[1].default_value=strength
    tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mix=nt.nodes.new('ShaderNodeMixShader')
    op=nt.nodes.new('ShaderNodeValue'); op.name='opacity'; op.outputs[0].default_value=1.0
    nt.links.new(op.outputs[0],mix.inputs[0]); nt.links.new(tr.outputs[0],mix.inputs[1]); nt.links.new(em.outputs[0],mix.inputs[2]); nt.links.new(mix.outputs[0],out.inputs[0])
    try: m.surface_render_method='BLENDED'
    except Exception: pass
    return m
def key_opacity(m,pairs):
    v=m.node_tree.nodes['opacity'].outputs[0]
    for f,a in pairs: v.default_value=a; v.keyframe_insert('default_value',frame=f)
def plane(name,mat,z,w=9.0,h=16.0):
    me=bpy.data.meshes.new(name); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)])
    me.uv_layers.new(); 
    for i,uv in enumerate([(0,0),(1,0),(1,1),(0,1)]): me.uv_layers[0].data[i].uv=uv
    o=link(bpy.data.objects.new(name,me)); o.location.z=z; o.data.materials.append(mat); return o
def kloc(o,f,loc=None,scale=None,rotz=None,interp='BEZIER'):
    if loc is not None: o.location=loc; o.keyframe_insert('location',frame=f)
    if scale is not None: o.scale=(scale,scale,1); o.keyframe_insert('scale',frame=f)
    if rotz is not None: o.rotation_euler.z=rotz; o.keyframe_insert('rotation_euler',index=2,frame=f)

# ---------- shots (absolute reel time) ----------
P=lambda n: os.path.join(IMG,n)
def zoom_to(o,t,p,P_,s_,rot=None):
    # keep image point p (plane coords at scale 1) at screen point P_ with scale s_
    kloc(o,F(t),loc=(P_[0]-s_*p[0],P_[1]-s_*p[1],o.location.z),scale=s_,rotz=rot)
m_sc=img_mat('m_scale',P('07_scale.png'),flow=(0.03,0.3,6,0.5)); scl=plane('scale',m_sc,0)
m_ma=img_mat('m_macro',P('08_macro.png'),flow=(0.012,0.0,3,0.2)); mac=plane('macro',m_ma,1)
m_cu=img_mat('m_cube',P('09_datacube.png'),True,flow=(0.015,0.0,8,0.4)); cub=plane('cube',m_cu,2)
m_to=img_mat('m_tower',P('10_tower.png')); tow=plane('tower',m_to,3)
m_wi=img_mat('m_wire',P('11_wire.png'),flow=(0.02,0.0,6,0.5)); wir=plane('wire',m_wi,4)
m_e1=img_mat('m_earth1',P('12_earth1.png')); e1=plane('earth1',m_e1,5)
m_e4=img_mat('m_earth4',P('13_earth4.png')); e4=plane('earth4',m_e4,6)
BR=(-0.3,0.0)
# scale: start tight on brain (continues from galaxy brain), pull out on 11.25 thud, push into brain 12.1-12.5
zoom_to(scl,10.7,BR,(0,-1.5),1.7); zoom_to(scl,11.25,BR,BR,1.0); zoom_to(scl,12.05,BR,BR,1.06); zoom_to(scl,12.5,BR,(0,-1),4.0)
key_opacity(m_sc,[(F(10.7),1),(F(12.4),1),(F(12.55),0)])
# macro: settle, then slow-then-fast dive into the tiny hot point
HP=(0.0,-4.1)
zoom_to(mac,12.4,HP,HP,1.6); zoom_to(mac,13.0,HP,HP,1.0); zoom_to(mac,14.6,HP,(0,-3.5),1.6); zoom_to(mac,15.8,HP,(0,-2.5),14.0)
key_opacity(m_ma,[(F(12.4),0),(F(12.55),1),(F(15.7),1),(F(15.82),0)])
# hot-point glow pulse on the macro
gp=color_mat('m_hot',(1,0.8,0.5),6.0); hot=plane('hot',gp,1.5,0.25,0.25); hot.parent=mac; hot.location=(HP[0],HP[1],0.05)
key_opacity(gp,[(F(12.5),0),(F(13.2),0),(F(13.5),0.9),(F(13.9),0.3),(F(14.3),0.9),(F(14.7),0.3),(F(15.1),1),(F(15.75),1),(F(15.82),0)])
# cube: burst out of the hot point on the kick
CU=(0.0,-2.0)
zoom_to(cub,15.8,CU,(0,-2.5),0.25,rot=0.6); zoom_to(cub,16.0,CU,CU,1.0,rot=0.0); zoom_to(cub,16.7,CU,CU,1.08,rot=0.0); zoom_to(cub,16.9,CU,CU,2.6,rot=-0.9)
key_opacity(m_cu,[(F(15.78),0),(F(15.82),1),(F(16.78),1),(F(16.9),0)])
# tower: tilt up from below, slow push, then dive into the ember 18.9-19.1
EM=(-3.3,-6.8)
kloc(tow,F(16.85),loc=(0,-7,3),scale=1.0); kloc(tow,F(17.15),loc=(0,0.3,3),scale=1.0); kloc(tow,F(18.85),loc=(0,0,3),scale=1.06)
zoom_to(tow,19.1,EM,(0,-3),6.0)
key_opacity(m_to,[(F(16.84),0),(F(16.9),1),(F(19.0),1),(F(19.12),0)])
# wire: from the ember straight into the burning brain, pull out, then whip-pan along the wire
WB=(2.0,-1.6)
zoom_to(wir,19.0,WB,(0,-2),3.0); zoom_to(wir,19.3,WB,WB,1.0)
kloc(wir,F(19.4),loc=(0,0,4),scale=1.0); kloc(wir,F(19.6),loc=(11,0,4),scale=1.1)
key_opacity(m_wi,[(F(19.0),0),(F(19.1),1),(F(19.5),1),(F(19.6),0)])
# earth x1..x3: comes in from the left, slow push and turn
kloc(e1,F(19.45),loc=(-10,0,5),scale=1.1,rotz=0.15); kloc(e1,F(19.6),loc=(0,0,5),scale=1.0,rotz=0.0); kloc(e1,F(21.2),loc=(0,0,5),scale=1.1,rotz=-0.05)
key_opacity(m_e1,[(F(19.45),0),(F(19.55),1),(F(21.15),1),(F(21.25),0)])
kloc(e4,F(21.2),loc=(0,0,6),scale=1.2,rotz=0.08); kloc(e4,F(21.45),loc=(0,0,6),scale=1.0,rotz=0.0); kloc(e4,F(22.3),scale=1.06)
key_opacity(m_e4,[(F(21.18),0),(F(21.22),1),(F(22.31),1)])
# ---------- flash ----------
m_fl=color_mat('m_flash',(1,0.85,0.7),3.0); fl=plane('flash',m_fl,8,40,60)
KICKS=[round(15.8+0.54*i,2) for i in range(13)]
CUTS=[11.25,12.5,15.8,16.88,19.1,19.58,21.2]
BEATS=sorted(set(CUTS+KICKS))
pairs=[(1,0)]
for t in BEATS:
    a=0.55 if t in CUTS else 0.22
    pairs+= [(F(t)-1,0),(F(t),a),(F(t)+3,0)]
key_opacity(m_fl,pairs)
# ---------- text ----------
def font(n,fallback=None):
    p=os.path.join(FONTS,n)
    if os.path.exists(p): return bpy.data.fonts.load(p,check_existing=True)
    return bpy.data.fonts.load(fallback,check_existing=True) if fallback else None
F_HEAT=font('Anton-Regular.ttf'); F_REB=font('RozhaOne-Regular.ttf'); F_AI=bpy.data.fonts.load(r'C:\Windows\Fonts\bahnschrift.ttf',check_existing=True)
HEAT=(1.0,0.55,0.12); HEAT_CORE=(1.0,0.82,0.45); RED=(0.85,0.02,0.01); ICE=(0.45,0.85,1.0); WHITE=(1,1,1)
def txt(name,body,fnt,rgb,size,y,t_in,t_out,z=10,glow=True,sx=1.0,pop=True,strength=1.6,x=0.0):
    y=y-1.3
    cu=bpy.data.curves.new(name,'FONT'); cu.body=body; cu.font=fnt; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.size=size
    o=link(bpy.data.objects.new(name,cu)); o.location=(x,y,z); o.scale=(sx,1,1); o.parent=rig
    m=color_mat('m_'+name,rgb,strength); o.data.materials.append(m)
    key_opacity(m,[(F(t_in)-1,0),(F(t_in),1),(F(t_out)-1,1),(F(t_out),0)])
    if pop:
        o.scale=(sx*1.15,1.15,1); o.keyframe_insert('scale',frame=F(t_in)); o.scale=(sx,1,1); o.keyframe_insert('scale',frame=F(t_in)+4)
    if glow:
        g=link(bpy.data.objects.new(name+'_glow',cu.copy())); g.parent=rig; g.location=(x+0.05,y-0.09,z-0.2); g.scale=(sx,1,1)
        gm=color_mat('m_'+name+'_glow',(0,0,0),0.0); g.data.materials.clear(); g.data.materials.append(gm); g.data.extrude=0; g.data.offset=0.035
        key_opacity(gm,[(F(t_in)-1,0),(F(t_in)+3,0.92),(F(t_out)-1,0.92),(F(t_out),0)])
    return o

txt('t_packed','ALL PACKED INTO',F_HEAT,WHITE,0.8,6.3,10.75,12.5)
txt('t_13','JUST 1.3 KG.',F_HEAT,HEAT,1.5,5.0,11.25,12.5,strength=2.0)
# reading on the scale panel (child of the scale plane)
cu=bpy.data.curves.new('t_panel','FONT'); cu.body='1.3 KG'; cu.font=F_AI; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.size=0.75
pn=link(bpy.data.objects.new('t_panel',cu)); pn.parent=scl; pn.location=(0.1,-5.1,0.05)
pm=color_mat('m_panel',(0.12,0.04,0.0),1.0); cu.materials.append(pm); key_opacity(pm,[(F(11.2),0),(F(11.25),1),(F(12.5),1),(F(12.55),0)])
txt('t_tiny','ONE TINY PIECE',F_HEAT,WHITE,0.85,6.3,12.5,19.1)
txt('t_ofyb','OF YOUR BRAIN',F_HEAT,HEAT_CORE,0.85,5.35,12.5,19.1)
txt('t_gb','= 1.4 MILLION GB.',F_HEAT,HEAT,1.35,4.1,15.8,19.1,strength=2.0)
txt('t_hd','HARD DRIVES',F_AI,ICE,0.5,-0.4,17.42,19.0,x=-1.9)
txt('t_tp','TINY PART OF BRAIN',F_HEAT,HEAT_CORE,0.45,-4.9,17.96,19.0,x=-1.6)
txt('t_wires','YOUR BRAIN\'S WIRES?',F_HEAT,HEAT_CORE,1.0,6.2,19.1,22.31)
txt('t_x1','×1',F_HEAT,HEAT,1.7,4.6,19.58,20.12,strength=2.0)
txt('t_x2','×2',F_HEAT,HEAT,1.7,4.6,20.12,20.66,strength=2.0)
txt('t_x3','×3',F_HEAT,HEAT,1.7,4.6,20.66,21.2,strength=2.0)
txt('t_4t','4 TIMES',F_HEAT,HEAT,1.5,4.8,21.2,22.31,strength=2.0)
txt('t_around','AROUND THE EARTH.',F_HEAT,WHITE,0.75,3.55,21.2,22.31)
# top dark gradient so text always reads
gm_=bpy.data.materials.new('m_topgrad'); gm_.use_nodes=True; nt=gm_.node_tree; nt.nodes.clear()
o_=nt.nodes.new('ShaderNodeOutputMaterial'); tc_=nt.nodes.new('ShaderNodeTexCoord'); sp_=nt.nodes.new('ShaderNodeSeparateXYZ')
mr_=nt.nodes.new('ShaderNodeMapRange'); mr_.inputs[1].default_value=0.0; mr_.inputs[2].default_value=0.75; mr_.inputs[3].default_value=0.0; mr_.inputs[4].default_value=0.7
tr_=nt.nodes.new('ShaderNodeBsdfTransparent'); em_=nt.nodes.new('ShaderNodeEmission'); em_.inputs[0].default_value=(0,0,0,1); mx_=nt.nodes.new('ShaderNodeMixShader')
nt.links.new(tc_.outputs['UV'],sp_.inputs[0]); nt.links.new(sp_.outputs[1],mr_.inputs[0]); nt.links.new(mr_.outputs[0],mx_.inputs[0])
nt.links.new(tr_.outputs[0],mx_.inputs[1]); nt.links.new(em_.outputs[0],mx_.inputs[2]); nt.links.new(mx_.outputs[0],o_.inputs[0])
try: gm_.surface_render_method='BLENDED'
except Exception: pass
tg=plane('topgrad',gm_,9.0,w=12,h=11); tg.parent=rig; tg.location=(0,2.4,9.0)
# ---------- shake ----------
rig.location=(0,0,0); rig.keyframe_insert('location',frame=1); rig.rotation_euler=(0,0,0); rig.keyframe_insert('rotation_euler',frame=1)
for t in BEATS+[0.25]:
    f=F(t); amp=0.45 if t in CUTS else 0.22
    for i,k in enumerate([1.0,-0.7,0.45,-0.25,0.1,0.0]):
        rig.location=(k*amp*random.choice([-1,1]),k*amp*random.choice([-1,1]),0)
        rig.rotation_euler=(0,0,k*0.02*random.choice([-1,1]))
        rig.keyframe_insert('location',frame=f+i); rig.keyframe_insert('rotation_euler',frame=f+i)
    rig.location=(0,0,0); rig.rotation_euler=(0,0,0)
    rig.keyframe_insert('location',frame=f-1); rig.keyframe_insert('rotation_euler',frame=f-1)
# ---------- audio ----------
se=sc.sequence_editor_create()
seqs=se.strips if hasattr(se,'strips') else se.sequences
def snd(path,t,ch,vol):
    if not os.path.exists(path): return None
    s=seqs.new_sound(os.path.basename(path)+str(t),path,ch,F(t)); s.volume=vol; return s
mus=snd(MUSIC,0,1,0.9)
if mus: mus.frame_final_end=END+1
S=lambda n: os.path.join(SFX,n+'.mp3')
ch=2
for path,t,vol in [(S('c1_fire_burning'),10.7,0.3),(S('sfx05_weight_thud'),11.25,0.8),(S('c1_sub_impact'),11.25,0.7),
    (S('c1_swirl_whoosh'),12.2,0.6),(S('sfx06_zoom_data'),14.2,0.6),(S('c1_sub_impact'),15.8,0.95),(S('sfx08_grid_ticks'),15.85,0.5),
    (S('c1_swirl_whoosh'),16.65,0.6),(S('c1_sub_impact'),16.88,0.8),(S('sfx02_plant_hum'),17.0,0.35),(S('sfx03_glow_pop'),17.96,0.5),
    (S('sfx01_zap'),19.1,0.7),(S('c1_fire_burning'),19.1,0.3),(S('c1_swirl_whoosh'),19.4,0.6),(S('sfx07_orbit'),19.58,0.6),
    (S('c1_sub_impact'),20.12,0.5),(S('c1_sub_impact'),20.66,0.5),(S('c1_sub_impact'),21.2,0.9),(S('sfx04_galaxy_sparkle'),21.2,0.5)]:
    snd(path,t,ch,vol); ch=2+((ch-1)%6)
# ---------- output ----------
r=sc.render
try: r.image_settings.media_type='VIDEO'
except Exception: pass
r.image_settings.file_format='FFMPEG'
r.ffmpeg.format='MPEG4'; r.ffmpeg.codec='H264'; r.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
r.ffmpeg.audio_codec='AAC'; r.ffmpeg.audio_bitrate=256; r.ffmpeg.audio_mixrate=48000
r.filepath=os.path.join(BASE,'renders','S001-chunk2-v1.mp4')
os.makedirs(os.path.join(BASE,'renders'),exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE,'S001_chunk2.blend'),copy=True)
