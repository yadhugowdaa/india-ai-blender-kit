# Block 13 redo: one real 3D Colossus building. Scale -> roof -> down a fan vent -> rack hall -> out the roof -> climb over Memphis.
import bpy, math, sys, os, json, random
from mathutils import Vector, Euler
D=os.path.dirname(os.path.abspath(__file__))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'still'
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; FPS=30; S.render.fps=FPS; S.frame_start=1; S.frame_end=1+round(9.2*FPS)
T=lambda s:1+round(s*FPS)
def P(n): return os.path.join(D,n)
def img(n,nc=False):
    i=bpy.data.images.load(P(n)); 
    if nc: i.colorspace_settings.name='Non-Color'
    return i
def has(n): return os.path.exists(P(n))
def nd(nt,t,**kw):
    n=nt.nodes.new(t)
    for k,v in kw.items(): setattr(n,k,v)
    return n
def newmat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree,m.node_tree.nodes['Principled BSDF']
def box(name,loc,size,mat=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.scale=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if mat: o.data.materials.append(mat)
    return o
def plane(name,loc,w,h,mat=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_plane_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.name=name; o.scale=(w,h,1)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if mat: o.data.materials.append(mat)
    return o
def emis(name,col,stren):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    e=nd(nt,'ShaderNodeEmission'); e.inputs[0].default_value=col; e.inputs[1].default_value=stren
    nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0]); return m
def texmat(name,f,rough=0.7,emit=0.0,scale=None,proj='UV',nc=False):
    m,nt,bs=newmat(name); L=nt.links; bs.inputs['Roughness'].default_value=rough
    tx=nd(nt,'ShaderNodeTexImage'); tx.image=img(f); tx.interpolation='Cubic'
    if scale:
        tc=nd(nt,'ShaderNodeTexCoord'); mp=nd(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale
        L.new(tc.outputs['UV' if proj=='UV' else 'Object'],mp.inputs[0]); L.new(mp.outputs[0],tx.inputs[0])
    L.new(tx.outputs['Color'],bs.inputs['Base Color'])
    if emit: L.new(tx.outputs['Color'],bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value=emit
    return m
def feather(m,e0=0.36,e1=0.5):
    nt=m.node_tree; L=nt.links; bs=nt.nodes['Principled BSDF']; out=nt.nodes['Material Output']
    tc=nd(nt,'ShaderNodeTexCoord'); sub=nd(nt,'ShaderNodeVectorMath'); sub.operation='SUBTRACT'; sub.inputs[1].default_value=(0.5,0.5,0)
    ab=nd(nt,'ShaderNodeVectorMath'); ab.operation='ABSOLUTE'; sp=nd(nt,'ShaderNodeSeparateXYZ'); mx=nd(nt,'ShaderNodeMath'); mx.operation='MAXIMUM'
    mr=nd(nt,'ShaderNodeMapRange'); mr.inputs['From Min'].default_value=e0; mr.inputs['From Max'].default_value=e1; mr.inputs['To Min'].default_value=1; mr.inputs['To Max'].default_value=0
    tr=nd(nt,'ShaderNodeBsdfTransparent'); ms=nd(nt,'ShaderNodeMixShader')
    L.new(tc.outputs['UV'],sub.inputs[0]); L.new(sub.outputs[0],ab.inputs[0]); L.new(ab.outputs[0],sp.inputs[0]); L.new(sp.outputs[0],mx.inputs[0]); L.new(sp.outputs[1],mx.inputs[1])
    L.new(mx.outputs[0],mr.inputs['Value'])
    fv=nd(nt,'ShaderNodeValue'); fv.name='fadev'; fv.outputs[0].default_value=1.0; mu=nd(nt,'ShaderNodeMath'); mu.operation='MULTIPLY'
    L.new(mr.outputs['Result'],mu.inputs[0]); L.new(fv.outputs[0],mu.inputs[1]); L.new(mu.outputs[0],ms.inputs[0]); L.new(tr.outputs[0],ms.inputs[1]); L.new(bs.outputs[0],ms.inputs[2]); L.new(ms.outputs[0],out.inputs[0])
    return m
# ---------------- dimensions ----------------
BL,BW,BH=300.0,120.0,16.0        # building length (x), width (y), height (z)
VX,VY=12.0,2.6000000000000014
EX,EY=VX+44.0,2.6000000000000014
# ---------------- world (night) ----------------
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; bg=W.node_tree.nodes['Background']; bg.inputs[0].default_value=(0.012,0.02,0.05,1); bg.inputs[1].default_value=1.0
bpy.ops.object.light_add(type='SUN',rotation=(math.radians(50),math.radians(10),math.radians(-35))); moon=bpy.context.object; moon.data.energy=0.6; moon.data.color=(0.7,0.8,1.0)
# ---------------- ground layers ----------------
gm,nt,bs=newmat('ground1'); tx=nd(nt,'ShaderNodeTexImage'); tx.image=img('ground41.jpg'); nt.links.new(tx.outputs['Color'],bs.inputs['Base Color']); nt.links.new(tx.outputs['Color'],bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value=0.6; bs.inputs['Roughness'].default_value=0.9
G1W=BL*1672/560.0                 # image 41: its building ~560 px long -> ours BL
feather(gm,0.30,0.5); plane('ground41',(0,0,-0.05),G1W,G1W*941/1672,gm)
if has('mid47.png') or has('mid47.jpg'):
    f='mid47.png' if has('mid47.png') else 'mid47.jpg'; m2=feather(texmat('ground2',f,0.9,emit=0.55),0.25,0.5); plane('ground47',(0,0,-3),80000,80000,m2)
if not (has('mid47.png') or has('mid47.jpg')):
    m2,nt,bs=newmat('ground2'); bs.inputs['Base Color'].default_value=(0.01,0.012,0.02,1)
    tc=nd(nt,'ShaderNodeTexCoord'); vo=nd(nt,'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=0.004; nt.links.new(tc.outputs['Object'],vo.inputs['Vector'])
    vo2=nd(nt,'ShaderNodeTexVoronoi'); vo2.inputs['Scale'].default_value=0.0004; nt.links.new(tc.outputs['Object'],vo2.inputs['Vector'])
    r1=nd(nt,'ShaderNodeValToRGB'); r1.color_ramp.elements[0].color=(1,0.7,0.35,1); r1.color_ramp.elements[1].position=0.08; r1.color_ramp.elements[1].color=(0,0,0,1)
    nt.links.new(vo.outputs['Distance'],r1.inputs[0])
    r2=nd(nt,'ShaderNodeValToRGB'); r2.color_ramp.elements[0].color=(1,1,1,1); r2.color_ramp.elements[1].position=0.6; r2.color_ramp.elements[1].color=(0.1,0.1,0.1,1)
    nt.links.new(vo2.outputs['Distance'],r2.inputs[0])
    mu=nd(nt,'ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; nt.links.new(r1.outputs[0],mu.inputs[6]); nt.links.new(r2.outputs[0],mu.inputs[7])
    nt.links.new(mu.outputs[2],bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value=3.0
    plane('ground47',(0,0,-3),80000,80000,m2)
m3=texmat('ground3','bm_memphis.jpg',0.9,emit=0.8); plane('groundBM',(0,0,-40),1186000,1186000,m3)
def fadekeys(m,keys):
    v=m.node_tree.nodes['fadev'].outputs[0]
    for tt,x in keys: v.default_value=x; v.keyframe_insert('default_value',frame=T(tt))
fadekeys(gm,[(0,1),(8.0,1),(8.3,0)]); fadekeys(m2,[(0,1),(8.5,1),(8.68,0)])
# ---------------- building shell ----------------
wm=texmat('wall','wall46.png',0.8,emit=0.6,scale=(8,1,1)) if has('wall46.png') else None
if wm is None:
    wm,nt,bs=newmat('wall'); bs.inputs['Base Color'].default_value=(0.42,0.43,0.45,1); bs.inputs['Roughness'].default_value=0.7
    br=nd(nt,'ShaderNodeTexBrick'); br.inputs['Scale'].default_value=0.02; br.inputs['Mortar Size'].default_value=0.004
    tc=nd(nt,'ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],br.inputs['Vector']); nt.links.new(br.outputs['Fac'],bs.inputs['Roughness'])
for nm,loc,sz in [('wN',(0,BW/2,BH/2),(BL,0.6,BH)),('wS',(0,-BW/2,BH/2),(BL,0.6,BH)),('wE',(BL/2,0,BH/2),(0.6,BW,BH)),('wW',(-BL/2,0,BH/2),(0.6,BW,BH))]:
    box(nm,loc,sz,wm)
# wall lights along the top
lm=emis('walllamp',(1.0,0.72,0.42,1),40)
for x in range(-140,141,14):
    for y in (BW/2+0.35,-BW/2-0.35): box('lamp',(x,y,BH-1.2),(0.8,0.2,0.3),lm)
# roof with two holes (entry/exit vents)
rm,nt,bs=newmat('roof'); bs.inputs['Base Color'].default_value=(0.55,0.56,0.57,1); bs.inputs['Roughness'].default_value=0.8
nz=nd(nt,'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=0.05; tc=nd(nt,'ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],nz.inputs['Vector'])
mx=nd(nt,'ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(nz.outputs['Fac'],mx.inputs[0]); mx.inputs[6].default_value=(0.2,0.205,0.21,1); mx.inputs[7].default_value=(0.32,0.325,0.33,1); nt.links.new(mx.outputs[2],bs.inputs['Base Color'])
roof=box('roof',(0,0,BH+0.4),(BL,BW,0.8),rm)
for nm,(x,y) in [('cutA',(VX,VY)),('cutB',(EX,EY))]:
    bpy.ops.mesh.primitive_cylinder_add(radius=1.35,depth=4,location=(x,y,BH+0.4)); c=bpy.context.object; c.name=nm; c.hide_render=True; c.hide_viewport=True
    b=roof.modifiers.new(nm,'BOOLEAN'); b.object=c; b.operation='DIFFERENCE'
for x in range(-135,136,45):
    for y in (-50,0,50):
        bpy.ops.object.light_add(type='POINT',location=(x,y,BH+14)); l=bpy.context.object; l.data.energy=2500; l.data.color=(1.0,0.78,0.55); l.data.shadow_soft_size=2
# ---------------- rooftop chiller units (fan rows) ----------------
um,nt,bs=newmat('unit'); bs.inputs['Base Color'].default_value=(0.45,0.46,0.47,1); bs.inputs['Roughness'].default_value=0.45; bs.inputs['Metallic'].default_value=0.6
top=texmat('unittop','chiller45.png',0.6) if has('chiller45.png') else None
fanm=emis('fanhole',(0.0,0.0,0.0,1),0); grill,nt,bs=newmat('grill'); bs.inputs['Base Color'].default_value=(0.05,0.05,0.055,1); bs.inputs['Metallic'].default_value=0.8; bs.inputs['Roughness'].default_value=0.4
bladem,nt,bs=newmat('blade'); bs.inputs['Base Color'].default_value=(0.035,0.037,0.04,1); bs.inputs['Metallic'].default_value=0.85; bs.inputs['Roughness'].default_value=0.35
def fan(x,y,z,r=1.25,name='fan',spin=False):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=0.9,location=(x,y,z+0.45),vertices=32); ring=bpy.context.object; ring.name=name+'_ring'; ring.data.materials.append(um)
    s=ring.modifiers.new('s','SOLIDIFY'); s.thickness=0.08
    # hollow: delete caps
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
    for p in ring.data.polygons: p.select=(abs(p.normal.z)>0.9)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.mesh.primitive_circle_add(radius=r*0.98,fill_type='NGON',location=(x,y,z+0.1)); dk=bpy.context.object; dk.name=name+'_disc'; dk.data.materials.append(fanm)
    if name.startswith('vent'): dk.hide_render=True
    bpy.ops.object.empty_add(location=(x,y,z+0.55)); hub=bpy.context.object; hub.name=name+'_hub'
    for k in range(5):
        b=box(name+f'_b{k}',(x,y,z+0.55),(r*0.92,0.32,0.03),bladem); b.location=(x,y,z+0.55)
        for v in b.data.vertices: v.co.x+=r*0.46
        b.rotation_euler=(math.radians(12),0,math.radians(72*k)); b.parent=hub; b.matrix_parent_inverse=hub.matrix_world.inverted()
    if name.startswith('vent'):
        for rr in (0.35,0.65,0.95):
            bpy.ops.mesh.primitive_torus_add(major_radius=r*rr,minor_radius=0.018,location=(x,y,z+0.92)); g=bpy.context.object; g.name=name+'_grill'; g.data.materials.append(grill)
        for k in range(4):
            g=box(name+f'_spoke{k}',(x,y,z+0.92),(2*r,0.05,0.04),grill); g.rotation_euler=(0,0,math.radians(45*k))
    if spin:
        hub.rotation_euler=(0,0,0); hub.keyframe_insert('rotation_euler',frame=1); hub.rotation_euler=(0,0,math.radians(-360*9.2*2.2)); hub.keyframe_insert('rotation_euler',frame=T(9.2))
        for fc in hub.animation_data.action.fcurves if hasattr(hub.animation_data.action,'fcurves') else []:
            for kp in fc.keyframe_points: kp.interpolation='LINEAR'
    return ring
UL,UW,UH=7.9,4.6,2.0
units=[]
for ix in range(-13,14):
    for iy in range(-4,5):
        x=ix*10.5; y=iy*12.0
        if abs(x-VX)<7 and abs(y-VY)<5: continue
        if abs(x-EX)<7 and abs(y-EY)<5: continue
        units.append((x,y))
# one unit as a real model (body + 6 fans), instanced everywhere via a collection
col=bpy.data.collections.new('unit'); S.collection.children.link(col)
def unit_model(cx,cy,z0,link_col=None,spin_first=False,name='U'):
    objs=[box(name+'body',(cx,cy,z0+UH/2),(UL,UW,UH),um)]
    if top: objs.append(plane(name+'top',(cx,cy,z0+UH+0.01),UL,UW,top))
    if not top:
        for i in range(3):
            for j in range(2):
                fx=cx-UL/3+i*UL/3; fy=cy-UW/4+j*UW/2
                objs.append(fan(fx,fy,z0+UH,1.05,name+f'f{i}{j}',spin=(spin_first and i==0 and j==0)))
    return objs
base=unit_model(0,0,0,name='UB')
for o in bpy.data.objects:
    if o.name.startswith('UB'):
        for c in o.users_collection: c.objects.unlink(o)
        col.objects.link(o)
for (x,y) in units:
    e=bpy.data.objects.new('inst',None); e.instance_type='COLLECTION'; e.instance_collection=col; e.location=(x,y,BH+0.8); S.collection.objects.link(e)
col.hide_render=False
# hide the template at origin (it lives in a collection that is not in the view layer directly)
lc=bpy.context.view_layer.layer_collection.children['unit']; lc.exclude=True
# entry vent: open fan stack over the hole, spinning
fan(VX,VY,BH+0.8,1.3,'ventA',spin=True); fan(EX,EY,BH+0.8,1.3,'ventB',spin=True)
# ducts under the vents into the hall
for (x,y) in [(VX,VY),(EX,EY)]:
    bpy.ops.mesh.primitive_cylinder_add(radius=1.35,depth=3.2,location=(x,y,BH-1.2),vertices=40); d=bpy.context.object; d.data.materials.append(um)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
    for p in d.data.polygons: p.select=(abs(p.normal.z)>0.9)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT')
    d.modifiers.new('s','SOLIDIFY').thickness=0.06
# ---------------- hall interior ----------------
fl=texmat('hallfloor','concrete.jpg',0.35,scale=(40,16,1)) 
plane('hallfloor',(0,0,0.01),BL-1,BW-1,fl)
ceil,nt,bs=newmat('ceil'); bs.inputs['Base Color'].default_value=(0.08,0.085,0.09,1)
plane('ceiling',(0,0,BH-0.02),BL-1,BW-1,ceil,rot=(math.pi,0,0))
# racks: rows along x, pairs back to back, cold aisles 2.4 m
rk=texmat('rack','rack44.png',0.5,emit=1.2) if has('rack44.png') else None
if rk is None:
    rk,nt,bs=newmat('rack'); bs.inputs['Base Color'].default_value=(0.03,0.032,0.035,1); bs.inputs['Roughness'].default_value=0.4
    tc=nd(nt,'ShaderNodeTexCoord'); vo=nd(nt,'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=60
    nt.links.new(tc.outputs['Object'],vo.inputs['Vector'])
    ramp=nd(nt,'ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position=0.0; ramp.color_ramp.elements[0].color=(0.35,0.7,1,1); ramp.color_ramp.elements[1].position=0.06; ramp.color_ramp.elements[1].color=(0,0,0,1)
    nt.links.new(vo.outputs['Distance'],ramp.inputs[0]); nt.links.new(ramp.outputs[0],bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value=8
RW,RD,RH=0.6,1.2,2.3
rk_obj=box('rackrow',(0,0,RH/2),(RW*0.96,RD,RH),rk)
arr=rk_obj.modifiers.new('a','ARRAY'); arr.count=int((BL-24)/RW); arr.relative_offset_displace=(1/0.96,0,0)
rk_obj.location=(-(BL-24)/2,0,RH/2)
pitch=2*RD+2.4+1.2
ys=[]
y=-BW/2+5
while y<BW/2-5: ys+= [y, y+RD]; y+=pitch
for i,yy in enumerate(ys):
    o=rk_obj if i==0 else rk_obj.copy()
    if i>0: S.collection.objects.link(o)
    o.location=(-(BL-24)/2,yy,RH/2)
# ceiling light strips over aisles + blue fill
sm=emis('strip',(0.75,0.88,1.0,1),18)
y=-BW/2+5+2*RD+1.2
while y<BW/2-5:
    if abs(y-VY)<1.0:
        xa=-(BL-30)/2; cuts=sorted([VX,EX])+[(BL-30)/2+4]
        for c in cuts:
            x0,x1=xa,c-4
            if x1>x0: box('strip',((x0+x1)/2,y,BH-0.6),(x1-x0,0.25,0.08),sm)
            xa=c+4
    else: box('strip',(0,y,BH-0.6),(BL-30,0.25,0.08),sm)
    y+=pitch
for x in range(-130,131,26):
    for yy in range(-50,51,20):
        bpy.ops.object.light_add(type='POINT',location=(x,yy,6)); l=bpy.context.object; l.data.energy=4000; l.data.color=(0.35,0.6,1.0)
# painted floor stencil in the main aisle under the entry vent
AISLE_Y=-BW/2+5+2*RD+1.2
while AISLE_Y+pitch<VY: AISLE_Y+=pitch
st=texmat('stencil','t_15m.png',0.6,emit=0.6); st.blend_method='BLEND' if hasattr(st,'blend_method') else None
nt=st.node_tree; bs=nt.nodes['Principled BSDF']; tx=[n for n in nt.nodes if n.type=='TEX_IMAGE'][0]; nt.links.new(tx.outputs['Alpha'],bs.inputs['Alpha'])
sw=2.1; sh=sw*413/1964
plane('stencil',(VX+9,AISLE_Y,0.03),sw,sh,st,rot=(0,0,math.radians(-90)))
# ---------------- camera path ----------------
bpy.ops.object.camera_add(); cam=bpy.context.object; S.camera=cam; cam.data.lens=28; cam.data.sensor_width=36; cam.data.clip_start=0.05; cam.data.clip_end=3.0e6
cam.rotation_mode='XYZ'
K=json.load(open(P('keys13d.json')))
for t,x,y,z,rx,ry,rz,lens in K['cam']:
    cam.location=(x,y,z); cam.rotation_euler=(math.radians(rx),math.radians(ry),math.radians(rz)); cam.data.lens=lens
    cam.keyframe_insert('location',frame=T(t)); cam.keyframe_insert('rotation_euler',frame=T(t)); cam.data.keyframe_insert('lens',frame=T(t))
def fcurves(idb):
    ad=idb.animation_data
    if not ad or not ad.action: return []
    a=ad.action
    if hasattr(a,'layers') and len(a.layers):
        out=[]
        for ly in a.layers:
            for st in ly.strips:
                for cb in st.channelbags: out+=list(cb.fcurves)
        return out
    return list(getattr(a,'fcurves',[]))
for fc in fcurves(cam):
    for kp in fc.keyframe_points:
        if kp.co[0]>=T(7.75): kp.interpolation='LINEAR'
for o in bpy.data.objects:
    if o.name.endswith('_hub'):
        for fc in fcurves(o):
            for kp in fc.keyframe_points: kp.interpolation='LINEAR'
# ---------------- render ----------------
R=S.render; R.engine='CYCLES'; R.resolution_x=1920; R.resolution_y=1080
S.cycles.samples=int(args[1]) if len(args)>1 else 16; S.cycles.use_denoising=True
R.use_motion_blur=True
for tt,v in [(0,0.3),(6.9,0.3),(7.1,0.08),(8.8,0.08)]:
    R.motion_blur_shutter=v; R.keyframe_insert('motion_blur_shutter',frame=T(tt))
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
S.cycles.max_bounces=4
if os.environ.get('GPU'):
    pr=bpy.context.preferences.addons['cycles'].preferences
    for dt in ('OPTIX','CUDA'):
        try: pr.compute_device_type=dt; pr.get_devices(); [setattr(d,'use',True) for d in pr.devices]; S.cycles.device='GPU'; S.cycles.denoiser='OPTIX' if dt=='OPTIX' else 'OPENIMAGEDENOISE'; break
        except Exception: pass
pct=int(os.environ.get('PCT','100')); R.resolution_percentage=pct
R.image_settings.file_format='JPEG'; R.image_settings.quality=92
if mode=='still':
    os.makedirs(P('std'),exist_ok=True)
    for t in [float(x) for x in args[2:]]:
        S.frame_set(T(t)); R.filepath=P(f'std/t{t:05.2f}.jpg'); bpy.ops.render.render(write_still=True)
elif mode=='anim':
    S.frame_start=int(args[2]); S.frame_end=int(args[3]); R.filepath=P(os.environ.get('OUTD','frd')+'/f'); bpy.ops.render.render(animation=True)
