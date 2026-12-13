# Block 22: hall (Block 21) placed beside the Block 20 street; slab runs out to Krutrim; shop changes state; bill flies to a government building.
if K.get('b22'):
    I22=lambda n: os.path.join(RT,'b22',n)
    L22=json.load(open(I22('layout22.json')))
    # ---- hall, rotated 180 deg, its stage-right door opening onto the near pavement
    _pre=set(bpy.data.objects.keys())
    exec(open(os.path.join(RT,'b21','hall21.py')).read())
    hroot=hinge('hallroot',(0,0,0))
    for _n in set(bpy.data.objects.keys())-_pre:
        _o=bpy.data.objects[_n]
        if _o.parent is None and _o!=hroot: _o.parent=hroot
    hroot.location=(8,-25,0); hroot.rotation_euler=(0,0,math.pi)
    # extend the near pavement + road south to the hall
    plane('pav1s',(-2.05,-30,0.004),3.9,20,pav); plane('roads',(-7.5,-27,0.002),7,22,road)
    # ---- Krutrim shop: see-through glass + interior
    for n_ in ('shop65back',):
        if n_ in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n_])
    bpy.data.objects['shop65'].data.materials[0]=texmat('kshop',I22('k_shop91.png'),0.3,alpha=True,ext='CLIP')
    IX0,IX1,IY0,IY1,IH=-13.05,-18.0,4.3,8.7,3.0
    flr=flat('kfl',(0.62,0.62,0.6,1),0.4); wl=flat('kwl',(0.9,0.9,0.88,1),0.8)
    plane('kfloor',((IX0+IX1)/2,(IY0+IY1)/2,0.005),abs(IX1-IX0),IY1-IY0,flr)
    plane('kceil',((IX0+IX1)/2,(IY0+IY1)/2,IH),abs(IX1-IX0),IY1-IY0,wl,rot=(math.pi,0,0))
    plane('kback',(IX1,(IY0+IY1)/2,IH/2),IY1-IY0,IH,wl,rot=(math.radians(90),0,math.radians(90)))
    for y_ in (IY0,IY1): plane('kside',((IX0+IX1)/2,y_,IH/2),abs(IX1-IX0),IH,wl,rot=(math.radians(90),0,0))
    for x_ in (-14.6,-16.6):
        bpy.ops.object.light_add(type='AREA',location=(x_,6.5,2.9)); l=bpy.context.object; l.data.energy=180; l.data.size=1.4; l.data.color=(1,0.97,0.92)
    # plaque on the door glass
    card('plaq',I22('plaque_unicorn.png'),(-12.96,7.6,1.02),0.78,rot=(math.radians(90),0,math.radians(90)),rough=0.3)
    # BUILDING INDIA'S OWN AI MODEL: hangs under the logo, swings down on its left chain
    sh_=hinge('ownh',(-12.9,5.2,2.2)); so=card('ownsign',I22('sign_ownmodel.png'),(0,1.3,-0.2275),2.6,rot=(math.radians(90),0,math.radians(90)),rough=0.6); so.parent=sh_
    chm=flat('chain',(0.3,0.3,0.32,1),0.4,1.0)
    box('chainL',(-12.9,5.25,2.25),(0.01,0.01,0.1),chm); chR=box('chainR',(0,2.55,0.05),(0.01,0.01,0.1),chm); chR.parent=sh_
    for t,a in K['ownsign']: sh_.rotation_euler=(math.radians(a),0,0); sh_.keyframe_insert('rotation_euler',frame=T(t))
    cs=card('cloudsign',I22('sign_cloud.png'),(-12.86,0,1.98),2.0,rot=(math.radians(90),0,math.radians(90)),rough=0.6)
    cs.location.y=7.25
    for t,z in K['cloudsign']: cs.location.z=z; cs.keyframe_insert('location',frame=T(t))
    # GPU racks (Block 13 look) with FOR RENT tags, rolling in at the back right
    rk=texmat('krack',I22('rack44.png'),0.5)
    for i,y_ in enumerate((7.45,8.1)):
        rh=hinge(f'rkh{i}',(0,0,0)); r=box(f'rack{i}',(-17.3,y_,1.0),(0.7,0.6,2.0),rk); r.parent=rh
        tw=0.32; tg=card(f'rtag{i}',I22('tag_rent.png'),(-16.93,y_,1.25),tw,rot=(math.radians(90),0,math.radians(90)-0.1),rough=0.7); tg.parent=rh
        for t,dy in K['racks']: rh.location=(0,dy,0); rh.keyframe_insert('location',frame=T(t))
    # desks + people; people disappear as the counter drops
    dmk=flat('kdesk',(0.85,0.84,0.8,1),0.5); seats=[]
    for r_,x_ in enumerate((-14.7,-16.0)):
        for j,y_ in enumerate((4.85,5.75,6.65)):
            box('kd',(x_,y_,0.73),(0.6,0.85,0.03),dmk)
            for sy in (-0.38,0.38): box('kdl',(x_,y_+sy,0.36),(0.03,0.03,0.72),al)
            box('kmon',(x_-0.22,y_,0.95),(0.03,0.45,0.28),flat('km',(0.05,0.05,0.06,1),0.4))
            cwh=0.95; card('kchair',I22('chair.png'),(x_+0.45,y_,cwh/2),cwh*L22['chair'][0]/L22['chair'][1],rot=(math.radians(90),0,math.radians(90)),rough=0.7)
            seats.append((x_,y_))
    L7=json.load(open(I22('layout17.json')))
    out=K['people_out']
    for i,(x_,y_) in enumerate(seats):
        nm=('eng_a','eng_b')[i%2]; w_,h_=L7[nm]; ph=1.3; pw=ph*w_/h_
        p_=card(f'kp{i}',I22(nm+'.png'),(x_+0.3,y_,ph/2),pw,rot=(math.radians(90),0,math.radians(90)),rough=0.8)
        if out[i] is not None:
            p_.keyframe_insert('scale',frame=T(out[i])); p_.scale=(0.001,)*3; p_.keyframe_insert('scale',frame=T(out[i]+0.15))
    # staff counter on the back wall
    PW_,PH_=1.5,1.5*700/1600; CZ=2.15; CY_=5.55
    card('cpanel',I22('counter_panel.png'),(IX1+0.02,CY_,CZ),PW_,rot=(math.radians(90),0,math.radians(90)),rough=0.5)
    wx0,wy0,wx1,wy1=L22['cwin']; NV=L22['nvals']
    m=bpy.data.materials.new('cnt'); m.use_nodes=True; nt=m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    e=nd(nt,'ShaderNodeEmission'); e.inputs[1].default_value=2.0; nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0])
    tc=nd(nt,'ShaderNodeTexCoord'); mp=nd(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1/NV,1); nt.links.new(tc.outputs['UV'],mp.inputs[0])
    ti=nd(nt,'ShaderNodeTexImage'); ti.image=img(I22('count_strip.png')); nt.links.new(mp.outputs[0],ti.inputs[0]); nt.links.new(ti.outputs[0],e.inputs[0])
    plane('cdig',(IX1+0.025,CY_-PW_/2+(wx0+wx1)/2/1600*PW_,CZ+PH_/2-(wy0+wy1)/2/700*PH_),(wx1-wx0)/1600*PW_*0.97,(wy1-wy0)/700*PH_*0.95,m,rot=(math.radians(90),0,math.radians(90)))
    sk=mp.inputs['Location']; prev=None
    for t,c in [[-1,0]]+[[K['count'][0]+(K['count'][1]-K['count'][0])*c/(NV-1),c] for c in range(1,NV)]:
        v=(0,(NV-1-c)/NV,0)
        if prev is not None: sk.default_value=prev; sk.keyframe_insert('default_value',frame=T(t)-1)
        sk.default_value=v; sk.keyframe_insert('default_value',frame=T(t)); prev=v
    d1=card('date1',I22('date_aug25.png'),(IX1+0.02,CY_,CZ-PH_/2-0.12),0.9,rot=(math.radians(90),0,math.radians(90)),rough=0.5)
    d2=card('date2',I22('date_mar26.png'),(IX1+0.021,CY_,CZ-PH_/2-0.12),0.9,rot=(math.radians(90),0,math.radians(90)),rough=0.5)
    td=K['count'][1]; d2.scale=(0.001,)*3; d2.keyframe_insert('scale',frame=T(td)-1); d2.scale=(1,1,1); d2.keyframe_insert('scale',frame=T(td))
    d1.keyframe_insert('scale',frame=T(td)-1); d1.scale=(0.001,)*3; d1.keyframe_insert('scale',frame=T(td))
    # ---- government building at the end of the plaza (facade y=46 facing -y), room behind the door
    GW,GH,GY=36,18,46.0
    plane('gov',(-7.5,GY,GH/2),GW,GH,texmat('govf',I22('gov105.png'),0.7,alpha=True,ext='CLIP'),rot=(math.radians(90),0,0))
    d0,d1_,dz0,dz1=L22['door']; DXc=-7.5-GW/2+(d0+d1_)/2*GW; DW=(d1_-d0)*GW; FZ=GH*(1-dz1); DH=GH*(dz1-dz0)
    sand=flat('sand',(0.62,0.42,0.3,1),0.8); RX0,RX1,RY1=DXc-3,DXc+3,GY+6
    box('gmL',((-25.5+RX0)/2,GY+7.3,5.4),(RX0+25.5,14,10.8),sand); box('gmR',((RX1+10.5)/2,GY+7.3,5.4),(10.5-RX1,14,10.8),sand)
    box('gmT',(DXc,GY+7.3,(FZ+4.5+10.8)/2),(6,14,10.8-FZ-4.5),sand); box('gmB',(DXc,GY+7.3,FZ/2),(6,14,FZ),sand); box('gmBk',(DXc,RY1+4,5),(6,8,10),sand)
    wm=texmat('gwall',I22('106.png'),0.8,scale=(1,1,1))
    for x_ in (RX0+0.01,RX1-0.01): plane('gw',(x_,GY+3.2,FZ+2.25),6,4.5,wm,rot=(math.radians(90),0,math.radians(90)))
    plane('gwb',(DXc,RY1-0.01,FZ+2.25),6,4.5,wm,rot=(math.radians(90),0,0))
    plane('gfl',(DXc,GY+3.15,FZ+0.005),6,5.7,flat('gfm',(0.35,0.22,0.14,1),0.5))
    plane('gce',(DXc,GY+3.15,FZ+4.5),6,5.7,flat('gcm',(0.9,0.88,0.82,1),0.8),rot=(math.pi,0,0))
    DSK=(DXc,GY+3.2,FZ+0.78)
    box('gdesk',(DSK[0],DSK[1],FZ+0.39),(1.8,0.95,0.78),flat('teak',(0.25,0.13,0.06,1),0.5))
    plane('gdtop',(DSK[0],DSK[1],FZ+0.781),1.76,0.92,texmat('gdt',I22('107.png'),0.5))
    bk=box('book',(DSK[0]-0.25,DSK[1]+0.05,FZ+0.78+0.045),(0.32,0.43,0.09),flat('bpages',(0.93,0.91,0.85,1),0.7))
    plane('bcover',(DSK[0]-0.25,DSK[1]+0.05,FZ+0.78+0.0905),0.32,0.43,texmat('bcv',I22('cover_indiaai.png'),0.4))
    bpy.ops.object.light_add(type='AREA',location=(DXc,GY+3.0,FZ+4.3)); l=bpy.context.object; l.data.energy=260; l.data.size=2.0; l.data.color=(1,0.9,0.75)
    bpy.ops.object.light_add(type='SPOT',location=(DXc+0.8,GY+2.2,FZ+2.4)); l=bpy.context.object; l.data.energy=120; l.data.spot_size=math.radians(50); l.data.color=(1,0.88,0.7)
    l.rotation_euler=(Vector(DSK)-l.location).to_track_quat('-Z','Y').to_euler()
    # ---- the bill
    bw=0.21; bill=card('bill',I22('bill.png'),(0,0,0),bw,rough=0.7)
    for t,x,y,z,rx,ry,rz in K['bill']: bill.location=(x,y,z); bill.rotation_euler=(math.radians(rx),math.radians(ry),math.radians(rz)); bill.keyframe_insert('location',frame=T(t)); bill.keyframe_insert('rotation_euler',frame=T(t))
    bill.scale=(0.001,)*3; bill.keyframe_insert('scale',frame=T(K['bill'][0][0])-1); bill.scale=(1,1,1); bill.keyframe_insert('scale',frame=T(K['bill'][0][0]))
    print('GOV', DXc, FZ, DW, DH, DSK)
