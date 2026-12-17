# Block 27: 12 JUN 2026 calendar + licence envelope + ThePrint headline on the Anthropic box; MYTHOS 5 / FABLE 5 lamps out, lever to OFF;
# cable to the Indian desks goes dead, screens go dark, clock +3 h, startup error; Pax Silica plaque, India tile greys out;
# Sameer Patil quote card pinned on the error screen, red underline on "overnight"; room dims, Sarvam box stays lit.
if K.get('b27'):
    I27=lambda n: os.path.join(RT,'b27',n)
    L27=json.load(open(I27('layout27.json'))); B=K['b27k']
    RX=(math.radians(90),0,math.pi)
    def ecard(name,f,loc,w,stren=1.2,rot=RX):
        i=img(I27(f)); h=w*i.size[1]/i.size[0]; return plane(name,loc,w,h,emis('e_'+name,(1,1,1,1),stren,I27(f)),rot)
    for n_ in ('capable','ptc','palt'):
        o=bpy.data.objects.get(n_)
        if o: vis(o,t_off=B['hide_old'] if n_!='capable' else 0.4)
    # headline print on the back panel above the Anthropic box
    card('print_z',I27('print_z.png'),(1.4,47.954,-1.31),0.74,rot=RX,rough=0.7)
    # calendar in the gap left of the Anthropic box: FEB 2026 -> 12 JUN 2026
    cw=0.17; chh=cw*L27['cal'][1]/L27['cal'][0]; A=math.radians(84); CX,CY=0.975,48.2; CZ=-1.935+chh/2*0.99
    croot=hinge('calroot',(CX,CY,0)); croot.rotation_euler=(0,0,math.pi)
    TOPP=Vector((0,math.cos(A)*chh/2,CZ+math.sin(A)*chh/2)); nrm=Vector((0,-math.sin(A),math.cos(A)))
    st_=box('calst',(0,0.03,CZ),(cw*1.05,0.06,chh*0.98),flat('calb',(0.25,0.25,0.27,1),0.6),rot=(A-math.radians(90),0,0)); st_.parent=croot
    pgb=flat('pgb27',(0.88,0.87,0.84,1),0.8); hs=[]
    for i in range(5):
        h=hinge('c27h%d'%i,tuple(TOPP+nrm*(0.0008*(5-i)))); h.rotation_euler=(A,0,0); h.parent=croot
        c=card('c27p%d'%i,I27('c%d.png'%i),(0,-chh/2,0),cw,rough=0.6); c.parent=h
        plane('c27b%d'%i,(0,-chh/2,-0.0004),cw*0.99,chh*0.99,pgb).parent=h; hs.append(h)
    for i,t in enumerate(B['calflip']):
        h=hs[i]; h.keyframe_insert('rotation_euler',frame=T(t)); h.rotation_euler=(A+math.radians(175),0,0); h.keyframe_insert('rotation_euler',frame=T(t+0.22)); vis(h,t_off=t+0.25)
    # envelope slides into a slot on the box top
    EZ=-1.615; plane('slot27',(1.4,48.32,EZ+0.0008),0.42,0.012,flat('slotm',(0.01,0.01,0.01,1),0.9))
    ew=0.4; eh=ew*L27['env'][1]/L27['env'][0]
    env=card('env27',I27('env.png'),(1.4,48.32,EZ+0.5),ew,rot=RX,rough=0.75)
    e0,e1=B['env']; env.location=(1.4,48.32,EZ+0.45); env.keyframe_insert('location',frame=T(e0)); env.location=(1.4,48.32,EZ+eh/2-0.025); env.keyframe_insert('location',frame=T(e1)); vis(env,t_on=e0)
    # control panel with two lamps and a lever on the box front (lower part)
    PY=48.37+0.0035; PZ=-1.86; pw=0.4
    card('panel27',I27('panel.png'),(1.4,PY,PZ),pw,rot=RX,rough=0.5)
    for j,(dx,t_off) in enumerate(((-0.143,B['lamps'][0]),(-0.027,B['lamps'][1]))):
        m=emis('lamp27_%d'%j,(0.15,1.0,0.25,1),4)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.012,location=(1.4-dx,PY+0.004,PZ+0.015)); o=bpy.context.object; o.data.materials.append(m); o.scale=(1,0.5,1)
        keyv(m.node_tree.nodes['Emission'].inputs[1],[(t_off-0.04,4),(t_off,0.0)])
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0125,location=(1.4-dx,PY+0.0035,PZ+0.015)); o2=bpy.context.object; o2.data.materials.append(flat('lampg%d'%j,(0.05,0.07,0.05,1),0.2)); o2.scale=(1,0.45,1)
    lev=hinge('lev27',(1.4-0.1,PY+0.006,PZ)); lev.rotation_euler=(0,0,0)
    lb=box('levh',(0,0,0.03),(0.014,0.014,0.06),flat('levm',(0.75,0.12,0.1,1),0.3)); lb.parent=lev
    kn=cyl('levk',(0,0,0.06),0.012,0.02,flat('levk',(0.1,0.1,0.1,1),0.4),rot=(0,math.radians(90),0)); kn.parent=lev
    l0=B['lever']; lev.keyframe_insert('rotation_euler',frame=T(l0)); lev.rotation_euler=(0,math.radians(-180),0); lev.keyframe_insert('rotation_euler',frame=T(l0+0.35))
    al=bpy.data.objects.get('anthled')
    if al and al.data.materials: keyv(al.data.materials[0].node_tree.nodes['Emission'].inputs[1],[(l0,25),(l0+0.1,0.0)])
    # live cable from the box to the Indian desks (glows, then dies)
    cm=emis('cab27',(0.2,0.6,1.0,1),3.0); cpts=[(1.15,48.36,-1.9),(1.0,48.5,-2.3),(0.6,48.55,LZ0+0.02),(-1.2,48.55,LZ0+0.02),(-1.65,48.45,TZ_-0.1),(-1.9,48.15,TZ_+0.1)]
    cpts2=[(-1.65,48.45,TZ_-0.1),(-2.3,48.42,TZ_-0.05),(-2.6,48.15,TZ_+0.1)]
    for nm,pts in (('cab27a',cpts),('cab27b',cpts2)):
        cu=bpy.data.curves.new(nm,'CURVE'); cu.dimensions='3D'; sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1)
        for p_,q in zip(sp.points,pts): p_.co=(*q,1)
        sp.use_endpoint_u=True; sp.order_u=3; cu.bevel_depth=0.007; o=bpy.data.objects.new(nm,cu); bpy.context.collection.objects.link(o); o.data.materials.append(cm)
    keyv(cm.node_tree.nodes['Emission'].inputs[1],[(B['cable'],3.0),(B['cable']+0.5,0.0)])
    # screens: dark one by one, last one shows the error
    blk=emis('dark27',(0.01,0.01,0.012,1),1.0)
    for x_,t_ in zip((-2.6,-1.9),B['dark']):
        s_=plane('dk27',(x_,48.2+0.019,TZ_+0.22),0.4,0.25,blk,rot=(math.radians(90),0,math.radians(180))); vis(s_,t_on=t_)
    er=ecard('err27','err.png',(-1.9,48.2+0.021,TZ_+0.22),0.4,1.0,rot=(math.radians(90),0,math.radians(180))); vis(er,t_on=B['err'])
    # wall clock on a stand: +3 hours
    cyl('clkpole',(-2.93,48.05,(LZ0+TZ_+0.55)/2),0.008,TZ_+0.55-LZ0,flat('clp',(0.3,0.3,0.32,1),0.4,metal=0.8),verts=10)
    card('clk27',I27('clock.png'),(-2.93,48.07,TZ_+0.55),0.2,rot=RX,rough=0.5)
    hm=flat('hands',(0.08,0.08,0.08,1),0.5)
    for nm,ln,turns in (('hh',0.05,0.25),('mh',0.075,3.0)):
        hg=hinge(nm+'27',(-2.93,48.075+(0.002 if nm=='mh' else 0.001),TZ_+0.55)); hb=box(nm+'b',(0,0,ln/2),(0.006,0.002,ln),hm); hb.parent=hg
        c0,c1=B['clock']; hg.rotation_euler=(0,0,0); hg.keyframe_insert('rotation_euler',frame=T(c0)); hg.rotation_euler=(0,-2*math.pi*turns,0); hg.keyframe_insert('rotation_euler',frame=T(c1))
    # Pax Silica plaque + member tiles on the board (replaces the TechCrunch prints)
    BX,BY=-4.85,48.323
    pq=card('plaque27',I27('plaque.png'),(BX,BY,LZ0+1.30),0.80,rot=RX,rough=0.35); vis(pq,t_on=B['hide_old'])
    tiles=['usa','japan','skorea','uk','australia','israel','uae','qatar','india']
    for k,nm in enumerate(tiles):
        r,c=divmod(k,3); loc=(BX+0.3-c*0.3,BY,LZ0+1.05-r*0.14)
        t_=card('tile27'+nm,I27('tile_%s.png'%nm),loc,0.27,rot=RX,rough=0.6); vis(t_,t_on=B['hide_old'],t_off=B['grey'] if nm=='india' else None)
        if nm=='india': g_=card('tile27g',I27('tile_india_g.png'),loc,0.27,rot=RX,rough=0.6); vis(g_,t_on=B['grey'])
    ps=card('print_ps27',I27('print_ps.png'),(BX,BY,LZ0+0.55),0.55,rot=RX,rough=0.7); vis(ps,t_on=B['hide_old'])
    # Patil card pinned on the error screen + underline
    qw=0.34; qh=qw*900/1600; QL=(-1.9,48.2+0.026,TZ_+0.22)
    q=card('patil27',I27('card_patil.png'),QL,qw,rot=(math.radians(90),0,math.radians(180)),rough=0.6)
    q0=B['patil']; q.location=(QL[0],QL[1]+0.05,QL[2]+0.03); q.keyframe_insert('location',frame=T(q0)); q.location=QL; q.keyframe_insert('location',frame=T(q0+0.3)); vis(q,t_on=q0)
    ux,uy,uw=L27['ul']; ul=box('ul27',(0,0,0),(1,0.001,0.004),flat('ulm',(0.8,0.08,0.06,1),0.5))
    x_l=QL[0]+qw/2-ux*qw; z_u=QL[2]+qh/2-uy*qh
    for v in ul.data.vertices: v.co.x-=0.5
    ul.location=(x_l,QL[1]+0.0012,z_u); ul.scale=(0.001,1,1); ul.keyframe_insert('scale',frame=T(B['ul'])); ul.scale=(uw*qw,1,1); ul.keyframe_insert('scale',frame=T(B['ul']+0.4))
    # dim the room at the end, keep the Sarvam box lit
    d0,d1=B['dim']; E27={}
    for o in [o for o in bpy.data.objects if o.type=='LIGHT']:
        e_=o.data.energy; E27[o.name]=e_; o.data.keyframe_insert('energy',frame=T(d0)); o.data.energy=e_*0.18; o.data.keyframe_insert('energy',frame=T(d1))
    bpy.ops.object.light_add(type='SPOT',location=(1.4,48.9,-2.2)); sl=bpy.context.object; sl.data.spot_size=math.radians(35); sl.data.energy=25
    sl.rotation_euler=(Vector((1.4,48.22,-2.75))-sl.location).to_track_quat('-Z','Y').to_euler()
