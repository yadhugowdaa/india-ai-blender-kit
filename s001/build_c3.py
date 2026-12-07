# S001 chunk 3 builder (22.3-36.2 s). Run inside Blender 5.3. Builds scene "S001_C3" and optionally renders.
import bpy, os, math, random
from mathutils import Vector
BASE=os.path.join(os.path.expanduser('~'),'OneDrive','Desktop','Sokratesgonemad','S001 brain vs AI')
IMG=os.path.join(BASE,'images'); SFX=os.path.join(BASE,'sfx'); FONTS=os.path.join(BASE,'fonts')
MUSIC=os.path.join(os.path.expanduser('~'),'Downloads','Your brain vs AI. Not even close.AI needs a whole power plant to run. Your brain does it on abou (1).mp4')
FPS=30; START=int(22.3*FPS)+2; END=int(36.2*FPS)
def F(t): return int(round(t*FPS))+1
random.seed(7)
# ---------- scene ----------
for s in list(bpy.data.scenes):
    if s.name.startswith('S001_C3'): bpy.data.scenes.remove(s)
sc=bpy.data.scenes.new('S001_C3'); bpy.context.window.scene=sc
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
    kloc(o,F(t),loc=(P_[0]-s_*p[0],P_[1]-s_*p[1],o.location.z),scale=s_,rotz=rot)
def shot(name,fn,z,flow=None,key=False):
    m=img_mat('m_'+name,P(fn),key,flow=flow); return m,plane(name,m,z)
def vis(m,t0,t1,fi=0.06,fo=0.06):
    key_opacity(m,[(F(t0-fi),0),(F(t0),1),(F(t1),1),(F(t1+fo),0)])
KICKS=[round(15.8+0.54*i,2) for i in range(40) if 22.3<=15.8+0.54*i<=36.2]
m14,n14=shot('neuron','14_neuron.png',0,(0.02,0.0,6,0.5))
m15,n15=shot('wall','15_wall.png',1,(0.01,0.0,8,0.3))
m16,n16=shot('connect','16_connect.png',2,(0.02,0.0,6,0.5))
m17,n17=shot('rewire','17_rewire.png',3,(0.015,0.0,6,0.4))
m18,n18=shot('frozen','18_frozen.png',4)
m17b,n17b=shot('rewire2','17_rewire.png',5,(0.02,0.0,6,0.6))
m13,n13=shot('earthb','13_earth4.png',6)
m09,n09=shot('cubeb','09_datacube.png',7,(0.02,0.0,8,0.6),True)
m19,n19=shot('swell','19_swell.png',8,(0.03,0.0,6,0.8))
m20,n20=shot('god','20_god.png',9,(0.035,0.0,5,0.7))
m21,n21=shot('head','21_head.png',10,(0.03,0.0,5,0.7))
# 14 neuron 22.33-23.42: comes out of the earth glow, slow push
NE=(-1.4,-1.9)
zoom_to(n14,22.33,NE,(0,-1.9),1.5); zoom_to(n14,22.7,NE,(-0.4,-1.9),1.1); zoom_to(n14,23.35,NE,(-0.6,-1.9),1.2)
vis(m14,22.34,23.42,0.01)
# 15 wall 23.42-25.58: starts tight on the tiny neuron, pulls back to reveal the wall, slow drift
WN=(-3.7,-5.8)
zoom_to(n15,23.42,WN,(-1.5,-2.5),3.0); zoom_to(n15,23.9,WN,WN,1.0); zoom_to(n15,25.5,WN,WN,1.08)
vis(m15,23.42,25.5,0.02,0.08)
# 16 connect 25.58-26.66: push into the spark
SP=(0.0,-1.3)
zoom_to(n16,25.58,SP,SP,1.15); zoom_to(n16,26.5,SP,SP,1.3); zoom_to(n16,26.7,SP,SP,3.5)
vis(m16,25.58,26.62,0.02,0.06)
# 17 rewire 26.66-27.74: out of the spark into the brain
RB=(0.0,-1.9)
zoom_to(n17,26.62,RB,RB,1.5); zoom_to(n17,26.9,RB,RB,1.0); zoom_to(n17,27.7,RB,RB,1.06)
vis(m17,26.64,27.72,0.03,0.04)
# 18 frozen 27.74-28.82: hard cut, dead still, tiny cold drift
zoom_to(n18,27.74,RB,RB,1.04); zoom_to(n18,28.8,RB,RB,1.0)
vis(m18,27.74,28.8,0.01,0.03)
# swell montage on the kicks
zoom_to(n17b,28.82,RB,RB,1.25,rot=0.05); zoom_to(n17b,29.36,RB,RB,1.0,rot=0.0); vis(m17b,28.82,29.33,0.01,0.03)
EA=(0.0,-2.7)
zoom_to(n13,29.36,EA,EA,1.3,rot=-0.1); zoom_to(n13,29.9,EA,EA,1.0,rot=0.05); vis(m13,29.36,29.87,0.01,0.03)
CU=(0.0,-2.0)
zoom_to(n09,29.9,CU,CU,0.4,rot=0.5); zoom_to(n09,30.1,CU,CU,1.0,rot=0.0); zoom_to(n09,30.44,CU,CU,1.4,rot=-0.3); vis(m09,29.9,30.41,0.01,0.03)
SW=(-0.3,-1.6)
zoom_to(n19,30.44,SW,SW,1.0); zoom_to(n19,32.2,SW,(0,-1.0),1.6); zoom_to(n19,32.6,SW,(0,-0.5),3.5)
vis(m19,30.44,32.55,0.01,0.05)
b19=m19.node_tree.nodes['bright'].outputs[0]
for t,v in [(30.44,1.0),(31.5,1.4),(32.2,2.4),(32.55,4.0)]: b19.default_value=v; b19.keyframe_insert('default_value',frame=F(t))
# white-out into the god shot
wo=color_mat('m_white',(1,0.95,0.85),4.0); wpl=plane('whiteout',wo,9.8,40,60); key_opacity(wo,[(F(32.0),0),(F(32.55),1),(F(32.75),0)])
# 20 god 32.6-35.3 (shifted down so the head clears the text)
GH=(0.0,2.1)
kloc(n20,F(32.6),loc=(0,-1.2,9),scale=1.12); kloc(n20,F(35.3),loc=(0,-0.9,9),scale=1.0)
vis(m20,32.6,35.28,0.05,0.04)
# 21 head close-up 35.3-36.2: final, slow push on the brain
HB=(0.0,1.3)
zoom_to(n21,35.3,HB,(0,-2.0),1.0); zoom_to(n21,36.2,HB,(0,-2.0),1.12)
vis(m21,35.3,36.3,0.02,0.01)
# heartbeat glow on the brain (god + head) on every kick
def glow_mat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    o=nt.nodes.new('ShaderNodeOutputMaterial'); tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Location'].default_value=(-1,-1,0); mp.inputs['Scale'].default_value=(2,2,1)
    gr=nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type='SPHERICAL'
    pw=nt.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=2.0
    op=nt.nodes.new('ShaderNodeValue'); op.name='opacity'; mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'
    em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(1,0.8,0.5,1); em.inputs[1].default_value=5.0
    tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader')
    L=nt.links.new; L(tc.outputs['UV'],mp.inputs[0]); L(mp.outputs[0],gr.inputs[0]); L(gr.outputs[1],pw.inputs[0]); L(pw.outputs[0],mu.inputs[0]); L(op.outputs[0],mu.inputs[1])
    L(mu.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0])
    try: m.surface_render_method='BLENDED'
    except Exception: pass
    return m
gm1=glow_mat('m_beat1'); g1=plane('beat1',gm1,9.2,2.6,2.6); g1.parent=n20; g1.location=(GH[0],GH[1],0.1)
gm2=glow_mat('m_beat2'); g2=plane('beat2',gm2,10.2,5.0,5.0); g2.parent=n21; g2.location=(HB[0],HB[1],0.1)
for gm,gobj,t0,t1 in [(gm1,g1,32.6,35.3),(gm2,g2,35.3,36.3)]:
    pr=[(F(t0)-1,0)]
    for k in KICKS:
        if t0<=k<t1:
            pr+=[(F(k)-1,0.15),(F(k),0.95),(F(k)+3,0.5),(F(k)+8,0.15)]
            gobj.scale=(1.35,1.35,1); gobj.keyframe_insert('scale',frame=F(k)); gobj.scale=(1,1,1); gobj.keyframe_insert('scale',frame=F(k)+8)
    pr+=[(F(t1)-1,pr[-1][1]),(F(t1),0)]
    key_opacity(gm,pr)
# ---------- flash ----------
m_fl=color_mat('m_flash',(1,0.85,0.7),3.0); fl=plane('flash',m_fl,11,40,60)
CUTS=[23.42,25.58,26.66,27.74,28.82,29.36,29.9,30.44,35.3]
BEATS=sorted(set(CUTS+KICKS))
pairs=[(1,0)]
for t in BEATS:
    if 32.0<t<32.7: continue
    a=0.55 if t in CUTS else 0.2
    if t==27.74: a=0.0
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


txt('t_one','1 OF YOUR NEURONS',F_HEAT,HEAT_CORE,1.0,6.2,22.4,25.5)
txt('t_1000','= 1,000 AI NEURONS.',F_AI,ICE,1.0,5.0,23.42,25.5)
txt('t_learn','LEARN SOMETHING NEW,',F_HEAT,WHITE,0.85,6.3,25.58,28.8)
txt('t_and','AND YOUR BRAIN',F_HEAT,HEAT_CORE,1.0,5.25,26.66,28.8)
txt('t_changes','CHANGES ITSELF.',F_HEAT,HEAT,1.25,4.05,26.66,28.8,strength=2.0)
txt('t_cant','AI CAN\'T.',F_REB,RED,2.0,2.6,27.74,28.8,sx=0.85,strength=1.2)
txt('t_smartest','THE SMARTEST',F_REB,RED,1.35,7.0,32.62,36.21,sx=0.85,strength=1.3)
txt('t_universe','IN THE UNIVERSE.',F_HEAT,WHITE,0.7,4.75,33.68,36.21)
# SHIT: burning letters (fire texture flowing inside the letters)
cu=bpy.data.curves.new('t_shit','FONT'); cu.body='SHIT'; cu.font=F_HEAT; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.size=1.9
sh=link(bpy.data.objects.new('t_shit',cu)); sh.parent=rig; sh.location=(0,5.95-1.3,10.3)
fm=img_mat('m_shit',os.path.join(IMG,'03_flame.png'),flow=(0.08,0.0,4,1.2))
nt=fm.node_tree; tex=[n for n in nt.nodes if n.bl_idname=='ShaderNodeTexImage'][0]
nt.nodes['bright'].outputs[0].default_value=2.6
tcs=[n for n in nt.nodes if n.bl_idname=='ShaderNodeTexCoord']
for tcn in tcs:
    for lk in list(tcn.outputs['UV'].links):
        nt.links.new(tcn.outputs['Generated'],lk.to_socket); nt.links.remove(lk)
cu.materials.append(fm)
key_opacity(fm,[(F(33.14)-1,0),(F(33.14),1),(F(36.21),1)])
sh.scale=(1.6,1.6,1); sh.keyframe_insert('scale',frame=F(33.14)); sh.scale=(1,1,1); sh.keyframe_insert('scale',frame=F(33.14)+5)
for k in KICKS:
    if k>33.2:
        sh.scale=(1.08,1.08,1); sh.keyframe_insert('scale',frame=F(k)); sh.scale=(1,1,1); sh.keyframe_insert('scale',frame=F(k)+6)
# dark copy behind SHIT for contrast
cu2=cu.copy(); cu2.materials.clear(); sb=link(bpy.data.objects.new('t_shit_bg',cu2)); sb.parent=rig; sb.location=(0.06,5.95-1.3-0.1,10.1); cu2.offset=0.05
sbm=color_mat('m_shit_bg',(0,0,0),0.0); cu2.materials.append(sbm); key_opacity(sbm,[(F(33.14)-1,0),(F(33.14)+2,0.9),(F(36.21),0.9)])
# embers glow behind SHIT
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
    if 27.7<t<28.8: amp=0.5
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
L_=[(S('c1_fire_burning'),22.3,0.25),(S('sfx08_grid_ticks'),23.42,0.5),(S('sfx09_ice_freeze'),23.45,0.35),(S('c1_sub_impact'),23.42,0.8),
    (S('sfx01_zap'),25.58,0.6),(S('sfx03_glow_pop'),26.66,0.6),(S('sfx09_ice_freeze'),27.74,0.8),(S('c1_sub_impact'),27.74,0.9),
    (S('c1_swirl_whoosh'),28.75,0.6),(S('c1_sub_impact'),28.82,0.6),(S('c1_sub_impact'),29.36,0.6),(S('c1_sub_impact'),29.9,0.6),
    (S('sfx10_fire_swell'),30.44,0.8),(S('c1_fire_burst'),32.55,0.9),(S('sfx11_end_sting'),32.6,0.8),(S('c1_fire_burning'),32.6,0.5),
    (S('c1_fire_burst'),33.14,0.6),(S('c1_fire_burning'),35.0,0.45)]
for k in KICKS:
    if k>=32.6: L_.append((S('c3_heartbeat'),k,0.75))
for path,t,vol in L_:
    snd(path,t,ch,vol); ch=2+((ch-1)%7)
# ---------- output ----------
r=sc.render
try: r.image_settings.media_type='VIDEO'
except Exception: pass
r.image_settings.file_format='FFMPEG'
r.ffmpeg.format='MPEG4'; r.ffmpeg.codec='H264'; r.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
r.ffmpeg.audio_codec='AAC'; r.ffmpeg.audio_bitrate=256; r.ffmpeg.audio_mixrate=48000
r.filepath=os.path.join(BASE,'renders','S001-chunk3-v1.mp4')
os.makedirs(os.path.join(BASE,'renders'),exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE,'S001_chunk3.blend'),copy=True)
