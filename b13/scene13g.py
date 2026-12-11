# Block 13 globe: Memphis at night -> swing to India -> India's lights lift off, form "38,000", rush past camera.
import bpy, math, sys, os, json, random
from mathutils import Vector, Euler
D=os.path.dirname(os.path.abspath(__file__))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'still'
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; FPS=30; S.render.fps=FPS; S.frame_start=1; S.frame_end=1+round(12*FPS)
T=lambda s:1+round(s*FPS)
R0=6.371
def nd(nt,t): return nt.nodes.new(t)
# ---------- Earth ----------
bpy.ops.mesh.primitive_uv_sphere_add(segments=256,ring_count=128,radius=R0); E=bpy.context.object; bpy.ops.object.shade_smooth()
m=bpy.data.materials.new('earth'); m.use_nodes=True; nt=m.node_tree; L=nt.links; out=nt.nodes['Material Output']; nt.nodes.remove(nt.nodes['Principled BSDF'])
tc=nd(nt,'ShaderNodeTexCoord'); sep=nd(nt,'ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sep.inputs[0])
at=nd(nt,'ShaderNodeMath'); at.operation='ARCTAN2'; L.new(sep.outputs[1],at.inputs[0]); L.new(sep.outputs[0],at.inputs[1])
u=nd(nt,'ShaderNodeMath'); u.operation='MULTIPLY_ADD'; u.inputs[1].default_value=1/(2*math.pi); u.inputs[2].default_value=0.5; L.new(at.outputs[0],u.inputs[0])
zr=nd(nt,'ShaderNodeMath'); zr.operation='DIVIDE'; zr.inputs[1].default_value=R0; L.new(sep.outputs[2],zr.inputs[0])
asn=nd(nt,'ShaderNodeMath'); asn.operation='ARCSINE'; L.new(zr.outputs[0],asn.inputs[0])
v=nd(nt,'ShaderNodeMath'); v.operation='MULTIPLY_ADD'; v.inputs[1].default_value=1/math.pi; v.inputs[2].default_value=0.5; L.new(asn.outputs[0],v.inputs[0])
cb=nd(nt,'ShaderNodeCombineXYZ'); L.new(u.outputs[0],cb.inputs[0]); L.new(v.outputs[0],cb.inputs[1])
tx=nd(nt,'ShaderNodeTexImage'); tx.image=bpy.data.images.load(os.path.join(D,'blackmarble.jpg')); tx.interpolation='Cubic'; tx.extension='EXTEND'; L.new(cb.outputs[0],tx.inputs[0])
em=nd(nt,'ShaderNodeEmission'); L.new(tx.outputs['Color'],em.inputs['Color']); em.inputs['Strength'].default_value=1.6
L.new(em.outputs[0],out.inputs[0]); E.data.materials.append(m)
for t,v in [(9.9,1.6),(10.4,0.8)]:
    em.inputs['Strength'].default_value=v; em.inputs['Strength'].keyframe_insert('default_value',frame=T(t))
# atmosphere rim
bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=R0*1.018); A=bpy.context.object; bpy.ops.object.shade_smooth()
am=bpy.data.materials.new('atm'); am.use_nodes=True; nt=am.node_tree; L=nt.links; out=nt.nodes['Material Output']; nt.nodes.remove(nt.nodes['Principled BSDF'])
lw=nd(nt,'ShaderNodeLayerWeight'); lw.inputs[0].default_value=0.25
pw=nd(nt,'ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=3.0; L.new(lw.outputs['Facing'],pw.inputs[0])
e2=nd(nt,'ShaderNodeEmission'); e2.inputs['Color'].default_value=(0.25,0.45,1.0,1); L.new(pw.outputs[0],e2.inputs['Strength'])
tr=nd(nt,'ShaderNodeBsdfTransparent'); ad=nd(nt,'ShaderNodeAddShader'); L.new(tr.outputs[0],ad.inputs[0]); L.new(e2.outputs[0],ad.inputs[1]); L.new(ad.outputs[0],out.inputs[0])
am.blend_method='BLEND' if hasattr(am,'blend_method') else None; A.data.materials.append(am)
# rotation so (lon,lat) faces +X
def rot(lon,lat): return (0.0,math.radians(lat),math.radians(-lon))
for o in (E,A): o.rotation_mode='ZYX'
KEYS=[(8.8,-90.05,35.15),(9.0,-90.05,35.15),(9.8,79.0,22.5),(12.0,79.0,22.5)]
for t,lo,la in KEYS:
    for o in (E,A): o.rotation_euler=rot(lo,la); o.keyframe_insert('rotation_euler',frame=T(t))
# world: black + sparse stars
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; wn=W.node_tree; bg=wn.nodes['Background']
vo=wn.nodes.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE' if False else 'F1'; vo.inputs['Scale'].default_value=180
ramp=wn.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position=0.0; ramp.color_ramp.elements[0].color=(1,1,1,1); ramp.color_ramp.elements[1].position=0.04; ramp.color_ramp.elements[1].color=(0,0,0,1)
wn.links.new(vo.outputs['Distance'],ramp.inputs[0]); wn.links.new(ramp.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=0.25
# ---------- camera ----------
bpy.ops.object.empty_add(location=(0,0,0)); tgt=bpy.context.object
bpy.ops.object.camera_add(location=(R0+1,0,0)); cam=bpy.context.object; S.camera=cam; cam.data.lens=35; cam.data.sensor_width=36; cam.data.clip_start=0.005
c=cam.constraints.new('TRACK_TO'); c.target=tgt; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
for t,dist,zoff in [(8.8,0.4,0.0),(9.25,13.0,0.0),(9.8,4.6,0.0),(12.0,3.9,0.0)]:
    cam.location=(R0+dist,0,zoff); cam.keyframe_insert('location',frame=T(t))
# ---------- India's lights ----------
pts=json.load(open(os.path.join(D,'india_lights.json'))); tgts=json.load(open(os.path.join(D,'num38k_pts.json')))
rng=random.Random(4)
while len(pts)<len(tgts): p=rng.choice(pts); pts.append([p[0]+rng.uniform(-.15,.15),p[1]+rng.uniform(-.15,.15),p[2]])
Rm=Euler(rot(79.0,22.5),'ZYX').to_matrix()
lm=bpy.data.materials.new('light'); lm.use_nodes=True; nt=lm.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
le=nt.nodes.new('ShaderNodeEmission'); le.inputs['Color'].default_value=(1.0,0.62,0.22,1); le.inputs['Strength'].default_value=9.0
nt.links.new(le.outputs[0],nt.nodes['Material Output'].inputs[0])
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); proto=bpy.context.object; proto.data.materials.append(lm); mesh=proto.data
bpy.data.objects.remove(proto)
CAMX=R0+3.9; PLX=CAMX-2.4
for i,(tg) in enumerate(tgts):
    lo,la,b=pts[i]
    lr,br=math.radians(lo),math.radians(la)
    p0=Rm@Vector((math.cos(br)*math.cos(lr),math.cos(br)*math.sin(lr),math.sin(br)))*R0*1.001
    n=p0.normalized()
    o=bpy.data.objects.new(f'L{i}',mesh); S.collection.objects.link(o)
    r=0.0045+0.004*b
    d0=rng.uniform(0,0.3)       # stagger lift
    t_up=9.95+d0; t_form=10.35+rng.uniform(0,0.15); t_out=11.0+rng.uniform(0,0.25)
    pf=Vector((PLX,tg[0],tg[1]))
    def K(t,pos,s):
        o.location=pos; o.scale=(s,s,s); o.keyframe_insert('location',frame=T(t)); o.keyframe_insert('scale',frame=T(t))
    K(9.85,p0,0.0001); K(t_up-0.05,p0,0.0001); K(t_up,p0,r); K(t_up+0.25,p0+n*0.25,r*1.2)
    mid=(p0+n*0.25).lerp(pf,0.5)+Vector((0.6,0,0))
    K(t_form-0.15,mid,r*1.1); K(t_form+0.25,pf,0.0045); K(t_out,pf,0.0045)
    K(t_out+0.35,Vector((CAMX+0.6,tg[0]*0.3,tg[1]*0.3-0.4)),0.006)
# ---------- render ----------
R=S.render; R.engine='CYCLES'; R.resolution_x=1920; R.resolution_y=1080
S.cycles.samples=int(args[1]) if len(args)>1 else 16; S.cycles.use_denoising=True
R.use_motion_blur=True; R.motion_blur_shutter=0.5
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
if os.environ.get('GPU'):
    pr=bpy.context.preferences.addons['cycles'].preferences
    for dt in ('OPTIX','CUDA'):
        try: pr.compute_device_type=dt; pr.get_devices(); [setattr(d,'use',True) for d in pr.devices]; S.cycles.device='GPU'; S.cycles.denoiser='OPTIX' if dt=='OPTIX' else 'OPENIMAGEDENOISE'; break
        except Exception: pass
if os.environ.get('SMALL'): R.resolution_percentage=40
R.image_settings.file_format='JPEG'; R.image_settings.quality=94
if mode=='still':
    for t in [float(x) for x in args[2:]]:
        S.frame_set(T(t)); R.filepath=os.path.join(D,'stg',f't{t:05.2f}.jpg'); bpy.ops.render.render(write_still=True)
elif mode=='anim':
    S.frame_start=int(args[2]); S.frame_end=int(args[3]); R.filepath=os.path.join(D,os.environ.get('OUTD','frg'),'f'); bpy.ops.render.render(animation=True)
