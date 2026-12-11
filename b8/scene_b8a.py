# Block 8 shot A: Diogenes with lantern in empty Indian server room (camera projection 2.5D)
# blender -b --factory-startup -P scene_b8a.py -- still|anim [samples] [pct] [f0] [f1]
import bpy, math, sys, os, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
D=os.path.dirname(os.path.abspath(__file__)); I=D+'/in/'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'still'
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; FPS=30; S.render.fps=FPS
DUR=5.1; NF=round(DUR*FPS)+1; S.frame_start=1; S.frame_end=NF
T=lambda s:1+round(s*FPS)
R=S.render; R.resolution_x=1920; R.resolution_y=1080
# ---- photo camera matching plate 02 (1672x941): corridor along +y, VP at (1060,500)
PW,PH=1672,941; FPX=1300.0
pc=bpy.data.objects.new('photo',bpy.data.cameras.new('photo')); S.collection.objects.link(pc)
pc.location=(0,0,1.6); pc.rotation_euler=(math.radians(90),0,0)
pc.data.sensor_fit='HORIZONTAL'; pc.data.sensor_width=36; pc.data.lens=36*FPX/PW
pc.data.shift_x=(1060-PW/2)/PW; pc.data.shift_y=-(500-PH/2)/PW
S.camera=pc; R.resolution_x=PW; R.resolution_y=PH
bpy.context.view_layer.update()
plate=bpy.data.images.load(I+'02.png')
def plate_mat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
    for k in list(N): N.remove(k)
    o=N.new('ShaderNodeOutputMaterial'); t=N.new('ShaderNodeTexImage'); t.image=plate; t.extension='EXTEND'
    uv=N.new('ShaderNodeUVMap'); L.new(uv.outputs[0],t.inputs[0])
    e=N.new('ShaderNodeEmission'); e.inputs[1].default_value=0.92; L.new(t.outputs[0],e.inputs[0])
    d=N.new('ShaderNodeBsdfDiffuse'); L.new(t.outputs[0],d.inputs[0])
    a=N.new('ShaderNodeAddShader'); L.new(e.outputs[0],a.inputs[0]); L.new(d.outputs[0],a.inputs[1]); L.new(a.outputs[0],o.inputs[0]); return m
def grid(name,nx,ny,fn):
    import bmesh
    me=bpy.data.meshes.new(name); bm=bmesh.new()
    vs=[[bm.verts.new(fn(i/nx,j/ny)) for i in range(nx+1)] for j in range(ny+1)]
    for j in range(ny):
        for i in range(nx): bm.faces.new((vs[j][i],vs[j][i+1],vs[j+1][i+1],vs[j+1][i]))
    bm.normal_update(); bm.to_mesh(me); o=bpy.data.objects.new(name,me); S.collection.objects.link(o)
    uvl=me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            co=me.vertices[me.loops[li].vertex_index].co
            p=world_to_camera_view(S,pc,co); uvl.data[li].uv=(p.x,p.y)
    o.data.materials.append(plate_mat(name+'m')); return o
XL,XR,ZC,YB=-2.2,1.6,3.6,17.3
grid('floor',40,80,lambda u,v:(XL+(XR-XL)*u,0.3+(YB-0.3)*v,0))
grid('ceil',40,80,lambda u,v:(XL+(XR-XL)*u,0.3+(YB-0.3)*v,ZC))
grid('wallL',80,30,lambda u,v:(XL,0.3+(YB-0.3)*u,ZC*v))
grid('wallR',80,30,lambda u,v:(XR,0.3+(YB-0.3)*u,ZC*v))
grid('back',30,30,lambda u,v:(XL+(XR-XL)*u,YB,ZC*v))
# ---- Diogenes cards
def card(name,img,hm,lan):   # lan = lantern px in cropped card
    im=bpy.data.images.load(I+img); w,h=im.size; s=hm/h
    me=bpy.data.meshes.new(name)
    me.from_pydata([(-w*s/2,0,0),(w*s/2,0,0),(w*s/2,0,h*s),(-w*s/2,0,h*s)],[],[(0,1,2,3)])
    uvl=me.uv_layers.new()
    for li,uv in zip(range(4),[(0,0),(1,0),(1,1),(0,1)]): uvl.data[li].uv=uv
    o=bpy.data.objects.new(name,me); S.collection.objects.link(o)
    m=bpy.data.materials.new(name+'m'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
    for k in list(N): N.remove(k)
    out=N.new('ShaderNodeOutputMaterial'); t=N.new('ShaderNodeTexImage'); t.image=im
    e=N.new('ShaderNodeEmission'); tr=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader')
    L.new(t.outputs[0],e.inputs[0]); L.new(t.outputs[1],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(e.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs[0])
    m.blend_method='HASHED' if hasattr(m,'blend_method') else None
    me.materials.append(m)
    o.visible_shadow=False
    return o,((lan[0]-w/2)*s,(h-lan[1])*s)
d3,lan3=card('dio03','dio03c.png',1.85,(126,152))
d4,lan4=card('dio04','dio04c.png',1.80,(44,606))
XD=-0.25
def ypos(t):  # walking toward camera, eases to a stop at 3.55
    k=min(1,t/3.55); return 8.6-3.6*(k*(1.6-0.6*k))
lantern=bpy.data.objects.new('lantern',None); S.collection.objects.link(lantern)
li=bpy.data.lights.new('lan','POINT'); li.energy=55; li.color=(1.0,0.56,0.22); li.shadow_soft_size=0.06
lo=bpy.data.objects.new('lanL',li); S.collection.objects.link(lo)
sh=bpy.data.images.load(D+'/../shadow.png')
shm=bpy.data.materials.new('shm'); shm.use_nodes=True; N=shm.node_tree.nodes; L=shm.node_tree.links
for k in list(N): N.remove(k)
o_=N.new('ShaderNodeOutputMaterial'); t_=N.new('ShaderNodeTexImage'); t_.image=sh; tr_=N.new('ShaderNodeBsdfTransparent'); em_=N.new('ShaderNodeEmission'); em_.inputs[0].default_value=(0,0,0,1)
mx_=N.new('ShaderNodeMixShader'); mt=N.new('ShaderNodeMath'); mt.operation='MULTIPLY'; mt.inputs[1].default_value=0.75
L.new(t_.outputs[1],mt.inputs[0]); L.new(mt.outputs[0],mx_.inputs[0]); L.new(tr_.outputs[0],mx_.inputs[1]); L.new(em_.outputs[0],mx_.inputs[2]); L.new(mx_.outputs[0],o_.inputs[0])
bpy.ops.mesh.primitive_plane_add(size=1); shp=bpy.context.active_object; shp.scale=(0.9,0.45,1); shp.data.materials.append(shm)
SWAP=3.9
times=[]
for f in range(1,NF+1):
    t=(f-1)/FPS; y=ypos(t)
    walking=t<3.55
    bob=0.025*abs(math.sin(math.pi*1.8*t)) if walking else 0
    sway=0.03*math.sin(math.pi*1.8*t) if walking else 0
    for ob in (d3,d4): ob.location=(XD+sway,y,bob)
    d3.hide_render = t>=SWAP; d4.hide_render = t<SWAP
    d3.keyframe_insert('location',frame=f); d4.keyframe_insert('location',frame=f)
    d3.keyframe_insert('hide_render',frame=f); d4.keyframe_insert('hide_render',frame=f)
    ln=lan3 if t<SWAP else lan4
    swing=0.02*math.sin(math.pi*1.8*t+0.6) if walking else 0.012*math.sin(6*t)
    lp=(XD+sway+ln[0]+swing,y-0.08,bob+ln[1])
    lantern.location=lp; lantern.keyframe_insert('location',frame=f)
    lo.location=(lp[0],lp[1]-0.12,lp[2]); lo.keyframe_insert('location',frame=f)
    li.energy=55*(1+0.08*math.sin(23*t)+0.05*math.sin(37*t+1)); li.keyframe_insert('energy',frame=f)
    shp.location=(XD+sway,y-0.05,0.003); shp.keyframe_insert('location',frame=f)
for ob in (d3,d4,shp,lantern,lo):
    if ob.animation_data and ob.animation_data.action:
        try:
            for fc in ob.animation_data.action.fcurves:
                for k in fc.keyframe_points: k.interpolation='LINEAR'
        except Exception: pass
# ---- render camera
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); S.collection.objects.link(cam)
cam.rotation_euler=(math.radians(90),0,0); cam.data.sensor_fit='HORIZONTAL'; cam.data.sensor_width=36
cam.data.clip_start=0.05
cam.data.dof.use_dof=True; cam.data.dof.focus_object=lantern; cam.data.dof.aperture_fstop=2.4
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def lerp(a,b,k): return tuple(a[i]+(b[i]-a[i])*k for i in range(len(a)))
K=[ # t, loc, lens, shiftx, shifty, fstop
 (0.0,(XD-0.25,5.2,1.55),62,0.0,0.0,2.0),
 (0.55,(XD-0.22,4.9,1.55),58,0.0,0.0,2.0),
 (3.55,(0.0,0.35,1.58),27,0.12,-0.015,4.0),
 (4.25,(0.0,0.6,1.5),28,0.11,-0.02,4.0),
 (5.1,(XD+lan4[0]+0.02,5.0-1.75,lan4[1]+0.08),48,0.0,0.0,1.8)]
for f in range(1,NF+1):
    t=(f-1)/FPS
    for a,b in zip(K,K[1:]):
        if a[0]<=t<=b[0]: k=(t-a[0])/(b[0]-a[0]); break
    else: a=b=K[-1]; k=0
    k=ease(k) if a[0]!=4.25 else k**2.2
    loc=lerp(a[1],b[1],k); cam.location=loc
    cam.data.lens=a[2]+(b[2]-a[2])*k; cam.data.shift_x=a[3]+(b[3]-a[3])*k; cam.data.shift_y=a[4]+(b[4]-a[4])*k
    cam.data.dof.aperture_fstop=a[5]+(b[5]-a[5])*k
    cam.keyframe_insert('location',frame=f)
    for p in ('lens','shift_x','shift_y'): cam.data.keyframe_insert(p,frame=f)
    cam.data.dof.keyframe_insert('aperture_fstop',frame=f)
S.camera=cam; R.resolution_x=1920; R.resolution_y=1080
# lantern screen positions for 2D glow
pos={}
for f in range(1,NF+1):
    S.frame_set(f); p=world_to_camera_view(S,cam,lantern.matrix_world.translation)
    pos[f]=(p.x*1920,(1-p.y)*1080,p.z,cam.data.lens)
json.dump(pos,open(D+'/b8a_lantern.json','w'))
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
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
S.cycles.samples=int(args[1]) if len(args)>1 else 32
S.cycles.use_denoising=True; S.cycles.max_bounces=3; S.cycles.diffuse_bounces=1; S.cycles.glossy_bounces=1; S.cycles.transparent_max_bounces=8
R.resolution_percentage=int(args[2]) if len(args)>2 else 100
R.use_motion_blur=True; R.motion_blur_shutter=0.5; R.use_persistent_data=True
R.image_settings.file_format='JPEG'; R.image_settings.quality=94
S.view_settings.view_transform='Standard'
os.makedirs(D+'/st',exist_ok=True); os.makedirs(D+'/fra',exist_ok=True)
if mode=='check': print('CHECK OK',lan3,lan4)
elif mode=='still':
    for s in [0.0,1.5,3.55,4.0,4.7,5.1]:
        S.frame_set(T(s)); R.filepath=D+f'/st/a_{s}.jpg'; bpy.ops.render.render(write_still=True)
    S.camera=pc; R.resolution_x=PW; R.resolution_y=PH; S.frame_set(1)
    d3.hide_render=True; d4.hide_render=True; shp.hide_render=True; lo.hide_render=True
    R.filepath=D+'/st/a_photo.jpg'; bpy.ops.render.render(write_still=True)
else:
    S.frame_start=int(args[3]); S.frame_end=int(args[4]); R.filepath=os.path.join(D,'fra','f'); bpy.ops.render.render(animation=True)
