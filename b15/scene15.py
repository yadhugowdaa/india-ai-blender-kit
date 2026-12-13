# Block 15: table continues from Block 14 -> 3 cheques sized by amount -> blank cheque, empty signature line ->
# tear opens a hole in the table -> camera drops into the R&D lab below (door, cash under the door, RETURNS tray +
# calendar YEAR 1-4, prototype shelf with FAILED tags, one screen stays lit). One camera, one scene.
# args: mode samples [times | start end]
import bpy, math, sys, os, json
from mathutils import Vector, Euler
D=os.path.dirname(os.path.abspath(__file__))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'still'
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S=bpy.context.scene; FPS=30; S.render.fps=FPS
T=lambda s:1+round(s*FPS)
P=lambda n: os.path.join(D,n)
K=json.load(open(P('keys15.json')))
K2=json.load(open(P(os.environ['K2']))) if os.environ.get('K2') else None
if K2: K['cam']+=K2['cam']; K['dof'][1]+=K2['dof']; K['end']=K2['end']
_imgs={}
def img(n,nc=False):
    if n in _imgs: return _imgs[n]
    i=bpy.data.images.load(P(n)); _imgs[n]=i
    if nc: i.colorspace_settings.name='Non-Color'
    return i
def nd(nt,t,**kw):
    n=nt.nodes.new(t)
    for k,v in kw.items(): setattr(n,k,v)
    return n
def newmat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree,m.node_tree.nodes['Principled BSDF']
def flat(name,col,rough=0.6,metal=0.0):
    m,nt,bs=newmat(name); bs.inputs['Base Color'].default_value=col; bs.inputs['Roughness'].default_value=rough; bs.inputs['Metallic'].default_value=metal; return m
def emis(name,col,stren,f=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    e=nd(nt,'ShaderNodeEmission'); e.inputs[0].default_value=col; e.inputs[1].default_value=stren
    if f: tx=nd(nt,'ShaderNodeTexImage'); tx.image=img(f); nt.links.new(tx.outputs[0],e.inputs[0])
    nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0]); return m
def texmat(name,f,rough=0.7,scale=(1,1,1),box=False,alpha=False,bump=0.0,metal=0.0,ext='REPEAT',hsv=None,geo=False):
    m,nt,bs=newmat(name); L=nt.links; bs.inputs['Roughness'].default_value=rough; bs.inputs['Metallic'].default_value=metal
    tx=nd(nt,'ShaderNodeTexImage'); tx.image=img(f); tx.interpolation='Cubic'; tx.extension=ext
    tc=nd(nt,'ShaderNodeTexCoord'); mp=nd(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale
    if box: tx.projection='BOX'; tx.projection_blend=0.15; L.new(tc.outputs['Object'],mp.inputs[0])
    elif geo: gg=nd(nt,'ShaderNodeNewGeometry'); L.new(gg.outputs['Position'],mp.inputs[0])
    else: L.new(tc.outputs['UV'],mp.inputs[0])
    L.new(mp.outputs[0],tx.inputs[0]); col=tx.outputs['Color']
    if hsv:
        hs=nd(nt,'ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=hsv[0]; hs.inputs['Value'].default_value=hsv[1]; L.new(col,hs.inputs['Color']); col=hs.outputs[0]
    L.new(col,bs.inputs['Base Color'])
    if alpha: L.new(tx.outputs['Alpha'],bs.inputs['Alpha'])
    if bump:
        bp=nd(nt,'ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; L.new(tx.outputs['Color'],bp.inputs['Height']); L.new(bp.outputs[0],bs.inputs['Normal'])
    return m
def box(name,loc,size,mat=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.name=name; o.scale=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if mat: o.data.materials.append(mat)
    return o
def plane(name,loc,w,h,mat=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_plane_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.name=name; o.scale=(w,h,1)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if mat: o.data.materials.append(mat)
    return o
def card(name,f,loc,w,rot=(0,0,0),rough=0.6):
    i=img(f); h=w*i.size[1]/i.size[0]
    return plane(name,loc,w,h,texmat('m_'+name,f,rough,alpha=True,ext='CLIP'),rot)
def cyl(name,loc,r,depth,mat=None,rot=(0,0,0),verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=depth,location=loc,rotation=rot,vertices=verts); o=bpy.context.object; o.name=name
    if mat: o.data.materials.append(mat)
    return o
def keyv(sock,keys):
    for t,v in keys: sock.default_value=v; sock.keyframe_insert('default_value',frame=T(t))
def kf(o,keys,attr='location'):
    for k in keys:
        setattr(o,attr,k[1:]); o.keyframe_insert(attr,frame=T(k[0]))
def hinge(name,loc):
    bpy.ops.object.empty_add(location=loc); e=bpy.context.object; e.name=name; return e
def cut(o,c,size):
    k=box('cut_'+o.name,c,size); m=o.modifiers.new('b','BOOLEAN'); m.object=k; m.operation='DIFFERENCE'; m.solver='EXACT'
    bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(k)
R=S.render; R.engine='CYCLES'; R.resolution_x=1920; R.resolution_y=1080
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(0.02,0.018,0.016,1)
S.frame_start=1; S.frame_end=T(K['end'])
TZ=0.75; FZ=-2.0; CZ=0.70
HX0,HX1,HY0,HY1=0.80,1.40,-0.54,-0.34   # hole under the blank cheque
# ---------------- table world (continues Block 14) ----------------
wm=texmat('walnut','61.png',0.8,scale=(7,3.1,1),bump=0.15,hsv=(0.62,0.5))
tb=box('table',(0.3,0,TZ-0.02),(3.2,1.4,0.04),wm)
import numpy as _np
_A=[];_U=[]
for _p in tb.data.polygons:
    if _p.normal.z>0.9:
        for _li in _p.loop_indices:
            _co=tb.matrix_world@tb.data.vertices[tb.data.loops[_li].vertex_index].co; _A.append([_co.x,_co.y,1]); _U.append(list(tb.data.uv_layers.active.data[_li].uv))
UVFIT=_np.linalg.lstsq(_np.array(_A),_np.array(_U),rcond=None)[0]
def uv_world(o):
    for _li,l in enumerate(o.data.loops):
        _co=o.matrix_world@o.data.vertices[l.vertex_index].co; o.data.uv_layers.active.data[_li].uv=tuple(_np.array([_co.x,_co.y,1])@UVFIT)
cut(tb,((HX0+HX1)/2,(HY0+HY1)/2,TZ-0.02),(HX1-HX0,HY1-HY0,0.2))
box('wall_up',(0,1.8,1.86),(20,0.1,2.3),flat('wl',(0.05,0.045,0.04,1),0.9))
dark=flat('dk',(0.03,0.028,0.026,1),0.9); labc=flat('labceil',(0.82,0.83,0.84,1),0.8)
RX0,RX1,RY0,RY1=-2.5,4.5,-2.5,5.2
def ring(name,z,mat):
    for i,(x0,x1,y0,y1) in enumerate([(RX0,HX0,RY0,RY1),(HX1,RX1,RY0,RY1),(HX0,HX1,RY0,HY0),(HX0,HX1,HY1,RY1)]):
        plane(f'{name}{i}',((x0+x1)/2,(y0+y1)/2,z),x1-x0,y1-y0,mat)
ring('slabtop',CZ+0.006,dark); ring('ceil',CZ,labc)
# walnut patch hides the hole until the tear
patch=plane('patch',((HX0+HX1)/2,(HY0+HY1)/2,TZ+0.0002),HX1-HX0+0.004,HY1-HY0+0.004,wm); uv_world(patch)
kf(patch,[[0,(HX0+HX1)/2,(HY0+HY1)/2,TZ+0.0002],[K['tear_top'][0][0]-0.05,(HX0+HX1)/2,(HY0+HY1)/2,TZ+0.0002],[K['tear_top'][0][0]-0.02,(HX0+HX1)/2,(HY0+HY1)/2,TZ-60]])
# hole liner (so the cut edge looks like thick board)
for i,(c,s) in enumerate([(((HX0+HX1)/2,HY0,CZ+0.022),(HX1-HX0,0.004,0.044)),(((HX0+HX1)/2,HY1,CZ+0.022),(HX1-HX0,0.004,0.044)),((HX0,(HY0+HY1)/2,CZ+0.022),(0.004,HY1-HY0,0.044)),((HX1,(HY0+HY1)/2,CZ+0.022),(0.004,HY1-HY0,0.044))]):
    box(f'liner{i}',c,s,flat('ln',(0.16,0.09,0.05,1),0.8))
for nm,f,x,y,w,rz in K['items14']:
    card(nm,f,(x,y,TZ+0.0015),w,rot=(0,0,math.radians(rz)),rough=(0.7 if nm.startswith('ph_') else 0.4))
tp=card('tape','tape_us.png',(0.50,0.0,TZ+0.004),0.16,rot=(0,0,math.radians(-28)))
# cheques
CW,CH=0.6,0.2
c1=card('chq1','chq1.png',(1.10,0.22,TZ+0.0012),CW,rough=0.55)
c2=card('chq2','chq2.png',(1.10,0.0,TZ+0.0012),CW,rough=0.55)
c3=card('chq3','chq3.png',(0,0,0),CH*520/800,rough=0.55); kf(c3,K['c3'])
# blank cheque: two halves on hinges (torn along the signature line), parented to a slider empty
TYF=688/800
sl=hinge('c4slide',(0,0,0)); kf(sl,K['c4'])
ht=hinge('c4top',(0,CH/2,0)); ht.parent=sl
hb=hinge('c4bot',(0,-CH/2,0)); hb.parent=sl
top=plane('c4t',(0,-CH*TYF/2,0),CW,CH*TYF,texmat('m_c4t','chq4_top.png',0.55,alpha=True,ext='CLIP')); top.parent=ht
bot=plane('c4b',(0,CH*(1-TYF)/2,-0.0003),CW,CH*(1-TYF),texmat('m_c4b','chq4_bot.png',0.55,alpha=True,ext='CLIP')); bot.parent=hb
# UVs of halves: remap to their part of the full image
for o,(v0,v1) in ((top,(1-TYF,1.0)),(bot,(0.0,1-TYF))):
    uv=o.data.uv_layers.active.data
    for l in uv: l.uv=(l.uv[0], v0+(v1-v0)*l.uv[1])
for ob,keys in ((ht,K['tear_top']),(hb,K['tear_bot'])):
    for t,a in keys: ob.rotation_euler=(math.radians(a),0,0); ob.keyframe_insert('rotation_euler',frame=T(t))
sl.location=K['c4'][0][1:]
full=plane('c4full',(0,0,0.0001),CW,CH,texmat('m_c4f','chq4.png',0.55,alpha=True,ext='CLIP')); full.parent=sl
TT=K['tear_top'][0][0]-0.05
for o,vis in ((full,[(0,1),(TT,1),(TT+0.034,0)]),(top,[(0,0),(TT,0),(TT+0.034,1)]),(bot,[(0,0),(TT,0),(TT+0.034,1)])):
    for t,v in vis: o.hide_render=not v; o.keyframe_insert('hide_render',frame=T(t))
# pen
pen=cyl('pen',(1.34,-0.585,TZ+0.0065),0.0065,0.145,flat('penb',(0.02,0.02,0.025,1),0.3),rot=(0,math.radians(90),math.radians(12)))
cyl('pencap',(1.28,-0.598,TZ+0.0068),0.0069,0.05,flat('penm',(0.75,0.7,0.6,1),0.25,1.0),rot=(0,math.radians(90),math.radians(12)))
# same two lights as Block 14's table (continuity at the join)
bpy.ops.object.light_add(type='AREA',location=(-1.0,0.6,1.45)); l=bpy.context.object; l.data.energy=170; l.data.size=1.2; l.data.color=(1,0.9,0.78)
l.rotation_euler=(Vector((0.3,0,TZ))-l.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='AREA',location=(1.2,0.8,1.4)); l=bpy.context.object; l.data.energy=35; l.data.size=1.5; l.data.color=(0.8,0.85,1)
l.rotation_euler=(Vector((0.3,0,TZ))-l.location).to_track_quat('-Z','Y').to_euler()
# ---------------- R&D lab below ----------------
plane('floor',((RX0+RX1)/2,(RY0+RY1)/2,FZ),RX1-RX0,RY1-RY0,texmat('epoxy','65.png',0.35,scale=(5,5.5,1),hsv=(1.0,0.62)))
wallm=texmat('labwall','64.png',0.85,box=True,scale=(0.32,0.32,0.32))
DW=1.0; DH=2.0; DX=1.10; WY=2.2
dw=box('doorwall',((RX0+RX1)/2,WY,(FZ+CZ)/2),(RX1-RX0,0.1,CZ-FZ),wallm); cut(dw,(DX,WY,FZ+0.05+DH/2),(DW+0.04,0.3,DH+0.1))
box('wallL',(RX0,(RY0+RY1)/2,(FZ+CZ)/2),(0.1,RY1-RY0,CZ-FZ),wallm); box('wallR',(RX1,(RY0+RY1)/2,(FZ+CZ)/2),(0.1,RY1-RY0,CZ-FZ),wallm)
box('wallF',((RX0+RX1)/2,RY0,(FZ+CZ)/2),(RX1-RX0,0.1,CZ-FZ),wallm); box('wallB',((RX0+RX1)/2,RY1,(FZ+CZ)/2),(RX1-RX0,0.1,CZ-FZ),wallm)
# door frame + door (glass cut out), glass, painted R&D
fr=flat('steel',(0.55,0.56,0.58,1),0.35,1.0)
for c,s in [((DX-DW/2-0.03,WY-0.06,FZ+DH/2+0.05),(0.05,0.04,DH+0.1)),((DX+DW/2+0.03,WY-0.06,FZ+DH/2+0.05),(0.05,0.04,DH+0.1)),((DX,WY-0.06,FZ+DH+0.1),(DW+0.11,0.04,0.05))]: box('frame',c,s,fr)
dz=FZ+0.11+DH/2
door=plane('door',(DX,WY-0.03,dz),DW,DH,texmat('m_door','door_cut.png',0.4,alpha=True,ext='CLIP',metal=0.3),rot=(math.radians(90),0,0))
gm,gnt,gbs=newmat('glass'); gbs.inputs['Transmission Weight'].default_value=1.0; gbs.inputs['Roughness'].default_value=0.04; gbs.inputs['IOR'].default_value=1.2
gbs.inputs['Base Color'].default_value=(0.9,0.97,0.98,1)
GX=DX+0.003*DW; GZ=dz+DH/2-DH*508.5/1774
plane('glass',(GX,WY-0.025,GZ),0.716*DW,0.795*DH/2,gm,rot=(math.radians(90),0,0))
card('rd','glass_rd.png',(GX,WY-0.036,GZ),0.70*DW,rot=(math.radians(90),0,0),rough=0.5)
# light under the door (gap) from the bright lab
plane('gapglow',(DX,WY+0.2,FZ+0.002),DW,0.4,emis('gg',(1,0.97,0.9,1),3.0))
# inner lab: bright ceiling, benches with chip trays, engineers
for i in range(3): plane(f'lp{i}',(DX-1+i*1.0,3.7,CZ-0.02),0.6,1.2,emis('lp',(0.95,0.97,1,1),6.0),rot=(math.radians(180),0,0))
bm=flat('bench',(0.86,0.87,0.88,1),0.5); tray=texmat('trayt','48.png',0.6)
for bx,by in ((0.55,3.5),(1.85,4.3)):
    box('bench',(bx,by,FZ+0.45),(1.3,0.6,0.9),bm); plane('benchtop',(bx,by,FZ+0.902),1.2,0.5,tray)
card('eng1','eng1.png',(0.75,3.15,FZ+0.68),0.80,rot=(math.radians(90),0,0),rough=0.8)
card('eng2','eng2.png',(1.70,3.95,FZ+0.80),0.95,rot=(math.radians(90),0,0),rough=0.8)
bpy.ops.object.light_add(type='AREA',location=(DX,3.8,CZ-0.1)); l=bpy.context.object; l.data.energy=900; l.data.size=2.5; l.data.color=(0.95,0.97,1)
# outer room lights: ceiling panels + area lights
for x in (-1.2,1.1,3.2):
    for y in (-1.2,0.9):
        if not (HX0-0.4<x<HX1+0.4 and HY0-0.8<y<HY1+0.8): plane('panel',(x,y,CZ-0.01),0.6,0.6,emis('pn',(1,0.98,0.94,1),1.0),rot=(math.radians(180),0,0))
for x in (-0.8,1.1,2.8):
    bpy.ops.object.light_add(type='AREA',location=(x,0.2,CZ-0.05)); l=bpy.context.object; l.data.energy=70; l.data.size=1.4; l.data.color=(1,0.97,0.92)
# cash bundles sliding under the door
btm=texmat('btop','66.png',0.7,hsv=(1.9,0.6)); bsd=texmat('bside','67.png',0.7,hsv=(1.9,0.6))
for i,(t0,x) in enumerate(K['cash']):
    b=box(f'cash{i}',(0,0,0),(0.30,0.15,0.085),bsd); b.data.materials.append(btm)
    for p in b.data.polygons: p.material_index=1 if p.normal.z>0.5 else 0
    b.rotation_euler=(0,0,math.radians((i*37)%9-4))
    bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
    kf(b,[[0,DX+x,0.2,FZ+0.0435],[t0,DX+x,0.2,FZ+0.0435],[t0+1.3,DX+x,WY+0.35,FZ+0.0435]])
    bpy.context.preferences.edit.keyframe_new_interpolation_type='BEZIER'
# RETURNS tray on a wall shelf + calendar
TX=2.75
box('shelfR',(TX,WY-0.2,FZ+0.95),(0.6,0.3,0.03),fr)
tm=flat('traym',(0.6,0.62,0.64,1),0.35,1.0)
tw,td,th=0.42,0.26,0.08; tz0=FZ+0.966
box('trayb',(TX,WY-0.2,tz0+0.004),(tw,td,0.008),tm)
for c,s in [((TX,WY-0.2-td/2,tz0+th/2),(tw,0.008,th)),((TX,WY-0.2+td/2,tz0+th/2),(tw,0.008,th)),((TX-tw/2,WY-0.2,tz0+th/2),(0.008,td,th)),((TX+tw/2,WY-0.2,tz0+th/2),(0.008,td,th))]: box('trayw',c,s,tm)
card('lblret','lbl_returns.png',(TX,WY-0.2-td/2-0.005,tz0+th/2),0.26,rot=(math.radians(90),0,0),rough=0.5)
CXc,CZc=TX,FZ+1.62; cw=0.36; chh=cw*1448/1086
for i in range(4):
    hg=hinge(f'calh{i}',(CXc,WY-0.055-0.0015*(4-i),CZc+chh/2))
    pg=card(f'cal{i+1}',f'cal{i+1}.png',(0,0,-chh/2),cw,rot=(math.radians(90),0,0),rough=0.7); pg.parent=hg
    if i<3:
        t=K['calflip'][i]; hg.rotation_euler=(0,0,0); hg.keyframe_insert('rotation_euler',frame=T(t)); hg.rotation_euler=(math.radians(-172),0,0); hg.keyframe_insert('rotation_euler',frame=T(t+0.35))
# prototype shelf (left) with boards, one lit screen, FAILED tags
SX=-0.55; sw=1.3; sd=0.36
for z in (0.9,1.35,1.8): box('sh',(SX,WY-0.05-sd/2,FZ+z),(sw,sd,0.025),fr)
for x in (-sw/2,sw/2):
    for y in (WY-0.07,WY-0.05-sd+0.02): box('post',(SX+x,y,FZ+1.0),(0.03,0.03,2.0),fr)
brd=texmat('proto','71.png',0.6)
slots=[(-0.38,0.9),(0.05,0.9),(0.42,0.9),(-0.30,1.35),(0.30,1.35)]
for i,(dx,z) in enumerate(slots):
    if i==K['lit']:
        box('mon',(SX+dx,WY-0.2,FZ+z+0.13),(0.26,0.02,0.18),flat('monb',(0.03,0.03,0.035,1),0.4))
        plane('scr',(SX+dx,WY-0.2-0.011,FZ+z+0.135),0.23,0.15,emis('scrm',(1,1,1,1),1.6,'scr.png'),rot=(math.radians(90),0,0))
        if K2:
            mm=bpy.data.materials['scrm']; nt=mm.node_tree; e=[n for n in nt.nodes if n.type=='EMISSION'][0]; t1=[n for n in nt.nodes if n.type=='TEX_IMAGE'][0]
            t2=nd(nt,'ShaderNodeTexImage'); t2.image=img('chat16.png'); mx=nd(nt,'ShaderNodeMix',data_type='RGBA')
            nt.links.new(t1.outputs[0],mx.inputs[6]); nt.links.new(t2.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],e.inputs[0])
            keyv(mx.inputs[0],K2['scrmix'])
            card('stk','stk_date.png',(SX+dx+0.06,WY-0.2-0.0112,FZ+z+0.13-0.08),0.085,rot=(math.radians(90),0,0),rough=0.6)
        box('monst',(SX+dx,WY-0.19,FZ+z+0.02),(0.06,0.06,0.04),flat('monb2',(0.05,0.05,0.05,1),0.5))
        bpy.ops.object.light_add(type='POINT',location=(SX+dx,WY-0.35,FZ+z+0.14)); bpy.context.object.data.energy=4; bpy.context.object.data.color=(0.7,0.95,0.9)
        continue
    plane('board',(SX+dx,WY-0.18,FZ+z+0.12),0.22,0.22,brd,rot=(math.radians(76),0,0))
    tg=hinge(f'tagh{i}',(SX+dx-0.07,WY-0.215,FZ+z+0.19))
    tc=card(f'tag{i}','tag_failed.png',(0.09,-0.002,-0.012),0.20,rot=(math.radians(90),0,0),rough=0.7); tc.parent=tg
    t0=K['tags'][min(i if i<K['lit'] else i-1,len(K['tags'])-1)]
    tg.scale=(0.001,0.001,0.001); tg.keyframe_insert('scale',frame=T(t0)-1)
    tg.scale=(1,1,1); tg.keyframe_insert('scale',frame=T(t0))
    for j,(dt,a) in enumerate([(0,40),(0.15,-22),(0.33,12),(0.52,-6),(0.75,3),(1.0,-8)]):
        tg.rotation_euler=(0,math.radians(a),0); tg.keyframe_insert('rotation_euler',frame=T(t0+dt))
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
cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=K['dof'][0]
for t,dist in K['dof'][1]: cam.data.dof.focus_distance=dist; cam.data.dof.keyframe_insert('focus_distance',frame=T(t))
S.cycles.samples=int(args[1]) if len(args)>1 else 16; S.cycles.use_denoising=True; S.cycles.max_bounces=6; S.cycles.transmission_bounces=6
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
