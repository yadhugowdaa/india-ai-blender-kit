# Block 19: Infosys SHAREHOLDERS door (cash out, ~85%) -> corridor -> Google: padlocked SHAREHOLDERS door (0 dividends 2004-2023),
# cash into the R&D door, new things on a shelf. exec'd inside b16/scene16.py after office18; only active when K['b19'].
if K.get('b19'):
    I9=lambda n: os.path.join(RT,'b19',n)
    L9=json.load(open(I9('layout19.json')))
    def key_steps(sock_owner,path,keys):
        # constant steps: duplicate previous value one frame before each change
        prev=None
        for t,v in keys:
            if prev is not None: setattr(sock_owner,path,prev); sock_owner.keyframe_insert(path,frame=T(t)-1)
            setattr(sock_owner,path,v); sock_owner.keyframe_insert(path,frame=T(t)); prev=v
    # ---------- Infosys: rebuild stack as 20 half slabs (17 leave = 85%) ----------
    for n in [f'inf{i}' for i in range(10)]+['infrd']:
        if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
    IX,IY=12.75,0.95; hs=sh8/2; NS=20; NK=3
    t0,stp=K['inf_out']
    for i in range(NS):
        b=box(f'inh{i}',(IX,IY,hs/2+i*hs),(sw8,sd8,hs*0.98),bsd); b.data.materials.append(btm)
        for p in b.data.polygons: p.material_index=1 if p.normal.z>0.5 else 0
        if i>=NK:
            ts=t0+(NS-1-i)*stp
            b.keyframe_insert('location',frame=T(ts)); b.location=(IX,1.62,hs/2+i*hs); b.keyframe_insert('location',frame=T(ts+0.42))
            b.location=(IX,2.4,hs/2+i*hs); b.keyframe_insert('location',frame=T(ts+0.5))
    th=0.0042; red=box('infrd19',(IX,IY,NS*hs+th/2),(sw8,sd8,th),flat('rdred9',(0.75,0.06,0.05,1),0.5))
    for k in range(NS-NK):
        ts=t0+k*stp; zt=(NS-k)*hs+th/2; zn=(NS-k-1)*hs+th/2
        red.location.z=zt; red.keyframe_insert('location',frame=T(ts+0.05)); red.location.z=zn; red.keyframe_insert('location',frame=T(ts+0.2))
    # label card flips to the ~85% card and drops onto the short stack
    lb=bpy.data.objects['lbl_infy']; lz=lb.location.z; ly=lb.location.y
    hg=hinge('lblflip',(IX,ly,lz)); lb.parent=hg; lb.location=(0,0,0)
    c85=card('lbl85',I9('lbl_infy85.png'),(0,0.0015,0),0.42,rot=(math.radians(90),0,math.radians(180)),rough=0.5); c85.parent=hg
    for t,z,rz in K['lblflip']:
        hg.location=(IX,ly,z); hg.rotation_euler=(0,0,math.radians(rz)); hg.keyframe_insert('location',frame=T(t)); hg.keyframe_insert('rotation_euler',frame=T(t))
    # wall panel with the SHAREHOLDERS door behind the stack
    PY=1.5; wpm=flat('wpan',(0.86,0.87,0.86,1),0.6)
    box('wpL',(11.7,PY,1.2),(1.1,0.08,2.4),wpm); box('wpR',(13.4,PY,1.2),(0.3,0.08,2.4),wpm); box('wpT',(12.75,PY,2.2),(1.0,0.08,0.4),wpm)
    for sx in (12.25,13.25): box('jamb',(sx,PY+0.06,1.0),(0.03,0.2,2.0),wpm)
    plane('shglow',(IX,PY+0.16,1.0),1.0,2.0,emis('shg',(1,0.9,0.7,1),5.0),rot=(math.radians(90),0,0))
    bpy.ops.object.light_add(type='AREA',location=(IX,PY+0.1,1.0)); l=bpy.context.object; l.data.shape='RECTANGLE'; l.data.size=0.9; l.data.size_y=1.9; l.data.color=(1,0.88,0.65)
    l.rotation_euler=(math.radians(-90),0,0); l.data.energy=0.001; l.data.keyframe_insert('energy',frame=T(K['shdoor'][1][0])); l.data.energy=140; l.data.keyframe_insert('energy',frame=T(K['shdoor'][-1][0]))
    dsh=plane('shdoor',(IX,PY-0.045,1.0),1.0,2.0,texmat('shd',I9('door_sh.png'),0.45),rot=(math.radians(90),0,0))
    for t,dx in K['shdoor']: dsh.location.x=IX+dx; dsh.keyframe_insert('location',frame=T(t))
    # ---------- Google: padlocked SHAREHOLDERS door, dividend plate, R&D door, belt, shelf ----------
    GDX=0.75
    plane('gshdoor',(GDX,2.985,1.0),1.0,2.0,texmat('gshd',I9('door_sh.png'),0.45),rot=(math.radians(90),0,0))
    steel=flat('steel',(0.25,0.26,0.28,1),0.35,1.0); brass=flat('brass9',(0.75,0.55,0.2,1),0.3,1.0)
    box('hasp',(GDX-0.45,2.97,0.9),(0.16,0.012,0.035),steel); box('staple',(GDX-0.52,2.965,0.9),(0.03,0.02,0.05),steel)
    box('lockbody',(GDX-0.43,2.955,0.845),(0.065,0.028,0.07),brass)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.022,minor_radius=0.006,location=(GDX-0.43,2.955,0.885),rotation=(math.radians(90),0,0)); bpy.context.object.data.materials.append(steel)
    PW9=0.5; PH9=PW9*L9['div_plate'][1]/L9['div_plate'][0]; PZ9=1.12
    card('divplate',I9('div_plate.png'),(GDX,2.976,PZ9),PW9,rot=(math.radians(90),0,0),rough=0.35)
    wx0,wy0,wx1,wy1=L9['div_win']; N9=L9['year_n']
    m=bpy.data.materials.new('years'); m.use_nodes=True; nt=m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    e=nd(nt,'ShaderNodeEmission'); e.inputs[1].default_value=1.6; nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0])
    tc=nd(nt,'ShaderNodeTexCoord'); mp=nd(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1/N9,1); nt.links.new(tc.outputs['UV'],mp.inputs[0])
    ty=nd(nt,'ShaderNodeTexImage'); ty.image=img(I9('year_strip.png')); nt.links.new(mp.outputs[0],ty.inputs[0]); nt.links.new(ty.outputs[0],e.inputs[0])
    plane('yeardig',(GDX-PW9/2+(wx0+wx1)/2/900*PW9,2.973,PZ9+PH9/2-(wy0+wy1)/2/420*PH9),(wx1-wx0)/900*PW9*0.97,(wy1-wy0)/420*PH9*0.92,m,rot=(math.radians(90),0,0))
    ya,yb=K['years']; ks=[[ya+(yb-ya)*c/(N9-1),(0,(N9-1-c)/N9,0)] for c in range(N9)]
    prev=None; sk=mp.inputs['Location']
    for t,v in [[min(0,ya-0.5),(0,(N9-1)/N9,0)]]+ks:
        if prev is not None: sk.default_value=prev; sk.keyframe_insert('default_value',frame=T(t)-1)
        sk.default_value=v; sk.keyframe_insert('default_value',frame=T(t)); prev=v
    # R&D door (Block 15/18 callback), open, glow behind
    RX=3.3
    plane('grdglow',(RX,2.984,1.0),1.0,2.0,emis('grdg',(1,0.93,0.8,1),4.0),rot=(math.radians(90),0,0))
    bpy.ops.object.light_add(type='AREA',location=(RX,2.9,1.0)); l=bpy.context.object; l.data.shape='RECTANGLE'; l.data.size=0.9; l.data.size_y=1.9; l.data.color=(1,0.9,0.7); l.rotation_euler=(math.radians(-90),0,0); l.data.energy=120
    gh9=hinge('grdh',(RX+0.5,2.97,0.05))
    gdp=plane('grddoor',(-0.5,0,1.0),1.0,2.0,texmat('grdd',I9('door_cut.png'),0.4,alpha=True,ext='CLIP',metal=0.3),rot=(math.radians(90),0,0)); gdp.parent=gh9
    card('grdpaint',I9('glass_rd.png'),(-0.5,-0.004,1.0+1.0-2.0*508.5/1774),0.7,rot=(math.radians(90),0,0),rough=0.5).parent=gh9
    gh9.rotation_euler=(0,0,math.radians(K.get('grd_open',62)))
    # belt from the desk edge to the R&D doorway
    bx0,by0,bx1,by1=2.86,1.82,RX,2.99; bl=math.hypot(bx1-bx0,by1-by0); ba=math.atan2(by1-by0,bx1-bx0)
    box('belt',((bx0+bx1)/2,(by0+by1)/2,0.752),(bl,0.2,0.025),flat('rub',(0.05,0.05,0.055,1),0.8),rot=(0,0,ba))
    for f in (0.15,0.85): box('beltleg',(bx0+(bx1-bx0)*f,by0+(by1-by0)*f,0.37),(0.04,0.04,0.74),al)
    # Google slabs into R&D; Alphabet label steps down
    la=bpy.data.objects['lblalpha']; lf=bpy.data.objects['lblfoot']
    for k,ts in enumerate(K['g_out']):
        s9=bpy.data.objects[f'slab{9-k}']; z0=s9.location.z
        s9.keyframe_insert('location',frame=T(ts)); s9.location=(bx0+0.02,by0,0.78); s9.keyframe_insert('location',frame=T(ts+0.35))
        s9.location=(RX,2.9,0.78); s9.keyframe_insert('location',frame=T(ts+0.55)); s9.location=(RX,3.4,0.78); s9.keyframe_insert('location',frame=T(ts+0.68))
        for o_ in (la,lf):
            o_.keyframe_insert('location',frame=T(ts+0.12)); o_.location.z-=shh; o_.keyframe_insert('location',frame=T(ts+0.28))
    # shelf of new things
    box('shelf9',(2.0,2.86,1.42),(1.9,0.26,0.025),dm)
    for sx in (1.2,2.8): box('shbr',(sx,2.97,1.37),(0.02,0.06,0.08),al)
    for j,(nm,x,w) in enumerate((('waymo',1.38,0.44),('tpu',2.0,0.46),('android',2.62,0.38))):
        fo=I9('obj_'+nm+'.png'); i_=img(fo); h_=w*i_.size[1]/i_.size[0]
        hp=hinge('shh'+nm,(x,2.84,1.4325)); o=card('obj'+nm,fo,(0,0,h_/2),w,rot=(math.radians(90),0,0),rough=0.5); o.parent=hp
        tg=card('tag'+nm,I9('lbl_'+nm+'.png'),(0,-0.132,-0.05),0.4,rot=(math.radians(90),0,0),rough=0.6); tg.parent=hp
        ta=K['shelf_in'][j]; hp.scale=(0.001,)*3; hp.keyframe_insert('scale',frame=T(ta)); hp.scale=(1.08,1.08,1.08); hp.keyframe_insert('scale',frame=T(ta+0.22)); hp.scale=(1,1,1); hp.keyframe_insert('scale',frame=T(ta+0.35))
    bpy.ops.object.light_add(type='AREA',location=(2.0,2.2,1.9)); l=bpy.context.object; l.data.energy=30; l.data.size=1.2
