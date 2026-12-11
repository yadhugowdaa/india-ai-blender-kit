# Block 8 shot B: engineer walks the jet bridge toward the campus door (camera projection 2.5D)
# blender -b --factory-startup -P scene_b8a.py -- still|anim [samples] [pct] [f0] [f1]
import bpy, math, sys, os, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
D=os.path.dirname(os.path.abspath(__file__)); I=D+'/in/'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'still'
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; FPS=30; S.render.fps=FPS
DUR=2.2; NF=round(DUR*FPS)+1; S.frame_start=1; S.frame_end=NF
T=lambda s:1+round(s*FPS)
R=S.render; R.resolution_x=1920; R.resolution_y=1080
# ---- photo camera matching plate 10 (empty bridge, campus door). VP ~ (950,400)
PW,PH=1672,941; FPX=1115.0
pc=bpy.data.objects.new('photo',bpy.data.cameras.new('photo')); S.collection.objects.link(pc)
pc.location=(0,0,1.35); pc.rotation_euler=(math.radians(90),0,0)
pc.data.sensor_fit='HORIZONTAL'; pc.data.sensor_width=36; pc.data.lens=36*FPX/PW
pc.data.shift_x=-(950-PW/2)/PW; pc.data.shift_y=(400-PH/2)/PW
S.camera=pc; R.resolution_x=PW; R.resolution_y=PH
bpy.context.view_layer.update()
plate=bpy.data.images.load(I+'10.png')
def plate_mat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
    for k in list(N): N.remove(k)
    o=N.new('ShaderNodeOutputMaterial'); t=N.new('ShaderNodeTexImage'); t.image=plate; t.extension='EXTEND'
    uv=N.new('ShaderNodeUVMap'); L.new(uv.outputs[0],t.inputs[0])
    e=N.new('ShaderNodeEmission'); e.inputs[1].default_value=1.0; L.new(t.outputs[0],e.inputs[0])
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
XL,XR,ZC,YB=-1.37,1.17,2.45,4.36
grid('floor',30,60,lambda u,v:(XL+(XR-XL)*u,0.25+(YB-0.25)*v,0))
grid('ceil',30,60,lambda u,v:(XL+(XR-XL)*u,0.25+(YB-0.25)*v,ZC))
grid('wallL',60,30,lambda u,v:(XL,0.25+(YB-0.25)*u,ZC*v))
grid('wallR',60,30,lambda u,v:(XR,0.25+(YB-0.25)*u,ZC*v))
grid('back',40,40,lambda u,v:(XL+(XR-XL)*u,YB,ZC*v))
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
eng,_=card('eng','eng11c.png',1.76,(0,0))
foc=bpy.data.objects.new('foc',None); S.collection.objects.link(foc)
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
for f in range(1,NF+1):
    t=(f-1)/FPS
    y=0.95+1.45*t            # walks ~1.45 m/s toward the door
    ph=math.pi*2*0.95*t
    eng.location=(-0.12+0.025*math.sin(ph),y,0.03*abs(math.sin(ph))); eng.keyframe_insert('location',frame=f)
    foc.location=(eng.location.x,y,1.4); foc.keyframe_insert('location',frame=f)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); S.collection.objects.link(cam)
cam.rotation_euler=(math.radians(90),0,0); cam.data.sensor_fit='HORIZONTAL'; cam.data.sensor_width=36; cam.data.clip_start=0.05
cam.data.dof.use_dof=True; cam.data.dof.focus_object=foc; cam.data.dof.aperture_fstop=3.5
for f in range(1,NF+1):
    t=(f-1)/FPS; k=ease(t/2.2)*0.55+0.45*(t/2.2)
    cam.location=(-0.05+0.03*math.sin(2*t),0.3+2.6*k,1.42-0.24*k+0.015*math.sin(math.pi*2*0.95*t+0.5))
    cam.data.lens=26+6*k
    cam.data.shift_x=-(950-PW/2)/PW*(1-k); cam.data.shift_y=(400-PH/2)/PW*(1-k)
    cam.keyframe_insert('location',frame=f)
    for p in ('lens','shift_x','shift_y'): cam.data.keyframe_insert(p,frame=f)
S.camera=cam; R.resolution_x=1920; R.resolution_y=1080
# door centre on screen per frame (for 2D light bloom)
pos={}
door=Vector((-0.1,YB,1.2))
for f in range(1,NF+1):
    S.frame_set(f); p=world_to_camera_view(S,cam,door); pos[f]=(p.x*1920,(1-p.y)*1080,cam.data.lens)
json.dump(pos,open(D+'/b8b_door.json','w'))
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
os.makedirs(D+'/st',exist_ok=True); os.makedirs(D+'/frb',exist_ok=True)
if mode=='check': print('CHECK OK')
elif mode=='still':
    for s in [0.0,1.0,2.2]:
        S.frame_set(T(s)); R.filepath=D+f'/st/b_{s}.jpg'; bpy.ops.render.render(write_still=True)
    S.camera=pc; R.resolution_x=PW; R.resolution_y=PH; S.frame_set(1)
    eng.animation_data_clear(); eng.hide_render=True
    R.filepath=D+'/st/b_photo.jpg'; bpy.ops.render.render(write_still=True)
else:
    S.frame_start=int(args[3]); S.frame_end=int(args[4]); R.filepath=os.path.join(D,'frb','f'); bpy.ops.render.render(animation=True)
