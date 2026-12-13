# Block 24: tap drips into a jar (~4% released), one drip falls through a desk slot into a basement GPU lab:
# portal wall (38,000+), idle AVAILABLE terminals, compute subsidy split (0.8%), bill spikes (39.7% vs 98.9% paid).
if K.get('b24'):
    I24=lambda n: os.path.join(RT,'b24',n)
    L24=json.load(open(I24('layout24.json')))
    def tent(name,f,loc,w,tilt=78):
        return card(name,I24(f),loc,w,rot=(math.radians(tilt),0,0))
    # ---- nudge the budget label aside, bring in the jar under the tap
    for t,dx in K['bud_slide']: bc.location.x=BX+dx; bc.keyframe_insert('location',frame=T(t))
    JX,JY,JR,JH=IXs+0.07,49.0,0.034,0.074
    jh=hinge('jarh',(JX,JY,DT))
    gl,gnt,gbs=newmat('glass'); gbs.inputs['Alpha'].default_value=0.24; gbs.inputs['Roughness'].default_value=0.05; gbs.inputs['Base Color'].default_value=(0.9,0.95,0.95,1)
    gbs.inputs['Coat Weight'].default_value=1.0
    bpy.ops.mesh.primitive_cylinder_add(radius=JR,depth=JH,location=(0,0,JH/2),vertices=40); jar=bpy.context.object; jar.name='jar'
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
    for p in jar.data.polygons: p.select=(p.normal.z>0.9)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT')
    jar.modifiers.new('s','SOLIDIFY').thickness=0.0022; jar.data.materials.append(gl); bpy.ops.object.shade_smooth(); jar.parent=jh
    jl=card('jarlbl',I24('lbl_jar.png'),(0,-JR-0.0015,JH*0.42),0.06,rot=(math.radians(90),0,0)); jl.parent=jh
    for t,dx in K['jar']: jh.location=(JX+dx,JY,DT); jh.keyframe_insert('location',frame=T(t))
    # tap handle turns
    tx_=bpy.data.objects['tapx']
    for t,a in K['tapturn']: tx_.rotation_euler=(0,0,math.radians(a)); tx_.keyframe_insert('rotation_euler',frame=T(t))
    # ---- drips: tiny slabs form at the spout and fall into the jar
    SPX,SPY,SPZ=IXs+0.07,IYs-SLD/2-0.016,BT+0.001+SLH/2-0.013
    rng_=__import__('random').Random(7)
    def tiny(name):
        b=box(name,(0,0,0),(0.022,0.011,0.004),bsd); b.data.materials.append(btm)
        for p in b.data.polygons: p.material_index=1 if p.normal.z>0.5 else 0
        return b
    for i,t in enumerate(K['drips']):
        d=tiny(f'drip{i}'); px,py=rng_.uniform(-0.012,0.012),rng_.uniform(-0.012,0.012); pz=DT+0.004+0.004*(i//3)
        d.location=(SPX,SPY,SPZ); d.keyframe_insert('location',frame=T(t)-6); d.keyframe_insert('location',frame=T(t))
        d.location=(JX+px,JY+py,pz); d.keyframe_insert('location',frame=T(t)+4)
        d.rotation_euler=(0,0,0); d.keyframe_insert('rotation_euler',frame=T(t)); d.rotation_euler=(0,0,rng_.uniform(-1,1)); d.keyframe_insert('rotation_euler',frame=T(t)+4)
        pop(d,t-0.2)
    SX,SY=JX+0.08,JY
    bd=tiny('bigdrip')
    for k in K['bigdrip']: bd.location=(SPX+k[1],SPY+k[2],k[3]); bd.rotation_euler=(k[4],k[5],k[6]); bd.keyframe_insert('location',frame=T(k[0])); bd.keyframe_insert('rotation_euler',frame=T(k[0]))
    pop(bd,K['bigdrip'][0][0])
    # ---- the slot: holes through desk, floor, plinth, street; a metal shaft down to the lab ceiling
    LZ0,LZ1=-4.0,-0.8
    gd0=bpy.data.objects['gdtop']; sh_=gd0.copy(); sh_.data=gd0.data.copy(); sh_.name='shutter'; S.collection.objects.link(sh_)
    kc=box('kc',(SX,SY,2.851),(0.06,0.04,0.02)); mb=sh_.modifiers.new('i','BOOLEAN'); mb.object=kc; mb.operation='INTERSECT'; mb.solver='EXACT'
    bpy.context.view_layer.objects.active=sh_; bpy.ops.object.modifier_apply(modifier='i'); bpy.data.objects.remove(kc)
    bpy.ops.object.select_all(action='DESELECT'); sh_.select_set(True); bpy.context.view_layer.objects.active=sh_
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY'); sh_.location.z+=0.0004; z_=sh_.location.z; x_=sh_.location.x
    for t,dz,dx in K['shutter']: sh_.location=(x_+dx,sh_.location.y,z_+dz); sh_.keyframe_insert('location',frame=T(t))
    import bmesh
    def cutplane(o,c,size):
        z0=sum((o.matrix_world@v.co).z for v in o.data.vertices)/len(o.data.vertices)
        cut(o,c,size); bm=bmesh.new(); bm.from_mesh(o.data)
        bad=[f for f in bm.faces if abs(f.normal.z)<0.9 or abs((o.matrix_world@f.calc_center_median()).z-z0)>0.002]
        bmesh.ops.delete(bm,geom=bad,context='FACES'); bm.to_mesh(o.data); bm.free()
    for nm in ('plaza','farg'): bpy.data.objects[nm].hide_render=True
    cut(bpy.data.objects['gdesk'],(SX,SY,1.0),(0.06,0.04,4.2)); cut(bpy.data.objects['gmB'],(SX,SY,1.0),(0.06,0.04,4.2))
    for nm in ('gdtop','gfl'): cutplane(bpy.data.objects[nm],(SX,SY,1.0),(0.06,0.04,4.2))
    sm_=flat('shaft',(0.16,0.16,0.17,1),0.4,metal=0.7)
    for (dx,dy,w,rz) in ((0.03,0,0.04,90),(-0.03,0,0.04,90),(0,0.02,0.06,0),(0,-0.02,0.06,0)):
        plane('shw',(SX+dx,SY+dy,(LZ1+DT)/2),w,DT-LZ1,sm_,rot=(math.radians(90),0,math.radians(rz)))
    rim=flat('slotrim',(0.75,0.56,0.26,1),0.3,metal=1.0)
    for (dx,dy,w,d_) in ((0,0.026,0.072,0.012),(0,-0.026,0.072,0.012),(0.036,0,0.012,0.04),(-0.036,0,0.012,0.04)): pop(box('srim',(SX+dx,SY+dy,DT+0.0015),(w,d_,0.003),rim),K['rim_on'])
    # ---- basement GPU lab
    X0,X1,Y0,Y1=-13.5,3.5,44.0,56.0
    plane('labfl',((X0+X1)/2,(Y0+Y1)/2,LZ0),X1-X0,Y1-Y0,texmat('lfl',I24('65.png'),0.6,scale=(6,4,1)))
    lc_=plane('labce',((X0+X1)/2,(Y0+Y1)/2,LZ1),X1-X0,Y1-Y0,texmat('lce',I24('77.png'),0.8,scale=(5,4,1)),rot=(math.pi,0,0))
    cutplane(lc_,(SX,SY,LZ1),(0.06,0.04,0.4))
    wm_=texmat('lwall',I24('64.png'),0.7,scale=(4,1,1))
    plane('lwN',((X0+X1)/2,Y1,(LZ0+LZ1)/2),X1-X0,LZ1-LZ0,wm_,rot=(math.radians(90),0,0))
    plane('lwS',((X0+X1)/2,Y0,(LZ0+LZ1)/2),X1-X0,LZ1-LZ0,wm_,rot=(math.radians(90),0,0))
    plane('lwW',(X0,(Y0+Y1)/2,(LZ0+LZ1)/2),Y1-Y0,LZ1-LZ0,wm_,rot=(math.radians(90),0,math.radians(90)))
    plane('lwE',(X1,(Y0+Y1)/2,(LZ0+LZ1)/2),Y1-Y0,LZ1-LZ0,wm_,rot=(math.radians(90),0,math.radians(90)))
    for x_ in (-11.5,-7.5,-3.5,0.5):
        bpy.ops.object.light_add(type='AREA',location=(x_,53.0,LZ1-0.05)); l=bpy.context.object; l.data.energy=380; l.data.size=2.5; l.data.color=(0.95,0.97,1.0)
    # wall display with the real portal page + brass plate
    DW_=3.2; DH_=DW_*L24['disp'][1]/L24['disp'][0]; DXd=-9.5
    box('dbez',(DXd,Y1-0.04,-1.95),(DW_+0.12,0.06,DH_+0.12),flat('bez',(0.03,0.03,0.035,1),0.4))
    dm=emis('dscr',(1,1,1,1),1.0,I24('disp_portal.png')) if False else None
    m_,nt_,bs2=newmat('dscr'); tx2=nd(nt_,'ShaderNodeTexImage'); tx2.image=img(I24('disp_portal.png')); em2=nd(nt_,'ShaderNodeEmission'); em2.inputs[1].default_value=1.1
    nt_.links.new(tx2.outputs[0],em2.inputs[0]); nt_.links.new(em2.outputs[0],nt_.nodes['Material Output'].inputs[0])
    plane('dscreen',(DXd,Y1-0.075,-1.95),DW_,DH_,m_,rot=(math.radians(90),0,0))
    card('p38k',I24('plate_38k.png'),(DXd,Y1-0.02,-2.62),1.7,rot=(math.radians(90),0,0),rough=0.35)
    rk=texmat('rackt',I24('rack44.png'),0.5); rkb=flat('rackb',(0.02,0.02,0.025,1),0.4)
    for x_ in (-13.0,-12.35,-11.7,-7.3+0.0):
        if x_>-8: continue
        b=box('rack',(x_,Y1-0.55,LZ0+1.0),(0.6,1.0,2.0),rkb); plane('rackf',(x_,Y1-1.051,LZ0+1.0),0.6,2.0,rk,rot=(math.radians(90),0,0))
    # terminals: desks, monitors showing AVAILABLE, empty chairs, one taped card
    dk=texmat('dtop',I24('74.png'),0.5); dl=flat('dleg',(0.2,0.2,0.22,1),0.4,metal=0.6); mon=flat('mon',(0.03,0.03,0.035,1),0.4)
    m3,nt3,bs3=newmat('avail'); tx3=nd(nt3,'ShaderNodeTexImage'); tx3.image=img(I24('scr_avail.png')); em3=nd(nt3,'ShaderNodeEmission'); em3.inputs[1].default_value=1.4
    nt3.links.new(tx3.outputs[0],em3.inputs[0]); nt3.links.new(em3.outputs[0],nt3.nodes['Material Output'].inputs[0])
    TZ_=LZ0+0.75
    for i,x_ in enumerate(K['term_x']):
        box('tdesk',(x_,55.2,TZ_-0.02),(0.9,0.6,0.04),dl); plane('tdtop',(x_,55.2,TZ_+0.0005),0.88,0.58,dk)
        for lx in (-0.4,0.4): box('tleg',(x_+lx,55.2,LZ0+TZ_/2-LZ0/2+0.0),(0.04,0.5,TZ_-LZ0),dl)
        box('tmon',(x_,55.35,TZ_+0.27),(0.56,0.03,0.35),mon); box('tst',(x_,55.38,TZ_+0.06),(0.05,0.05,0.12),mon)
        plane('tscr',(x_,55.334,TZ_+0.27),0.53,0.33,m3,rot=(math.radians(90),0,0))
        card('tchair',I24('chair.png'),(x_+0.05,54.55,LZ0+0.5),0.62,rot=(math.radians(90),0,0),rough=0.5)
        if i==K['uptake_i']: card('uptake',I24('card_uptake.png'),(x_,55.328,TZ_+0.25),0.5,rot=(math.radians(90),0,math.radians(-3)),rough=0.6)
    # subsidy table: big pile vs one slab
    def table(cx,cy,ln):
        box('ltab',(cx,cy,TZ_-0.02),(ln,0.8,0.04),dl); plane('ltop',(cx,cy,TZ_+0.0005),ln-0.02,0.78,dk)
        for lx in (-ln/2+0.06,ln/2-0.06):
            for ly in (-0.34,0.34): box('lleg',(cx+lx,cy+ly,(TZ_+LZ0)/2),(0.04,0.04,TZ_-LZ0),dl)
    table(-2.2,54.0,2.4); table(0.9,54.0,2.0)
    def slab4(name,loc):
        b=box(name,loc,(0.2,0.1,0.0196),bsd); b.data.materials.append(btm)
        for p in b.data.polygons: p.material_index=1 if p.normal.z>0.5 else 0
        return b
    n=0
    for lay in range(8):
        for ix in range(4):
            for iy in range(4):
                if n>=124: break
                slab4('sub',(-2.95+(ix-1.5)*0.205,54.05+(iy-1.5)*0.105,TZ_+0.01+lay*0.02)); n+=1
    slab4('sliver',(-1.3,54.05,TZ_+0.01))
    tent('lrest',I24('lbl_rest.png') if False else 'lbl_rest.png',(-2.95,53.55,TZ_+0.075),0.5)
    tent('lrs','lbl_rs.png',(-1.3,53.55,TZ_+0.075),0.5)
    # bill spikes
    pm=flat('spk',(0.7,0.7,0.72,1),0.25,metal=1.0); bb=flat('spkb',(0.05,0.05,0.05,1),0.4)
    def spike(x,y):
        cyl('spbase',(x,y,TZ_+0.006),0.045,0.012,bb,verts=24); cyl('sprod',(x,y,TZ_+0.1),0.0025,0.19,pm,verts=10)
    spike(0.45,54.1); spike(1.3,54.1)
    BW_,BH_=0.17,0.227
    rng2=__import__('random').Random(11)
    for i in range(11):
        b=card(f'bu{i}',I24('bill_unpaid.png'),(0.45+rng2.uniform(-0.01,0.01),54.1+0.05,TZ_+0.014+i*0.006),BW_,rough=0.8); b.rotation_euler=(0,0,math.radians(rng2.uniform(-12,12)))
    # PAID tray, model builders' bills move from the spike into the tray
    tm_=flat('ptray',(0.6,0.62,0.64,1),0.35,1.0); TXp,TYp=1.68,54.1
    box('ptb',(TXp,TYp,TZ_+0.004),(0.2,0.24,0.008),tm_)
    for c,s_ in [((TXp,TYp-0.12,TZ_+0.025),(0.2,0.006,0.05)),((TXp,TYp+0.12,TZ_+0.025),(0.2,0.006,0.05)),((TXp-0.1,TYp,TZ_+0.025),(0.006,0.24,0.05)),((TXp+0.1,TYp,TZ_+0.025),(0.006,0.24,0.05))]: box('ptw',c,s_,tm_)
    pt=K['paidmove']
    for i in range(10):
        b=card(f'bp{i}',I24('bill_paid.png'),(0,0,0),BW_,rough=0.8)
        z_s=TZ_+0.014+(9-i)*0.006; r0=rng2.uniform(-10,10)
        b.location=(1.3,54.15,z_s); b.rotation_euler=(0,0,math.radians(r0)); b.keyframe_insert('location',frame=1); b.keyframe_insert('rotation_euler',frame=1)
        if i<9:
            t0=pt[0]+i*(pt[1]-pt[0])/9; b.keyframe_insert('location',frame=T(t0)); b.keyframe_insert('rotation_euler',frame=T(t0))
            b.location=(1.48,54.12,z_s+0.08); b.keyframe_insert('location',frame=T(t0)+4)
            b.location=(TXp,TYp,TZ_+0.012+i*0.005); b.rotation_euler=(0,0,math.radians(rng2.uniform(-8,8))); b.keyframe_insert('location',frame=T(t0)+9); b.keyframe_insert('rotation_euler',frame=T(t0)+9)
    tent('tres','tag_res.png',(0.45,53.55,TZ_+0.075),0.5); tent('tbld','tag_bld.png',(1.45,53.55,TZ_+0.075),0.5)
    cw=0.2; ch_=cw*L24['cal'][1]/L24['cal'][0]
    cl=card('calp',I24('cal_oct.png'),(0.9,54.32,TZ_+ch_/2*0.97),cw,rot=(math.radians(82),0,0),rough=0.6)
    box('calbk',(0.9,54.36,TZ_+ch_/2*0.97),(cw,0.01,ch_*0.97),flat('calb',(0.15,0.12,0.1,1),0.6),rot=(math.radians(-8),0,0))
