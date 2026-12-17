# Block 29: the factory opens north into a rack hall with an India outline painted on the floor; COMPANY DATA files slide
# into the racks -> DeepSeek box with an empty lever socket "NO OFF SWITCH" beside a print of Anthropic's OFF lever ->
# a China chute drops v2, v3, v4 and pushes each old box off (Sarvam box stays) -> split-flap WAITING ON: USA -> CHINA
# -> north door opens onto Block 20's street: the fenced empty plot "INDIA'S OWN AI?" -> Nilekani VS Srinivas boards.
if K.get('b29'):
    I29=lambda n: os.path.join(RT,'b29',n)
    L29=json.load(open(I29('layout29.json'))); B9=K['b29k']
    RYm=(math.radians(90),0,0)            # card facing -y
    def pop(o,t_,d_=0.25):
        for ff,s_ in ((T(t_)-1,0.001),(T(t_),0.001),(T(t_+d_),1.0)): o.scale=(s_,)*3; o.keyframe_insert('scale',frame=ff)
    # ---- extend the factory north: y 52.5 .. 58.5
    HX0,HX1,HY0,HY1=3.5,7.8,52.5,58.5
    if 'fwN' in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects['fwN'])
    fw=bpy.data.materials['fwall']; WH=-0.8-LZ0
    plane('hfl',((HX0+HX1)/2,(HY0+HY1)/2,LZ0),HX1-HX0,HY1-HY0,bpy.data.materials['lfl'])
    plane('hce',((HX0+HX1)/2,(HY0+HY1)/2,-0.8),HX1-HX0,HY1-HY0,bpy.data.materials['lce'],rot=(math.pi,0,0))
    plane('hwE',(HX1,(HY0+HY1)/2,LZ0+WH/2),HY1-HY0,WH,fw,rot=(math.radians(90),0,math.radians(90)))
    plane('hwW',(HX0+0.01,(HY0+HY1)/2,LZ0+WH/2),HY1-HY0,WH,fw,rot=(math.radians(90),0,math.radians(90)))
    DX0,DX1,DH=6.4,7.4,2.2
    for (cx,w_,z0,z1) in (((HX0+DX0)/2,DX0-HX0,LZ0,-0.8),((DX1+HX1)/2,HX1-DX1,LZ0,-0.8),((DX0+DX1)/2,DX1-DX0,LZ0+DH,-0.8)):
        box('hwN',(cx,HY1+0.05,(z0+z1)/2),(w_,0.1,z1-z0),fw)
    trim=bpy.data.materials['dtrim']
    for x_ in (DX0,DX1): box('hdtr',(x_,HY1,LZ0+DH/2),(0.06,0.14,DH),trim)
    box('hdtr',((DX0+DX1)/2,HY1,LZ0+DH),(DX1-DX0+0.06,0.14,0.06),trim)
    for y_ in (54.3,57.0):
        bpy.ops.object.light_add(type='AREA',location=(5.65,y_,-0.9)); l=bpy.context.object; l.data.energy=170; l.data.size=2.0; l.data.color=(1.0,0.97,0.92)
    # ---- India outline painted on the floor + three mini racks inside it
    OW=3.4; card('indo',I29('india_outline.png'),(5.65,54.9,LZ0+0.003),OW,rough=0.8)
    rk=bpy.data.materials['rackt']; rkb=bpy.data.materials['rackb']; RH=1.25; RYF=55.6; RXS=(4.98,5.65,6.32)
    led=emis('led29',(0.25,1.0,0.35,1),0.0)
    for x_ in RXS:
        box('hrack',(x_,RYF+0.3,LZ0+RH/2),(0.62,0.6,RH),rkb); plane('hrackf',(x_,RYF-0.001,LZ0+RH/2),0.62,RH,rk,rot=RYm)
    # data files slide into the racks (flat, at slot height), rack LEDs come on
    fo_=L29['folder']; FW=0.26; FL=FW*fo_[1]/fo_[0]; fm=flat('fold29',(0.62,0.45,0.25,1),0.8)
    for k,(x_,t_) in enumerate(zip(RXS,B9['files'])):
        h=hinge('file%d'%k,(x_,53.6,LZ0+0.78)); box('fileb',(0,0,-0.008),(FW,FL,0.014),fm).parent=h
        card('filec',I29('folder.png'),(0,0,0.0),FW,rough=0.8).parent=h
        kf(h,[(t_-0.01,x_,53.3,LZ0+0.78),(t_,x_,53.3,LZ0+0.78),(t_+0.7,x_,RYF-0.05,LZ0+0.78),(t_+1.0,x_,RYF+0.35,LZ0+0.78)])
        vis(h,t_on=t_,t_off=t_+1.0)
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x_,RYF-0.006,LZ0+0.78)); lb=bpy.context.object; lb.scale=(0.5,0.004,0.012); lb.name='hled'
        m_=emis('led29_%d'%k,(0.25,1.0,0.35,1),0.0); lb.data.materials.append(m_); st_=m_.node_tree.nodes['Emission'].inputs['Strength']
        keyv(st_,[(t_+0.9,0.0),(t_+1.05,6.0)])
    # ---- boxes on the rack tops (face -y): DeepSeek (L), Anthropic print (M), Sarvam (R)
    pmb=texmat('pm29',I29('110.png'),0.8)
    def mbox9(name,f,x_,y_,z_,w=0.5,d=0.36,h=0.32):
        hb=hinge(name,(x_,y_,z_)); box(name+'b',(0,0,h/2),(w,d,h),pmb).parent=hb
        card(name+'f',I29(f),(0,-d/2-0.0008,h/2),w*0.97,rot=RYm,rough=0.7).parent=hb; return hb
    TOP=LZ0+RH; BY=RYF+0.3
    ds=mbox9('ds29','bx_ds4p.png',RXS[0],BY,TOP)
    # empty lever socket on the DeepSeek box's right side panel strip + NO OFF SWITCH tag hanging from the rack front
    sp=card('sock29',I29('socket.png'),(0.17,-0.18-0.0015,0.075),0.12,rot=RYm,rough=0.4); sp.parent=ds
    th=hinge('tagh',(RXS[0],RYF-0.012,TOP-0.08)); tg=card('nooff',I29('tag_nooff.png'),(0,0,-0.09),0.44,rot=RYm,rough=0.6); tg.parent=th
    th.rotation_euler=(0,math.radians(3),0); pop(th,B9['nooff'])
    pa=L29['pa']; PW=0.46; ph_=PW*pa[1]/pa[0]
    prh=hinge('prh',(RXS[1]-0.1,BY-0.05,TOP)); pr=card('panth',I29('print_anth.png'),(0,0,ph_/2+0.02),PW,rot=(math.radians(80),0,0),rough=0.5); pr.parent=prh
    box('prst',(0,0.06,0.01),(0.2,0.1,0.02),trim).parent=prh; pop(prh,B9['print'])
    mbox9('sv29','bx_sarvam.png',RXS[2],BY,TOP,w=0.52)
    # ---- China chute above the left rack: v2, v3, v4 slide down, each pushes the old box off the front onto the floor
    cm=flat('chute29',(0.55,0.57,0.6,1),0.35,metal=0.8)
    c0=Vector((RXS[0],57.2,-1.05)); c1=Vector((RXS[0],BY+0.25,TOP+0.05)); cv=c1-c0; ang=math.atan2(-cv.z,-cv.y)
    ch=box('chute',((c0+c1)/2).to_tuple(),(0.58,cv.length,0.03),cm,rot=(ang,0,0))
    for sx in (-0.3,0.3):
        b_=box('chutes',((c0+c1)/2+Vector((sx,0,0.06))).to_tuple(),(0.02,cv.length,0.14),cm,rot=(ang,0,0))
    mid=(c0+c1)/2; card('chplate',I29('chute_plate.png'),(RXS[0],mid.y-0.02,mid.z+0.32),0.5,rot=RYm,rough=0.5)
    for sx in (-0.2,0.2): box('chrod',(RXS[0]+sx,mid.y,mid.z+0.2),(0.012,0.012,0.2),cm)
    olds=[ds]
    for k,(v,t_) in enumerate(zip(('v2','v3','v4'),B9['drops'])):
        nb=mbox9('nv'+v,'bx_%s.png'%v,RXS[0],c0.y,c0.z+0.02)
        kf(nb,[(t_-0.6,RXS[0],c0.y,c0.z+0.02),(t_,RXS[0],c1.y,c1.z-0.03),(t_+0.25,RXS[0],BY,TOP)])
        nb.rotation_euler=(ang,0,0); nb.keyframe_insert('rotation_euler',frame=T(t_-0.01)); nb.rotation_euler=(0,0,0); nb.keyframe_insert('rotation_euler',frame=T(t_+0.12))
        vis(nb,t_on=t_-0.6)
        ob=olds[-1]; fy=53.95+0.0*k; fx=RXS[0]-0.35+k*0.32
        kf(ob,[(t_,RXS[0],BY,TOP),(t_+0.25,RXS[0],BY-0.4,TOP),(t_+0.6,fx,fy,LZ0+0.18)])
        ob.rotation_euler=(0,0,0); ob.keyframe_insert('rotation_euler',frame=T(t_+0.25)); ob.rotation_euler=(math.radians(90),0,math.radians(8-k*9)); ob.keyframe_insert('rotation_euler',frame=T(t_+0.6))
        olds.append(nb)
    # ---- split-flap board on the north wall (left of the door): WAITING ON: USA -> CHINA
    FZ=LZ0+2.45; FXc=5.35
    box('flapbk',(FXc,HY1-0.03,FZ),(2.05,0.04,0.36),flat('flapbk',(0.05,0.05,0.055,1),0.5))
    fhd=card('flaphead',I29('flap_head.png'),(FXc-0.48,HY1-0.052,FZ),0.95,rot=RYm,rough=0.5); pop(fhd,B9['usa'],0.15)
    old='USA  '; new='CHINA'; CW=0.16; f0=B9['flap']; u0=B9['usa']; rnd=['KQ','RT','MP','LW','XE']
    for i in range(5):
        x_=FXc+0.12+i*(CW+0.02); seq=[old[i]]+list(rnd[i])+[new[i]]
        b0=card('flapb%d'%i,I29('flap__.png'),(x_,HY1-0.0525,FZ),CW,rot=RYm,rough=0.5); vis(b0,t_off=u0+i*0.06)
        for j,chr_ in enumerate(seq):
            c=card('flap%d_%d'%(i,j),I29('flap_%s.png'%('_' if chr_==' ' else chr_)),(x_,HY1-0.053-0.0005*j,FZ),CW,rot=RYm,rough=0.5)
            if j==0: vis(c,t_on=u0+i*0.06)
            ts=f0+i*0.07+(j-1)*0.09
            if j>0: vis(c,t_on=ts)
            if j<len(seq)-1: vis(c,t_off=f0+i*0.07+j*0.09)
    # ---- north door (opens outward) + daylight street beyond: Block 20's fenced empty plot
    dh=hinge('ndoorh',(DX1,HY1+0.05,LZ0)); box('ndoor',(-(DX1-DX0)/2,0,DH/2),(DX1-DX0-0.02,0.05,DH-0.01),flat('ndoorm',(0.36,0.38,0.4,1),0.5,metal=0.4)).parent=dh
    d0_,d1_=B9['door']; dh.rotation_euler=(0,0,0); dh.keyframe_insert('rotation_euler',frame=T(d0_)); dh.rotation_euler=(0,0,math.radians(-165)); dh.keyframe_insert('rotation_euler',frame=T(d1_))
    I20=lambda n: os.path.join(RT,'b20',n)
    pav=bpy.data.materials.get('pav') or texmat('pav29',I20('90.png'),0.85,geo=True)
    PY0=HY1+0.1; FY=61.2; PB=65.8; PCX=6.9
    plane('spav',(PCX,(PY0+FY)/2,LZ0+0.004),22,FY-PY0,pav)
    plane('splot',(PCX,(FY+PB)/2,LZ0+0.006),5,PB-FY,texmat('plotg29',I20('53.png'),0.95,scale=(2,2,1)))
    al=flat('al29',(0.6,0.62,0.64,1),0.35,metal=0.8)
    for i in range(8): box('sfpost',(PCX-2.45+i*0.7,FY,LZ0+0.6),(0.05,0.05,1.2),al)
    fmm,fnt,fbs=newmat('fence29'); fbs.inputs['Base Color'].default_value=(0.5,0.52,0.54,1); fbs.inputs['Alpha'].default_value=0.35; fbs.inputs['Metallic'].default_value=0.8
    plane('sfmesh',(PCX,FY,LZ0+0.6),4.9,1.1,fmm,rot=RYm); box('sfwire',(PCX,FY,LZ0+1.18),(4.9,0.02,0.02),al)
    box('splotback',(PCX,PB+0.15,LZ0+4.0),(5.0,0.3,8.0),flat('pb29',(0.62,0.6,0.56,1),0.9))
    for (cx,tx,cc) in ((PCX-4.75,'91',(0.82,0.78,0.70,1)),(PCX+4.75,'92',(0.86,0.82,0.72,1)),(PCX-9.25,'92',(0.78,0.80,0.82,1)),(PCX+9.25,'91',(0.74,0.78,0.80,1))):
        nm='sshop%d'%int(cx*10)
        plane(nm,(cx,FY,LZ0+1.5),4.5,3.0,texmat(nm,I20(tx+'.png'),0.6),rot=(math.radians(90),0,math.pi))
        box(nm+'up',(cx,FY+3,LZ0+6.0),(4.5,6,6.0),flat(nm+'c',cc,0.85))
        box(nm+'bk',(cx,FY+3,LZ0+1.5),(4.4,5.9,3.0),flat(nm+'b',(0.2,0.2,0.2,1),0.9))
        box(nm+'cor',(cx,FY-0.04,LZ0+3.07),(4.55,0.12,0.14),flat(nm+'cc',(0.6,0.58,0.55,1),0.7))
    for x_ in (PCX-7,PCX-2.5,PCX+2.5,PCX+7): box('spil',(x_,FY-0.06,LZ0+1.5),(0.25,0.14,3.0),flat('spilm',(0.7,0.68,0.64,1),0.8))
    # low facade around the door seen from the street (hides the hall's wall tops / ceiling edge)
    fc_=box('ffac',(PCX,HY1+0.13,LZ0+1.95),(16,0.04,3.9),flat('ffacm',(0.72,0.71,0.68,1),0.9))
    cut(fc_,((DX0+DX1)/2,HY1+0.13,LZ0+DH/2),(DX1-DX0,0.4,DH))
    # the govt building mass above (z>0) would float over this lower street: hide it in this block
    for o in bpy.data.objects:
        if o.name.startswith(('gmL','gmR','gmT','gmB')): o.hide_render=True
    # soft sky fill over the street (no light reaches the hall: it has a ceiling)
    bpy.ops.object.light_add(type='AREA',location=(PCX,61.5,LZ0+6.0)); l=bpy.context.object; l.data.energy=900; l.data.size=8.0; l.data.color=(0.9,0.95,1.0); l.visible_camera=False; l.visible_glossy=False
    # INDIA'S OWN AI? sign on posts inside the plot
    for x_ in (PCX-0.9,PCX+0.9): box('osp',(x_,63.3,LZ0+0.8),(0.06,0.06,1.6),flat('ospm',(0.35,0.3,0.25,1),0.8))
    card('ownai',I29('sign_ownai.png'),(PCX,63.26,LZ0+1.45),2.2,rot=RYm,rough=0.6)
    # Nilekani / Srinivas boards on the pavement, angled toward each other; VS stamp between
    def board(name,f,x_,y_,yaw):
        h=hinge(name,(x_,y_,LZ0)); bw_=0.86; bh_=bw_*1500/1200
        card(name+'c',I29(f),(0,0,0.55+bh_/2),bw_,rot=RYm,rough=0.6).parent=h
        box(name+'bk',(0,0.012,0.55+bh_/2),(bw_+0.03,0.02,bh_+0.03),flat('bdbk',(0.15,0.15,0.16,1),0.6)).parent=h
        for sx in (-0.3,0.3): box(name+'l',(sx,0.03,0.3),(0.04,0.04,0.6),flat('bdl',(0.15,0.15,0.16,1),0.6)).parent=h
        h.rotation_euler=(0,0,math.radians(yaw)); return h
    nn=board('bnn','board_nn.png',5.95,60.5,65); pop(nn,B9['nn'],0.35)
    asb=board('bas','board_as.png',7.85,60.5,-65); pop(asb,B9['as'],0.35)
    vh=hinge('vsh',(6.9,60.6,LZ0+1.2)); card('vs',I29('vs.png'),(0,0,0),0.36,rot=RYm,rough=0.5).parent=vh
    v0=B9['vs']; vh.scale=(0.001,)*3; vh.keyframe_insert('scale',frame=T(v0)-1); vh.scale=(1.6,)*3; vh.keyframe_insert('scale',frame=T(v0)); vh.scale=(1,1,1); vh.keyframe_insert('scale',frame=T(v0+0.15))
