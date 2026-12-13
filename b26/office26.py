# Block 26: shelf with SMALL / MID-SIZE / FRONTIER rows; Sarvam box joins the mid row (GPT-OSS-120B, GLM-4.5-Air, real benchmark print);
# frontier row (OpenAI, Anthropic, Google) + 60-80% capability card; cash conveyor from Indian desks; #2 podium with TechCrunch print.
if K.get('b26'):
    I26=lambda n: os.path.join(RT,'b26',n)
    L26=json.load(open(I26('layout26.json')))
    sh=flat('shelfm',(0.32,0.34,0.36,1),0.4,metal=0.7); pan=flat('shelfp',(0.55,0.56,0.57,1),0.6,metal=0.3)
    X0s,X1s,YB,YF=0.0,2.8,47.95,48.45; ZS,ZM,ZF,ZT=-3.65,-2.85,-1.95,-1.05
    for x_ in (X0s,X1s):
        for y_ in (YB+0.02,YF-0.02): box('up',(x_,y_,(LZ0+ZT)/2),(0.05,0.04,ZT-LZ0),sh)
    plane('sback',((X0s+X1s)/2,YB,(LZ0+ZT)/2),X1s-X0s,ZT-LZ0,pan,rot=(math.radians(90),0,math.pi))
    for z_,lab in ((ZS,'row_small.png'),(ZM,'row_mid.png'),(ZF,'row_front.png'),(ZT,None)):
        box('board',((X0s+X1s)/2,(YB+YF)/2,z_),(X1s-X0s,YF-YB,0.03),sh)
        if lab: card('rl'+lab[4:7],I26(lab),((X0s+X1s)/2,YF+0.0015,z_-0.002),0.36,rot=(math.radians(90),0,math.pi),rough=0.5)
    pm_=texmat('bxp26',I26('bx_plain.png'),0.8)
    def mbox(name,f,cx,z_,w,d,h):
        box(name,(cx,(YB+YF)/2+0.02,z_+0.015+h/2),(w,d,h),pm_)
        return card(name+'f',I26(f),(cx,(YB+YF)/2+0.02+d/2+0.0008,z_+0.015+h/2),w*0.97,rot=(math.radians(90),0,math.pi),rough=0.7)
    mbox('bgpt','bx_gptoss.png',0.6,ZM,0.34,0.22,0.15); mbox('bglm','bx_glm.png',2.2,ZM,0.34,0.22,0.15)
    for nm,f,x_ in (('bopenai','bx_openai.png',0.55),('banth','bx_anthropic.png',1.4),('bgoog','bx_google.png',2.25)): mbox(nm,f,x_,ZF,0.5,0.3,0.32)
    led=emis('led26',(0.2,1.0,0.3,1),25); bpy.ops.mesh.primitive_uv_sphere_add(radius=0.008,location=(1.4+0.21,(YB+YF)/2+0.02+0.151,ZF+0.015+0.03)); bpy.context.object.data.materials.append(led); bpy.context.object.name='anthled'
    bw_=0.55; card('bench',I26('print_bench.png'),(1.4,YB+0.004,ZM+0.43),bw_,rot=(math.radians(90),0,math.pi),rough=0.7)
    card('capable',I26('card_capable.png'),(1.4,YB+0.004,ZF+0.6),0.8,rot=(math.radians(90),0,math.pi),rough=0.6)
    for x_ in (0.6,1.4,2.2): bpy.ops.object.light_add(type='SPOT',location=(x_,YF+1.2,ZT-0.1)); l=bpy.context.object; l.data.energy=40; l.data.spot_size=math.radians(70); l.rotation_euler=(math.radians(50),0,math.radians(180))
    # Sarvam box (from Block 25) rides onto the mid row: extra keys appended in keys26 'box'
    # desks of Indian companies + conveyor up to the frontier row
    for x_ in (-2.6,-1.9):
        box('icd',(x_,48.3,TZ_-0.02),(0.6,0.55,0.04),dl); plane('icdt',(x_,48.3,TZ_+0.0005),0.58,0.53,dk)
        for lx in (-0.27,0.27): box('icl',(x_+lx,48.3,(TZ_+LZ0)/2),(0.03,0.5,TZ_-LZ0),dl)
        box('icm',(x_,48.2,TZ_+0.22),(0.42,0.03,0.27),mon); plane('icms',(x_,48.2+0.016,TZ_+0.22),0.4,0.25,m3,rot=(math.radians(90),0,math.radians(180)))
    card('signinco',I26('sign_inco.png'),(-2.25,48.05,TZ_+0.55),0.85,rot=(math.radians(90),0,math.pi),rough=0.5)
    P0=Vector((-1.45,48.3,TZ_+0.06)); P1=Vector((0.22,48.3,ZF+0.06)); mid=(P0+P1)/2; ln=(P1-P0).length; ang=math.atan2(P1.z-P0.z,P1.x-P0.x)
    belt=flat('belt',(0.03,0.03,0.035,1),0.85)
    box('belt',tuple(mid),(ln,0.22,0.03),belt,rot=(0,-ang,0))
    for dy in (-0.12,0.12): box('rail',tuple(mid+Vector((0,dy,0.03))),(ln,0.015,0.06),sh,rot=(0,-ang,0))
    for f_ in (0.0,0.5,1.0):
        p=P0+(P1-P0)*f_; box('leg',(p.x,48.3,(p.z+LZ0)/2),(0.04,0.18,p.z-LZ0),sh)
    def slab5(name):
        b=box(name,(0,0,0),(0.18,0.09,0.04),bsd); b.data.materials.append(btm)
        for p in b.data.polygons: p.material_index=1 if p.normal.z>0.5 else 0
        return b
    c0,c1,cn=K['conv']
    for i in range(cn):
        t0=c0+i*(c1-c0)/cn; s_=slab5(f'cs{i}'); s_.rotation_euler=(0,-ang,0)
        s_.location=P0+Vector((0,0,0.03)); s_.keyframe_insert('location',frame=T(t0))
        s_.location=P1+Vector((0,0,0.03)); s_.keyframe_insert('location',frame=T(t0+1.2)); s_.keyframe_insert('rotation_euler',frame=T(t0+1.2))
        s_.rotation_euler=(0,0,0); s_.keyframe_insert('rotation_euler',frame=T(t0+1.3))
        endx=0.45 if i%2==0 else 1.3
        if i%2==1: s_.location=(1.0,48.3,ZF+0.03); s_.keyframe_insert('location',frame=T(t0+1.75))
        s_.location=(endx,48.3,ZF+0.03); s_.keyframe_insert('location',frame=T(t0+(1.55 if i%2==0 else 2.0)))
        vis(s_,t_on=t0,t_off=t0+(1.6 if i%2==0 else 2.05))
    # podium: #1 USA, #2 INDIA (no US number: the script gives only the ranking) + TechCrunch print and Altman photo
    pd_=flat('podm',(0.12,0.16,0.3,1),0.5)
    box('pod1',(-3.95,48.6,LZ0+0.25),(0.6,0.5,0.5),pd_); box('pod2',(-3.35,48.6,LZ0+0.175),(0.6,0.5,0.35),pd_)
    card('l_us1',I26('lbl_us1.png'),(-3.95,48.851,LZ0+0.3),0.4,rot=(math.radians(90),0,math.pi),rough=0.5)
    card('l_in2',I26('lbl_in2.png'),(-3.35,48.851,LZ0+0.2),0.56,rot=(math.radians(90),0,math.pi),rough=0.5)
    pl=flat('pole',(0.7,0.7,0.72,1),0.3,metal=1.0)
    for x_,z0,f in ((-3.95,LZ0+0.5,'flag_us.png'),(-3.35,LZ0+0.35,'flag_in.png')):
        cyl('fpole',(x_-0.13,48.6,z0+0.25),0.006,0.5,pl,verts=10)
        card('flg'+f[5:7],I26(f),(x_+0.03,48.6,z0+0.4),0.3,rot=(math.radians(90),0,math.pi),rough=0.6)
    box('pboard',(-4.85,48.3,LZ0+0.8),(1.3,0.04,1.6),flat('pbm',(0.85,0.84,0.8,1),0.8))
    tw=0.75; card('ptc',I26('print_tc.png'),(-5.12,48.323,LZ0+0.95),tw,rot=(math.radians(90),0,math.pi),rough=0.7)
    aw=0.4; card('palt',I26('print_altman.png'),(-4.43,48.323,LZ0+0.95),aw,rot=(math.radians(90),0,math.pi),rough=0.7)
    bpy.ops.object.light_add(type='AREA',location=(-4.2,50.0,LZ0+2.2)); l=bpy.context.object; l.data.energy=120; l.data.size=1.5; l.rotation_euler=(math.radians(55),0,math.radians(180))
