# Block 28: Sarvam box (lit) -> padlocks on the FRONTIER row -> OPEN MODELS shelf on the east wall, a DeepSeek copy rides to an Indian rack;
# China pins -> conveyor through a new east-wall door "SARVAM TOKEN FACTORY" (launch page on a monitor) -> counter: cash in, tokens out
# -> factory shelf of 8 boxes with flag pins (6 CN, 1 IN, 1 US) + "6 OF 8" tag.
if K.get('b28'):
    I28=lambda n: os.path.join(RT,'b28',n)
    L28=json.load(open(I28('layout28.json'))); B8=K['b28k']
    RXm=(math.radians(90),0,-math.pi/2)   # card facing -x
    # lights back up (Block 27 dimmed them)
    u0,u1=B8['undim']
    for nm_,e_ in E27.items():
        o=bpy.data.objects.get(nm_)
        if o: o.data.energy=e_*0.18; o.data.keyframe_insert('energy',frame=T(u0)); o.data.energy=e_; o.data.keyframe_insert('energy',frame=T(u1))
    # padlocks on the frontier boxes
    lk=flat('lock28',(0.72,0.6,0.25,1),0.3,metal=1.0); lk2=flat('lock28s',(0.7,0.7,0.72,1),0.25,metal=1.0)
    for x_,t_ in zip((0.55,1.4,2.25),B8['locks']):
        h=hinge('lockh',(x_-0.235,48.395,-1.675)); box('lkb',(0,0,0),(0.055,0.022,0.05),lk).parent=h
        bpy.ops.mesh.primitive_torus_add(major_radius=0.019,minor_radius=0.005,location=(0,0,0.03),rotation=(math.radians(90),0,0)); tt=bpy.context.object; tt.data.materials.append(lk2); tt.parent=h
        vis(h,t_on=t_)
    # ---- OPEN shelf on the east wall (faces -x), y 50.55..51.85
    sh=flat('oshelf',(0.32,0.34,0.36,1),0.4,metal=0.7); OX=3.2; OZ=-2.62
    for z_ in (OZ,OZ-0.6): box('oboard',(OX,51.2,z_),(0.5,1.3,0.03),sh)
    for y_ in (50.57,51.83): box('oup',(OX,y_,(LZ0+OZ+0.4)/2),(0.5,0.04,OZ+0.4-LZ0),sh)
    card('osign',I28('sign_open.png'),(3.49,51.3,-1.95),1.05,rot=RXm,rough=0.5)
    obm=texmat('obplain',I28('bx_plain.png'),0.8); bw,bd,bh=0.27,0.3,0.2
    def mbox(name,f,x_,y_,z_,face=RXm,w=bw,d=bd,h=bh):
        hb=hinge(name,(x_,y_,z_)); b=box(name+'b',(0,0,h/2),(d,w,h),obm); b.parent=hb
        c=card(name+'f',I28(f),(-d/2-0.0008,0,h/2),w*0.97,rot=face,rough=0.7); c.parent=hb; return hb
    oys=(50.72,51.04,51.36,51.68); onames=('ob_glm','ob_kimi','ob_qwen','ob_ds')
    cnf=I28('flag_cn.png'); pin=flat('pin28',(0.8,0.8,0.82,1),0.3,metal=1.0)
    def flagpin(par,h,t_on,f=cnf):
        fp=hinge('fp',(0,0,h)); fp.parent=par
        cyl('fpp',(0,0,0.05),0.003,0.1,pin,verts=8).parent=fp
        card('fpf',f,(-0.001,0.04,0.085),0.075,rot=RXm,rough=0.6).parent=fp
        vis(fp,t_on=t_on)
    for k,(y_,nm) in enumerate(zip(oys,onames)):
        hb=mbox('ob%d'%k,nm+'.png',OX,y_,OZ+0.015)
        flagpin(hb,bh,B8['pins'][k])
    # DeepSeek box: lid opens, an exact copy rises out and rides a rail onto the first Indian rack (y 52.2)
    lid=hinge('olid',(OX+bd/2,51.68,OZ+0.015+bh)); lp=box('olidp',(-bd/2,0,0.003),(bd,bw,0.006),obm); lp.parent=lid
    l0=B8['lid']; lid.keyframe_insert('rotation_euler',frame=T(l0)); lid.rotation_euler=(0,math.radians(-110),0); lid.keyframe_insert('rotation_euler',frame=T(l0+0.35))
    cp=mbox('ocopy','ob_ds.png',OX,51.68,OZ+0.015)
    c0,c1,c2=B8['copy']
    kf(cp,[(c0,OX,51.68,OZ+0.015),(c0+0.35,OX,51.68,OZ+0.24),(c0+0.6,OX-0.3,51.68,OZ+0.24),(c1,OX-0.3,52.2,OZ+0.24),(c2,2.84,52.2,OZ+0.12)])
    vis(cp,t_on=c0)
    box('orail',(OX-0.3,51.95,OZ+0.2),(0.02,0.6,0.02),sh)
    gl=emis('cpglow',(0.3,0.75,1.0,1),0.0); st_=box('cpstrip',(0,0,0.004),(bd*1.02,bw*1.02,0.008),gl); st_.parent=cp
    keyv(gl.node_tree.nodes['Emission'].inputs[1],[(c2,0.0),(c2+0.3,6.0)])
    box('obrk',(2.86,52.2,OZ+0.105),(0.3,0.3,0.02),sh)
    bpy.ops.object.light_add(type='POINT',location=(2.55,52.2,OZ+0.4)); pl_=bpy.context.object; pl_.data.color=(0.4,0.7,1.0); pl_.data.shadow_soft_size=0.1
    for t_,e_ in ((c2,0.0),(c2+0.3,25.0)): pl_.data.energy=e_; pl_.data.keyframe_insert('energy',frame=T(t_))
    # ---- east-wall doorway into the Token Factory (y 49.6..50.4), wall rebuilt around it
    bpy.data.objects['lwE'].hide_render=True
    wm=bpy.data.materials['lwall']
    plane('lwE1',(3.5,(44+49.6)/2,(LZ0-0.8)/2),49.6-44,-0.8-LZ0,wm,rot=(math.radians(90),0,math.radians(90)))
    plane('lwE2',(3.5,(50.4+56)/2,(LZ0-0.8)/2),56-50.4,-0.8-LZ0,wm,rot=(math.radians(90),0,math.radians(90)))
    plane('lwE3',(3.5,50.0,(-2.2-0.8)/2),0.8,-0.8+2.2,wm,rot=(math.radians(90),0,math.radians(90)))
    trim=flat('dtrim',(0.15,0.15,0.17,1),0.4,metal=0.5)
    for y_ in (49.58,50.42): box('dtr',(3.5,y_,(LZ0-2.2)/2),(0.12,0.04,-2.2-LZ0),trim)
    box('dtr',(3.5,50.0,-2.18),(0.12,0.88,0.04),trim)
    tfs=card('tfsign',I28('sign_tf.png'),(3.44,49.95,-1.82),0.9,rot=RXm,rough=0.5)
    # sign switches on with the launch date (16 Nov 2026 line); hidden during the shelf shot
    ts_=B8.get('tfsign',17.35)
    for t_,s_ in ((ts_-0.01,0.001),(ts_,0.001),(ts_+0.3,1.0)):
        tfs.scale=(s_,s_,s_); tfs.keyframe_insert('scale',frame=T(t_))
    # launch page on a wall monitor beside the door
    mw=0.8; mh=mw*L28['tf'][1]/L28['tf'][0]
    box('tfmon',(3.46,48.95,-2.45),(0.05,mw+0.04,mh+0.04),flat('tfbz',(0.02,0.02,0.02,1),0.4))
    plane('tfscr',(3.43,48.95,-2.45),mw,mh,emis('tfscr',(1,1,1,1),1.0,I28('mon_tf.png')),rot=RXm)
    # factory room behind the door: x 3.5..7.8, y 47.5..52.5
    FX0,FX1,FY0,FY1=3.5,7.8,47.5,52.5
    fw=texmat('fwall',I28('115.png'),0.8,scale=(3,1,1))
    plane('ffl',((FX0+FX1)/2,(FY0+FY1)/2,LZ0),FX1-FX0,FY1-FY0,bpy.data.materials['lfl'])
    plane('fce',((FX0+FX1)/2,(FY0+FY1)/2,-0.8),FX1-FX0,FY1-FY0,bpy.data.materials['lce'],rot=(math.pi,0,0))
    plane('fwS',((FX0+FX1)/2,FY0,(LZ0-0.8)/2),FX1-FX0,-0.8-LZ0,fw,rot=(math.radians(90),0,0))
    plane('fwN',((FX0+FX1)/2,FY1,(LZ0-0.8)/2),FX1-FX0,-0.8-LZ0,fw,rot=(math.radians(90),0,0))
    plane('fwE',(FX1,(FY0+FY1)/2,(LZ0-0.8)/2),FY1-FY0,-0.8-LZ0,fw,rot=(math.radians(90),0,math.radians(90)))
    for x_ in (4.6,6.6):
        bpy.ops.object.light_add(type='AREA',location=(x_,50.0,-0.9)); l=bpy.context.object; l.data.energy=180; l.data.size=2.0; l.data.color=(1.0,0.97,0.92)
    # conveyor: from the OPEN shelf south along x 2.85, then east through the door
    belt=flat('belt28',(0.03,0.03,0.035,1),0.85); BZ=LZ0+0.72
    box('cv1',(2.75,50.75,BZ),(0.3,1.6,0.04),belt); box('cv2',(4.05,50.0,BZ),(2.9,0.3,0.04),belt)
    for (cx,cy,sx,sy) in ((2.75,50.75,0.3,1.6),(4.05,50.0,2.9,0.3)):
        for y_ in (cy,):
            pass
    for p_ in ((2.75,51.5),(2.75,50.2),(3.2,50.0),(4.5,50.0),(5.4,50.0)): box('cvl',(p_[0],p_[1],(LZ0+BZ)/2),(0.05,0.05,BZ-LZ0),sh)
    v0,v1=B8['conv']
    for k,nm in enumerate(('ob_glm','ob_kimi','ob_qwen','ob_ds')):
        t0=v0+k*(v1-v0)/4; cb_=mbox('cvb%d'%k,nm+'.png',2.75,51.5,BZ+0.02,w=0.2,d=0.22,h=0.15)
        kf(cb_,[(t0,2.75,51.5,BZ+0.02),(t0+1.2,2.75,50.0,BZ+0.02),(t0+2.6,5.3,50.0,BZ+0.02)])
        cb_.rotation_euler=(0,0,0); cb_.keyframe_insert('rotation_euler',frame=T(t0+1.2)); cb_.rotation_euler=(0,0,math.radians(90)); cb_.keyframe_insert('rotation_euler',frame=T(t0+1.5))
        vis(cb_,t_on=t0,t_off=t0+2.65)
    # token counter just inside: cash slab in, token chips out
    box('ctr',(4.7,48.55,LZ0+0.5),(0.9,0.5,1.0),flat('ctrm',(0.85,0.84,0.8,1),0.6))
    card('ctrsign',I28('sign_counter.png'),(4.7,48.8+0.002,LZ0+0.82),0.6,rot=(math.radians(90),0,math.pi),rough=0.5)
    lh=hinge('ctrlblh',(5.02,48.42,LZ0+1.0)); card('ctrlbl',I28('lbl_inco.png'),(0,0,0.045),0.3,rot=(math.radians(80),0,math.pi),rough=0.5).parent=lh
    sl_=box('ctrcash',(0,0,0),(0.18,0.09,0.04),bsd); sl_.data.materials.append(btm)
    for p in sl_.data.polygons: p.material_index=1 if p.normal.z>0.5 else 0
    s0=B8['cash']; kf(sl_,[(s0,4.2,48.6,LZ0+1.02),(s0+0.5,4.75,48.6,LZ0+1.02),(s0+0.9,5.05,48.45,LZ0+1.02)]); vis(sl_,t_on=s0,t_off=s0+0.9)
    chm=texmat('chip28',I28('chip.png'),0.3,metal=0.6)
    chips=hinge('chips',(5.0,48.62,LZ0+1.0))
    for k in range(6): cyl('chip',(0,0,0.006+k*0.012),0.035,0.011,flat('chipg',(0.85,0.66,0.22,1),0.25,metal=1.0),verts=24).parent=chips
    card('chipt',I28('chip.png'),(0,0.0,0.075),0.07,rough=0.3).parent=chips
    kf(chips,[(s0+1.0,5.05,48.6,LZ0+1.0),(s0+1.5,4.55,48.62,LZ0+1.0)]); vis(chips,t_on=s0+1.0)
    # factory shelf of 8 boxes on the east wall (faces -x): two rows of 4, flag pins, 6-of-8 tag
    SXf=7.55
    for z_ in (-2.95,-2.35,-1.75): box('fsb',(SXf,50.0,z_),(0.5,2.5,0.03),sh)
    for y_ in (48.73,51.27): box('fsu',(SXf,y_,(LZ0-1.75)/2),(0.5,0.04,-1.75-LZ0),sh)
    eight=[('bx_glm53.png',cnf),('bx_glm53f.png',cnf),('bx_ds41.png',cnf),('bx_ds4p.png',cnf),('bx_kimi.png',cnf),('bx_qwen.png',cnf),('bx_sarvam.png',I28('flag_in.png')),('bx_gemma.png',I28('flag_us.png'))]
    for k,(f,fl) in enumerate(eight):
        r,c=divmod(k,4); y_=49.1+c*0.6; z_=(-2.35 if r==0 else -2.95)+0.015
        hb=mbox('fb%d'%k,f,SXf,y_,z_,w=0.42,d=0.3,h=0.27)
        flagpin(hb,0.27,B8['fpins'][k],f=fl)
    tg=card('tag6of8',I28('tag_6of8.png'),(SXf-0.27,50.0,-1.98),0.95,rot=RXm,rough=0.5); vis(tg,t_on=B8['tag'])
