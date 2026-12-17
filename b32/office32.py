# Block 32: west down the street to High-Flyer's office (trading floor in the window, DEEPSEEK plate on the door);
# inside: crates "10,000 NVIDIA CHIPS", US EXPORT BAN · OCT 2022 stamp on the loading shutter; team wall (university
# pennants, Liang Wenfeng's real photo, representational portraits, "TEAM: NOBODY BACK FROM ABROAD"); his exact 2024
# quote with a red underline; door to the GPU hall: DeepSeek ~50,000 GPUs (50 racks, 1 rack = 1,000), India's 38 racks
# rise beside them, to scale.
if K.get('b32'):
    I32=lambda n: os.path.join(RT,'b32',n)
    L32=json.load(open(I32('layout32.json'))); B2=K['b32k']
    RYm=(math.radians(90),0,0); RXm=(math.radians(90),0,math.radians(-90))
    def pop(o,t_,d_=0.25):
        for ff,s_ in ((T(t_)-1,0.001),(T(t_),0.001),(T(t_+d_),1.0)): o.scale=(s_,)*3; o.keyframe_insert('scale',frame=ff)
    def arealight(loc,en,size,col=(1,0.97,0.92)):
        bpy.ops.object.light_add(type='AREA',location=loc); l=bpy.context.object; l.data.energy=en; l.data.size=size; l.data.color=col
        l.visible_camera=False; l.visible_glossy=False; return l
    for ff,v in B2.get('shut',[]): R.motion_blur_shutter=v; R.keyframe_insert('motion_blur_shutter',frame=T(ff))
    wallm=flat('hf_wall',(0.80,0.79,0.76,1),0.85); facm=flat('hf_fac',(0.17,0.18,0.20,1),0.5,metal=0.3)
    flm=flat('hf_floor',(0.36,0.35,0.34,1),0.7); dkm=flat('hf_dk',(0.10,0.10,0.11,1),0.4,metal=0.5)
    FZ=LZ0; CZ=-0.8
    # ---------------- facade (y 61.2, faces the street) ----------------
    fac=box('hf_facade',(-10.0,61.3,(FZ+1.0)/2),(10.4,0.2,1.0-FZ),facm)
    cut(fac,(-10.7,61.3,(-3.3-1.75)/2),(2.6,0.6,1.55))          # window x -12.0..-9.4
    cut(fac,(-8.2,61.3,(FZ-1.8)/2),(1.2,0.6,(-1.8-FZ)))           # door x -8.8..-7.6
    gm,gnt,gbs=newmat('hf_glass'); gbs.inputs['Base Color'].default_value=(0.6,0.7,0.75,1); gbs.inputs['Alpha'].default_value=0.24
    gbs.inputs['Roughness'].default_value=0.05; gbs.inputs['Coat Weight'].default_value=1.0
    plane('hf_win',(-10.7,61.2,(-3.3-1.75)/2),2.6,1.55,gm,rot=RYm)
    trm=emis('hf_trade',(1,1,1,1),0.9,I32('win_trade.png'))
    plane('hf_trade',(-10.7,61.75,(-3.3-1.75)/2+0.05),2.9,1.72,trm,rot=RYm)
    card('hf_sign',I32('sign_hf.png'),(-9.8,61.19,-1.33),3.2,rot=RYm,rough=0.5)
    for x_ in (-12.6,-7.0): plane('hf_lamp',(x_,61.18,-1.33),0.12,0.5,emis('hf_lmp',(1,0.85,0.6,1),6.0),rot=RYm)
    # door leaf + DEEPSEEK plate
    d1=hinge('hf_d1',(-8.8,61.25,FZ)); dl=box('hf_door1',(0.6,0,(-1.8-FZ)/2),(1.18,0.05,(-1.8-FZ)),dkm); dl.parent=d1
    card('hf_plate',I32('plate_ds.png'),(0.6,-0.03,1.55),0.8,rot=RYm,rough=0.4).parent=d1
    kf(d1,[[B2['door1'][0],0,0,0],[B2['door1'][1],0,0,math.radians(100)]],'rotation_euler')
    # ---------------- front room x -15..-5, y 61.4..67.8 ----------------
    box('hf_wW',(-15.1,64.6,(FZ+CZ)/2),(0.2,6.6,CZ-FZ),wallm); box('hf_wE',(-4.9,64.6,(FZ+CZ)/2),(0.2,6.6,CZ-FZ),wallm)
    wn=box('hf_wN',(-10.0,67.9,(FZ+CZ)/2),(10.4,0.2,CZ-FZ),wallm); cut(wn,(-7.0,67.9,(FZ-1.8)/2),(1.6,0.6,(-1.8-FZ)))
    plane('hf_fl',(-10.0,64.6,FZ+0.004),10.2,6.6,flm); box('hf_ce',(-10.0,64.6,CZ+0.1),(10.4,6.8,0.2),wallm)
    arealight((-10.5,64.4,CZ-0.05),260,3.0); arealight((-6.6,64.4,CZ-0.05),180,1.8)
    # loading shutter on the north wall behind the crates + stamp
    shm=flat('hf_shut',(0.55,0.56,0.58,1),0.5,metal=0.6)
    for k in range(22): box('hf_rib',(-10.6,67.78,FZ+0.06+k*0.115),(3.2,0.04,0.1),shm)
    box('hf_shbox',(-10.6,67.74,-1.35),(3.4,0.12,0.26),dkm)
    stp=card('hf_stamp',I32('stamp_ban.png'),(-10.6,67.75,-1.95),1.55,rot=RYm,rough=0.6); pop(stp,B2['stamp'],0.12)
    # crates 3 x 2 x 3 + leaning sign board
    cam_=texmat('hf_crate',I32('crate_a.png'),0.8); cpm=texmat('hf_cp',I32('crate_p.png'),0.8,box=True)
    for ci,x_ in enumerate((-11.55,-10.6,-9.65)):
        for yy in (64.5,65.15):
            for zz in range(3):
                cz=FZ+0.08+0.25+zz*0.5
                box('hf_cr',(x_,yy,cz),(0.9,0.6,0.48),cpm)
                if yy==64.5: plane('hf_crf',(x_,yy-0.302,cz),0.86,0.44,cam_,rot=RYm)
    box('hf_pal',(-10.6,64.82,FZ+0.04),(2.9,1.3,0.08),flat('hf_pl',(0.45,0.33,0.2,1),0.8))
    bb=hinge('hf_bigh',(-10.6,64.05,FZ)); bb.rotation_euler=(math.radians(-9),0,0)
    card('hf_big',I32('crate_big.png'),(0,0,0.49),1.4,rot=RYm,rough=0.8).parent=bb
    # ---------------- team wall (east wall, faces -x) ----------------
    WX=-4.79-0.0; wx=-5.03
    for k,y_ in enumerate((65.55,64.4,63.25)):
        h=hinge('pen32_%d'%k,(wx,y_,-1.55)); card('pen',I32('pen%d.png'%k),(0,0,0),0.78,rot=RXm,rough=0.8).parent=h; pop(h,B2['pen'][k],0.25)
    lh=hinge('liang32',(wx-0.003,64.4,-2.08)); card('liang',I32('liang.png'),(0,0,0),0.46,rot=RXm,rough=0.5).parent=lh; pop(lh,B2['liang'],0.25)
    fw=0.3
    slots=[(y_,z_) for z_ in (-1.98,-2.36) for y_ in (66.0,65.64,65.28)]+[(y_,z_) for z_ in (-1.98,-2.36) for y_ in (63.52,63.16,62.8)]
    for k,(y_,z_) in enumerate(slots):
        h=hinge('face32_%d'%k,(wx-0.002,y_,z_)); card('face',I32('face%02d.png'%k),(0,0,0),fw,rot=(math.radians(90),math.radians([-3,2,-1,3,-2,1][k%6]),math.radians(-90)),rough=0.6).parent=h
        pop(h,B2['faces'][k],0.2)
    for y_ in (65.64,63.16):
        h=hinge('rep32',(wx-0.002,y_,-2.63)); card('rep',I32('rep.png'),(0,0,0),0.78,rot=RXm,rough=0.6).parent=h; pop(h,B2['faces'][0],0.2)
        h.scale=(1,1,1); h.keyframe_insert('scale',frame=T(B2['quote'])-1); h.scale=(0.001,)*3; h.keyframe_insert('scale',frame=T(B2['quote']))
    th=hinge('team32',(wx-0.004,64.4,-2.78)); card('team',I32('card_team.png'),(0,0,0),1.12,rot=RXm,rough=0.6).parent=th; pop(th,B2['team'],0.25)
    # quote paper over the lower middle + red underline
    QW=1.0; qd=L32['quote']; QH=QW*qd[1]/qd[0]
    qh=hinge('quote32',(wx-0.012,64.4,-2.75)); card('quote',I32('quote.png'),(0,0,0),QW,rot=RXm,rough=0.7).parent=qh; pop(qh,B2['quote'],0.25)
    ulm=flat('ul32',(0.82,0.08,0.06,1),0.5)
    for k,(x0,x1,y) in enumerate(L32['ul']):
        w_=(x1-x0)/qd[0]*QW
        u=plane('ul32_%d'%k,(-0.0015,(0.5-x0/qd[0])*QW,(0.5-y/qd[1])*QH),w_,0.009,ulm,rot=RXm); u.parent=qh
        for v in u.data.vertices: v.co.x+=w_/2
        t0=B2['ul'][k]; u.scale=(0.001,1,1); u.keyframe_insert('scale',frame=T(t0)); u.scale=(1,1,1); u.keyframe_insert('scale',frame=T(t0+0.4))
    arealight((-6.2,64.4,-1.0),90,1.2)
    # door to the hall (north wall, x -7.8..-6.2)
    d2=hinge('hf_d2',(-7.8,67.95,FZ)); box('hf_door2',(0.8,0,(-1.8-FZ)/2),(1.58,0.05,(-1.8-FZ)),dkm).parent=d2
    kf(d2,[[B2['door2'][0],0,0,0],[B2['door2'][1],0,0,math.radians(105)]],'rotation_euler')
    # ---------------- GPU hall x -15..1.6, y 68..90, z FZ..2.5 ----------------
    HZ=2.5; hwm=flat('hall_w',(0.55,0.57,0.6,1),0.8)
    hs=box('hall_wS',(-6.7,68.1,(FZ+HZ)/2),(16.6,0.2,HZ-FZ),hwm); cut(hs,(-7.0,68.1,(FZ-1.8)/2),(1.6,0.6,(-1.8-FZ)))
    box('hall_wN',(-6.7,90.1,(FZ+HZ)/2),(16.6,0.2,HZ-FZ),hwm); box('hall_wW',(-15.1,79.1,(FZ+HZ)/2),(0.2,22.2,HZ-FZ),hwm)
    box('hall_wE',(1.7,79.1,(FZ+HZ)/2),(0.2,22.2,HZ-FZ),hwm); box('hall_ce',(-6.7,79.1,HZ+0.1),(17,22.4,0.2),hwm)
    plane('hall_fl',(-6.7,79.1,FZ+0.004),16.6,22.0,flat('hall_flm',(0.22,0.23,0.25,1),0.45))
    for x_ in (-11.0,-3.5):
        for y_ in (72.0,79.0,85.5): arealight((x_,y_,HZ-0.05),650,3.5,(0.9,0.95,1.0))
    rkm=flat('rack_b',(0.08,0.085,0.095,1),0.35,metal=0.6); rfm=emis('rack_f',(1,1,1,1),1.2,I32('rack_front.png'))
    proto=box('rack_p',(0,0,1.0),(0.6,1.0,2.0),rkm); fproto=plane('rackf_p',(0,-0.502,1.0),0.56,1.9,rfm,rot=RYm)
    fproto.parent=proto; proto.location=(0,0,-50)
    ROWS=[78.5,80.1,81.7,83.3,84.9]
    def rack(name,x_,y_,par):
        o=proto.copy(); o.name=name; bpy.context.collection.objects.link(o); o.location=(x_,y_,0); o.parent=par
        f=fproto.copy(); bpy.context.collection.objects.link(f); f.parent=o; f.location=fproto.location
        return o
    dsp=hinge('ds_blk',(0,0,FZ))
    for r_,y_ in enumerate(ROWS):
        for i in range(10): rack('dsr',-13.3+0.65*i,y_,dsp)
    inp=hinge('in_blk',(0,0,FZ)); n=0
    for r_,y_ in enumerate(ROWS):
        for i in range(8):
            if r_==4 and i>=6: continue
            rack('inr',-5.95+0.65*i,y_,inp); n+=1
    print('INDIA RACKS',n)
    t0,t1=B2['india']; kf(inp,[[t0-0.02,0,0,FZ-2.3],[t0,0,0,FZ-2.3],[t1,0,0,FZ]])
    sfm=emis('in_strip',(1.0,0.55,0.15,1),2.0)
    sp=hinge('in_strip',(0,0,0))
    for (cx,cy,w_,h_) in ((-3.675,77.85,5.5,0.06),(-3.675,85.55,5.5,0.06),(-6.42,81.7,0.06,7.7),(-0.93,81.7,0.06,7.7)):
        plane('ins',(cx,cy,FZ+0.008),w_,h_,sfm).parent=sp
    vis(sp,t_on=t0-0.3)
    def stand(name,f,x_,t_):
        h=hinge(name,(x_,77.2,FZ)); h.rotation_euler=(math.radians(-25),0,0)
        card(name+'c',I32(f),(0,0,0.62),2.8,rot=RYm,rough=0.5).parent=h
        box(name+'l',(0,0.03,0.3),(0.06,0.04,0.6),dkm).parent=h
        pop(h,t_,0.3); return h
    stand('dsb32','board_ds.png',-10.375,B2['dsb']); stand('inb32','board_in.png',-3.675,B2['inb'])
    nh=hinge('note32',(-7.0,76.6,FZ)); nh.rotation_euler=(math.radians(-35),0,0)
    card('note32c',I32('note_rack.png'),(0,0,0.2),1.9,rot=RYm,rough=0.6).parent=nh; pop(nh,B2['note'],0.25)
