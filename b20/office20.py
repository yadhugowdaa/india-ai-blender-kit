# Block 20: out of Google's window onto a street (x<0): empty plot (the gap), Krutrim shop + van + $50M pallet, Mistral shop + truck +
# $640M pallet, world AI money mountain (166 slabs, India = 1), India slab vs Zepto slab + scooter, push into the ice cream.
if K.get('b20') or K.get('b22'):
    I20=lambda n: os.path.join(RT,'b20',n)
    L20=json.load(open(I20('layout20.json')))
    # Google left wall gets a window (y 0.4..2.2, z 0.8..2.3)
    if 'gleft' in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects['gleft'])
    WY0,WY1,WZ0,WZ1=0.4,2.2,0.8,2.3
    box('gl1',(-0.05,WY0/2,CH_/2),(0.1,WY0,CH_),gw); box('gl2',(-0.05,(WY1+3)/2,CH_/2),(0.1,3-WY1,CH_),gw)
    box('gl3',(-0.05,(WY0+WY1)/2,WZ0/2),(0.1,WY1-WY0,WZ0),gw); box('gl4',(-0.05,(WY0+WY1)/2,(WZ1+CH_)/2),(0.1,WY1-WY0,CH_-WZ1),gw)
    for y in (WY0,WY1): box('wfr',(-0.05,y,(WZ0+WZ1)/2),(0.12,0.04,WZ1-WZ0),al)
    for z in (WZ0,WZ1): box('wfr',(-0.05,(WY0+WY1)/2,z),(0.12,WY1-WY0,0.04),al)
    # daylight (ramps up as the camera reaches the window)
    wb=W.node_tree.nodes['Background']; t_on=K['day_on']
    wb.inputs[0].default_value=(0.01,0.01,0.012,1); wb.inputs[1].default_value=1; wb.inputs[0].keyframe_insert('default_value',frame=T(t_on[0]))
    wb.inputs[0].default_value=(0.55,0.68,0.85,1); wb.inputs[0].keyframe_insert('default_value',frame=T(t_on[1]))
    bpy.ops.object.light_add(type='SUN',location=(0,10,20)); sun=bpy.context.object; sun.data.angle=math.radians(2); sun.data.color=(1,0.95,0.86)
    sun.rotation_euler=Euler((math.radians(50),0,math.radians(-110)))
    sun.data.energy=0; sun.data.keyframe_insert('energy',frame=T(t_on[0])); sun.data.energy=3.2; sun.data.keyframe_insert('energy',frame=T(t_on[1]))
    # ground: near pavement x -0.1..-4, road -4..-11, far pavement -11..-13, plaza y>24
    pav=texmat('pav',I20('90.png'),0.85,scale=(1,1,1),geo=True); road=texmat('road',I20('89.png'),0.9,geo=True)
    for m_,sc in ((pav,0.5),(road,0.25)):
        mp_=[n for n in m_.node_tree.nodes if n.type=='MAPPING'][0]; mp_.inputs['Scale'].default_value=(sc,sc,sc)
    plane('pav1',(-2.05,10,0.004),3.9,60,pav); plane('road',(-7.5,6,0.002),7,44,road); plane('pav2',(-12,6,0.004),2,44,pav)
    plane('plaza',(-8,40,0.003),40,32,pav); plane('farg',(-8,40,-0.01),300,300,flat('fg',(0.35,0.36,0.34,1),0.9))
    # shop row: fronts at x=-13 facing +x; 4.5 m wide units along y
    SXF=-13.0; units=[(-7.0,'92',(0.15,0.6)),(-2.5,'91',(0.6,0.9)),(2.0,'gap',None),(6.5,'91',None),(11.0,'92',None),(15.5,'91',(1.6,0.85)),(20.0,'92',(0.7,0.8))]
    cols=[(0.82,0.78,0.70,1),(0.78,0.80,0.82,1),None,(0.90,0.88,0.84,1),(0.86,0.82,0.72,1),(0.74,0.78,0.80,1),(0.84,0.80,0.74,1)]
    for (cy,tx,hsv),cc in zip(units,cols):
        if tx=='gap':
            plane('plot',(SXF-2.5,cy,0.006),5,4.5,texmat('plotg',I20('53.png'),0.95,scale=(2,2,1)))
            for i in range(7): box('fpost',(SXF+0.1,cy-2.1+i*0.7,0.6),(0.05,0.05,1.2),al)
            fm,fnt,fbs=newmat('fence'); fbs.inputs['Base Color'].default_value=(0.5,0.52,0.54,1); fbs.inputs['Alpha'].default_value=0.35; fbs.inputs['Metallic'].default_value=0.8
            plane('fmesh',(SXF+0.1,cy,0.6),4.2,1.1,fm,rot=(math.radians(90),0,math.radians(90)))
            box('fwire',(SXF+0.1,cy,1.18),(0.02,4.2,0.02),al)
            box('plotback',(SXF-5.2,cy,4.0),(0.3,4.5,8.0),flat('pb',(0.62,0.6,0.56,1),0.9))
            continue
        nm=f'shop{int(cy*10)}'
        mt=texmat(nm,I20(tx+'.png'),0.6,hsv=hsv) if hsv else texmat(nm,I20(tx+'.png'),0.6)
        plane(nm,(SXF,cy,1.5),4.5,3.0,mt,rot=(math.radians(90),0,math.radians(90)))
        box(nm+'up',(SXF-3,cy,6.0),(6,4.5,6.0),flat(nm+'c',cc,0.85))
        box(nm+'back',(SXF-3,cy,1.5),(5.9,4.4,3.0),flat(nm+'b',(0.2,0.2,0.2,1),0.9))
        box(nm+'cor',(SXF+0.04,cy,3.07),(0.12,4.55,0.14),flat(nm+'cc',(0.6,0.58,0.55,1),0.7))
    for y in (-9.25,-4.75,-0.25,4.25,8.75,13.25,17.75,22.25): box('pil',(SXF+0.06,y,1.5),(0.14,0.25,3.0),flat('pilm',(0.7,0.68,0.64,1),0.8))
    # signs, plates, headline print
    card('sgnk',I20('sign_krutrim.png'),(SXF+0.02,6.5,2.65),3.0,rot=(math.radians(90),0,math.radians(90)),rough=0.5)
    card('sgnm',I20('sign_mistral.png'),(SXF+0.02,11.0,2.72),2.6,rot=(math.radians(90),0,math.radians(90)),rough=0.5)
    card('plk',I20('plate_krutrim.png'),(SXF+0.03,7.95,1.6),1.25,rot=(math.radians(90),0,math.radians(90)),rough=0.5)
    card('plm',I20('plate_mistral.png'),(SXF+0.03,12.45,1.6),1.25,rot=(math.radians(90),0,math.radians(90)),rough=0.5)
    card('tck',I20('tc_krutrim.png'),(SXF+0.03,5.45,1.45),1.5,rot=(math.radians(90),0,math.radians(92)),rough=0.6)
    for dz in (0.5,-0.5):
        for dy in (-0.5,0.5): box('tape',(SXF+0.035,5.45+dy*1.45,1.45+dz*1.52),(0.004,0.12,0.04),flat('tp',(0.95,0.93,0.82,1),0.5),rot=(math.radians(35*dy*dz*4),0,0))
    if K.get('b20'):
        # pallets + cash slabs (street unit: 1.0 x 0.5 x 0.2)
        wood=flat('wood',(0.55,0.4,0.25,1),0.8)
        def pallet(name,lx,ly,ny,nx):
            o=hinge(name,(lx,ly,0))
            pw_,pd_=1.05*ny,0.55*nx
            for i,yy in enumerate((-0.45,0,0.45)): box(name+'r',(0,yy*pw_/1.0,0.05),(pd_,0.08,0.1),wood).parent=o
            box(name+'t',(0,0,0.12),(pd_,pw_,0.03),wood).parent=o
            return o
        def slab(name,loc,size):
            b=box(name,loc,size,bsd); b.data.materials.append(btm)
            for p in b.data.polygons: p.material_index=1 if p.normal.z>0.5 else 0
            return b
        pk=pallet('palk',0,0,1,1); slab('ks0',(0,0,0.135+0.1),(0.5,1.0,0.2)).parent=pk
        card('lk50',I20('lbl_k50.png'),(0.28,0,0.55),0.9,rot=(math.radians(90),0,math.radians(90)),rough=0.5).parent=pk
        pm=pallet('palm',0,0,2,2)
        n=0
        for lay in range(4):
            for ix in (-0.25,0.25):
                for iy in (-0.5,0.5):
                    if n<13: slab(f'ms{n}',(ix,iy,0.235+lay*0.2),(0.5,1.0,0.2)).parent=pm; n+=1
        card('lm640',I20('lbl_m640.png'),(0.53,0,0.48),1.2,rot=(math.radians(90),0,math.radians(90)),rough=0.5).parent=pm
        pk.scale=(0.001,)*3; pk.keyframe_insert('scale',frame=T(K['palk_show'])-1); pk.scale=(1,1,1); pk.keyframe_insert('scale',frame=T(K['palk_show']))
        for o_,ks in ((pk,K['palk']),(pm,K['palm'])):
            for t,x,y,z in ks: o_.location=(x,y,z); o_.keyframe_insert('location',frame=T(t))
        # van and truck (painted cut-outs driving along the road, facing +y)
        for nm,wd,ks in (('van',4.4,K['van']),('truck',8.0,K['truck'])):
            sz=L20[nm]; h_=wd*sz[1]/sz[0]
            v=card(nm,I20(nm+'.png'),(0,0,h_/2),wd,rot=(math.radians(90),0,math.radians(90)),rough=0.5)
            vh=hinge(nm+'h',(0,0,0)); v.parent=vh
            for t,x,y in ks: vh.location=(x,y,0); vh.keyframe_insert('location',frame=T(t))
        # world money mountain: 165 slabs + India's 1 (unit 2.0 x 1.0 x 0.4) at the plaza
        MX_,MY_=-7.5,33.0; n=0; lay=0; dims=[(8,5),(7,5),(6,4),(6,3),(5,3),(4,3),(4,2),(3,2),(2,2),(2,1),(1,1)]
        mmat=bsd
        for cx_,cy_ in dims:
            for i in range(cx_):
                for j in range(cy_):
                    if n>=165: break
                    slab(f'mt{n}',(MX_+(i-(cx_-1)/2)*2.0+(lay%2)*0.15,MY_+(j-(cy_-1)/2)*1.0,0.2+lay*0.4),(1.96,0.98,0.39)); n+=1
            lay+=1
        card('lworld',I20('lbl_world.png'),(MX_,MY_-0.6,5.4),5.0,rot=(math.radians(80),0,0),rough=0.5)
        box('lwpost',(MX_,MY_-0.5,4.8),(0.08,0.08,1.0),al)
        ind=hinge('indh',(0,0,0)); slab('inds',(0,0,0.2),(1.96,0.98,0.39)).parent=ind
        box('ipost',(0,-0.1,0.7),(0.04,0.04,0.8),al).parent=ind
        card('lind',I20('lbl_india.png'),(0,-0.13,1.0),1.1,rot=(math.radians(90),0,0),rough=0.5).parent=ind
        box('fpin',(0.7,0,0.75),(0.02,0.02,0.7),al).parent=ind
        card('flagin',I20('flag_in.png'),(0.93,0,0.98),0.45,rot=(math.radians(90),0,0),rough=0.7).parent=ind
        for t,x,y in K['india']: ind.location=(x,y,0); ind.keyframe_insert('location',frame=T(t))
        lia=card('lindai',I20('lbl_indai.png'),(0,-0.135,1.0),1.5,rot=(math.radians(90),0,0),rough=0.5); lia.parent=ind
        lia.scale=(0.001,)*3; lia.keyframe_insert('scale',frame=T(K['relabel'])); lia.scale=(1,1,1); lia.keyframe_insert('scale',frame=T(K['relabel']+0.3))
        li=bpy.data.objects['lind']; li.keyframe_insert('scale',frame=T(K['relabel'])); li.scale=(0.001,)*3; li.keyframe_insert('scale',frame=T(K['relabel']+0.3))
        ZX,ZY=-6.1,25.0
        slab('zps',(ZX,ZY,0.2),(1.96,0.98,0.39)); box('zpost',(ZX,ZY-0.1,0.7),(0.04,0.04,0.8),al); card('lzep',I20('lbl_zepto.png'),(ZX,ZY-0.135,1.0),1.5,rot=(math.radians(90),0,0),rough=0.5)
        # scooter + 3D delivery box with lid, ice cream inside
        SCX,SCY=-3.9,25.2; sw_=1.9; ssz=L20['scooter']; s_=sw_/ssz[0]; sh_=ssz[1]*s_
        card('scoot',I20('scooter.png'),(SCX,SCY,sh_/2),sw_,rot=(math.radians(90),0,0),rough=0.4)
        bx0,by0,bx1,by1=L20['box']; bcx=SCX-sw_/2+(bx0+bx1)/2*s_; btop=sh_-by0*s_; bbot=sh_-by1*s_; bw_=(bx1-bx0)*s_+0.03; bh_=btop-bbot
        pm_=flat('zpur',(0.3,0.06,0.55,1),0.55)
        box('zbox',(bcx,SCY,bbot+bh_/2),(bw_,0.62,bh_),pm_)
        card('zstk',I20('sticker_zepto.png'),(bcx,SCY-0.312,bbot+bh_*0.55),bw_*0.8,rot=(math.radians(90),0,0),rough=0.5)
        lh=hinge('zlidh',(bcx,SCY+0.31,btop)); lid=box('zlid',(0,-0.31,0.02),(bw_+0.02,0.64,0.04),pm_); lid.parent=lh
        for t,a in K['lid']: lh.rotation_euler=(math.radians(a),0,0); lh.keyframe_insert('rotation_euler',frame=T(t))
        cw=0.17; csz=L20['cone']; chh=cw*csz[1]/csz[0]
        ch=hinge('coneh',(bcx,SCY-0.05,0)); cc=card('cone',I20('cone.png'),(0,0,0),cw,rot=(math.radians(90),0,0),rough=0.5); cc.parent=ch
        sr=cw*0.47; bpy.ops.mesh.primitive_uv_sphere_add(radius=sr,location=(0,-0.02,chh/2-sr*0.98),segments=64,ring_count=32); sp_=bpy.context.object; sp_.name='scoop'; bpy.ops.object.shade_smooth()
        _cm=texmat('cream',I20('97.png'),0.55,box=True,scale=(5,5,5)); [n for n in _cm.node_tree.nodes if n.type=='MAPPING'][0].inputs['Location'].default_value=(0.5,0.5,0.5); sp_.data.materials.append(_cm); sp_.parent=ch
        for t,z in K['cone']: ch.location.z=btop+z; ch.keyframe_insert('location',frame=T(t))
