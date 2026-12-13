# Block 25: lab calendar flips back to 30 JAN 2025 (Guardian DeepSeek print beside it), Vaishnaw's "few months" note,
# pages tear forward 13 months to 18 FEB 2026, east-wall racks: 4,096 GPUs / Rs 98.68 cr, Sarvam box + MADE IN INDIA.
if K.get('b25'):
    I25=lambda n: os.path.join(RT,'b25',n)
    L25=json.load(open(I25('layout25.json')))
    bpy.data.objects['calp'].hide_render=True
    cw=0.2; chh=cw*L25['cal'][1]/L25['cal'][0]; CZ=TZ_+chh/2*0.97; A=math.radians(82)
    TOPP=(0.9,54.32+math.cos(A)*chh/2,CZ+math.sin(A)*chh/2)
    nrm=Vector((0,-math.sin(A),math.cos(A)))
    pgback=flat('pgback',(0.88,0.87,0.84,1),0.8)
    def calpage(name,f,o):
        h=hinge('ph_'+name,tuple(Vector(TOPP)+nrm*(0.0006*o))); h.rotation_euler=(A,0,0)
        c=card('pg_'+name,I25(f) if not f.startswith('/') else f,(0,-chh/2,0),cw,rough=0.6); c.parent=h
        plane('pgb_'+name,(0,-chh/2,-0.0003),cw*0.99,chh*0.99,pgback).parent=h
        return h
    def vis(o,t_on=None,t_off=None):
        if t_on is not None: o.scale=(0.001,)*3; o.keyframe_insert('scale',frame=max(T(t_on)-1,0)); o.scale=(1,1,1); o.keyframe_insert('scale',frame=T(t_on))
        if t_off is not None: o.scale=(1,1,1); o.keyframe_insert('scale',frame=T(t_off)-1); o.scale=(0.001,)*3; o.keyframe_insert('scale',frame=T(t_off))
    # backwards: OCT 2026 page (same as Block 24), then pages drop over the top onto the front
    seq=[('oct',I24('cal_oct.png'))]+[(f'b{i}',f'pb{i}.png') for i in range(7)]+[('jan30','p_jan30.png')]
    bt=K['backflip']; hs=[]
    for i,(nm,f) in enumerate(seq):
        h=calpage(nm,f,i); hs.append(h)
        if i>0:
            t0=bt[0]+(i-1)*(bt[1]-bt[0])/(len(seq)-1); t1=t0+(bt[1]-bt[0])/(len(seq)-1)
            h.rotation_euler=(A+math.radians(170),0,0); h.keyframe_insert('rotation_euler',frame=T(t0)); h.rotation_euler=(A,0,0); h.keyframe_insert('rotation_euler',frame=T(t1))
            vis(h,t_on=t0)
            vis(hs[i-1],t_off=t1+0.07)
    # forward: month pages behind 30 JAN; each tear flies the front page onto the pile
    fwd=[('jan30',None)]+[(f'm{m:02d}','pm%02d.png'%m) for m in range(1,13)]+[('feb18','p_feb18.png')]
    ft=K['tears']; front=hs[-1]; rng3=__import__('random').Random(4)
    for m in range(1,14):
        nm,f=fwd[m]; h=calpage(nm,f,8-0.05*m); t=ft[m-1]
        vis(h,t_on=t-0.05)
        # tear the current front page
        fr=front; px=0.9+rng3.choice([-1,1])*rng3.uniform(0.12,0.3); py=rng3.uniform(53.82,54.0); pz=TZ_+0.002+m*0.0012
        fr.keyframe_insert('rotation_euler',frame=T(t)-1); fr.keyframe_insert('location',frame=T(t)-1)
        fr.rotation_euler=(A-math.radians(40),0,rng3.uniform(-0.3,0.3)); fr.location=Vector(fr.location)+Vector((0,-0.08,0.05)); fr.keyframe_insert('rotation_euler',frame=T(t)+3); fr.keyframe_insert('location',frame=T(t)+3)
        fr.rotation_euler=(0,0,rng3.uniform(-0.8,0.8)); fr.location=(px,py+chh/2,pz); fr.keyframe_insert('rotation_euler',frame=T(t)+9); fr.keyframe_insert('location',frame=T(t)+9)
        front=h
    # month counter in front of the calendar
    for k in range(14):
        c=card(f'cnt{k}',I25('cnt%02d.png'%k),(0.9,54.13,TZ_+0.03),0.17,rot=(math.radians(75),0,0),rough=0.5)
        on=K['cnt_on'] if k==0 else ft[k-1]; off=ft[k] if k<13 else None
        vis(c,t_on=on,t_off=off)
    vis(box('cntb',(0.9,54.15,TZ_+0.012),(0.19,0.05,0.024),flat('cntbm',(0.1,0.1,0.11,1),0.5)),t_on=K['cnt_on'])
    # Vaishnaw's note pinned to the calendar (stays while pages tear)
    nh=hinge('noteh',tuple(Vector((0.9+0.065,54.32,CZ-0.055))+nrm*0.012)); nh.rotation_euler=(A,0,0)
    nc=card('note',I25('note_quote.png'),(0,0,0),0.17,rot=(0,0,math.radians(-4)),rough=0.7); nc.parent=nh
    cyl('pin',(0,0.035,0.004),0.004,0.008,flat('pinr',(0.75,0.1,0.08,1),0.3),verts=12).parent=nh
    for t,dx,dz in K['note']: nh.location=Vector((0.985+dx,54.32,CZ))+Vector((0,math.cos(A),math.sin(A)))*(-0.075+dz)+nrm*0.012; nh.keyframe_insert('location',frame=T(t))
    vis(nh,t_on=K['note'][0][0])
    # Guardian printout clipped on a stand beside the calendar
    gw=0.36; gh=gw*L25['gpr'][1]/L25['gpr'][0]; gx,gy=0.47,54.42
    cyl('gstand',(gx,gy+0.01,TZ_+0.15),0.004,0.3,flat('gst',(0.5,0.5,0.52,1),0.3,metal=1.0),verts=10)
    gp=hinge('gprh',(gx,gy,TZ_+0.31)); gp.rotation_euler=(math.radians(80),0,math.radians(6))
    gc=card('gpr',I25('print_guardian.png'),(0,-gh/2,0),gw,rough=0.75); gc.parent=gp
    box('gclip',(0,0.0,0.004),(0.05,0.012,0.008),flat('gcl',(0.08,0.08,0.09,1),0.4,metal=0.8)).parent=gp
    for t,dz in K['gpr']: gp.location=(gx,gy,TZ_+0.31+dz); gp.keyframe_insert('location',frame=T(t))
    vis(gp,t_on=K['gpr'][0][0])
    # ---- east-wall racks (face -x), one lights up with its tag; monitor with the real launch photo
    RX=3.25; rkf=texmat('rackt25',I25('rack44.png'),0.5); rb=flat('rackb25',(0.02,0.02,0.025,1),0.4)
    lit=None
    for j,y_ in enumerate((52.2,52.8,53.4,54.0,54.6)):
        box('erack',(RX,y_,LZ0+1.0),(0.5,0.58,2.0),rb)
        if y_==53.4:
            m_,nt_,bs_=newmat('racklit'); tx_=nd(nt_,'ShaderNodeTexImage'); tx_.image=img(I25('rack44.png')); em_=nd(nt_,'ShaderNodeEmission')
            nt_.links.new(tx_.outputs[0],em_.inputs[0]); ad=nd(nt_,'ShaderNodeAddShader'); nt_.links.new(bs_.outputs[0],ad.inputs[0]); nt_.links.new(em_.outputs[0],ad.inputs[1])
            nt_.links.new(tx_.outputs[0],bs_.inputs['Base Color']); nt_.links.new(ad.outputs[0],nt_.nodes['Material Output'].inputs[0])
            keyv(em_.inputs[1],K['rack_glow']); plane('erackf',(RX-0.251,y_,LZ0+1.0),0.58,2.0,m_,rot=(math.radians(90),0,math.radians(-90)))
        else: plane('erackf',(RX-0.251,y_,LZ0+1.0),0.58,2.0,rkf,rot=(math.radians(90),0,math.radians(-90)))
    bpy.ops.object.light_add(type='AREA',location=(RX-0.9,53.4,LZ0+1.6)); l=bpy.context.object; l.rotation_euler=(0,math.radians(90),0); l.data.size=0.8; l.data.color=(0.55,0.7,1.0)
    for t,e in K['rack_light']: l.data.energy=e; l.data.keyframe_insert('energy',frame=T(t))
    tg=card('tag4096',I25('tag_4096.png'),(RX-0.262,53.4,LZ0+1.3),0.62,rot=(math.radians(90),0,math.radians(-90)),rough=0.5); vis(tg,t_on=K['tag_on'])
    # monitor on a stand with the Sarvam launch photo
    mw=0.62; mh_=mw*L25['mon'][1]/L25['mon'][0]
    box('mstand',(2.75,52.85,LZ0+0.6),(0.06,0.06,1.2),flat('mst',(0.15,0.15,0.16,1),0.4,metal=0.6))
    box('mbez',(2.75,52.85,LZ0+1.45),(0.04,mw+0.04,mh_+0.04),flat('mbz',(0.02,0.02,0.02,1),0.4))
    m4,nt4,bs4=newmat('monph'); tx4=nd(nt4,'ShaderNodeTexImage'); tx4.image=img(I25('mon_sarvam.png')); em4=nd(nt4,'ShaderNodeEmission'); em4.inputs[1].default_value=1.0
    nt4.links.new(tx4.outputs[0],em4.inputs[0]); nt4.links.new(em4.outputs[0],nt4.nodes['Material Output'].inputs[0])
    plane('mscr',(2.729,52.85,LZ0+1.45),mw,mh_,m4,rot=(math.radians(90),0,math.radians(-90)))
    # small table + Sarvam model box sliding out of the lit rack
    box('stab',(2.4,54.55,TZ_-0.02),(0.6,0.5,0.04),dl); plane('stabt',(2.4,54.55,TZ_+0.0005),0.58,0.48,dk)
    for lx in (-0.26,0.26):
        for ly in (-0.21,0.21): box('sleg',(2.4+lx,54.55+ly,(TZ_+LZ0)/2),(0.03,0.03,TZ_-LZ0),dl)
    bxh=hinge('sbox',(0,0,0)); bw,bd_,bhh=0.34,0.22,0.15
    pbm=texmat('bplain',I25('box_plain.png'),0.8); box('sboxb',(0,0,bhh/2),(bd_,bw,bhh),pbm).parent=bxh
    card('sboxf',I25('box_front.png'),(-bd_/2-0.0008,0,bhh/2),bw*0.96,rot=(math.radians(90),0,math.radians(-90)),rough=0.7).parent=bxh
    mii=card('sboxm',I25('mark_mii.png'),(-bd_/2-0.0016,-0.02,bhh*0.24),0.15,rot=(math.radians(90),0,math.radians(-90)),rough=0.6); mii.parent=bxh
    vis(mii,t_on=K['mii_on'])
    for t,x,y,z,rz in K['box']: bxh.location=(x,y,z); bxh.rotation_euler=(0,0,math.radians(rz)); bxh.keyframe_insert('location',frame=T(t)); bxh.keyframe_insert('rotation_euler',frame=T(t))
    vis(bxh,t_on=K['box'][0][0])
    # stamp (same model as Block 23) presses MADE IN INDIA onto the box side
    st5=hinge('stamp25',(0,0,0)); wd5=texmat('stw25',I25('stamp_wood.png'),0.5); kn5=texmat('stk25',I25('stamp_knob.png'),0.3)
    box('s5blk',(0,0,0.016),(0.11,0.065,0.026),wd5).parent=st5; cyl('s5neck',(0,0,0.04),0.017,0.024,flat('brass5',(0.75,0.55,0.25,1),0.3,metal=1.0)).parent=st5
    cyl('s5stem',(0,0,0.075),0.013,0.05,wd5).parent=st5
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.028,location=(0,0,0.115)); kb5=bpy.context.object; kb5.scale=(1,1,1.2); kb5.data.materials.append(kn5); kb5.parent=st5
    for t,x,y,z,ry in K['stamp25']: st5.location=(x,y,z); st5.rotation_euler=(0,math.radians(ry),0); st5.keyframe_insert('location',frame=T(t)); st5.keyframe_insert('rotation_euler',frame=T(t))
    vis(st5,t_on=K['stamp25'][0][0],t_off=K['stamp25'][-1][0])
