import bpy, math, sys, os, json, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
D=os.path.dirname(os.path.abspath(__file__)); B=os.path.dirname(D)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'still'
TM=json.load(open(D+'/times.json'))   # shot-relative seconds
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; FPS=30; S.render.fps=FPS; S.frame_start=1
DUR=TM['dur']; NF=round(DUR*FPS); S.frame_end=NF
T=lambda s:1+round(s*FPS)
random.seed(11)
R=S.render; R.resolution_x=1920; R.resolution_y=1080
# --- photo camera (matches plate 01) ---
th=math.radians(7.28)
pc=bpy.data.objects.new('photo',bpy.data.cameras.new('photo')); S.collection.objects.link(pc)
pc.location=(0,0,100); pc.rotation_euler=(math.radians(90)-th,0,0); pc.data.lens=50; pc.data.sensor_width=36
bpy.context.view_layer.update()
plate=bpy.data.images.load(B+'/in/01.png')
def proj_mat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
    for k in list(N): N.remove(k)
    o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); t=N.new('ShaderNodeTexImage'); t.image=plate; t.extension='EXTEND'
    uv=N.new('ShaderNodeUVMap'); L.new(uv.outputs[0],t.inputs[0]); L.new(t.outputs[0],e.inputs[0]); L.new(e.outputs[0],o.inputs[0]); return m
def grid(name,nx,ny,fn):
    import bmesh
    me=bpy.data.meshes.new(name); bm=bmesh.new()
    vs=[[bm.verts.new(fn(i/nx,j/ny)) for i in range(nx+1)] for j in range(ny+1)]
    for j in range(ny):
        for i in range(nx): bm.faces.new((vs[j][i],vs[j][i+1],vs[j+1][i+1],vs[j+1][i]))
    bm.to_mesh(me); o=bpy.data.objects.new(name,me); S.collection.objects.link(o)
    uvl=me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            co=me.vertices[me.loops[li].vertex_index].co
            p=world_to_camera_view(S,pc,co); uvl.data[li].uv=(p.x,p.y)
    o.data.materials.append(proj_mat(name+'m')); return o
WALL=815
grid('ground',140,80,lambda u,v:(-900+1800*u, 60+(WALL-60)*v, 0))
grid('wall',160,90,lambda u,v:(-2600+5200*u, WALL, 2200*v))
# --- materials ---
FAC=[bpy.data.images.load(B+f'/in/0{k}.png') for k in (2,3,4)]
FW=[44,44,48]; FH=[24.8,24.8,27]
def fac_mat(k,seed):
    m=bpy.data.materials.new(f'f{k}_{seed}'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
    for x in list(N): N.remove(x)
    o=N.new('ShaderNodeOutputMaterial'); tc=N.new('ShaderNodeTexCoord'); geo=N.new('ShaderNodeNewGeometry')
    sx=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sx.inputs[0])
    sn=N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'],sn.inputs[0])
    ab=N.new('ShaderNodeMath'); ab.operation='ABSOLUTE'; L.new(sn.outputs['X'],ab.inputs[0])
    gt=N.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=0.5; L.new(ab.outputs[0],gt.inputs[0])
    mx=N.new('ShaderNodeMix'); mx.data_type='FLOAT'; L.new(gt.outputs[0],mx.inputs['Factor']); L.new(sx.outputs['X'],mx.inputs[2]); L.new(sx.outputs['Y'],mx.inputs[3])
    u=N.new('ShaderNodeMath'); u.operation='MULTIPLY_ADD'; L.new(mx.outputs[0],u.inputs[0]); u.inputs[1].default_value=1/FW[k]; u.inputs[2].default_value=random.random()
    v=N.new('ShaderNodeMath'); v.operation='MULTIPLY_ADD'; L.new(sx.outputs['Z'],v.inputs[0]); v.inputs[1].default_value=1/FH[k]; v.inputs[2].default_value=random.random()
    cv=N.new('ShaderNodeCombineXYZ'); L.new(u.outputs[0],cv.inputs[0]); L.new(v.outputs[0],cv.inputs[1])
    t=N.new('ShaderNodeTexImage'); t.image=FAC[k]; t.extension='REPEAT'; L.new(cv.outputs[0],t.inputs[0])
    # roof dark
    az=N.new('ShaderNodeMath'); az.operation='ABSOLUTE'; L.new(sn.outputs['Z'],az.inputs[0])
    rf=N.new('ShaderNodeMix'); rf.data_type='RGBA'; L.new(az.outputs[0],rf.inputs['Factor']); L.new(t.outputs[0],rf.inputs[6]); rf.inputs[7].default_value=(0.02,0.02,0.025,1)
    e=N.new('ShaderNodeEmission'); L.new(rf.outputs[2],e.inputs[0]); e.inputs[1].default_value=1.15
    L.new(e.outputs[0],o.inputs[0]); return m
def emis_img(name,path,strength=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
    for k in list(N): N.remove(k)
    o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path); t.extension='CLIP'
    L.new(t.outputs['Color'],e.inputs['Color']); e.inputs['Strength'].default_value=strength; L.new(e.outputs[0],o.inputs[0]); return m
def box(name,x,y,w,dp,h,m):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name=name
    o.scale=(w,dp,h); bpy.ops.object.transform_apply(scale=True)
    for vv in o.data.vertices: vv.co.z+=h/2
    o.location=(x,y,0); o.data.materials.append(m); return o
def plane(name,mat,sx,sy,loc,rot=(math.radians(90),0,0),parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1); p=bpy.context.object; p.name=name; p.scale=(sx,sy,1); p.rotation_euler=rot; p.location=loc
    p.data.materials.append(mat)
    if parent: p.parent=parent
    return p
# --- towers ---
SJ=json.load(open(B+'/tex/signs.json')); n1,n2=SJ['n2023'],SJ['n2025']
spots=[(-113+37.7*i+random.uniform(-3,3), 527+53*j+random.uniform(-4,4), j) for j in range(5) for i in range(7)]
order=list(range(35)); random.shuffle(order)
for idx in range(n1+n2):
    x,y,row=spots[order[idx]]
    w=random.uniform(18,24); col=order[idx]%7; h=(30+row*9+random.uniform(0,18)+(5 if idx>=n1 else 0)) if col!=3 else random.uniform(28,42)
    o=box(f'h{idx}',x,y,w,w*random.uniform(0.85,1.0),h,fac_mat(random.randrange(3),idx))
    sw=w*0.94
    plane(f'sg{idx}',emis_img(f'sgm{idx}',B+f'/tex/signs/s{idx:02d}.png',1.25),sw,sw*0.3,(0,-o.dimensions.y/2-0.35,h-sw*0.3/2-2.0),parent=o)
    t0=TM['rise23'][0]+(TM['rise23'][1]-TM['rise23'][0])*random.random() if idx<n1 else TM['rise25'][0]+(TM['rise25'][1]-TM['rise25'][0])*random.random()
    o.location.z=-h-1; o.keyframe_insert('location',index=2,frame=1); o.keyframe_insert('location',index=2,frame=T(t0))
    o.location.z=0; o.keyframe_insert('location',index=2,frame=T(t0+TM['risedur']))
    for fc in o.animation_data.action.fcurves if hasattr(o.animation_data.action,'fcurves') else []:
        for kp in fc.keyframe_points: kp.interpolation='SINE'; kp.easing='EASE_OUT'
# --- LED tower + flag ---
LX,LY,LW,LH=0,792,34,110
lt=box('led_tower',LX,LY,LW,LW,LH,fac_mat(0,999))
for n,a,b in [('15',-1,TM['flip']),('35',TM['flip'],99)]:
    p=plane('led'+n,emis_img('ledm'+n,B+f'/tex/led{n}.png',1.6),LW*0.82,LW*0.82*4/3,(LX,LY-LW/2-0.4,LH-6-LW*0.82*4/6))
    keys=[(1,a>0)] + ([(T(a),False)] if a>0 else []) + ([(T(b),True)] if b<99 else [])
    for f,hid in keys: p.hide_render=hid; p.keyframe_insert('hide_render',frame=f)
# pole
bpy.ops.mesh.primitive_cylinder_add(radius=0.5,depth=24,location=(LX-LW/2+4,LY,LH+12)); pole=bpy.context.object
pm=bpy.data.materials.new('pole'); pm.use_nodes=True; pm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.5,0.5,0.52,1); pole.data.materials.append(pm)
# flag 27 x 18
FWd,FHt=18,12
bpy.ops.mesh.primitive_grid_add(x_subdivisions=80,y_subdivisions=54,size=1); fl=bpy.context.object; fl.name='flag'
fl.scale=(FWd,FHt,1); bpy.ops.object.transform_apply(scale=True)
for vv in fl.data.vertices: vv.co.x+=FWd/2
fl.rotation_euler=(math.radians(90),0,0); fl.location=(LX-LW/2+4.5,LY,LH+24-FHt/2-0.5)
vg=fl.vertex_groups.new(name='w')
for vv in fl.data.vertices: vg.add([vv.index],min(1.0,(vv.co.x/FWd)*1.6),'REPLACE')
tx=bpy.data.textures.new('wood','WOOD'); tx.wood_type='BANDS'; tx.noise_basis_2='SIN'; tx.noise_scale=0.9
mvr=bpy.data.objects.new('flagmover',None); S.collection.objects.link(mvr); mvr.rotation_euler=(0,math.radians(18),0); mvr.scale=(5,5,5)
mvr.location=(0,0,0); mvr.keyframe_insert('location',frame=1); mvr.location=(-2.2*DUR*8,0,0); mvr.keyframe_insert('location',frame=NF)
try:
    for fc in mvr.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
except Exception:
    for l in mvr.animation_data.action.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation='LINEAR'
sd=fl.modifiers.new('sub','SUBSURF'); sd.levels=1; sd.render_levels=1
dp=fl.modifiers.new('disp','DISPLACE'); dp.texture=tx; dp.texture_coords='OBJECT'; dp.texture_coords_object=mvr; dp.strength=1.3; dp.mid_level=0.5; dp.vertex_group='w'; dp.direction='NORMAL'
fm=bpy.data.materials.new('flagm'); fm.use_nodes=True; N=fm.node_tree.nodes; Lk=fm.node_tree.links
for k in list(N): N.remove(k)
o=N.new('ShaderNodeOutputMaterial'); t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(B+'/tex/flag_cn.png')
lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=0.55
mul=N.new('ShaderNodeMix'); mul.data_type='RGBA'; mul.blend_type='MULTIPLY'; mul.inputs['Factor'].default_value=1.0
inv=N.new('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1.0; Lk.new(lw.outputs['Facing'],inv.inputs[1])
cr=N.new('ShaderNodeCombineColor'); [Lk.new(inv.outputs[0],cr.inputs[i]) for i in range(3)]
Lk.new(t.outputs[0],mul.inputs[6]); Lk.new(cr.outputs[0],mul.inputs[7])
e=N.new('ShaderNodeEmission'); e.inputs[1].default_value=0.95; Lk.new(mul.outputs[2],e.inputs[0]); Lk.new(e.outputs[0],o.inputs[0])
fl.data.materials.append(fm)
# --- camera ---
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera=cam; cam.data.sensor_width=36
aim=bpy.data.objects.new('aim',None); S.collection.objects.link(aim)
c=cam.constraints.new('TRACK_TO'); c.target=aim; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
for k in TM['cam']:
    t=k['t']; cam.location=k['p']; aim.location=k['a']; cam.data.lens=k.get('lens',50)
    for ob,prop in [(cam,'location'),(aim,'location'),(cam.data,'lens')]: ob.keyframe_insert(prop,frame=T(t))
for ob in (cam,aim,cam.data):
    ad=ob.animation_data
    if ad and ad.action:
        try: fcs=ad.action.fcurves
        except: fcs=[fc for l in ad.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
        for fc in fcs:
            for kp in fc.keyframe_points: kp.interpolation='BEZIER'; kp.handle_left_type='AUTO_CLAMPED'; kp.handle_right_type='AUTO_CLAMPED'
cam.data.clip_start=0.5; cam.data.clip_end=8000
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(0.01,0.012,0.02,1)
R.engine='CYCLES'
if os.environ.get('GPU'):
    pr=bpy.context.preferences.addons['cycles'].preferences
    for typ in ('OPTIX','CUDA'):
        try:
            pr.compute_device_type=typ; pr.get_devices()
            for dv in pr.devices: dv.use=(dv.type==typ)
            break
        except Exception as e: print('dev',typ,e)
    S.cycles.device='GPU'; S.cycles.denoiser='OPTIX'
else: S.cycles.device='CPU'; S.cycles.samples=int(args[1]) if len(args)>1 else 16
S.cycles.use_denoising=True; S.cycles.max_bounces=2; S.cycles.diffuse_bounces=1; S.cycles.glossy_bounces=1
R.resolution_percentage=int(args[2]) if len(args)>2 else 100
R.use_motion_blur=True; R.motion_blur_shutter=0.5; R.use_persistent_data=True
S.view_settings.view_transform='Standard'; S.view_settings.look='None'
R.image_settings.file_format='JPEG'; R.image_settings.quality=94
if mode=='still':
    os.makedirs(D+'/st',exist_ok=True)
    for s in [float(x) for x in args[3].split(',')]:
        S.frame_set(T(s)); R.filepath=D+f'/st/s_{s}.jpg'; bpy.ops.render.render(write_still=True)
if mode=='photo':
    S.camera=pc; S.frame_set(NF); R.filepath=D+'/st/photo.jpg'; bpy.ops.render.render(write_still=True)
if mode=='anim':
    S.frame_start=int(args[3]); S.frame_end=int(args[4]); R.filepath=os.path.join(D,'fr','f'); bpy.ops.render.render(animation=True)
