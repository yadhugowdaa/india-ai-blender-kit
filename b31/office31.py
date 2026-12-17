# Block 31: back across the plot to Srinivas's board: CHENNAI -> PERPLEXITY (USA) · CEO luggage tag; his real 21 Jan 2025 post
# pinned on, red underline on "Essential to do both"; two small tables USE AI / BUILD AI light up together;
# then Nilekani's board fills up: Anthropic OFF print taped, the real Business Today 13 Jun 2026 article ("one more LLM"
# circled) and Chinmay Singh's real 13 Jun 2026 post pinned over it.
if K.get('b31'):
    I31=lambda n: os.path.join(RT,'b31',n)
    L31=json.load(open(I31('layout31.json'))); B1=K['b31k']
    RYm=(math.radians(90),0,0)
    def pop(o,t_,d_=0.25):
        for ff,s_ in ((T(t_)-1,0.001),(T(t_),0.001),(T(t_+d_),1.0)): o.scale=(s_,)*3; o.keyframe_insert('scale',frame=ff)
    # lectern + book leave while the camera faces east
    for nm in ('lecth','lposth'):
        o=bpy.data.objects.get(nm)
        if o: vis(o,t_off=B1['lect_off'])
    asb=bpy.data.objects['bas']; nnb=bpy.data.objects['bnn']
    pinm=flat('pin31',(0.85,0.12,0.1,1),0.3)
    def pincard(par,name,f,loc,w,tilt,t_):
        h=hinge(name+'h',loc); h.parent=par
        c=card(name,I31(f),(0,0,0),w,rot=(math.radians(90),math.radians(tilt),0),rough=0.6); c.parent=h
        sz=L31.get({'print_sr.png':'sr','print_bt.png':'bt','print_cs.png':'cs','print_anth.png':'pa'}.get(f,''),None)
        hh=w*(sz[1]/sz[0]) if sz else 0.2
        for sx in (-0.42,0.42):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.01,location=(sx*w,-0.006,hh*0.42)); pb=bpy.context.object; pb.data.materials.append(pinm); pb.parent=h
        pop(h,t_,0.2); return h,hh
    L31['pa']=[1080,782]
    # ---- Srinivas: luggage tag on a string from the board's top-right corner
    tg=L31['tag']; TW=0.34; th=TW*tg[1]/tg[0]
    tgh=hinge('tagh31',(0.30,-0.02,1.60)); tgh.parent=asb
    card('tag31',I31('tag_chennai.png'),(0.0,0,-th/2-0.02),TW,rot=(math.radians(90),math.radians(-8),0),rough=0.7).parent=tgh
    box('tstr',(-0.08,0,-0.01),(0.004,0.004,0.06),flat('str31',(0.92,0.9,0.85,1),0.8)).parent=tgh
    pop(tgh,B1['tag'],0.3)
    tgh.rotation_euler=(0,math.radians(10),0); tgh.keyframe_insert('rotation_euler',frame=T(B1['tag']+0.3))
    tgh.rotation_euler=(0,math.radians(-4),0); tgh.keyframe_insert('rotation_euler',frame=T(B1['tag']+0.9))
    tgh.rotation_euler=(0,0,0); tgh.keyframe_insert('rotation_euler',frame=T(B1['tag']+1.6))
    # ---- his post printed and pinned over the lower half; red underline on "Essential to do / both."
    sr=L31['sr']; SW=0.70; SH=SW*sr[1]/sr[0]; SZ=0.82
    srh,_=pincard(asb,'psr','print_sr.png',(0,-0.012,SZ),SW,0,B1['sr'])
    ulm=flat('ul31',(0.82,0.08,0.06,1),0.5)
    for k,(x0,x1,y) in enumerate(L31['ul']):
        u=plane('ul31_%d'%k,((x0/sr[0]-0.5)*SW,-0.0012,(0.5-y/sr[1])*SH),(x1-x0)/sr[0]*SW,0.006,ulm,rot=RYm); u.parent=srh
        for v in u.data.vertices: v.co.x+=(x1-x0)/sr[0]*SW/2
        t0=B1['ul'][k]; u.scale=(0.001,1,1); u.keyframe_insert('scale',frame=T(t0)); u.scale=(1,1,1); u.keyframe_insert('scale',frame=T(t0+0.35))
    # ---- USE AI / BUILD AI tables between the boards, both laptops light up together
    tb=flat('tb31',(0.78,0.74,0.68,1),0.6); lgm=flat('tbl31',(0.2,0.2,0.22,1),0.5,metal=0.5)
    for k,(x_,sgn,scr) in enumerate(((6.58,'tb_use.png','G1-chatgpt-representational.png'),(7.22,'tb_build.png','F-work.png'))):
        h=hinge('tbl31_%d'%k,(x_,60.85,LZ0))
        box('tt',(0,0,0.72),(0.56,0.4,0.03),tb).parent=h
        for sx in (-0.25,0.25): box('tl',(sx,0,0.36),(0.03,0.36,0.72),lgm).parent=h
        card('tsg',I31(sgn),(0,-0.202,0.62),0.44,rot=RYm,rough=0.6).parent=h
        box('lpb',(0,0.02,0.745),(0.34,0.22,0.015),lgm).parent=h
        lid=hinge('lid',(0,0.13,0.752)); lid.parent=h; lid.rotation_euler=(math.radians(-15),0,0)
        box('lpl',(0,0.005,0.11),(0.34,0.01,0.22),lgm).parent=lid
        sm=emis('tscr31_%d'%k,(1,1,1,1),0.0,I31(scr)); st_=sm.node_tree.nodes['Emission'].inputs['Strength']
        plane('lps',(0,-0.0012,0.11),0.31,0.19,sm,rot=RYm).parent=lid
        keyv(st_,[(B1['lit']-0.01,0.0),(B1['lit']+0.25,1.6)])
        pop(h,B1['tables'],0.3)
    # ---- Nilekani's board fills up: Anthropic OFF print, Business Today article (circle), Chinmay Singh post
    pincard(nnb,'pan31','print_anth.png',(-0.24,-0.016,1.42),0.40,-6,B1['anth'])
    bt=L31['bt']; BW=0.92; BH=BW*bt[1]/bt[0]
    bth,_=pincard(nnb,'pbt31','print_bt.png',(0.02,-0.020,0.92),BW,1.5,B1['bt'])
    cx0,cy0,cx1,cy1=L31['circ']; cw=(cx1-cx0)/bt[0]*BW*1.12
    ci=card('circ31',I31('circle.png'),(((cx0+cx1)/2/bt[0]-0.5)*BW,-0.0015,(0.5-(cy0+cy1)/2/bt[1])*BH),cw,rot=RYm,rough=0.5); ci.parent=bth
    pop(ci,B1['circ'],0.3)
    pincard(nnb,'pcs31','print_cs.png',(0.20,-0.024,1.36),0.56,3,B1['cs'])
