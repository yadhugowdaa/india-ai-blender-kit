# Block 30: same street. Push into Nilekani's board (OCT 2024 · BENGALURU), his two real quotes pinned on it ->
# down the street the Valley towers (Google / OpenAI / Meta) swallow falling cash -> the plot fills with desks lit with
# AI apps, the plot sign spins to "WORLD'S CAPITAL FOR USING AI" -> the real Economic Survey 2025-26 lands on a lectern,
# opens at p.556, "prohibitive fiscal costs" highlighted -> up the street: IndiaAI's thin stack vs Colossus 2's tower.
if K.get('b30'):
    I30=lambda n: os.path.join(RT,'b30',n)
    L30=json.load(open(I30('layout30.json'))); B0=K['b30k']
    RYm=(math.radians(90),0,0); RXm=(math.radians(90),0,-math.pi/2)
    def pop(o,t_,d_=0.25):
        for ff,s_ in ((T(t_)-1,0.001),(T(t_),0.001),(T(t_+d_),1.0)): o.scale=(s_,)*3; o.keyframe_insert('scale',frame=ff)
    PCX=6.9; FY=61.2
    # VS stamp leaves with the camera
    vs_=bpy.data.objects.get('vsh')
    if vs_: vis(vs_,t_off=B0['vs_off'])
    # ---- Nilekani board: date sticker on the photo, two quote cards over the paraphrase
    nn=bpy.data.objects['bnn']
    st=card('stk30',I30('stk_date.png'),(-0.14,-0.006,1.47),0.28,rot=(math.radians(90),math.radians(-4),0),rough=0.5); st.parent=nn; pop(st,B0['date'])
    q1=card('q1c',I30('card_q1.png'),(0,-0.008,0.87),0.80,rot=(math.radians(90),math.radians(1.5),0),rough=0.6); q1.parent=nn; pop(q1,B0['q1'])
    q2=card('q2c',I30('card_q2.png'),(0,-0.010,0.64),0.80,rot=(math.radians(90),math.radians(-1.5),0),rough=0.6); q2.parent=nn; pop(q2,B0['q2'])
    # ---- wider ground both ways
    pav=bpy.data.materials.get('pav') or bpy.data.materials.get('pav29')
    plane('spavW',(-13,60,LZ0+0.003),18,16,pav); plane('spavE',(31,60,LZ0+0.003),26.4,16,pav)
    # shorter facade (ends at x 10.4) so the street opens up toward the east end
    ff_=bpy.data.objects.get('ffac')
    if ff_: ff_.hide_render=True
    fm_=bpy.data.materials['ffacm']; HY_=58.5
    for (cx,w_,z0,z1) in ((4.95,2.9,0,3.9),(8.9,3.0,0,3.9),(6.9,1.0,2.2,3.9)): box('ffac30',(cx,HY_+0.13,LZ0+(z0+z1)/2),(w_,0.04,z1-z0),fm_)
    plane('spavS',(13.0,54.3,LZ0+0.002),12,8.6,pav); plane('sground',(PCX,60,LZ0-0.012),300,300,pav)
    # ---- the Valley at the east end (beyond the stacks): three glass towers facing -x, cash falls into them
    gl=flat('glass30',(0.16,0.22,0.3,1),0.08,metal=0.85)
    mul=flat('mull30',(0.7,0.72,0.75,1),0.3,metal=0.9)
    TW=[(30.5,57.4,3.0,10.0,'pn_google.png'),(34.0,59.6,4.0,15.0,'pn_openai.png'),(36.5,62.9,3.2,12.0,'pn_meta.png')]
    for k,(tx,ty,tw,th,lg) in enumerate(TW):
        box('tw30_%d'%k,(tx,ty,LZ0+th/2),(tw,tw,th),gl)
        for j in range(1,int(th/1.2)): box('twm',(tx-tw/2-0.01,ty,LZ0+j*1.2),(0.03,tw+0.02,0.05),mul)
        for j in (-1,0,1): box('twv',(tx-tw/2-0.012,ty+j*tw/3,LZ0+th/2),(0.03,0.05,th),mul)
        pw_=tw*0.8; card('twlogo%d'%k,I30(lg),(tx-tw/2-0.05,ty,LZ0+th-pw_*0.5),pw_,rot=RXm,rough=0.4)
        # cash slabs dropping onto the roof
        c0,c1=B0['cash']
        for i in range(7):
            t0=c0+(c1-c0)*((i*0.37+k*0.21)%1.0)
            s=box('tc%d_%d'%(k,i),(tx+(i%3-1)*0.5,ty+((i*7)%3-1)*0.5,LZ0+th+9),(0.96,0.48,0.08),bsd); s.data.materials.append(btm)
            for p in s.data.polygons: p.material_index=1 if p.normal.z>0.5 else 0
            kf(s,[(t0,s.location.x,s.location.y,LZ0+th+9),(t0+0.55,s.location.x,s.location.y,LZ0+th+0.1)])
            s.rotation_euler=(0.3*(i%2),0.2,i*0.7); s.keyframe_insert('rotation_euler',frame=T(t0)); s.rotation_euler=(0,0,i*0.7+0.8); s.keyframe_insert('rotation_euler',frame=T(t0+0.55))
            vis(s,t_on=t0,t_off=t0+0.56)
    vp=hinge('valpost',(28.0,59.4,LZ0)); card('valsign',I30('sign_valley.png'),(-0.05,0,2.6),2.6,rot=RXm,rough=0.5).parent=vp
    for sy in (-1.0,1.0): box('valpl',(0,sy,1.25),(0.08,0.08,2.5),bpy.data.materials['pole30'] if 'pole30' in bpy.data.materials else flat('vpl30',(0.4,0.4,0.42,1),0.4,metal=0.8)).parent=vp
    # ---- plot: desks lit with AI apps rise in; the sign spins to its back side
    dk=flat('desk30',(0.78,0.74,0.68,1),0.6); lg_=flat('dleg30',(0.2,0.2,0.22,1),0.5,metal=0.5)
    scr=['G1-chatgpt-representational.png','G2-gemini-representational.png','F-work.png','G3-copilot-representational.png','G1-chatgpt-representational.png','G2-gemini-representational.png']
    dpos=[(5.3,62.3),(6.9,62.3),(8.5,62.3),(4.95,64.6),(8.85,64.6),(6.9,65.3)]
    for k,((dx,dy),sf) in enumerate(zip(dpos,scr)):
        h=hinge('desk30_%d'%k,(dx,dy,LZ0))
        box('dtop',(0,0,0.74),(1.0,0.55,0.03),dk).parent=h
        for sx in (-0.45,0.45): box('dl',(sx,0,0.37),(0.04,0.5,0.74),lg_).parent=h
        box('mst',(0,0.12,0.85),(0.04,0.04,0.2),lg_).parent=h
        box('mbz',(0,0.12,1.02),(0.58,0.02,0.34),flat('mbz30',(0.03,0.03,0.035,1),0.4)).parent=h
        plane('mscr',(0,0.108,1.02),0.55,0.31,emis('scr30_%d'%k,(1,1,1,1),1.6,I30(sf)),rot=RYm).parent=h
        box('kbd',(0,-0.1,0.765),(0.4,0.14,0.015),lg_).parent=h
        pop(h,B0['desks'][0]+k*(B0['desks'][1]-B0['desks'][0])/5,0.3)
    ow=bpy.data.objects['ownai']; sh_=hinge('signh',tuple(ow.location)); ow.parent=sh_; ow.location=(0,0,0)
    card('capital',I30('sign_capital.png'),(0,0.004,0),2.2,rot=(math.radians(90),0,math.pi),rough=0.6).parent=sh_
    s0,s1=B0['spin']; sh_.rotation_euler=(0,0,0); sh_.keyframe_insert('rotation_euler',frame=T(s0)); sh_.rotation_euler=(0,0,math.pi); sh_.keyframe_insert('rotation_euler',frame=T(s1))
    # ---- Economic Survey on a lectern in front of the fence (top tilted 35 deg toward the street)
    LH=(PCX,60.25,LZ0+1.1); TL=math.radians(35)
    wd=flat('lect30',(0.32,0.22,0.14,1),0.55)
    lp_=hinge('lposth',(PCX,60.33,LZ0)); box('lpost',(0,0,0.53),(0.08,0.08,1.06),wd).parent=lp_; box('lfoot',(0,0,0.02),(0.5,0.4,0.04),wd).parent=lp_; pop(lp_,B0['lect'],0.3)
    lh=hinge('lecth',LH); lh.rotation_euler=(TL,0,0)
    box('ltop',(0,0,-0.012),(0.74,0.52,0.024),wd).parent=lh; box('llip',(0,-0.255,0.01),(0.74,0.02,0.03),wd).parent=lh
    pop(lh,B0['lect'],0.3)
    cw=0.30; ch=cw*L30['cover'][1]/L30['cover'][0]
    bk=hinge('book30',(0,0,0)); bk.parent=lh
    box('bblock',(0,0,0.015),(cw,ch,0.03),flat('bpages',(0.94,0.92,0.86,1),0.7)).parent=bk
    pg=L30['p556']; PW=0.29; PH=PW*pg[1]/pg[0]
    card('p556',I30('es_p556.png'),(0,0,0.0302),PW,rough=0.8).parent=bk
    cv=hinge('cover30',(-cw/2,0,0.0305)); cv.parent=bk
    card('escover',I30('es_cover.png'),(cw/2,0,0.0006),cw,rough=0.5).parent=cv
    card('esopen',I30('es_open.png'),(cw/2,0,-0.0003),PW,rot=(0,math.pi,0),rough=0.8).parent=cv
    b0,b1=B0['book']; kf(bk,[(b0,0,0,1.4),(b1,0,0,0)]); vis(bk,t_on=b0)
    o0,o1=B0['open']; cv.rotation_euler=(0,0,0); cv.keyframe_insert('rotation_euler',frame=T(o0)); cv.rotation_euler=(0,-math.pi,0); cv.keyframe_insert('rotation_euler',frame=T(o1))
    # highlighter over "prohibitive fiscal costs" (multiply-yellow plane wiped left to right)
    x0_,y0_,x1_,y1_=L30['hl']; u0,u1=x0_/pg[0],x1_/pg[0]; v0,v1=y0_/pg[1],y1_/pg[1]
    hm=bpy.data.materials.new('hl30'); hm.use_nodes=True; nt=hm.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    tb=nt.nodes.new('ShaderNodeBsdfTransparent'); tb.inputs[0].default_value=(1.0,0.86,0.12,1); nt.links.new(tb.outputs[0],nt.nodes['Material Output'].inputs[0])
    hw=(u1-u0)*PW; hh=(v1-v0)*PH+0.002
    hl=plane('hl30',((u0-0.5)*PW,(0.5-(v0+v1)/2)*PH,0.0306),hw,hh,hm); hl.parent=bk
    for v in hl.data.vertices: v.co.x+=hw/2
    h0,h1=B0['hl']; hl.scale=(0.001,1,1); hl.keyframe_insert('scale',frame=T(h0)); hl.scale=(1,1,1); hl.keyframe_insert('scale',frame=T(h1))
    bpy.ops.object.light_add(type='AREA',location=(PCX,59.7,LZ0+2.0)); ll=bpy.context.object; ll.data.energy=12; ll.data.size=0.8; ll.visible_camera=False
    ll.rotation_euler=(math.radians(25),0,0)
    # ---- up the street (east end): IndiaAI's 4 slabs vs Colossus 2's 150 (same 37.6x as Block 23), labels from Block 23
    I23=lambda n: os.path.join(RT,'b23',n)
    SW,SD,SH=0.96,0.48,0.04; pdm=flat('ped30',(0.08,0.05,0.035,1),0.45)
    g0,g1=B0['grow']
    def stack(name,x_,y_,n,ped=0.8):
        pp=box(name+'p',(x_,y_,LZ0+ped/2),(SD+0.12,SW+0.12,ped),pdm); pop(pp,g0-0.3,0.2)
        for i in range(n):
            s=box(name+'%d'%i,(x_,y_,LZ0+ped+SH/2+i*SH),(SD,SW,SH*0.97),bsd); s.data.materials.append(btm)
            for p in s.data.polygons: p.material_index=1 if p.normal.z>0.5 else 0
            vis(s,t_on=g0+(g1-g0)*i/max(n-1,1)*(1 if n>10 else 0.1))
        return LZ0+ped+n*SH
    t_i=stack('ia30',18.9,59.25,4); t_c=stack('co30',20.8,60.6,150)
    lb_=card('lbud30',I23('lbl_budget.png'),(18.9-SD/2-0.07,59.25,LZ0+0.45),0.62,rot=RXm,rough=0.5); pop(lb_,g0-0.3)
    lc_=card('lcol30',I23('lbl_colossus.png'),(20.8-SD/2-0.07,60.6,LZ0+0.45),0.62,rot=RXm,rough=0.5); pop(lc_,g0-0.3)
    ph_=hinge('lpoleh',(18.9,57.9,LZ0)); box('lpole',(0,0,1.0),(0.06,0.06,2.0),flat('pole30',(0.4,0.4,0.42,1),0.4,metal=0.8)).parent=ph_
    card('llt30',I23('lbl_lt3.png'),(-0.04,0,2.05),2.2,rot=RXm,rough=0.5).parent=ph_; pop(ph_,g1-0.2,0.3)
