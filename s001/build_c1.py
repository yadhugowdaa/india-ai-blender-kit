# S001 chunk 1 builder (0-10.7 s). Run inside Blender 5.3. Builds scene "S001_C1" and optionally renders.
import bpy, os, math, random
from mathutils import Vector
BASE=os.path.join(os.path.expanduser('~'),'OneDrive','Desktop','Sokratesgonemad','S001 brain vs AI')
IMG=os.path.join(BASE,'images'); SFX=os.path.join(BASE,'sfx'); FONTS=os.path.join(BASE,'fonts')
MUSIC=os.path.join(os.path.expanduser('~'),'Downloads','Your brain vs AI. Not even close.AI needs a whole power plant to run. Your brain does it on abou (1).mp4')
FPS=30; END=int(10.7*FPS)+1
def F(t): return int(round(t*FPS))+1
random.seed(7)
# ---------- scene ----------
for s in list(bpy.data.scenes):
    if s.name.startswith('S001_C1'): bpy.data.scenes.remove(s)
sc=bpy.data.scenes.new('S001_C1'); bpy.context.window.scene=sc
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.fps=FPS
sc.frame_start=1; sc.frame_end=END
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
# ---------- shots ----------
P=lambda n: os.path.join(IMG,n)
m_spark=img_mat('m_spark',P('01_spark.png'),True,flow=(0.025,0.0,8,0.5)); spark=plane('spark',m_spark,0)
m_chip=img_mat('m_chip',P('02_chip.png'),True); chip=plane('chip',m_chip,0.5)
m_flame=img_mat('m_flame',P('03_flame.png'),flow=(0.045,0.0,5,0.6)); flame=plane('flame',m_flame,1)
m_plant=img_mat('m_plant',P('04_plant.png'),flow=(0.04,0.55,4,0.25)); plant=plane('plant',m_plant,2)
m_burg=img_mat('m_burger',P('05_burger_brain.png'),True,flow=(0.03,0.45,6,0.5)); burg=plane('burger',m_burg,3)
m_gal=img_mat('m_galaxy',P('06_galaxy_brain.png')); gal=plane('galaxy',m_gal,4)
# spark: drift to centre + push in (spark sits lower-left in the source image)
def spk(t,T,s): kloc(spark,F(t),loc=(T[0]+0.15*s,T[1]-0.03*s,0),scale=s)
spk(0,(-5.5,1.5),2.0); spk(1.0,(0,-1.2),3.5); spk(1.5,(-0.2,-1.4),3.5); spk(1.8,(-2.2,-2.2),3.2); spk(2.6,(-2.5,-2.4),3.8)
key_opacity(m_spark,[(F(0),1),(F(2.55),1),(F(2.65),0)])
# chip: small at top from 1.5
kloc(chip,F(1.5),loc=(6.5,-2.2,0.5),scale=0.5); kloc(chip,F(1.8),loc=(2.3,-2.2,0.5),scale=0.5); kloc(chip,F(2.6),loc=(2.4,-2.3,0.5),scale=0.56)
key_opacity(m_chip,[(F(1.45),0),(F(1.5),1),(F(2.55),1),(F(2.65),0)])
# flame: burst 2.6, push up into smoke 3.0-3.4
kloc(flame,F(2.6),loc=(0,0,1),scale=1.25); kloc(flame,F(3.0),loc=(0,-1.0,1),scale=1.35); kloc(flame,F(3.4),loc=(0,-9,1),scale=2.4)
key_opacity(m_flame,[(F(2.55),0),(F(2.6),1),(F(3.25),1),(F(3.45),0)])
m_flame.node_tree.nodes['bright'].outputs[0].default_value=0.5
# plant: enter from steam (top) and tilt down 3.3-5.0, then zoom into red light 5.0-5.4
# red light sits at ~ (0.67, 0.60) of the image (u,v) -> plane coords x=(0.67-0.5)*9=1.53, y=(0.60-0.5)*16=1.6
kloc(plant,F(3.25),loc=(0,-7,2),scale=1.9); kloc(plant,F(3.8),loc=(0,-2.5,2),scale=1.25); kloc(plant,F(4.95),loc=(0,-1.2,2),scale=1.02)
kloc(plant,F(5.35),loc=(-1.53*9,-1.6*9,2),scale=9.0)
key_opacity(m_plant,[(F(3.2),0),(F(3.4),1),(F(5.25),1),(F(5.4),0)])
# burger/brain: start tight on the brain (ember) then pull out to reveal burger at 5.8
kloc(burg,F(5.2),loc=(0,-14,3),scale=4.0); kloc(burg,F(5.8),loc=(0,-3.6,3),scale=0.55); kloc(burg,F(7.2),loc=(0,-3.55,3),scale=0.57)
kloc(burg,F(7.4),rotz=0); kloc(burg,F(7.45),rotz=0)
key_opacity(m_burg,[(F(5.2),0),(F(5.35),1),(F(7.2),1),(F(7.38),0)]); kloc(burg,F(7.45),scale=2.4)
burg.rotation_euler.z=0; burg.keyframe_insert('rotation_euler',index=2,frame=F(7.0)); burg.rotation_euler.z=-2.5; burg.keyframe_insert('rotation_euler',index=2,frame=F(7.45))
# galaxy: spin in and settle, slow push
gal.rotation_euler.z=2.8; gal.keyframe_insert('rotation_euler',index=2,frame=F(7.2)); gal.rotation_euler.z=0; gal.keyframe_insert('rotation_euler',index=2,frame=F(7.9))
kloc(gal,F(7.2),loc=(0,-1.5,4),scale=2.3); kloc(gal,F(7.9),loc=(0,-2.8,4),scale=1.0); kloc(gal,F(10.7),scale=1.1)
key_opacity(m_gal,[(F(7.2),0),(F(7.4),1),(F(10.7),1)])
# ---------- flash ----------
m_fl=color_mat('m_flash',(1,0.85,0.7),3.0); fl=plane('flash',m_fl,8,40,60)
BEATS=[1.5,2.6,3.3,4.4,5.0,5.8,6.1,6.9,7.2,8.1,8.5,9.4]
pairs=[(1,0)]
for t in BEATS: pairs+= [(F(t)-1,0),(F(t),0.55),(F(t)+3,0)]
key_opacity(m_fl,pairs)
# ---------- text ----------
def font(n,fallback=None):
    p=os.path.join(FONTS,n)
    if os.path.exists(p): return bpy.data.fonts.load(p,check_existing=True)
    return bpy.data.fonts.load(fallback,check_existing=True) if fallback else None
F_HEAT=font('Anton-Regular.ttf'); F_REB=font('RozhaOne-Regular.ttf'); F_AI=bpy.data.fonts.load(r'C:\Windows\Fonts\bahnschrift.ttf',check_existing=True)
HEAT=(1.0,0.55,0.12); HEAT_CORE=(1.0,0.82,0.45); RED=(0.85,0.02,0.01); ICE=(0.45,0.85,1.0); WHITE=(1,1,1)
def txt(name,body,fnt,rgb,size,y,t_in,t_out,z=10,glow=True,sx=1.0,pop=True,strength=1.6):
    y=y-1.3
    cu=bpy.data.curves.new(name,'FONT'); cu.body=body; cu.font=fnt; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.size=size
    o=link(bpy.data.objects.new(name,cu)); o.location=(0,y,z); o.scale=(sx,1,1); o.parent=rig
    m=color_mat('m_'+name,rgb,strength); o.data.materials.append(m)
    key_opacity(m,[(F(t_in)-1,0),(F(t_in),1),(F(t_out)-1,1),(F(t_out),0)])
    if pop:
        o.scale=(sx*1.15,1.15,1); o.keyframe_insert('scale',frame=F(t_in)); o.scale=(sx,1,1); o.keyframe_insert('scale',frame=F(t_in)+4)
    if glow:
        g=link(bpy.data.objects.new(name+'_glow',cu.copy())); g.parent=rig; g.location=(0.05,y-0.09,z-0.2); g.scale=(sx,1,1)
        gm=color_mat('m_'+name+'_glow',(0,0,0),0.0); g.data.materials.clear(); g.data.materials.append(gm); g.data.extrude=0; g.data.offset=0.035
        key_opacity(gm,[(F(t_in)-1,0),(F(t_in)+3,0.92),(F(t_out)-1,0.92),(F(t_out),0)])
    return o
txt('t_yourbrain','YOUR BRAIN',F_HEAT,HEAT_CORE,1.35,6.1,0.25,2.6)
txt('t_vsai_vs','VS',F_HEAT,WHITE,0.7,5.05,1.5,2.6)
txt('t_vsai_ai','AI.',F_AI,ICE,1.35,4.1,1.5,2.6)
txt('t_close','IT\'S NOT\nEVEN CLOSE.',F_REB,RED,1.7,5.0,2.6,3.45,sx=0.82,strength=1.1)
txt('t_aineeds','AI NEEDS A',F_AI,WHITE,0.75,6.3,3.4,7.2)
txt('t_plant','NUCLEAR POWER PLANT.',F_AI,ICE,0.85,5.3,3.4,7.2)
txt('t_yb2','YOUR BRAIN?',F_HEAT,HEAT_CORE,1.0,3.9,5.2,7.2)
txt('t_burger','ONE BURGER.',F_HEAT,HEAT,1.45,2.65,5.8,7.2,strength=2.0)
txt('t_has','YOUR BRAIN HAS',F_HEAT,WHITE,0.75,6.4,7.45,10.71)
txt('t_100t','100 TRILLION',F_HEAT,HEAT,1.5,5.2,7.45,10.71,strength=2.0)
txt('t_conn','CONNECTIONS.',F_HEAT,HEAT_CORE,0.95,4.0,7.45,10.71)
txt('t_stars','MORE THAN ALL THE STARS\nIN OUR GALAXY.',F_HEAT,WHITE,0.62,2.6,8.5,10.71)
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
    f=F(t); amp=0.45 if t in (2.6,5.8,8.1) else 0.3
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
for path,t,vol in [(S('c1_spark_ignite'),0.15,0.8),(S('sfx01_zap'),1.5,0.6),(S('sfx09_ice_freeze'),1.55,0.35),
    (S('c1_fire_burst'),2.55,0.85),(S('c1_fire_burning'),2.6,0.55),(S('c1_fire_burning'),5.2,0.4),(S('c1_fire_burning'),0.0,0.18),(S('c1_sub_impact'),2.6,0.9),(S('c1_swirl_whoosh'),3.15,0.45),(S('sfx02_plant_hum'),3.4,0.6),
    (S('c1_sub_impact'),4.4,0.6),(S('sfx03_glow_pop'),5.0,0.7),(S('c1_sub_impact'),5.8,0.95),(S('sfx05_weight_thud'),5.8,0.6),
    (S('c1_sub_impact'),6.1,0.4),(S('c1_sub_impact'),6.9,0.4),(S('c1_swirl_whoosh'),7.1,0.8),(S('sfx04_galaxy_sparkle'),7.5,0.6),
    (S('c1_sub_impact'),8.1,0.8),(S('c1_sub_impact'),8.5,0.6),(S('c1_sub_impact'),9.4,0.6),(S('sfx04_galaxy_sparkle'),9.4,0.4)]:
    snd(path,t,ch,vol); ch=2+((ch-1)%6)
# ---------- output ----------
r=sc.render
try: r.image_settings.media_type='VIDEO'
except Exception: pass
r.image_settings.file_format='FFMPEG'
r.ffmpeg.format='MPEG4'; r.ffmpeg.codec='H264'; r.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
r.ffmpeg.audio_codec='AAC'; r.ffmpeg.audio_bitrate=256; r.ffmpeg.audio_mixrate=48000
r.filepath=os.path.join(BASE,'renders','S001-chunk1-v7.mp4')
os.makedirs(os.path.join(BASE,'renders'),exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE,'S001_chunk1.blend'),copy=True)
