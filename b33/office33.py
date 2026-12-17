# Block 33 (+ set for Block 34): the rack hall's east wall sinks; beyond it is the ET "Conversations with Sam Altman"
# hall from Block 1 (purple drape, banner, stage, seats). On stage: three Indian engineers at billing desks whose meters
# stop; front-centre one table = the video's props: Block 15's unsigned cheque + pen, empty RETURNS tray, YEAR 1->4
# calendar; the Sarvam box (MADE IN INDIA) slides on; the co-founders' real photo goes up with "~15 ENGINEERS" tag.
if K.get('b33'):
    I33=lambda n: os.path.join(RT,'b33',n); I15=lambda n: os.path.join(RT,'b15',n); I17=lambda n: os.path.join(RT,'b17',n); I25=lambda n: os.path.join(RT,'b25',n)
    L33=json.load(open(I33('layout33.json'))); B3=K['b33k']; L7=json.load(open(I17('layout17.json')))
    RYm=(math.radians(90),0,0)
    def pop(o,t_,d_=0.25):
        for ff,s_ in ((T(t_)-1,0.001),(T(t_),0.001),(T(t_+d_),1.0)): o.scale=(s_,)*3; o.keyframe_insert('scale',frame=ff)
    def arealight(loc,en,size,col=(1,0.97,0.92),rot=(0,0,0)):
        bpy.ops.object.light_add(type='AREA',location=loc,rotation=rot); l=bpy.context.object; l.data.energy=en; l.data.size=size; l.data.color=col
        l.visible_camera=False; l.visible_glossy=False; return l
    def spot(loc,tgt,en,ang=35,col=(1,0.88,0.7)):
        bpy.ops.object.light_add(type='SPOT',location=loc); l=bpy.context.object; l.data.energy=en; l.data.spot_size=math.radians(ang); l.data.spot_blend=0.4; l.data.color=col
        d=Vector(tgt)-Vector(loc); l.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); l.data.shadow_soft_size=0.3; return l
    if 'shut' in B3:
        for ff,v in B3['shut']: R.motion_blur_shutter=v; R.keyframe_insert('motion_blur_shutter',frame=T(ff))
    FZ=LZ0; SZ=FZ+0.9; HZ3=4.5
    # the rack hall's east wall sinks into the floor
    for nm in ('dsb32','inb32','note32'):
        o=bpy.data.objects.get(nm)
        if o:
            o.scale=(1,1,1); o.keyframe_insert('scale',frame=T(B3['boards_off'])); o.scale=(0.001,)*3; o.keyframe_insert('scale',frame=T(B3['boards_off']+0.25))
    we=bpy.data.objects.get('hall_wE')
    if we:
        kf(we,[[B3['wall'][0],we.location.x,we.location.y,we.location.z],[B3['wall'][1],we.location.x,we.location.y,we.location.z-7.0]])
    # ---------------- ET hall x 1.8..17.5, y 68..92 ----------------
    wood=flat('et_wood',(0.32,0.18,0.10,1),0.55); wall3=flat('et_wall',(0.42,0.30,0.22,1),0.8)
    box('et_wN',(9.6,92.1,(FZ+HZ3)/2),(16.0,0.2,HZ3-FZ),wall3); box('et_wE',(17.6,80.0,(FZ+HZ3)/2),(0.2,24.4,HZ3-FZ),wall3)
    box('et_wS',(9.6,67.9,(FZ+HZ3)/2),(16.0,0.2,HZ3-FZ),wall3); box('et_ce',(9.6,80,HZ3+0.1),(16.2,24.4,0.2),flat('et_ce',(0.25,0.18,0.13,1),0.8))
    plane('et_fl',(9.6,80.0,FZ+0.004),15.8,24.0,flat('et_carpet',(0.33,0.10,0.10,1),0.9))
    # stage x 2.6..16.6, y 80.6..90.2
    box('et_stage',(9.6,85.4,(FZ+SZ)/2),(14.0,9.6,SZ-FZ),wood)
    plane('et_stfl',(9.6,85.4,SZ+0.003),14.0,9.6,flat('et_board',(0.40,0.24,0.13,1),0.4))
    for k in range(3): box('et_step',(9.6,80.15-k*0.3,FZ+0.15+k*0.3),(3.0,0.3,0.3),wood)
    drm=texmat('et_drape',I33('drape.png'),0.95,scale=(3,1,1))
    plane('et_drape',(9.6,90.15,(SZ+HZ3)/2),14.6,HZ3-SZ,drm,rot=RYm)
    card('et_banner',I33('banner.png'),(9.6,90.05,2.3),5.4,rot=RYm,rough=0.7)
    # stage screen (dark in Block 33, plays the Altman clip in Block 34)
    scm=emis('et_screen',(0.02,0.02,0.025,1),1.0); box('et_scrf',(9.6,90.0,0.25),(4.7,0.08,2.75),flat('et_scrfm',(0.05,0.05,0.05,1),0.4))
    plane('et_scr',(9.6,89.955,0.25),4.5,2.55,scm,rot=RYm)
    # house seats y 68.8..78.6 (rows face the stage, +y)
    sm=flat('et_seat',(0.36,0.17,0.09,1),0.6); sb=box('seat_p',(0,0,0.22),(0.5,0.5,0.44),sm); bk=box('seatb_p',(0,0.22,0.6),(0.5,0.08,0.75),sm); bk.parent=sb; sb.location=(0,0,-60)
    for r in range(9):
        for c in range(16):
            if 7<=c<=8: continue
            o=sb.copy(); bpy.context.collection.objects.link(o); o.location=(3.6+c*0.75,69.2+r*1.05,FZ)
            b_=bk.copy(); bpy.context.collection.objects.link(b_); b_.parent=o; b_.location=bk.location
    # lights: stage wash + warm house
    for x_ in (5.5,9.6,13.7): spot((x_,76.0,3.6),(x_,84.5,SZ+0.8),1800,38)
    arealight((9.6,74,HZ3-0.05),500,8.0,(1,0.85,0.65))
    for x_ in (4,9.6,15): arealight((x_,85.5,HZ3-0.05),300,3.0,(1,0.92,0.82))
    # ---------------- engineers on stage left (x 3.4..7.4), y 86 ----------------
    dsk=flat('et_desk',(0.85,0.85,0.83,1),0.5); al3=flat('et_al',(0.7,0.72,0.75,1),0.3,1.0); mb=flat('et_mon',(0.03,0.03,0.035,1),0.4)
    def desk3(cx,cy,w=1.0,d=0.6):
        box('d3',(cx,cy,SZ+0.735),(w,d,0.03),dsk)
        for sx in (-1,1):
            for sy in (-1,1): box('l3',(cx+sx*(w/2-0.05),cy+sy*(d/2-0.05),SZ+0.36),(0.04,0.04,0.72),al3)
    ENG=[(3.7,'eng_a',False),(5.3,'eng_c',None),(6.9,'eng_b',True)]
    for si,(sx,eng,flip) in enumerate(ENG):
        desk3(sx,86.0)
        box('m3',(sx,85.85,SZ+0.95),(0.55,0.03,0.33),mb)
        w_,h_=L7[eng]; ch_=1.35; cw_=ch_*w_/h_
        o=card('eng33_%d'%si,I17(eng+'.png'),(sx+(0 if flip is None else 0.05),86.55,SZ+ch_/2),cw_,rot=RYm,rough=0.8)
        if flip: o.scale.x=-1
        # meter on a pole above each engineer; digits roll, then stop
        box('mp3',(sx+0.45,86.3,SZ+1.1),(0.025,0.025,1.5),al3)
        mw_=0.34; mh_=mw_*L7['meter_face'][1]/L7['meter_face'][0]; mz=SZ+1.95
        card('mf33_%d'%si,I17('meter_face.png'),(sx+0.45,86.28,mz),mw_,rot=RYm,rough=0.5)
        card('ml33_%d'%si,I17('lbl_billed.png'),(sx+0.45,86.28,mz+mh_/2+0.04),0.3,rot=RYm,rough=0.6)
        x0,x1,y0,y1=L7['meter_win']; FWp,FHp=L7['meter_face']
        wcx=sx+0.45-mw_/2+(x0+x1)/2/FWp*mw_; wcz=mz+mh_/2-(y0+y1)/2/FHp*mh_; ww_=(x1-x0)/FWp*mw_*0.96; wh_=(y1-y0)/FHp*mh_*0.9
        m=bpy.data.materials.new('dig33_%d'%si); m.use_nodes=True; nt=m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
        e=nd(nt,'ShaderNodeEmission'); e.inputs[1].default_value=2.0; nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0])
        tc=nd(nt,'ShaderNodeTexCoord'); mp=nd(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1/16,1); nt.links.new(tc.outputs['UV'],mp.inputs[0])
        ta=nd(nt,'ShaderNodeTexImage'); ta.image=img(I17('mstrip_amb.png')); nt.links.new(mp.outputs[0],ta.inputs[0]); nt.links.new(ta.outputs[0],e.inputs[0])
        plane('md33_%d'%si,(wcx,86.276,wcz),ww_,wh_,m,rot=RYm)
        bpy.context.preferences.edit.keyframe_new_interpolation_type='CONSTANT'
        cell=si*3
        for k in range(8):
            t_=k*0.25; mp.inputs['Location'].default_value=(0,(15-((cell+k)%16))/16,0); mp.inputs['Location'].keyframe_insert('default_value',frame=T(t_)+si)
        bpy.context.preferences.edit.keyframe_new_interpolation_type='BEZIER'
    # ---------------- props table, front centre (x 8.2..11.0) ----------------
    TX,TY=9.6,82.6; TT=SZ+0.76
    box('t33',(TX,TY,TT-0.02),(2.8,1.0,0.04),flat('t33w',(0.30,0.17,0.09,1),0.45))
    box('t33c',(TX,TY,SZ+0.37),(2.7,0.92,0.74),flat('t33cl',(0.75,0.72,0.66,1),0.9))
    # cheque on a small easel (Block 15's unsigned pay order), centre back
    ch=hinge('chq33',(TX,TY+0.25,TT+0.06)); ch.rotation_euler=(math.radians(-14),0,0)
    card('chq33c',I15('chq4.png'),(0,0,0.2),1.2,rot=RYm,rough=0.6).parent=ch
    box('chq33b',(0,0.02,0.0),(1.1,0.06,0.02),wood).parent=ch
    for sx in (-0.45,0.45): box('chq33l',(sx,0.05,-0.03),(0.03,0.03,0.08),wood).parent=ch
    penm=flat('pen33m',(0.05,0.05,0.06,1),0.3,0.6); peng=flat('pen33g',(0.8,0.65,0.25,1),0.3,1.0)
    def mkpen(name,x_,y_,yaw):
        p=hinge(name,(x_,y_,TT+0.008)); p.rotation_euler=(0,0,math.radians(yaw))
        cyl(name+'b',(0,0,0),0.008,0.15,penm,rot=(0,math.radians(90),0)).parent=p
        cyl(name+'t',(0.08,0,0),0.006,0.02,peng,rot=(0,math.radians(90),0)).parent=p; return p
    mkpen('pen33',TX+0.2,TY-0.22,12)
    # empty RETURNS tray (right front)
    tm=flat('tray33',(0.6,0.62,0.64,1),0.35,1.0); trh=hinge('tray33',(TX+0.85,TY-0.12,TT))
    tw,td,th=0.46,0.32,0.07
    for c,s_ in [((0,0,0.004),(tw,td,0.008)),((0,-td/2,th/2),(tw,0.008,th)),((0,td/2,th/2),(tw,0.008,th)),((-tw/2,0,th/2),(0.008,td,th)),((tw/2,0,th/2),(0.008,td,th))]: box('tr33',c,s_,tm).parent=trh
    card('ret33',I15('lbl_returns.png'),(0,-td/2-0.005,th/2),0.3,rot=RYm,rough=0.5).parent=trh
    # YEAR calendar (right back): pages flip 1->4
    CXc=TX+1.05; cw,chh=0.32,0.32*1448/1086
    for i in range(4):
        hg=hinge('cal33_%d'%i,(CXc,TY+0.2-0.0015*(4-i),TT+chh+0.02)); hg.rotation_euler=(math.radians(-8),0,0)
        card('calp33_%d'%i,I15('cal%d.png'%(i+1)),(0,0,-chh/2),cw,rot=RYm,rough=0.6).parent=hg
        if i<3:
            t_=B3['cal'][i]; hg.keyframe_insert('rotation_euler',frame=T(t_)); hg.rotation_euler=(math.radians(-8-165),0,0); hg.keyframe_insert('rotation_euler',frame=T(t_+0.25))
            hg.keyframe_insert('scale',frame=T(t_+0.25)); hg.scale=(0.001,)*3; hg.keyframe_insert('scale',frame=T(t_+0.33))
    box('calst33',(CXc,TY+0.28,TT+chh/2),(0.34,0.02,chh+0.02),flat('calst',(0.2,0.2,0.22,1),0.5))
    # Sarvam box slides on from the left
    BXx=TX-0.95; bx=hinge('sbox33',(BXx,TY-0.1,TT)); bw,bd_,bh_=0.42,0.32,0.28
    box('sbx33',(0,0,bh_/2),(bw,bd_,bh_),texmat('sbx33m',I25('box_plain.png'),0.8)).parent=bx
    card('sbxf33',I25('box_front.png'),(0,-bd_/2-0.001,bh_/2),bw*0.96,rot=RYm,rough=0.7).parent=bx
    card('sbxm33',I25('mark_mii.png'),(0.13,-bd_/2-0.003,bh_*0.22),0.12,rot=RYm,rough=0.6).parent=bx
    t0,t1=B3['box']; kf(bx,[[t0,BXx-1.6,TY-0.1,TT],[t1,BXx,TY-0.1,TT]]); vis(bx,t_on=t0)
    # co-founders' photo on a stand behind the box, tag under it
    PX=TX-1.3; ph=hinge('ph33',(PX,TY+0.95,SZ)); pw=0.7
    box('phst',(0,0.04,1.0),(0.05,0.05,2.0),wood).parent=ph
    card('ph33c',I33('photo_st.png'),(0,0,1.77),pw,rot=RYm,rough=0.6).parent=ph; pop(ph,B3['photo'],0.3)
    tgh=hinge('tag33',(PX,TY+0.93,SZ+1.25)); card('tag33c',I33('tag15.png'),(0,0,0),0.9,rot=RYm,rough=0.6).parent=tgh; pop(tgh,B3['tag'],0.3)
