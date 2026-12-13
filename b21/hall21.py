# Block 21 hall (also exec'd by Block 22 inside the street world)
H21=lambda n: os.path.join(RT,'b21',n)
L21=json.load(open(H21('layout21.json')))
# ---------------- Startup Mahakumbh hall: stage y 0..6 (top z 0.8), back wall y 6.5, audience y<-2
SZ=0.8
plane('hfloor',(0,-2,0),30,24,flat('hcarpet',(0.06,0.05,0.06,1),0.9))
stm=texmat('stage',H21('98.png'),0.35,geo=True); [n for n in stm.node_tree.nodes if n.type=='MAPPING'][0].inputs['Scale'].default_value=(0.35,0.35,0.35)
stg=box('stage',(0,3.25,SZ/2),(12,6.5,SZ),flat('stfront',(0.03,0.03,0.035,1),0.6)); plane('stagetop',(0,3.25,SZ+0.002),12,6.5,stm)
plane('backwall',(0,6.5,4.0),16,8,texmat('bw',H21('99.png'),0.8,scale=(1,1,1)),rot=(math.radians(90),0,0))
for sx in ((-8,) if K.get('b22') else (-8,8)): plane('sidew',(sx,0,4),24,8,flat('sw',(0.025,0.025,0.03,1),0.9),rot=(math.radians(90),0,math.radians(90)))
if K.get('b22'):
    swm=flat('sw2',(0.025,0.025,0.03,1),0.9); DY0_,DY1_,DZ_=0.3,1.7,2.4
    plane('sidewA',(8,(-12+DY0_)/2,4),DY0_+12,8,swm,rot=(math.radians(90),0,math.radians(90)))
    plane('sidewB',(8,(DY1_+12)/2,4),12-DY1_,8,swm,rot=(math.radians(90),0,math.radians(90)))
    plane('sidewC',(8,(DY0_+DY1_)/2,(DZ_+8)/2),DY1_-DY0_,8-DZ_,swm,rot=(math.radians(90),0,math.radians(90)))
    hdh=hinge('hdoorh',(8.0,DY0_,0)); hdl=box('hdoor',(0.03,(DY1_-DY0_)/2,DZ_/2),(0.05,DY1_-DY0_,DZ_),flat('hdm',(0.12,0.12,0.13,1),0.5)); hdl.parent=hdh
    for t,a in K['hdoor']: hdh.rotation_euler=(0,0,math.radians(a)); hdh.keyframe_insert('rotation_euler',frame=T(t))
    om_=flat('hout',(0.52,0.5,0.47,1),0.85)
    plane('soutA',(8.06,(-12+DY0_)/2,4),DY0_+12,8,om_,rot=(math.radians(90),0,math.radians(90)))
    plane('soutB',(8.06,(DY1_+12)/2,4),12-DY1_,8,om_,rot=(math.radians(90),0,math.radians(90)))
    plane('soutC',(8.06,(DY0_+DY1_)/2,(DZ_+8)/2),DY1_-DY0_,8-DZ_,om_,rot=(math.radians(90),0,math.radians(90)))
    box('ramp',(6.7,1.0,0.4),(1.4,1.0,0.05),flat('rmp',(0.1,0.1,0.11,1),0.6),rot=(0,math.radians(30),0))
# LED screen with the real clip
box('scrframe',(0,6.45,3.6),(5.85,0.08,3.35),flat('sf',(0.01,0.01,0.012,1),0.4))
sm=bpy.data.materials.new('scrv'); sm.use_nodes=True; nt=sm.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
em=nd(nt,'ShaderNodeEmission'); em.inputs[1].default_value=1.25; nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs[0])
tv=nd(nt,'ShaderNodeTexImage'); mv=bpy.data.images.load(H21('clipN.mp4')); mv.source='MOVIE'; tv.image=mv
tv.image_user.frame_duration=390; tv.image_user.frame_start=T(K['clip_start']); tv.image_user.frame_offset=0; tv.image_user.use_auto_refresh=True
nt.links.new(tv.outputs[0],em.inputs[0])
plane('screen',(0,6.40,3.6),5.6,3.15,sm,rot=(math.radians(90),0,0))
card('banner',H21('banner.png'),(0,6.40,5.75),6.4,rot=(math.radians(90),0,0),rough=0.6)
# tables with black cloth
cl=texmat('cloth',H21('102.png'),0.9,geo=True); [n for n in cl.node_tree.nodes if n.type=='MAPPING'][0].inputs['Scale'].default_value=(1.5,1.5,1.5)
TZ=SZ+0.75
for tx in (-1.0,1.0):
    box('tcloth',(tx,2.4,SZ+0.375),(1.36,0.76,0.75),cl)
# LEFT: ice cream cone (same build as Block 20) + delivery bag
cw=0.17; csz=(501,973); chh=cw*csz[1]/csz[0]; CX,CY=-1.25,2.3
ch=hinge('coneh',(CX,CY,TZ+chh/2)); cc=card('cone',H21('cone.png'),(0,0,0),cw,rot=(math.radians(90),0,0),rough=0.5); cc.parent=ch
sr=cw*0.47; bpy.ops.mesh.primitive_uv_sphere_add(radius=sr,location=(0,-0.02,chh/2-sr*0.98),segments=64,ring_count=32); sp_=bpy.context.object; sp_.name='scoop'; bpy.ops.object.shade_smooth()
_cm=texmat('cream',H21('97.png'),0.55,box=True,scale=(5,5,5)); [n for n in _cm.node_tree.nodes if n.type=='MAPPING'][0].inputs['Location'].default_value=(0.5,0.5,0.5); sp_.data.materials.append(_cm); sp_.parent=ch
bw_=0.42; card('bag',H21('bag.png'),(-0.68,2.45,TZ+bw_*L21['bag'][1]/L21['bag'][0]/2),bw_,rot=(math.radians(90),0,0),rough=0.6)
# RIGHT: wafer on a stand (Block 14 callback), chip carrier tray, one packaged chip
wtop=texmat('wafer',H21('59.png'),0.12,metal=0.55)
nt2=wtop.node_tree; tx_=[n for n in nt2.nodes if n.type=='TEX_IMAGE'][0]; mp2=[n for n in nt2.nodes if n.type=='MAPPING'][0]; tc2=[n for n in nt2.nodes if n.type=='TEX_COORD'][0]
for l_ in list(nt2.links):
    if l_.to_node==mp2: nt2.links.remove(l_)
nt2.links.new(tc2.outputs['Object'],mp2.inputs[0]); mp2.inputs['Scale'].default_value=(1/0.302,1/0.302,1); mp2.inputs['Location'].default_value=(0.5,0.5,0)
wd=cyl('wafer',(1.3,2.5,TZ+0.17),0.15,0.0015,wtop,rot=(math.radians(75),0,0),verts=96)
al=flat('alu',(0.7,0.72,0.75,1),0.3,1.0); box('wstand',(1.3,2.56,TZ+0.03),(0.2,0.08,0.06),al)
plane('ctray',(0.75,2.35,TZ+0.006),0.34,0.34,texmat('ctr',H21('48.png'),0.4))
card('chip',H21('chip.png'),(0.88,2.15,TZ+0.07),0.13,rot=(math.radians(70),0,0),rough=0.4)
# cash trays on the stage floor + slabs (66/67)
btm=texmat('btop',H21('66.png'),0.7,hsv=(1.9,0.6)); bsd=texmat('bside',H21('67.png'),0.7,hsv=(1.9,0.6))
def slab(name,loc,size=(0.4,0.25,0.08)):
    b=box(name,loc,size,bsd); b.data.materials.append(btm)
    for p in b.data.polygons: p.material_index=1 if p.normal.z>0.5 else 0
    return b
trm=flat('traym',(0.55,0.57,0.6,1),0.3,0.9)
def tray(name,x,y):
    box(name+'b',(x,y,SZ+0.01),(0.95,0.65,0.02),trm)
    for dx,dy,sx,sy in ((0,0.32,0.95,0.02),(0,-0.32,0.95,0.02),(0.47,0,0.02,0.65),(-0.47,0,0.02,0.65)): box(name+'w',(x+dx,y+dy,SZ+0.07),(sx,sy,0.12),trm)
tray('trI',-2.5,1.0); tray('trC',2.5,1.0)
n=0
for lz in range(2):
    for ix in (-0.21,0.21):
        for iy in (-0.14,0.14): slab(f'tI{n}',(-2.5+ix,1.0+iy,SZ+0.06+lz*0.082)); n+=1
mv_=slab('moveslab',(-2.5,1.0,SZ+0.06+2*0.082))
for t,x,y,z in K['moveslab']: mv_.location=(x,y,z); mv_.keyframe_insert('location',frame=T(t))
card('lcap',H21('lbl_capital.png'),(2.5,0.66,SZ+0.18),0.62,rot=(math.radians(80),0,0),rough=0.5)
plane('fline',(0,1.0,SZ+0.003),4.0,4.0*300/4000,texmat('fl',H21('floorline.png'),0.6,alpha=True,ext='CLIP'),rot=(0,0,math.radians(180)))
# press table with flipping card
box('ptab',(0,-1.5,0.36),(1.3,0.62,0.72),cl)
ph=hinge('pflip',(0,-1.56,0.72+0.21))
c1=card('pcard1',H21('press_pai.png'),(0,0,0),0.84,rot=(math.radians(78),0,0),rough=0.6); c1.parent=ph
c2=card('pcard2',H21('press_palicha.png'),(0,0,0),0.84,rot=(math.radians(78),0,0),rough=0.6); c2.parent=ph
_sw=K['pswap']; c2.scale=(0.001,)*3; c2.keyframe_insert('scale',frame=T(_sw)-1); c2.scale=(1,1,1); c2.keyframe_insert('scale',frame=T(_sw))
c1.keyframe_insert('scale',frame=T(_sw)-1); c1.scale=(0.001,)*3; c1.keyframe_insert('scale',frame=T(_sw))
for t,rz in K['pflip']: ph.rotation_euler=(0,0,math.radians(rz)); ph.keyframe_insert('rotation_euler',frame=T(t))
# audience rows (backs of heads) between camera and stage
aw=4.8; ah=aw*L21['aud'][1]/L21['aud'][0]
for (x,y) in ((-2.45,-3.3),(2.45,-3.3),(-3.6,-4.5),(1.3,-4.5),(6.1,-4.5)):
    card('aud',H21('aud.png'),(x,y,0.55+ah/2+(0.08 if y<-4 else 0)),aw,rot=(math.radians(90),0,0),rough=0.8)
# lights: warm key spots from the front truss + soft wash
def spot(loc,tgt,e,size=35,col=(1,0.9,0.78)):
    bpy.ops.object.light_add(type='SPOT',location=loc); l=bpy.context.object; l.data.energy=e; l.data.spot_size=math.radians(size); l.data.spot_blend=0.6; l.data.color=col; l.data.shadow_soft_size=0.3
    l.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return l
spot((-2.5,-2.5,6),(-1.1,2.3,1.5),800,col=(1,0.9,0.8)); spot((2.5,-2.5,6),(1.1,2.3,1.5),1800); spot((0,-4,7),(0,1.0,0.8),1800,size=60)
spot((0,-1.0,4.5),(0,-1.5,0.9),500,size=30)
bpy.ops.object.light_add(type='AREA',location=(0,0,7)); l=bpy.context.object; l.data.energy=600; l.data.size=8; l.data.color=(0.85,0.88,1)
if K.get('b22'):
    plane('hroof',(0,-2,8),16,24,flat('hr',(0.02,0.02,0.025,1),0.9),rot=(math.radians(180),0,0))
    plane('hfront',(0,-12,4),16,8,flat('hfw',(0.025,0.025,0.03,1),0.9),rot=(math.radians(90),0,0))
