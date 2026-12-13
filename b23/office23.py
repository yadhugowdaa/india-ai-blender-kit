# Block 23: same government desk. Oxford report slides in, red pen scores India 96 and US 92.5, gold A+ stamp,
# the plan opens on the real PIB page, Rs 10,372 cr slabs, then a 37.6x taller Colossus 2 stack on a pedestal.
if K.get('b23'):
    I23=lambda n: os.path.join(RT,'b23',n)
    L23=json.load(open(I23('layout23.json')))
    def pop(o,t,s=1.0,t_off=None):
        o.scale=(0.001,)*3; o.keyframe_insert('scale',frame=T(t)-1); o.scale=(s,s,s); o.keyframe_insert('scale',frame=T(t))
        if t_off is not None: o.keyframe_insert('scale',frame=T(t_off)-1); o.scale=(0.001,)*3; o.keyframe_insert('scale',frame=T(t_off))
    def maskmat(name,f,mode,keys,c=(0.5,0.5),aspect=1.0,rough=0.5):
        m,nt,bs=newmat(name); Ln=nt.links; bs.inputs['Roughness'].default_value=rough
        tx=nd(nt,'ShaderNodeTexImage'); tx.image=img(f); tx.extension='CLIP'
        tc=nd(nt,'ShaderNodeTexCoord'); Ln.new(tc.outputs['UV'],tx.inputs[0]); Ln.new(tx.outputs['Color'],bs.inputs['Base Color'])
        sp=nd(nt,'ShaderNodeSeparateXYZ'); Ln.new(tc.outputs['UV'],sp.inputs[0])
        gv=nd(nt,'ShaderNodeValue'); gv.name='grow'
        if mode=='x': par=sp.outputs[0]
        else:
            a=nd(nt,'ShaderNodeMath',operation='SUBTRACT'); Ln.new(sp.outputs[0],a.inputs[0]); a.inputs[1].default_value=c[0]
            a2=nd(nt,'ShaderNodeMath',operation='MULTIPLY'); Ln.new(a.outputs[0],a2.inputs[0]); a2.inputs[1].default_value=aspect
            b=nd(nt,'ShaderNodeMath',operation='SUBTRACT'); Ln.new(sp.outputs[1],b.inputs[0]); b.inputs[1].default_value=c[1]
            at=nd(nt,'ShaderNodeMath',operation='ARCTAN2'); Ln.new(b.outputs[0],at.inputs[0]); Ln.new(a2.outputs[0],at.inputs[1])
            # start the stroke at angle -0.5 rad going counter-clockwise in image space (image y is flipped: v up)
            s1=nd(nt,'ShaderNodeMath',operation='MULTIPLY'); Ln.new(at.outputs[0],s1.inputs[0]); s1.inputs[1].default_value=-1.0
            s2=nd(nt,'ShaderNodeMath',operation='ADD'); Ln.new(s1.outputs[0],s2.inputs[0]); s2.inputs[1].default_value=0.5
            s3=nd(nt,'ShaderNodeMath',operation='WRAP'); Ln.new(s2.outputs[0],s3.inputs[0]); s3.inputs[1].default_value=2*math.pi; s3.inputs[2].default_value=0
            s4=nd(nt,'ShaderNodeMath',operation='DIVIDE'); Ln.new(s3.outputs[0],s4.inputs[0]); s4.inputs[1].default_value=2*math.pi
            par=s4.outputs[0]
        lt=nd(nt,'ShaderNodeMath',operation='LESS_THAN'); Ln.new(par,lt.inputs[0]); Ln.new(gv.outputs[0],lt.inputs[1])
        mu=nd(nt,'ShaderNodeMath',operation='MULTIPLY'); Ln.new(lt.outputs[0],mu.inputs[0]); Ln.new(tx.outputs['Alpha'],mu.inputs[1]); Ln.new(mu.outputs[0],bs.inputs['Alpha'])
        for t,v in keys: gv.outputs[0].default_value=v; gv.outputs[0].keyframe_insert('default_value',frame=T(t))
        return m
    BX,BY=DSK[0]-0.25,DSK[1]+0.05; BT=FZ+0.87; DT=FZ+0.78
    # ---- India's plan: replace the flat cover with a hinged cover (spine on the left)
    bpy.data.objects['bcover'].hide_render=True
    ch=hinge('coverh',(BX-0.16,BY,BT))
    cvb=box('cvbox',(0.16,0,0.002),(0.322,0.432,0.004),flat('endp',(0.86,0.84,0.78,1),0.8)); cvb.parent=ch
    plane('cvtop',(0.16,0,0.0042),0.322,0.432,texmat('cvt',I22('cover_indiaai.png'),0.4)).parent=ch
    for t,a,dz,dx in K['cover']:
        ch.rotation_euler=(0,math.radians(a),0); ch.location=(BX-0.16+dx,BY,BT+dz); ch.keyframe_insert('rotation_euler',frame=T(t)); ch.keyframe_insert('location',frame=T(t))
    PW=0.30; PH=PW*L23['pib'][1]/L23['pib'][0]
    plane('pib',(BX,BY,BT+0.0008),PW,PH,texmat('pibm',I23('pib_page.png'),0.75))
    # score slip + red ink (on the cover, moves with it)
    SW_,SH_=0.22,0.086
    def scoreslip(par,cx,cy,cz,ink,inkkeys,ring=None,nm='s',keys=None):
        sl=plane(nm+'slip',(cx,cy,cz),SW_,SH_,texmat(nm+'slm',I23('slip.png'),0.7),rot=(0,0,math.radians(2.5))); sl.parent=par
        if keys:
            for t,x,y,z,rz in keys: sl.location=(x,y,z); sl.rotation_euler=(0,0,math.radians(rz)); sl.keyframe_insert('location',frame=T(t)); sl.keyframe_insert('rotation_euler',frame=T(t))
        ik=plane(nm+'ink',(0,0,0.0004),SW_,SH_,maskmat(nm+'inkm',I23(ink),'x',inkkeys)); ik.parent=sl
        if ring:
            rg=plane(nm+'ring',(0,0,0.0007),SW_,SH_,maskmat(nm+'ringm',I23('ring.png'),'ang',ring,c=(0.5,1-288/430),aspect=1100/430)); rg.parent=sl
        return sl
    g96=K['ink96']; g925=K['ink925']; gring=K['ring']
    scoreslip(ch,0.16+0.07,-0.16,0.0046,'ink96.png',[[0,0.39],[g96[0],0.39],[g96[1],0.63]],ring=[[0,0],[gring[0],0],[gring[1],1.0]],nm='in',keys=K['slipkeys'])
    # gold A+ (appears when the stamp lands)
    ap=plane('aplus',(0.16-0.085,-0.14,0.0048),0.14,0.14,texmat('apm',I23('aplus.png'),0.3,alpha=True,ext='CLIP',metal=0.15)); ap.parent=ch
    ap.scale=(0.001,)*3; ap.keyframe_insert('scale',frame=T(K['stamp_hit'])-1); ap.scale=(1,1,1); ap.keyframe_insert('scale',frame=T(K['stamp_hit']))
    # ---- Oxford Insights report (real cover) slides in
    rh=hinge('reporth',(0,0,0)); rw=0.23; rhh=rw*678/526
    box('rpages',(0,0,0.005),(rw,rhh,0.01),flat('rpg',(0.93,0.92,0.88,1),0.7)).parent=rh
    plane('rcover',(0,0,0.0102),rw,rhh,texmat('rcv',I23('Q-oxford-insights-2025-cover.png'),0.45)).parent=rh
    for t,x,y,rz in K['report']: rh.location=(x,y,DT); rh.rotation_euler=(0,0,math.radians(rz)); rh.keyframe_insert('location',frame=T(t)); rh.keyframe_insert('rotation_euler',frame=T(t))
    # ---- US plan (static) with a flag tab and its own score slip
    UX,UY=K['us_xy']; uh=hinge('ush',(UX,UY,DT))
    for t,x in K['us']: uh.location=(x,UY,DT); uh.keyframe_insert('location',frame=T(t))
    box('usbook',(0,0,0.045),(0.32,0.43,0.09),flat('uspg',(0.93,0.91,0.85,1),0.7)).parent=uh
    plane('uscover',(0,0,0.0905),0.322,0.432,texmat('usc',I23('cover_us.png'),0.4)).parent=uh
    fl=card('usflag',I23('flag_us.png'),(0.16+0.035,0.12,0.083),0.09,rough=0.6); fl.parent=uh
    scoreslip(uh,0.07,-0.16,0.0905+0.0006,'ink925.png',[[0,0.30],[g925[0],0.30],[g925[1],0.73]],nm='us')
    # ---- red examiner's pen (origin at the nib)
    pen=hinge('pen',(0,0,0))
    rp=flat('penred',(0.55,0.03,0.03,1),0.3); bl_=flat('penblk',(0.02,0.02,0.02,1),0.4); sv=flat('pensil',(0.8,0.8,0.82,1),0.25,metal=0.9)
    bpy.ops.mesh.primitive_cone_add(radius1=0.0055,radius2=0.0003,depth=0.016,location=(0,0,0.008),rotation=(math.pi,0,0),vertices=20); cn=bpy.context.object; cn.data.materials.append(bl_); cn.parent=pen
    cyl('penb',(0,0,0.016+0.06),0.0058,0.12,rp,verts=20).parent=pen
    cyl('penc',(0,0,0.016+0.12+0.006),0.0062,0.012,sv,verts=20).parent=pen
    pen.rotation_euler=(math.radians(-28),math.radians(18),0)
    def inkpath(px,py,u0,u1,v0,v1,t0,t1,waves=3,ring=None):
        ks=[]; n=max(4,int((t1-t0)*30/2))
        for i in range(n+1):
            f=i/n; t=t0+(t1-t0)*f
            if ring:
                a=-0.5+f*2*math.pi*1.04; u=0.5+ring[0]*math.cos(a); v=(1-288/430)-ring[1]*math.sin(a)
            else:
                u=u0+(u1-u0)*f; v=(v0+v1)/2+(v1-v0)/2*0.8*math.sin(2*math.pi*waves*f)
            ks.append((t,px+(u-0.5)*SW_,py+(v-0.5)*SH_))
        return ks
    PZ=BT+0.0052
    ix,iy=BX+0.07,BY-0.16; ux,uy=UX+0.07,UY-0.16
    pk=[(0,ix+0.25,iy+0.1,PZ+0.35),(g96[0]-0.35,ix+0.25,iy+0.1,PZ+0.35),(g96[0]-0.05,ix-0.03,iy,PZ+0.01)]
    pk+=[(t,x,y,PZ) for t,x,y in inkpath(ix,iy,0.39,0.63,1-361/430,1-165/430,g96[0],g96[1])]
    pk+=[(gring[0]-0.04,ix-0.02,iy,PZ+0.008)]
    pk+=[(t,x,y,PZ) for t,x,y in inkpath(ix,iy,0,0,0,0,gring[0],gring[1],ring=(250/1100,128/430))]
    pk+=[(gring[1]+0.5,ix+0.25,iy+0.1,PZ+0.35),(g925[0]-0.45,ux+0.2,uy+0.1,PZ+0.3),(g925[0]-0.05,ux-0.09,uy,PZ+0.01)]
    pk+=[(t,x,y,PZ) for t,x,y in inkpath(ux,uy,0.30,0.73,1-361/430,1-165/430,g925[0],g925[1],waves=4)]
    pk+=[(g925[1]+0.6,ux+0.35,uy+0.15,PZ+0.45),(K['end'],ux+0.35,uy+0.15,PZ+0.45)]
    for t,x,y,z in pk: pen.location=(x,y,z); pen.keyframe_insert('location',frame=T(t))
    pen.scale=(0.001,)*3; pen.keyframe_insert('scale',frame=T(g96[0]-0.4)); pen.scale=(1,1,1); pen.keyframe_insert('scale',frame=T(g96[0]-0.35))
    pen.keyframe_insert('scale',frame=T(g925[1]+0.6)); pen.scale=(0.001,)*3; pen.keyframe_insert('scale',frame=T(g925[1]+0.65))
    # ---- rubber stamp (handle + brass neck + wooden block)
    st=hinge('stamp',(0,0,0)); wd=texmat('stw',I23('stamp_wood.png'),0.5); kn=texmat('stk',I23('stamp_knob.png'),0.3)
    box('stblk',(0,0,0.016),(0.11,0.065,0.026),wd).parent=st
    box('strub',(0,0,0.0015),(0.105,0.06,0.003),flat('rub',(0.12,0.1,0.06,1),0.9)).parent=st
    cyl('stneck',(0,0,0.04),0.017,0.024,flat('brass',(0.75,0.55,0.25,1),0.3,metal=1.0)).parent=st
    cyl('ststem',(0,0,0.075),0.013,0.05,wd).parent=st
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.028,location=(0,0,0.115)); kb=bpy.context.object; kb.scale=(1,1,1.2); kb.data.materials.append(kn); bpy.ops.object.shade_smooth(); kb.parent=st
    ax,ay=BX-0.085,BY-0.14
    for t,dz in K['stamp']: st.location=(ax,ay,BT+0.0045+dz); st.keyframe_insert('location',frame=T(t))
    pop(st,K['stamp'][1][0],t_off=K['stamp'][-2][0]+0.1)
    # ---- Rs 10,372 cr: four slabs rise out of the page; brass tap marked RELEASED on the bottom slab
    SLW,SLD,SLH=0.24,0.12,0.010
    def slab3(name,loc):
        b=box(name,loc,(SLW,SLD,SLH*0.97),bsd); b.data.materials.append(btm)
        for p in b.data.polygons: p.material_index=1 if p.normal.z>0.5 else 0
        return b
    IXs,IYs=BX,BY-0.085
    for i,t in enumerate(K['islabs']):
        s=slab3(f'is{i}',(IXs,IYs,BT+0.001+SLH/2+i*SLH))
        s.location.z+=0.05; s.keyframe_insert('location',frame=T(t)); s.location.z-=0.05; s.keyframe_insert('location',frame=T(t)+5)
        pop(s,t)
    tp=hinge('tap',(IXs+0.07,IYs-SLD/2,BT+0.001+SLH/2)); br=flat('brass2',(0.78,0.58,0.27,1),0.28,metal=1.0)
    cyl('tapb',(0,-0.008,0),0.004,0.016,br,rot=(math.radians(90),0,0),verts=16).parent=tp
    cyl('taps',(0,-0.016,-0.006),0.0035,0.012,br,verts=16).parent=tp
    cyl('taph',(0,-0.012,0.007),0.0015,0.012,br,verts=12).parent=tp
    box('tapx',(0,-0.012,0.0135),(0.018,0.003,0.003),br).parent=tp
    ct=card('tagrel',I23('tag_released.png'),(-0.045,-0.0012,0),0.045,rot=(math.radians(90),0,0),rough=0.35); ct.parent=tp
    pop(tp,K['islabs'][0])
    bc=card('lblbud',I23('lbl_budget.png'),(BX,BY-0.215-0.06,DT+0.056),0.34,rot=(math.radians(74),0,0)); pop(bc,K['lbl_budget'])
    # ---- Colossus 2: pedestal + 150 slabs (37.6x), the Block 13 building as a model on top
    PX,PY=DSK[0]+1.12,BY
    pdm=flat('pedm',(0.08,0.05,0.035,1),0.45)
    pd=box('pedestal',(PX,PY,FZ+(BT-FZ)/2),(0.34,0.22,BT-FZ),pdm); pop(pd,K['ped_on'])
    NG=150; g0,g1=K['grow']
    for i in range(NG):
        s=slab3(f'gs{i}',(PX,PY,BT+SLH/2+i*SLH)); pop(s,g0+(g1-g0)*i/(NG-1))
    TOP=BT+NG*SLH
    mh=hinge('colmodel',(PX,PY,TOP))
    wl=flat('cwall',(0.24,0.245,0.26,1),0.7); rf=flat('croof',(0.3,0.305,0.31,1),0.8); un=flat('cunit',(0.5,0.51,0.52,1),0.45,metal=0.6); fn_=flat('cfan',(0.05,0.05,0.055,1),0.5)
    box('cbody',(0,0,0.04),(0.5,0.2,0.08),wl).parent=mh; box('croof',(0,0,0.0815),(0.5,0.2,0.003),rf).parent=mh
    for ix_ in range(-7,8):
        for iy_ in (-1,0,1):
            box('cu',(ix_*0.031,iy_*0.06,0.089),(0.024,0.042,0.012),un).parent=mh
            for fy in (-0.01,0.01): cyl('cf',(ix_*0.031,iy_*0.06+fy,0.0952),0.007,0.001,fn_,verts=12).parent=mh
    lm=emis('clamp',(1.0,0.72,0.42,1),15)
    for x_ in range(-7,8): box('cl',(x_*0.031,-0.1005,0.065),(0.014,0.002,0.005),lm).parent=mh
    for t,dz in K['model']: mh.location=(PX,PY,TOP+dz); mh.keyframe_insert('location',frame=T(t))
    pop(mh,K['model'][0][0])
    cc=card('lblcol',I23('lbl_colossus.png'),(PX,PY-SLD/2-0.012,TOP-0.17),0.8,rot=(math.radians(90),0,0)); pop(cc,K['lbl_col'])
    ih=hinge('ltpin',(IXs-0.06,IYs,BT+4*SLH)); cyl('pinrod',(0,0,0.15),0.003,0.3,flat('pinm',(0.6,0.6,0.62,1),0.3,metal=1.0)).parent=ih
    lc=card('lbllt3',I23('lbl_lt3.png'),(0.06,-0.005,0.3+0.133),0.8,rot=(math.radians(90),0,0)); lc.parent=ih
    for t,z in K['pin']: ih.location.z=BT+4*SLH-0.43*(1-z); ih.keyframe_insert('location',frame=T(t))
    pop(ih,K['pin'][1][0])
    bpy.ops.object.light_add(type='AREA',location=(PX-0.9,PY-1.6,TOP-0.6)); l=bpy.context.object; l.data.energy=0.001; l.data.size=1.2; l.data.color=(1,0.9,0.78)
    l.rotation_euler=(math.radians(70),0,math.radians(-30))
    for t,e in K['col_light']: l.data.energy=e; l.data.keyframe_insert('energy',frame=T(t))
