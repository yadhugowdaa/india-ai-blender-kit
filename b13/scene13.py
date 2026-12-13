# Block 13 floor + graph scene (Colossus chip field, India patch, Stanford bars). Block time t in seconds; frame = 1+round(t*30)
import bpy, math, sys, os, random
D=os.path.dirname(os.path.abspath(__file__))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'still'
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; FPS=30; S.render.fps=FPS; S.frame_start=1; S.frame_end=1+round(32.6*FPS)
T=lambda s:1+round(s*FPS)
CHIP=os.path.join(D,'chip.png') if os.path.exists(os.path.join(D,'chip.png')) else os.path.join(D,'chip_ph.png')
LED=os.path.join(D,'led.png') if os.path.exists(os.path.join(D,'led.png')) else os.path.join(D,'led_ph.png')
CS=0.02; NF=1225; HF=NF*CS/2            # field 24.5 m, 1.5M cells
NP=195; PW=NP*CS                          # India patch 3.9 m, 38k cells
PX,PY0=15.2,-HF                           # patch centre x, bottom edge y
U=PW/4.3                                  # graph unit: patch == India bar 4.3
BX=PX+8.0                                 # Brazil bar centre x
def img(p): return bpy.data.images.load(p if os.path.isabs(p) else os.path.join(D,p))
def nd(nt,t,**kw):
    n=nt.nodes.new(t)
    for k,v in kw.items(): setattr(n,k,v)
    return n
def math_(nt,op,a,b=None,c=None):
    m=nd(nt,'ShaderNodeMath',operation=op)
    for i,v in enumerate((a,b,c)):
        if v is None: continue
        if isinstance(v,(int,float)): m.inputs[i].default_value=v
        else: nt.links.new(v,m.inputs[i])
    return m.outputs[0]
VALS={}
def val(nt,name,v0):
    n=nd(nt,'ShaderNodeValue'); n.name=name; n.outputs[0].default_value=v0; VALS.setdefault(name,[]).append(n); return n.outputs[0]
def setk(name,t,v,interp='BEZIER'):
    for n in VALS[name]:
        n.outputs[0].default_value=v; n.outputs[0].keyframe_insert('default_value',frame=T(t))
def chipmat(name,n_cells,x0,y0,tint,patch=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; L=nt.links
    out=nt.nodes['Material Output']; nt.nodes.remove(nt.nodes['Principled BSDF'])
    bs=nd(nt,'ShaderNodeBsdfPrincipled'); bs.inputs['Roughness'].default_value=0.6; bs.inputs['Metallic'].default_value=0.0
    geo=nd(nt,'ShaderNodeNewGeometry'); sep=nd(nt,'ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'],sep.inputs[0])
    cx=math_(nt,'DIVIDE',math_(nt,'SUBTRACT',sep.outputs[0],x0),CS); cy=math_(nt,'DIVIDE',math_(nt,'SUBTRACT',sep.outputs[1],y0),CS)
    fx=math_(nt,'FLOOR',cx); fy=math_(nt,'FLOOR',cy)
    lx=math_(nt,'FRACT',cx); ly=math_(nt,'FRACT',cy)
    uv=nd(nt,'ShaderNodeCombineXYZ'); L.new(lx,uv.inputs[0]); L.new(ly,uv.inputs[1])
    tx=nd(nt,'ShaderNodeTexImage'); tx.image=img(CHIP); tx.extension='EXTEND'; tx.interpolation='Linear'; L.new(uv.outputs[0],tx.inputs[0])
    tl=nd(nt,'ShaderNodeTexImage'); tl.image=img(LED); tl.extension='EXTEND'; tl.image.colorspace_settings.name='Non-Color'; L.new(uv.outputs[0],tl.inputs[0])
    cell=nd(nt,'ShaderNodeCombineXYZ'); L.new(fx,cell.inputs[0]); L.new(fy,cell.inputs[1])
    t=val(nt,'time',0)
    # wave: diagonal band sweeping the whole field together (training: one machine)
    d=math_(nt,'DIVIDE',math_(nt,'ADD',fx,fy),2*n_cells)
    ph=math_(nt,'FRACT',math_(nt,'SUBTRACT',math_(nt,'MULTIPLY',d,12.0),math_(nt,'MULTIPLY',t,1.1)))
    band=math_(nt,'MAXIMUM',math_(nt,'SUBTRACT',1.0,math_(nt,'MULTIPLY',math_(nt,'ABSOLUTE',math_(nt,'SUBTRACT',ph,0.5)),7.0)),0.0)
    band=math_(nt,'POWER',band,2.0)
    # twinkle: each chip on its own random beat
    wn=nd(nt,'ShaderNodeTexWhiteNoise'); wn.noise_dimensions='4D'; L.new(cell.outputs[0],wn.inputs['Vector'])
    L.new(math_(nt,'FLOOR',math_(nt,'MULTIPLY',t,4.0)),wn.inputs['W'])
    tw=math_(nt,'MULTIPLY',math_(nt,'GREATER_THAN',wn.outputs['Value'],0.8),val(nt,'twk_'+name,0))
    # per-cell idle variation + reveal (patch rains in)
    wn2=nd(nt,'ShaderNodeTexWhiteNoise'); wn2.noise_dimensions='3D'; L.new(cell.outputs[0],wn2.inputs['Vector'])
    rev=math_(nt,'LESS_THAN',wn2.outputs['Value'],val(nt,'rev_'+name,0 if patch else 1.01))
    base=math_(nt,'MULTIPLY_ADD',wn2.outputs['Value'],0.08,0.22)
    wave=math_(nt,'MULTIPLY',band,val(nt,'wave_'+name,0))
    bse=math_(nt,'MULTIPLY',base,val(nt,'idle',1.0))
    lvl=math_(nt,'ADD',math_(nt,'ADD',math_(nt,'MULTIPLY',bse,12.0),math_(nt,'MULTIPLY',wave,30.0)),math_(nt,'MULTIPLY',tw,30.0))
    ledc=math_(nt,'MULTIPLY',tl.outputs['Color'],lvl)
    glow=math_(nt,'ADD',math_(nt,'ADD',math_(nt,'MULTIPLY',bse,0.03),math_(nt,'MULTIPLY',wave,0.3)),math_(nt,'MULTIPLY',tw,0.35))
    e=math_(nt,'ADD',ledc,glow)
    e=math_(nt,'MULTIPLY',e,rev)
    em=nd(nt,'ShaderNodeEmission'); em.inputs['Color'].default_value=tint
    L.new(math_(nt,'MULTIPLY',e,val(nt,'emi',1.0)),em.inputs['Strength'])
    # base colour: chip photo, tinted saffron for India; flat ink when it becomes the bar
    mixc=nd(nt,'ShaderNodeMix'); mixc.data_type='RGBA'; mixc.blend_type='MULTIPLY'; mixc.inputs['Factor'].default_value=0.85 if patch else 0.0
    nzv=nd(nt,'ShaderNodeTexNoise'); nzv.inputs['Scale'].default_value=0.35; nzv.inputs['Detail'].default_value=3; L.new(geo.outputs['Position'],nzv.inputs['Vector'])
    var=nd(nt,'ShaderNodeMix'); var.data_type='RGBA'; var.blend_type='MULTIPLY'; var.inputs[0].default_value=1.0; L.new(tx.outputs['Color'],var.inputs[6])
    L.new(math_(nt,'MULTIPLY_ADD',nzv.outputs['Fac'],1.1,0.45),var.inputs[7])
    L.new(var.outputs[2],mixc.inputs[6]); mixc.inputs[7].default_value=(1.0,0.55,0.12,1)
    ink=nd(nt,'ShaderNodeMix'); ink.data_type='RGBA'; L.new(val(nt,'ink',0),ink.inputs['Factor']); L.new(mixc.outputs[2],ink.inputs[6])
    ink.inputs[7].default_value=(0.95,0.36,0.02,1) if patch else (0.9,0.88,0.82,1)
    L.new(ink.outputs[2],bs.inputs['Base Color'])
    add=nd(nt,'ShaderNodeAddShader'); L.new(bs.outputs[0],add.inputs[0]); L.new(em.outputs[0],add.inputs[1])
    # alpha: reveal * fade
    tr=nd(nt,'ShaderNodeBsdfTransparent'); mx=nd(nt,'ShaderNodeMixShader')
    L.new(math_(nt,'MULTIPLY',rev,val(nt,'fade_'+name,1.0)),mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(add.outputs[0],mx.inputs[2])
    L.new(mx.outputs[0],out.inputs[0]); return m
def plane(name,x,y,z,w,h,m):
    bpy.ops.mesh.primitive_plane_add(size=1,location=(x,y,z)); o=bpy.context.object; o.name=name
    o.scale=(w,h,1); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(m); return o
def imgmat(name,f,rough=0.85,emit=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; L=nt.links; out=nt.nodes['Material Output']
    bs=nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value=rough
    tx=nd(nt,'ShaderNodeTexImage'); tx.image=img(f); L.new(tx.outputs['Color'],bs.inputs['Base Color'])
    if emit: L.new(tx.outputs['Color'],bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value=emit
    a=math_(nt,'MULTIPLY',tx.outputs['Alpha'],val(nt,'fade_'+name,0.0))
    gr=val(nt,'grow_'+name,99.0)   # reveal where local y < grow (for painted-on / growing bars)
    geo=nd(nt,'ShaderNodeTexCoord'); sep=nd(nt,'ShaderNodeSeparateXYZ'); L.new(geo.outputs['Generated'],sep.inputs[0])
    a=math_(nt,'MULTIPLY',a,math_(nt,'LESS_THAN',sep.outputs[1],gr))
    L.new(a,bs.inputs['Alpha']); return m
def iplane(name,f,x,y,w,z=0.003,rough=0.85,emit=0.0,rot=0):
    im=img(f); h=w*im.size[1]/im.size[0]; o=plane(name,x,y,z,w,h,imgmat(name,f,rough,emit)); o.rotation_euler[2]=math.radians(rot); return o
# ---------------- world, lights ----------------
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; bg=W.node_tree.nodes['Background']; bg.inputs[0].default_value=(0.02,0.025,0.035,1); bg.inputs[1].default_value=0.3
bpy.ops.object.light_add(type='SUN',rotation=(math.radians(28),math.radians(-18),math.radians(30))); sun=bpy.context.object; sun.data.energy=0.15; sun.data.angle=math.radians(8)
def keysun(t,e): sun.data.energy=e; sun.data.keyframe_insert('energy',frame=T(t))
def keybg(t,s): bg.inputs[1].default_value=s; bg.inputs[1].keyframe_insert('default_value',frame=T(t))
# ---------------- concrete floor + graph paper (procedural) ----------------
fm=bpy.data.materials.new('floor'); fm.use_nodes=True; nt=fm.node_tree; L=nt.links; bs=nt.nodes['Principled BSDF']
geo=nd(nt,'ShaderNodeNewGeometry'); nz=nd(nt,'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=0.8; nz.inputs['Detail'].default_value=8; L.new(geo.outputs['Position'],nz.inputs['Vector'])
conc=nd(nt,'ShaderNodeMix'); conc.data_type='RGBA'; L.new(nz.outputs['Fac'],conc.inputs[0]); conc.inputs[6].default_value=(0.035,0.037,0.04,1); conc.inputs[7].default_value=(0.07,0.072,0.075,1)
# paper: cream + grain, grid every U (wobbly, faint)
nzp=nd(nt,'ShaderNodeTexNoise'); nzp.inputs['Scale'].default_value=40; nzp.inputs['Detail'].default_value=6; L.new(geo.outputs['Position'],nzp.inputs['Vector'])
paper=nd(nt,'ShaderNodeMix'); paper.data_type='RGBA'; L.new(nzp.outputs['Fac'],paper.inputs[0]); paper.inputs[6].default_value=(0.86,0.8,0.66,1); paper.inputs[7].default_value=(0.93,0.88,0.75,1)
sep=nd(nt,'ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'],sep.inputs[0])
wob=nd(nt,'ShaderNodeTexNoise'); wob.inputs['Scale'].default_value=0.15; L.new(geo.outputs['Position'],wob.inputs['Vector'])
def gridline(ax,origin):
    v=math_(nt,'ADD',math_(nt,'DIVIDE',math_(nt,'SUBTRACT',sep.outputs[ax],origin),U),math_(nt,'MULTIPLY',wob.outputs['Fac'],0.06))
    f=math_(nt,'ABSOLUTE',math_(nt,'SUBTRACT',math_(nt,'FRACT',v),0.5))
    return math_(nt,'GREATER_THAN',f,0.5-0.012)
g=math_(nt,'MAXIMUM',gridline(0,PX-PW/2),gridline(1,PY0))
gl=nd(nt,'ShaderNodeMix'); gl.data_type='RGBA'; L.new(math_(nt,'MULTIPLY',g,0.55),gl.inputs[0]); L.new(paper.outputs[2],gl.inputs[6]); gl.inputs[7].default_value=(0.42,0.5,0.6,1)
pf=nd(nt,'ShaderNodeMix'); pf.data_type='RGBA'; L.new(val(nt,'paper',0.0),pf.inputs[0]); L.new(conc.outputs[2],pf.inputs[6]); L.new(gl.outputs[2],pf.inputs[7])
ctx=nd(nt,'ShaderNodeTexImage'); ctx.image=img('concrete.jpg'); ctx.extension='MIRROR'
cmap=nd(nt,'ShaderNodeVectorMath'); cmap.operation='SCALE'; cmap.inputs['Scale'].default_value=1/6.0; L.new(geo.outputs['Position'],cmap.inputs[0]); L.new(cmap.outputs[0],ctx.inputs[0])
cdk=nd(nt,'ShaderNodeMix'); cdk.data_type='RGBA'; cdk.blend_type='MULTIPLY'; cdk.inputs[0].default_value=1.0; L.new(ctx.outputs['Color'],cdk.inputs[6]); cdk.inputs[7].default_value=(0.32,0.33,0.36,1)
L.new(cdk.outputs[2],pf.inputs[6])
L.new(pf.outputs[2],bs.inputs['Base Color'])
rr=math_(nt,'MULTIPLY_ADD',VALS['paper'][0].outputs[0] if False else val(nt,'paper',0.0),0.6,0.3); L.new(rr,bs.inputs['Roughness'])
plane('floor',10,-2,-0.002,90,60,fm)
# ---------------- chip field + India patch ----------------
field=plane('field',0,0,0,NF*CS,NF*CS,chipmat('field',NF,-HF,-HF,(0.35,0.6,1.0,1)))
patch=plane('patch',PX,PY0+PW/2,0.001,PW,PW,chipmat('patch',NP,PX-PW/2,PY0,(1.0,0.55,0.15,1),patch=True))
patch.data.vertices  # bar grows by scaling y from bottom edge
for v in patch.data.vertices: v.co.y+=PW/2
patch.location=(PX,PY0,0.001)
# ---------------- stencils & paper props ----------------
st15=iplane('t_15m','t_15m.png',0,0,5.0,z=0.004,emit=0.4)
st38=iplane('t_38k','t_38k.png',PX,PY0+PW+1.6,6.4,z=0.004,emit=0.4)
strun=iplane('t_run','t_run.png',13.85,-9.55,1.15,z=0.004,emit=1.5)
sttr=iplane('t_train','t_train.png',11.6,-9.55,0.95,z=0.004,emit=1.5)
# Subbarao photo print + quote card (images 42/43 + his photo, composited into prints by prep; placeholders until then)
for nm,f,x,y,w,r in [('photo','print_subbarao.png',5.2,-5.6,5.0,-3),('quote','card_quote.png',10.0,-9.6,5.4,2)]:
    if os.path.exists(os.path.join(D,f)): iplane(nm,f,x,y,w,z=0.006,rough=0.6,emit=0.35,rot=r)
# graph labels
for nm,f,x,y,w in [('title','g_title.png',13.5,2.0,12.0),('st_in','st_in.png',PX,PY0+PW+1.0,3.6),('st_br','st_br.png',BX,PY0+1.0,3.6),
                    ('n43','n_43.png',PX,PY0+PW+3.0,2.6),('n14','n_14w.png',BX,PY0+14*U-1.3,2.4),('ol_in','ol_in.png',PX,PY0+14.0/2,4.3),
                    ('ol_br','ol_br.png',BX,PY0+7.7/2,4.3),('stamp','stamp3x.png',BX-4.3,PY0+9.6,5.6),('src','g_src.png',28.8,-11.3,6.5)]:
    if os.path.exists(os.path.join(D,f)): iplane(nm,f,x,y,w,z=0.005 if nm[:2]!='ol' else 0.0005)
# Brazil bar: flat green ink, grows from baseline
bm=imgmat('bar_br','bar_br.png',0.8) if os.path.exists(os.path.join(D,'bar_br.png')) else None
if bm:
    br=plane('bar_br',BX,PY0+14*U/2,0.001,PW,14*U,bm)
# ---------------- camera ----------------
bpy.ops.object.camera_add(rotation=(0,0,0)); cam=bpy.context.object; S.camera=cam; cam.data.lens=35; cam.data.sensor_width=36
def ck(t,x,y,h,interp='BEZIER'):
    cam.location=(x,y,h); cam.keyframe_insert('location',frame=T(t))
import json
KEYS=json.load(open(os.path.join(D,'keys13.json')))
if os.environ.get('K2'):
    K2=json.load(open(os.path.join(D,os.environ['K2'])))
    for kk in ('cam','sun','bg'): KEYS[kk]+=K2.get(kk,[])
    for nm,ks in K2.get('vals',{}).items(): KEYS['vals'].setdefault(nm,[]); KEYS['vals'][nm]+=ks
    S.frame_end=T(K2['end'])
for k in KEYS['cam']: ck(*k)
for name,ks in KEYS['vals'].items():
    if name in VALS:
        for t,v in ks: setk(name,t,v)
for t,e in KEYS['sun']: keysun(t,e)
for t,s in KEYS['bg']: keybg(t,s)
# time value linear across block
for n in VALS['time']:
    n.outputs[0].default_value=0; n.outputs[0].keyframe_insert('default_value',frame=1)
    n.outputs[0].default_value=36.6; n.outputs[0].keyframe_insert('default_value',frame=T(36.6))
# Brazil bar growth: scale y from bottom via object scale keyed
if bm:
    for v in br.data.vertices: v.co.y+=14*U/2
    br.location=(BX,PY0,0.001)
    for t,s in KEYS['brgrow']: br.scale=(1,max(s,0.0001),1); br.keyframe_insert('scale',frame=T(t))
for a in bpy.data.actions:
    for fc in getattr(a,'fcurves',[]):
        for kp in fc.keyframe_points: kp.interpolation='BEZIER'
# patch/brazil sticker & number ride bar top
if 'st_br' in bpy.data.objects and bm:
    sb=bpy.data.objects['st_br']; sb.parent=None
    for t,s in KEYS['brgrow']: sb.location=(BX,PY0+14*U*s+1.15,0.005); sb.keyframe_insert('location',frame=T(t))
# ---------------- render ----------------
R=S.render; R.engine='CYCLES'; R.resolution_x=1920; R.resolution_y=1080
S.cycles.samples=int(args[1]) if len(args)>1 else 16; S.cycles.use_denoising=True
R.use_motion_blur=True; R.motion_blur_shutter=0.4
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
if os.environ.get('GPU'):
    pr=bpy.context.preferences.addons['cycles'].preferences
    for dt in ('OPTIX','CUDA'):
        try: pr.compute_device_type=dt; pr.get_devices(); [setattr(d,'use',True) for d in pr.devices]; S.cycles.device='GPU'; S.cycles.denoiser='OPTIX' if dt=='OPTIX' else 'OPENIMAGEDENOISE'; break
        except Exception: pass
R.image_settings.file_format='JPEG'; R.image_settings.quality=94
OUT=os.path.join(D,os.environ.get('OUTD','fr'))
if os.environ.get('SMALL'): R.resolution_percentage=40
if mode=='still':
    for t in [float(x) for x in args[2:]]:
        S.frame_set(T(t)); R.filepath=os.path.join(D,'st',f't{t:05.2f}.jpg'); bpy.ops.render.render(write_still=True)
elif mode=='anim':
    S.frame_start=int(args[2]); S.frame_end=int(args[3]); R.filepath=os.path.join(OUT,'f'); bpy.ops.render.render(animation=True)
if mode=='safe':
    from bpy_extras.object_utils import world_to_camera_view
    import mathutils
    TXT=['t_15m','t_38k','t_run','t_train','title','src','st_in','st_br','n43','n14','stamp','photo','quote']
    bad={}
    for f in range(T(3.0),T(32.6)+1):
        if T(7.7)<f<T(11.4): continue
        S.frame_set(f)
        for n in TXT:
            if n not in bpy.data.objects: continue
            o=bpy.data.objects[n]; fv=VALS['fade_'+n][0].outputs[0].default_value
            if fv<0.02: continue
            ps=[world_to_camera_view(S,cam,o.matrix_world@mathutils.Vector(c)) for c in o.bound_box]
            x0=min(p.x for p in ps); x1=max(p.x for p in ps); y0=min(p.y for p in ps); y1=max(p.y for p in ps)
            if x1<0 or x0>1 or y1<0 or y0>1: continue
            if x0<0.05 or x1>0.95 or y0<0.05 or y1>0.95: bad.setdefault(n,[]).append((round((f-1)/30,2),round(x0,3),round(x1,3),round(y0,3),round(y1,3)))
    for n,v in bad.items(): print('UNSAFE',n,len(v),v[0],v[-1])
    print('SAFE CHECK DONE')
