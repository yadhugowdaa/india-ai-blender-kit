# Block 17 Indian IT office (x 8..14), exec'd inside b16/scene16.py. Uses K.get(...) so Block 16 renders it static.
I7=lambda n: os.path.join(RT,'b17',n)
L7=json.load(open(I7('layout17.json')))
box('iback',(11,3.05,CH_/2),(6,0.1,CH_),texmat('iwall',I7('64.png'),0.85,box=True,scale=(0.32,0.32,0.32)))
partition(14.0)
box('tback',(16,3.05,CH_/2),(4,0.1,CH_),flat('tw',(0.25,0.08,0.07,1),0.7))
def screen_mat(name,files,keys,pf=None):
    pf=pf or I7
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    e=nd(nt,'ShaderNodeEmission'); e.inputs[1].default_value=1.4; nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0])
    prev=None
    for i,f in enumerate(files):
        tx=nd(nt,'ShaderNodeTexImage'); tx.image=img(pf(f))
        if prev is None: prev=tx.outputs[0]; continue
        mx=nd(nt,'ShaderNodeMix',data_type='RGBA'); nt.links.new(prev,mx.inputs[6]); nt.links.new(tx.outputs[0],mx.inputs[7]); prev=mx.outputs[2]
        keyv(mx.inputs[0],keys[i-1])
    nt.links.new(prev,e.inputs[0]); return m
# ---- front desk: unsigned cheque on easel + tear-off calendar + bundle stack; safe
desk(9.4,1.5)
ez=0.77
box('easelbar7',(9.2,1.45,ez+0.03),(0.86,0.05,0.03),flat('wd7',(0.35,0.22,0.12,1),0.6))
card('chq_unsigned',I7('chq4.png'),(9.2,1.465,ez+0.05+0.133),0.8,rot=(math.radians(80),0,0),rough=0.55)
calx,caly=9.84,1.40
box('calbase',(calx,caly+0.02,ez+0.012),(0.2,0.12,0.024),flat('cb',(0.12,0.12,0.13,1),0.5))
cw7=0.17; chh7=cw7*1448/1086
pages=K.get('calpages',[])
for i in range(12):
    hg=hinge(f'cpg{i}',(calx,caly+0.0006*i,ez+0.025+chh7))
    pg=card(f'cpage{i}',I7(f'cal_{i:02d}.png'),(0,0,-chh7/2),cw7,rot=(math.radians(90),0,0),rough=0.7); pg.parent=hg
    hg.rotation_euler=(math.radians(-8),0,0); hg.keyframe_insert('rotation_euler',frame=1)
    if i<len(pages):
        t=pages[i]
        hg.keyframe_insert('location',frame=T(t)); hg.keyframe_insert('rotation_euler',frame=T(t))
        hg.location=(calx+0.15,caly-0.35,ez+0.5); hg.rotation_euler=(math.radians(-140),math.radians(30),math.radians(25)); hg.keyframe_insert('location',frame=T(t+0.45)); hg.keyframe_insert('rotation_euler',frame=T(t+0.45))
        hg.scale=(1,1,1); hg.keyframe_insert('scale',frame=T(t+0.4)); hg.scale=(0.001,)*3; hg.keyframe_insert('scale',frame=T(t+0.46))
btm7=texmat('btop7',I7('66.png'),0.7,hsv=(1.9,0.6)); bsd7=texmat('bside7',I7('67.png'),0.7,hsv=(1.9,0.6))
def bundle(name,loc,rz=0):
    b=box(name,loc,(0.15,0.075,0.03),bsd7,rot=(0,0,math.radians(rz))); b.data.materials.append(btm7)
    for p in b.data.polygons: p.material_index=1 if p.normal.z>0.5 else 0
    return b
stx,sty=10.04,1.48
for i in range(3): bundle(f'stk{i}',(stx,sty,ez+0.015+i*0.03),rz=(i*13)%7-3)
for i,t in enumerate(pages):
    b=bundle(f'drop{i}',(stx,sty,ez+0.015+(3+i)*0.03),rz=(i*29)%9-4)
    z=b.location.z; b.location.z=z+0.6; b.keyframe_insert('location',frame=1); b.keyframe_insert('location',frame=T(t+0.05))
    b.location.z=z; b.keyframe_insert('location',frame=T(t+0.3))
    b.scale=(0.001,)*3; b.keyframe_insert('scale',frame=T(t)); b.scale=(1,1,1); b.keyframe_insert('scale',frame=T(t+0.04))
# safe: hollow body, cash inside, hinged door with real safe front, brass plaque on a stand on top
SX7,SY7=10.75,1.6; sw7,sd7,sh7=0.76,0.66,1.0
sm7=flat('safeb',(0.13,0.15,0.13,1),0.45,0.6)
for c,sz in [((SX7,SY7+sd7/2-0.02,sh7/2),(sw7,0.04,sh7)),((SX7-sw7/2+0.02,SY7,sh7/2),(0.04,sd7,sh7)),((SX7+sw7/2-0.02,SY7,sh7/2),(0.04,sd7,sh7)),((SX7,SY7,sh7-0.02),(sw7,sd7,0.04)),((SX7,SY7,0.02),(sw7,sd7,0.04))]: box('safe',c,sz,sm7)
cbm=texmat('cashbox',I7('67.png'),0.7,box=True,scale=(3.33,3.33,10),hsv=(1.9,0.6))
cb7=box('safecash',(SX7,SY7+0.02,0.5),(sw7-0.1,sd7-0.12,0.9),cbm); cb7.data.materials.append(btm7)
for p in cb7.data.polygons: p.material_index=1 if p.normal.z>0.5 else 0
for i in range(4): bundle(f'spill{i}',(SX7-0.2+i*0.13,SY7-sd7/2-0.02,0.06+(i%2)*0.03),rz=i*17%11-5).hide_render=True
dh=hinge('safedoorh',(SX7-sw7/2+0.01,SY7-sd7/2-0.006,sh7/2))
dw7=0.72; dhh=dw7*1448/1086
dr=plane('safedoor',(dw7/2,0,0),dw7,min(dhh,0.98),texmat('sdoor',I7('78.png'),0.45,metal=0.5),rot=(math.radians(90),0,0)); dr.parent=dh
dth=box('safedoorthick',(dw7/2,0.03,0),(dw7,0.05,min(dhh,0.98)),sm7); dth.parent=dh
for t,a in K.get('safedoor',[[0,-4]]): dh.rotation_euler=(0,0,math.radians(a)); dh.keyframe_insert('rotation_euler',frame=T(t))
box('plqstand',(SX7,SY7-0.12,sh7+0.06),(0.04,0.04,0.12),flat('br2',(0.45,0.33,0.12,1),0.35,1.0))
card('plaque',I7('plate_tcs.png'),(SX7,SY7-0.15,sh7+0.2),0.62,rot=(math.radians(82),0,0),rough=0.35)
# ---- engineers' row: desks, monitors, meters, flags
stations=[(11.0,'eng_a',True,'flag_de.png'),(12.2,'eng_b',False,'flag_uk.png'),(13.4,'eng_a',False,'flag_us.png')]
scr_keys=K.get('scr',{})
for si,(sx,eng,flip,flag) in enumerate(stations):
    desk(sx,2.4,w=1.1,d=0.7)
    box('mon7',(sx+0.12,2.55,1.07),(0.6,0.03,0.36),flat('mb7',(0.03,0.03,0.035,1),0.4))
    box('monst7',(sx+0.12,2.58,0.86),(0.06,0.04,0.2),flat('mb7s',(0.05,0.05,0.05,1),0.5))
    files=['F-work.png','F-coding-assistant-representational.png',['G1-chatgpt-representational.png','G2-gemini-representational.png','G3-copilot-representational.png'][[1,2,0][si]]]
    ks=scr_keys.get(str(si),[[[0,0]],[[0,0]]])
    plane(f'scr7_{si}',(sx+0.12,2.534,1.07),0.56,0.315,screen_mat(f'sm7_{si}',files,ks),rot=(math.radians(90),0,0))
    w_=L7[eng][0]; h_=L7[eng][1]; ch_=1.35; cw_=ch_*w_/h_
    o=card(f'{eng}{si}',I7(eng+'.png'),(sx-0.12,1.85,ch_/2),cw_,rot=(math.radians(90),0,0),rough=0.8)
    if flip: o.scale.x=-1
    # meter on a pole
    box('mpole',(sx-0.45,2.62,1.3),(0.025,0.025,1.1),al)
    mw_=0.34; mh_=mw_*L7['meter_face'][1]/L7['meter_face'][0]; mz=1.82
    card(f'mface{si}',I7('meter_face.png'),(sx-0.45,2.6,mz),mw_,rot=(math.radians(90),0,0),rough=0.5)
    card(f'mlbl{si}',I7('lbl_billed.png'),(sx-0.45,2.6,mz+mh_/2+0.04),0.3,rot=(math.radians(90),0,0),rough=0.6)
    x0,x1,y0,y1=L7['meter_win']; FWp,FHp=L7['meter_face']
    wcx=sx-0.45-mw_/2+(x0+x1)/2/FWp*mw_; wcz=mz+mh_/2-(y0+y1)/2/FHp*mh_; ww_=(x1-x0)/FWp*mw_*0.96; wh_=(y1-y0)/FHp*mh_*0.9
    # digits: one cell of the strip shown via UV mapping offset (constant steps); amber/red mix
    m=bpy.data.materials.new(f'dig{si}'); m.use_nodes=True; nt=m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    e=nd(nt,'ShaderNodeEmission'); e.inputs[1].default_value=2.0; nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0])
    tc=nd(nt,'ShaderNodeTexCoord'); mp=nd(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1/16,1); nt.links.new(tc.outputs['UV'],mp.inputs[0])
    ta=nd(nt,'ShaderNodeTexImage'); ta.image=img(I7('mstrip_amb.png')); tr=nd(nt,'ShaderNodeTexImage'); tr.image=img(I7('mstrip_red.png'))
    nt.links.new(mp.outputs[0],ta.inputs[0]); nt.links.new(mp.outputs[0],tr.inputs[0])
    mx=nd(nt,'ShaderNodeMix',data_type='RGBA'); nt.links.new(ta.outputs[0],mx.inputs[6]); nt.links.new(tr.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],e.inputs[0])
    plane(f'mdig{si}',(wcx,2.6-0.004,wcz),ww_,wh_,m,rot=(math.radians(90),0,0))
    bpy.context.preferences.edit.keyframe_new_interpolation_type='CONSTANT'
    prevc=None
    for t,cell in K.get('ticks',{}).get(str(si),[[0,0]]):
        if prevc is not None:
            mp.inputs['Location'].default_value=(0,(15-prevc)/16,0); mp.inputs['Location'].keyframe_insert('default_value',frame=T(t)-1)
        mp.inputs['Location'].default_value=(0,(15-cell)/16,0); mp.inputs['Location'].keyframe_insert('default_value',frame=T(t)); prevc=cell
    prevv=None
    for t,v in K.get('red',{}).get(str(si),[[0,0]]):
        if prevv is not None: mx.inputs[0].default_value=prevv; mx.inputs[0].keyframe_insert('default_value',frame=T(t)-1)
        mx.inputs[0].default_value=v; mx.inputs[0].keyframe_insert('default_value',frame=T(t)); prevv=v
    bpy.context.preferences.edit.keyframe_new_interpolation_type='BEZIER'
    box('fpole',(sx-0.45+mw_/2+0.02,2.6,mz+0.12),(0.008,0.008,0.22),al)
    card(f'flag{si}',I7(flag),(sx-0.45+mw_/2+0.1,2.6,mz+0.18),0.15,rot=(math.radians(90),0,0),rough=0.7)
# eng_c at a front desk facing the camera (monitor back to camera)
desk(8.9,2.35,w=1.0,d=0.6)
box('monC',(8.9,2.2,1.0),(0.55,0.03,0.33),flat('mbc',(0.05,0.05,0.055,1),0.4))
w_,h_=L7['eng_c']; card('engc',I7('eng_c.png'),(8.95,2.8,0.675),1.35*w_/h_,rot=(math.radians(90),0,0),rough=0.8)
# training sign drops from the ceiling
sg=card('signtr',I7('sign_training.png'),(12.2,2.0,3.2),1.7,rot=(math.radians(90),0,0),rough=0.6)
for t,z in K.get('sign',[[0,3.3]]): sg.location.z=z; sg.keyframe_insert('location',frame=T(t))
for x in (9.5,12.2):
    bpy.ops.object.light_add(type='AREA',location=(x,1.3,2.7)); l=bpy.context.object; l.data.energy=220; l.data.size=2.0; l.data.color=(0.97,0.98,1.0)
