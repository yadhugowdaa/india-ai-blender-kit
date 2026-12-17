# Block 16 Part G: Google office (ChatGPT screen pulls back, NYT 'code red' sheet, revenue cash stack with SEARCH 57% band,
# red beacon) -> slide sideways through the glass doorway -> Microsoft office (signed $13B cheque on easel, wall meter rolls to 13).
# Part L (lab push into the screen) is rendered by b15/scene15.py with K2=keys16L.json.  args: mode samples [times | start end]
import bpy, math, sys, os, json
from mathutils import Vector, Euler
D=os.path.dirname(os.path.abspath(__file__)); RT=os.path.dirname(D)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'still'
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S=bpy.context.scene; FPS=30; S.render.fps=FPS
T=lambda s:1+round(s*FPS)
P=lambda n: os.path.join(D,n)
K=json.load(open(P(os.environ.get('KEYS','keys16.json'))))
_imgs={}
def img(n,nc=False):
    if n in _imgs: return _imgs[n]
    i=bpy.data.images.load(P(n)); _imgs[n]=i
    if nc: i.colorspace_settings.name='Non-Color'
    return i
exec(open(os.path.join(RT,'kit3d.py')).read())
R=S.render; R.engine='CYCLES'; R.resolution_x=1920; R.resolution_y=1080
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(0.01,0.01,0.012,1)
S.frame_start=T(K['start']); S.frame_end=T(K['end'])
# ---------------- corridor of offices: Google x 0..4, Microsoft x 4..8; back wall y=3; open front (corridor y<0)
CH_=2.8
plane('carpet',(8,0.5,0),20,8,texmat('carpet','76.png',0.9,scale=(10,4,1)))
plane('ceiling',(8,0.5,CH_),20,8,texmat('ceil','77.png',0.8,scale=(8.3,3.3,1)),rot=(math.radians(180),0,0))
gw=texmat('gwall','73.png',0.8,box=True,scale=(0.45,0.45,0.45)); mw=texmat('mwall','75.png',0.6,box=True,scale=(0.4,0.4,0.4))
box('gback',(2,3.05,CH_/2),(4,0.1,CH_),gw); box('gleft',(-0.05,1.5,CH_/2),(0.1,3,CH_),gw)
box('mback',(6,3.05,CH_/2),(4,0.1,CH_),mw)
# glass partition at x=4 with a doorway (y 0.25..1.15)
al=flat('alu',(0.7,0.72,0.75,1),0.3,1.0)
gm,gnt,gbs=newmat('glass'); gbs.inputs['Transmission Weight'].default_value=1.0; gbs.inputs['Roughness'].default_value=0.03; gbs.inputs['IOR'].default_value=1.45
DY0,DY1=0.25,1.25
plane('glassA',(4,(DY1+3)/2,CH_/2),3-DY1,CH_,gm,rot=(math.radians(90),0,math.radians(90)))
plane('glassB',(4,(DY0-0.4)/2,CH_/2),DY0+0.4,CH_,gm,rot=(math.radians(90),0,math.radians(90)))
plane('glassT',(4,(DY0+DY1)/2,(2.15+CH_)/2),DY1-DY0,CH_-2.15,gm,rot=(math.radians(90),0,math.radians(90)))
for y in (DY0,DY1,2.1,3.0,-0.4): box('mull',(4,y,CH_/2),(0.05,0.05,CH_),al)
box('mullH',(4,1.3,2.15),(0.05,3.4,0.05),al); box('mullB',(4,1.3,0.02),(0.06,3.4,0.04),al)
def partition(px):
    plane('glassA',(px,(DY1+3)/2,CH_/2),3-DY1,CH_,gm,rot=(math.radians(90),0,math.radians(90)))
    plane('glassB',(px,(DY0-0.4)/2,CH_/2),DY0+0.4,CH_,gm,rot=(math.radians(90),0,math.radians(90)))
    plane('glassT',(px,(DY0+DY1)/2,(2.15+CH_)/2),DY1-DY0,CH_-2.15,gm,rot=(math.radians(90),0,math.radians(90)))
    for y in (DY0,DY1,2.1,3.0,-0.4): box('mull',(px,y,CH_/2),(0.05,0.05,CH_),al)
    box('mullH',(px,1.3,2.15),(0.05,3.4,0.05),al); box('mullB',(px,1.3,0.02),(0.06,3.4,0.04),al)
partition(8.0)
# desks
dm=texmat('desk','74.png',0.5)
def desk(cx,cy,w=1.6,d=0.8):
    box('desk',(cx,cy,0.735),(w,d,0.03),dm)
    for sx in (-1,1):
        for sy in (-1,1): box('leg',(cx+sx*(w/2-0.05),cy+sy*(d/2-0.05),0.36),(0.04,0.04,0.72),al)
GX,GY=2.0,1.7; desk(GX,GY)
# monitor identical to the Block 15 lab screen (swap point)
MX,MY,MZ=GX,1.95,0.75+0.04+0.09+0.002
box('mon',(MX,MY,MZ),(0.26,0.02,0.18),flat('monb',(0.03,0.03,0.035,1),0.4))
plane('scr',(MX,MY-0.011,MZ+0.005),0.23,0.15,emis('scrm',(1,1,1,1),1.6,'chat16.png'),rot=(math.radians(90),0,0))
card('stk','stk_date.png',(MX+0.06,MY-0.0112,MZ-0.08),0.085,rot=(math.radians(90),0,0),rough=0.6)
box('monst',(MX,MY+0.01,0.75+0.02),(0.06,0.06,0.04),flat('monb2',(0.05,0.05,0.05,1),0.5))
box('monneck',(MX,MY+0.012,0.75+0.05),(0.025,0.012,0.06),flat('monb3',(0.05,0.05,0.05,1),0.5))
# pinboard with the real NYT headline sheet, right of the monitor
PBX,PBY=2.47,1.98
box('pinboard',(PBX,PBY+0.012,0.75+0.21),(0.56,0.02,0.34),texmat('cork','74.png',0.9,hsv=(0.4,0.55)))
box('pbfoot',(PBX,PBY+0.03,0.75+0.02),(0.4,0.12,0.03),al)
card('nyt','nyt_sheet.png',(PBX,PBY-0.0015,0.75+0.22),0.5,rot=(math.radians(90),0,0),rough=0.7)
for x in (-0.22,0.22): cyl('pin',(PBX+x,PBY-0.004,0.75+0.33),0.006,0.008,flat('pinr',(0.75,0.06,0.05,1),0.3),rot=(math.radians(90),0,0))
# Alphabet revenue cash stack (10 slabs), SEARCH 57% band over the bottom 57%
CX,CY=1.52,1.82; sw,sd,shh=0.30,0.15,0.03
btm=texmat('btop','66.png',0.7,hsv=(1.9,0.6)); bsd=texmat('bside','67.png',0.7,hsv=(1.9,0.6))
for i in range(10):
    b=box(f'slab{i}',(CX,CY,0.75+shh/2+i*shh),(sw,sd,shh*0.98),bsd); b.data.materials.append(btm)
    for p in b.data.polygons: p.material_index=1 if p.normal.z>0.5 else 0
card('band','band_search.png',(CX,CY-sd/2-0.002,0.75+0.30*0.57/2),0.304,rot=(math.radians(90),0,0),rough=0.6)
card('lblalpha','lbl_alpha.png',(CX,CY,0.75+0.30+0.047),0.2,rot=(math.radians(84),0,0),rough=0.6)
box('lblfoot',(CX,CY+0.02,0.75+0.30+0.004),(0.16,0.04,0.008),al)
# red alarm beacon: dome + rotating spot
BX,BY=2.42,1.55
cyl('bbase',(BX,BY,0.75+0.02),0.045,0.04,flat('bb',(0.08,0.08,0.08,1),0.5))
bd=cyl('bdome',(BX,BY,0.75+0.07),0.038,0.07,None)
dmat=emis('bdm',(1,0.05,0.03,1),0.0); keyv(dmat.node_tree.nodes['Emission'].inputs[1],K['beacon_on'])
bd.data.materials.append(dmat)
bpy.ops.object.light_add(type='SPOT',location=(BX,BY,0.75+0.075)); sp=bpy.context.object; sp.data.color=(1,0.08,0.05); sp.data.spot_size=math.radians(50); sp.data.shadow_soft_size=0.01
for t,e in K['beacon_light']: sp.data.energy=e*2; sp.data.keyframe_insert('energy',frame=T(t))
bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
t0,t1=K['beacon_spin']; n=int((t1-t0)*1.6)+1
for i in range(n+1):
    sp.rotation_euler=(math.radians(90),0,math.radians(360*i)); sp.keyframe_insert('rotation_euler',frame=T(t0+i/1.6))
bpy.context.preferences.edit.keyframe_new_interpolation_type='BEZIER'
# Google-colour LED strips on the back wall (no logo)
for i,c in enumerate([(0.26,0.52,0.96,1),(0.92,0.26,0.21,1),(0.98,0.74,0.02,1),(0.20,0.66,0.33,1)]):
    plane(f'led{i}',(0.6+i*0.95,2.995,2.35),0.8,0.03,emis(f'le{i}',c,6.0),rot=(math.radians(90),0,0))
bpy.ops.object.light_add(type='AREA',location=(2.0,0.8,2.6)); l=bpy.context.object; l.data.energy=90; l.data.size=1.6; l.data.color=(0.8,0.85,1.0)
bpy.ops.object.light_add(type='AREA',location=(1.2,1.0,1.6)); l=bpy.context.object; l.data.energy=25; l.data.size=0.8; l.data.color=(0.9,0.92,1.0)
l.rotation_euler=(Vector((1.6,1.8,0.9))-l.location).to_track_quat('-Z','Y').to_euler()
# ---------------- Microsoft office: warm, signed cheque on an easel, wall meter
MSX=6.0; desk(MSX,1.6,w=1.8)
ez=0.75+0.02
box('easelbar',(MSX,1.55,ez+0.03),(1.06,0.05,0.03),flat('wd',(0.35,0.22,0.12,1),0.6))
for sx in (-0.4,0.4): box('easelleg',(MSX+sx,1.63,ez+0.2),(0.025,0.025,0.4),flat('wd2',(0.35,0.22,0.12,1),0.6),rot=(math.radians(-12),0,0))
card('chqms','chq_ms.png',(MSX,1.565,ez+0.05+0.1665),1.0,rot=(math.radians(80),0,0),rough=0.55)
ML=json.load(open(P('meter_layout.json'))); MW=1.5; MH=MW*ML['PH']/ML['PW']; MZc=1.62; MYw=2.99
plane('meter',(MSX,MYw-0.02,MZc),MW,MH,texmat('mp','meter_panel.png',0.5,alpha=True,ext='CLIP'),rot=(math.radians(90),0,0))
box('meterback',(MSX,MYw+0.0,MZc),(MW,0.02,MH),flat('mb',(0.01,0.01,0.01,1),0.8))
wx0,wx1,wy0,wy1=ML['win']; ww=(wx1-wx0)/ML['PW']*MW; wh=(wy1-wy0)/ML['PH']*MH
wc=Vector((MSX-MW/2+(wx0+wx1)/2/ML['PW']*MW, MYw-0.01, MZc+MH/2-(wy0+wy1)/2/ML['PH']*MH))
ncell=14
stp=plane('mstrip',(0,0,0),ww,wh*ncell,emis('ms',(1,1,1,1),2.2,'meter_strip.png'),rot=(math.radians(90),0,0))
for v_ in stp.data.vertices: v_.co.y-= wh*ncell/2-wh/2
mm=stp.data.materials[0]; nt_=mm.node_tree; out_=nt_.nodes['Material Output']; em_=nt_.nodes['Emission']
gp=nd(nt_,'ShaderNodeNewGeometry'); sz=nd(nt_,'ShaderNodeSeparateXYZ'); nt_.links.new(gp.outputs['Position'],sz.inputs[0])
sb=nd(nt_,'ShaderNodeMath',operation='SUBTRACT'); sb.inputs[1].default_value=wc.z; nt_.links.new(sz.outputs[2],sb.inputs[0])
ad=nd(nt_,'ShaderNodeMath',operation='ABSOLUTE'); nt_.links.new(sb.outputs[0],ad.inputs[0])
lt=nd(nt_,'ShaderNodeMath',operation='LESS_THAN'); lt.inputs[1].default_value=wh*0.5; nt_.links.new(ad.outputs[0],lt.inputs[0])
trn=nd(nt_,'ShaderNodeBsdfTransparent'); mxs=nd(nt_,'ShaderNodeMixShader'); nt_.links.new(lt.outputs[0],mxs.inputs[0]); nt_.links.new(trn.outputs[0],mxs.inputs[1]); nt_.links.new(em_.outputs[0],mxs.inputs[2]); nt_.links.new(mxs.outputs[0],out_.inputs[0])
bpy.context.preferences.edit.keyframe_new_interpolation_type='CONSTANT'
for t,cell in K['meter']: stp.location=(wc.x,wc.y,wc.z+cell*wh); stp.keyframe_insert('location',frame=T(t))
bpy.context.preferences.edit.keyframe_new_interpolation_type='BEZIER'
for x in (5.2,6.8):
    bpy.ops.object.light_add(type='AREA',location=(x,0.6,2.6)); l=bpy.context.object; l.data.energy=150; l.data.size=1.4; l.data.color=(1,0.82,0.6)
bpy.ops.object.light_add(type='AREA',location=(MSX,0.4,1.7)); l=bpy.context.object; l.data.energy=40; l.data.size=1.0; l.data.color=(1,0.9,0.75)
l.rotation_euler=(Vector((MSX,1.6,1.1))-l.location).to_track_quat('-Z','Y').to_euler()
_o17=os.path.join(RT,'b17','office17.py')
if os.path.exists(_o17): exec(open(_o17).read())
_o18=os.path.join(RT,'b18','office18.py')
if os.path.exists(_o18): exec(open(_o18).read())
_o19=os.path.join(RT,'b19','office19.py')
if os.path.exists(_o19): exec(open(_o19).read())
_o20=os.path.join(RT,'b20','office20.py')
if os.path.exists(_o20): exec(open(_o20).read())
_o22=os.path.join(RT,'b22','office22.py')
if os.path.exists(_o22): exec(open(_o22).read())
_o23=os.path.join(RT,'b23','office23.py')
if os.path.exists(_o23): exec(open(_o23).read())
_o24=os.path.join(RT,'b24','office24.py')
if os.path.exists(_o24): exec(open(_o24).read())
_o25=os.path.join(RT,'b25','office25.py')
if os.path.exists(_o25): exec(open(_o25).read())
_o26=os.path.join(RT,'b26','office26.py')
if os.path.exists(_o26): exec(open(_o26).read())
_o27=os.path.join(RT,'b27','office27.py')
if os.path.exists(_o27): exec(open(_o27).read())
_o28=os.path.join(RT,'b28','office28.py')
if os.path.exists(_o28): exec(open(_o28).read())
_o29=os.path.join(RT,'b29','office29.py')
if os.path.exists(_o29): exec(open(_o29).read())
_o30=os.path.join(RT,'b30','office30.py')
if os.path.exists(_o30): exec(open(_o30).read())
_o31=os.path.join(RT,'b31','office31.py')
if os.path.exists(_o31): exec(open(_o31).read())
_o32=os.path.join(RT,'b32','office32.py')
if os.path.exists(_o32): exec(open(_o32).read())
_o33=os.path.join(RT,'b33','office33.py')
if os.path.exists(_o33): exec(open(_o33).read())
_o34=os.path.join(RT,'b34','office34.py')
if os.path.exists(_o34): exec(open(_o34).read())
# ---------------- camera ----------------
bpy.ops.object.camera_add(); cam=bpy.context.object; S.camera=cam; cam.data.sensor_width=36; cam.data.clip_start=0.005; cam.data.clip_end=200
prev=None
for k in K['cam']:
    t,x,y,z=k[:4]
    if k[4]=='E': e=Euler((math.radians(k[5]),math.radians(k[6]),math.radians(k[7])),'XYZ'); lens=k[8]
    else:
        d=Vector((k[4],k[5],k[6]))-Vector((x,y,z)); e=d.to_track_quat('-Z','Y').to_euler('XYZ',prev) if prev else d.to_track_quat('-Z','Y').to_euler('XYZ'); lens=k[7]
    if prev: e.make_compatible(prev)
    prev=e.copy()
    cam.location=(x,y,z); cam.rotation_euler=e; cam.data.lens=lens
    cam.keyframe_insert('location',frame=T(t)); cam.keyframe_insert('rotation_euler',frame=T(t)); cam.data.keyframe_insert('lens',frame=T(t))
if 'FADE34' in globals():
    _fp=plane('fade34p',(0,0,0),0.3,0.3,FADE34); _fp.parent=cam; _fp.location=(0,0,-0.03)
cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=K['dof'][0]
for t,dist in K['dof'][1]: cam.data.dof.focus_distance=dist; cam.data.dof.keyframe_insert('focus_distance',frame=T(t))
S.cycles.samples=int(args[1]) if len(args)>1 else 16; S.cycles.use_denoising=True; S.cycles.max_bounces=6
R.use_motion_blur=True; R.motion_blur_shutter=0.25
if os.environ.get('GPU'):
    pr=bpy.context.preferences.addons['cycles'].preferences
    for dt in ('OPTIX','CUDA'):
        try: pr.compute_device_type=dt; pr.get_devices(); [setattr(d,'use',True) for d in pr.devices]; S.cycles.device='GPU'; S.cycles.denoiser='OPTIX' if dt=='OPTIX' else 'OPENIMAGEDENOISE'; break
        except Exception: pass
R.resolution_percentage=int(os.environ.get('PCT','100'))
R.image_settings.file_format='JPEG'; R.image_settings.quality=93
OUTD=os.environ.get('OUTD','fr')
if mode=='still':
    os.makedirs(P('st'),exist_ok=True)
    for t in [float(x) for x in args[2:]]:
        S.frame_set(T(t)); R.filepath=P(f'st/{t:05.2f}.jpg'); bpy.ops.render.render(write_still=True)
elif mode=='anim':
    S.frame_start=int(args[2]); S.frame_end=int(args[3]); R.filepath=P(OUTD+'/f'); bpy.ops.render.render(animation=True)
