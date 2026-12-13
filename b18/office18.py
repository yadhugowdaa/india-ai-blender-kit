# Block 18 Tencent office (x 14..18) + TCS/Infosys stacks + ThePrint printout, exec'd inside b16/scene16.py
I8=lambda n: os.path.join(RT,'b18',n)
plane('twall84',(16,2.99,CH_/2),4,CH_,texmat('tw84',I8('84.png'),0.6,scale=(2,1,1)),rot=(math.radians(90),0,0))
box('tright',(18.05,1.5,CH_/2),(0.1,3,CH_),flat('twr',(0.9,0.92,0.9,1),0.6))
for x in (15.0,16.8):
    bpy.ops.object.light_add(type='AREA',location=(x,1.2,2.7)); l=bpy.context.object; l.data.energy=200; l.data.size=1.8; l.data.color=(0.95,1.0,0.97)
# phone desk
desk(16.6,1.5,w=1.4,d=0.7)
card('tplate',I8('plate_tencent.png'),(16.6,1.24,0.75+0.035),0.28,rot=(math.radians(78),0,0),rough=0.4)
def phone(name,x,portrait,files,keys):
    w,h=(0.095,0.2) if portrait else (0.2,0.095)
    piv=hinge(name,(x,1.55,0.765))
    b=box(name+'b',(0,0,h/2+0.01),(w+0.008,0.009,h+0.008),flat('ph',(0.04,0.04,0.045,1),0.3,0.3),rot=(0,0,0)); b.parent=piv
    m=screen_mat(name+'m',files,keys,pf=I8) if len(files)>1 else emis(name+'m',(1,1,1,1),1.3,I8(files[0]))
    sc=plane(name+'s',(0,-0.0047,h/2+0.01),w,h,m,rot=(math.radians(90),0,0)); sc.parent=piv
    piv.rotation_euler=(math.radians(-14),0,0)
    box(name+'st',(x,1.585,0.765+0.02),(0.05,0.05,0.04),al)
pk=K.get('phones',{})
phone('ph1',16.33,True,['H-wechat-chats-playstore.png','J-tencent-yuanbao-ai-writing-playstore.png'],[pk.get('1',[[0,0]])])
phone('ph2',16.56,True,['H2-wechat-group-chat-playstore.png','J2-tencent-yuanbao-ai-images-playstore.png'],[pk.get('2',[[0,0]])])
phone('ph3',16.86,False,['I-honor-of-kings-gameplay-playstore.png'],[])
# R&D door on the back wall (callback to Block 15)
DX8=15.55
dh8=hinge('rddoorh',(DX8-0.5,2.97,0.05))
dp=plane('rddoor',(0.5,0,1.0),1.0,2.0,texmat('rdd',I8('door_cut.png'),0.4,alpha=True,ext='CLIP',metal=0.3),rot=(math.radians(90),0,0)); dp.parent=dh8
gz=1.0+1.0-2.0*508.5/1774
card('rdpaint',I8('glass_rd.png'),(0.5,-0.004,gz),0.7,rot=(math.radians(90),0,0),rough=0.5).parent=dh8
for t,a in K.get('rddoor',[[0,0]]): dh8.rotation_euler=(0,0,math.radians(a)); dh8.keyframe_insert('rotation_euler',frame=T(t))
_g=plane('rdglow',(DX8,2.984,1.0),1.0,2.0,emis('rdg',(1,0.97,0.9,1),4.0),rot=(math.radians(90),0,0))
_go=K.get('rddoor',[[0,0],[99,0]])[1][0] if len(K.get('rddoor',[]))>1 else 99
_g.scale=(0.001,)*3; _g.keyframe_insert('scale',frame=max(1,T(_go)-1)); _g.scale=(1,1,1); _g.keyframe_insert('scale',frame=T(_go))
for fc in _g.animation_data.action.fcurves if hasattr(_g.animation_data.action,'fcurves') else []:
    for kp in fc.keyframe_points: kp.interpolation='CONSTANT'
_before=set(bpy.data.objects.keys())
# stacks: equal height = each company's revenue; red slice = R&D share
sw8,sd8,sh8=0.6,0.3,0.06
def stack(name,x,y,rd_frac,top_slides=None):
    for i in range(10):
        if top_slides is not None and i==9: continue
        b=box(f'{name}{i}',(x,y,sh8/2+i*sh8),(sw8,sd8,sh8*0.98),bsd); b.data.materials.append(btm)
        for p in b.data.polygons: p.material_index=1 if p.normal.z>0.5 else 0
    red=flat('rdred',(0.75,0.06,0.05,1),0.5)
    if top_slides is not None:
        b=box(name+'top',(x,y,sh8/2+9*sh8),(sw8,sd8,sh8*0.98),red)
        for t,px,py,pz in top_slides: b.location=(px,py,pz); b.keyframe_insert('location',frame=T(t))
    else:
        th=max(10*sh8*rd_frac,0.004); box(name+'rd',(x,y,10*sh8+th/2),(sw8,sd8,th),red)
stack('tc',14.75,0.95,0.107,K.get('tslab',[[0,14.75,0.95,0.57]]))
gm8,gn8,gb8=newmat('ghost'); gb8.inputs['Base Color'].default_value=(0.9,0.1,0.08,1); gb8.inputs['Alpha'].default_value=0.25
gh=box('tcghost',(14.75,0.95,9.5*sh8),(sw8,sd8,sh8*0.98),gm8); gh.scale=(0.001,)*3; gh.keyframe_insert('scale',frame=T(K.get('ghost',99)))
gh.scale=(1,1,1); gh.keyframe_insert('scale',frame=T(K.get('ghost',99)+0.3))
stack('tcs',13.35,0.95,0.01); stack('inf',12.75,0.95,0.007)
for nm,x in (('lbl_tencent',14.75),('lbl_tcs',13.35),('lbl_infy',12.75)):
    card(nm,I8(nm+'.png'),(x,0.95-sd8/2-0.003,0.33),0.42,rot=(math.radians(90),0,0),rough=0.5)
# ThePrint printout on a side table
box('ptable',(12.0,0.9,0.73),(0.6,0.5,0.03),dm)
for sx in (-1,1):
    for sy in (-1,1): box('ptl',(12.0+sx*0.26,0.9+sy*0.21,0.36),(0.03,0.03,0.72),al)
PL=json.load(open(I8('print_layout.json'))); pw=0.48; ph=pw*PL['H']/PL['W']
card('print',I8('print_page.png'),(12.0,0.9,0.7465),pw,rough=0.7)
_pm=bpy.data.objects['print'].data.materials[0].node_tree; _tx=[n for n in _pm.nodes if n.type=='TEX_IMAGE'][0]; _hs=_pm.nodes.new('ShaderNodeHueSaturation'); _hs.inputs['Value'].default_value=0.8; _pm.links.new(_tx.outputs[0],_hs.inputs['Color']); _pm.links.new(_hs.outputs[0],_pm.nodes['Principled BSDF'].inputs['Base Color'])
o=bpy.data.objects['print']; o.rotation_euler=(0,0,0)
hm=bpy.data.materials.new('hl'); hm.use_nodes=True; _hn=hm.node_tree.nodes; _hn.clear(); _ho=_hn.new('ShaderNodeOutputMaterial'); _ht=_hn.new('ShaderNodeBsdfTransparent'); _ht.inputs['Color'].default_value=(1,0.82,0.12,1); hm.node_tree.links.new(_ht.outputs[0],_ho.inputs['Surface'])
for i,(x0,y0,x1,y1) in enumerate(PL['hl']):
    wx0=12.0-pw/2+x0/PL['W']*pw; wx1=12.0-pw/2+x1/PL['W']*pw; wyc=0.9+ph/2-(y0+y1)/2/PL['H']*ph; hh=(y1-y0)/PL['H']*ph
    hg=hinge(f'hlh{i}',(wx0,wyc,0.7468)); hp=plane(f'hlp{i}',((wx1-wx0)/2,0,0),wx1-wx0,hh,hm); hp.parent=hg
    for t,sx in K.get('hl',{}).get(str(i),[[0,0.001]]): hg.scale=(sx,1,1); hg.keyframe_insert('scale',frame=T(t))

# stacks, labels, printout only exist from Block 18's reveal time (hidden in Block 17's frames)
_rv=K.get('reveal18')
for _n in set(bpy.data.objects.keys())-_before:
    _o=bpy.data.objects[_n]
    _o.hide_render=True; _o.keyframe_insert('hide_render',frame=1)
    if _rv is not None: _o.hide_render=False; _o.keyframe_insert('hide_render',frame=T(_rv))
