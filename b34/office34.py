# Block 34 (ending), on Block 33's ET hall set: the stage screen plays the real Altman clip and freezes on Altman;
# Gurnani's printed tweet is taped to the table front, CHALLENGE ACCEPTED gets highlighted; month pages roll
# JUN 2023 -> DEC 2026 while the print ages; the Sarvam box lights up; two pens COMPANIES / GOVERNMENT beside the
# unsigned cheque; dashed NEXT / AFTER THAT boxes stack on the Sarvam box; pull back to the full hall; push into the
# empty signature line, fade out.
if K.get('b34'):
    I34=lambda n: os.path.join(RT,'b34',n)
    L34=json.load(open(I34('layout34.json'))); B4=K['b34k']
    RYm=(math.radians(90),0,0)
    def pop(o,t_,d_=0.25):
        for ff,s_ in ((T(t_)-1,0.001),(T(t_),0.001),(T(t_+d_),1.0)): o.scale=(s_,)*3; o.keyframe_insert('scale',frame=ff)
    def hide(o,t_):
        o.scale=(1,1,1); o.keyframe_insert('scale',frame=T(t_)-1); o.scale=(0.001,)*3; o.keyframe_insert('scale',frame=T(t_))
    for ff,v in B4.get('shut',[]): R.motion_blur_shutter=v; R.keyframe_insert('motion_blur_shutter',frame=T(ff))
    SZ=LZ0+0.9; TX,TY=9.6,82.6; TT=SZ+0.76
    # ---- stage screen: real clip (clip_33_48.mp4 7-15 s), holds its last frame (Altman)
    so=bpy.data.objects['et_scr']; m=bpy.data.materials.new('scr34'); m.use_nodes=True; nt=m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    e=nd(nt,'ShaderNodeEmission'); nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0])
    tx=nd(nt,'ShaderNodeTexImage'); im=bpy.data.images.load(I34('clip/c0001.jpg')); im.source='SEQUENCE'; tx.image=im
    nclip=len([f for f in os.listdir(I34('clip')) if f.endswith('.jpg')])
    iu=tx.image_user; iu.frame_duration=nclip; iu.frame_start=T(B4['clip']); iu.frame_offset=0; iu.use_cyclic=False; iu.use_auto_refresh=True
    nt.links.new(tx.outputs[0],e.inputs[0]); keyv(e.inputs[1],[(0.0,1.0),(B4['clip'],1.0)])
    so.data.materials.clear(); so.data.materials.append(m)
    # ---- photo stand + tag leave while the camera is on the tweet
    for nm in ('ph33','tag33','pen33'):
        o=bpy.data.objects.get(nm)
        if o: hide(o,B4['phoff'] if nm!='pen33' else B4['pens'][0])
    # ---- printed tweet taped on the table front; ages; highlighter
    tw=L34['tweet']; PW=0.62; PH=PW*tw[1]/tw[0]
    pm,pnt,pbs=newmat('tw34'); pbs.inputs['Roughness'].default_value=0.7
    t1=nd(pnt,'ShaderNodeTexImage'); t1.image=img(os.path.join(RT,'tweet_print.png')); t2=nd(pnt,'ShaderNodeTexImage'); t2.image=img(I34('tweet_aged.png'))
    mx=nd(pnt,'ShaderNodeMix',data_type='RGBA'); pnt.links.new(t1.outputs[0],mx.inputs[6]); pnt.links.new(t2.outputs[0],mx.inputs[7]); pnt.links.new(mx.outputs[2],pbs.inputs['Base Color'])
    keyv(mx.inputs[0],[(B4['age'][0],0.0),(B4['age'][1],1.0)])
    twh=hinge('tw34',(TX,TY-0.466,SZ+0.40)); plane('tw34p',(0,0,0),PW,PH,pm,rot=RYm).parent=twh
    tpm=flat('tape34',(0.92,0.9,0.8,1),0.6)
    for sx,sz_ in ((-1,1),(1,1)):
        plane('tape34',(sx*(PW/2-0.03),-0.002,sz_*(PH/2-0.01)),0.12,0.035,tpm,rot=(math.radians(90),math.radians(sx*30),0)).parent=twh
    pop(twh,B4['tweet'],0.25)
    x0,y0,x1,y1=L34['hl']; hw=(x1-x0)/tw[0]*PW; hh=(y1-y0)/tw[1]*PH*1.15
    hm,hnt,hbs=newmat('hl34'); hbs.inputs['Roughness'].default_value=0.6
    ht=nd(hnt,'ShaderNodeTexImage'); ht.image=img(I34('hl.png')); hnt.links.new(ht.outputs[0],hbs.inputs['Base Color'])
    tc=nd(hnt,'ShaderNodeTexCoord'); sx_=nd(hnt,'ShaderNodeSeparateXYZ'); hnt.links.new(tc.outputs['UV'],sx_.inputs[0])
    wv=nd(hnt,'ShaderNodeValue'); lt=nd(hnt,'ShaderNodeMath',operation='LESS_THAN'); hnt.links.new(sx_.outputs[0],lt.inputs[0]); hnt.links.new(wv.outputs[0],lt.inputs[1])
    hnt.links.new(lt.outputs[0],hbs.inputs['Alpha'])
    keyv(wv.outputs[0],[(0.0,0.0),(B4['hl'][0],0.0),(B4['hl'][1],1.001)])
    plane('hl34',(((x0+x1)/2/tw[0]-0.5)*PW,-0.0015,(0.5-(y0+y1)/2/tw[1])*PH),hw,hh,hm,rot=RYm).parent=twh
    # ---- month pages in front of the YEAR calendar: JUN 2023 -> DEC 2026
    CXc=TX+1.05; mw,mh=0.32,0.32*L34['mon'][1]/L34['mon'][0]
    mg=hinge('mon34',(0,0,0)); 
    for i in range(8):
        hg=hinge('mon34_%d'%i,(CXc,TY+0.2-0.0015*4-0.002-0.0012*(8-i),TT+mh+0.02)); hg.rotation_euler=(math.radians(-8),0,0); hg.parent=mg
        card('monp34_%d'%i,I34('mon%d.png'%i),(0,0,-mh/2),mw,rot=RYm,rough=0.6).parent=hg
        if i<7:
            t_=B4['mon'][i]; hg.keyframe_insert('rotation_euler',frame=T(t_)); hg.rotation_euler=(math.radians(-8-165),0,0); hg.keyframe_insert('rotation_euler',frame=T(t_+0.18))
            hg.keyframe_insert('scale',frame=T(t_+0.18)); hg.scale=(0.001,)*3; hg.keyframe_insert('scale',frame=T(t_+0.24))
    mg.scale=(0.001,)*3; mg.keyframe_insert('scale',frame=T(B4['monon'])-1); mg.scale=(1,1,1); mg.keyframe_insert('scale',frame=T(B4['monon']))
    # ---- Sarvam box lights up
    BXx=TX-0.95
    bpy.ops.object.light_add(type='AREA',location=(BXx,TY-0.6,TT+0.35)); bl=bpy.context.object; bl.data.size=0.5; bl.data.color=(1.0,0.8,0.5)
    bl.rotation_euler=(math.radians(-70),0,0); bl.visible_camera=False; bl.visible_glossy=False
    bl.data.energy=0.0; bl.data.keyframe_insert('energy',frame=T(B4['boxlit'])); bl.data.energy=45.0; bl.data.keyframe_insert('energy',frame=T(B4['boxlit']+0.4))
    # ---- pens COMPANIES / GOVERNMENT either side of the cheque
    penm=flat('pen34m',(0.05,0.05,0.06,1),0.3,0.6); peng=flat('pen34g',(0.8,0.65,0.25,1),0.3,1.0)
    for k,(x_,yaw,f) in enumerate(((TX-0.5,-20,'tag_co.png'),(TX+0.42,20,'tag_gov.png'))):
        g=hinge('pens34_%d'%k,(x_,TY-0.2,TT))
        p=hinge('pen34_%d'%k,(0,0,0.009)); p.parent=g; p.rotation_euler=(0,0,math.radians(yaw))
        cyl('pb',(0,0,0),0.009,0.16,penm,rot=(0,math.radians(90),0)).parent=p; cyl('pt',(0.085,0,0),0.007,0.02,peng,rot=(0,math.radians(90),0)).parent=p
        tg=hinge('tent34_%d'%k,(0,0.1,0)); tg.parent=g
        card('tent34c',I34(f),(0,0,0.05),0.3,rot=(math.radians(75),0,0),rough=0.6).parent=tg
        box('tent34b',(0,0.03,0.045),(0.3,0.003,0.09),flat('tentb',(0.9,0.88,0.82,1),0.7),rot=(math.radians(-15),0,0)).parent=tg
        pop(g,B4['pens'][k],0.25)
    # ---- dashed NEXT / AFTER THAT boxes stacked on the Sarvam box
    dm=emis('dash34',(0.95,0.93,0.85,1),1.6); bw,bd_,bh_=0.42,0.32,0.28
    for k,(lab,t_) in enumerate((('lbl_next.png',B4['next']),('lbl_after.png',B4['after']))):
        g=hinge('dsh34_%d'%k,(BXx,TY-0.1,TT+bh_*(k+1)+0.01*(k+1))); n=0
        edges=[]
        for sy in (-1,1):
            for sz in (0,1): edges.append(((0,sy*bd_/2,sz*bh_),'x',bw))
        for sx in (-1,1):
            for sz in (0,1): edges.append(((sx*bw/2,0,sz*bh_),'y',bd_))
        for sx in (-1,1):
            for sy in (-1,1): edges.append(((sx*bw/2,sy*bd_/2,bh_/2),'z',bh_))
        for (c,ax,L_) in edges:
            nd_=max(3,int(L_/0.05))
            for j in range(nd_):
                if j%2: continue
                f=(j+0.5)/nd_-0.5; sl=L_/nd_
                pos=list(c); sz3=[0.006,0.006,0.006]
                i_={'x':0,'y':1,'z':2}[ax]; pos[i_]+=f*L_; sz3[i_]=sl
                box('dash',tuple(pos),tuple(sz3),dm).parent=g
        card('dl34_%d'%k,I34(lab),(0,-bd_/2-0.002,bh_/2),0.3,rot=RYm,rough=0.6).parent=g
        pop(g,t_,0.3)
    # ---- fade to black at the very end (plane in front of the lens)
    fm,fnt,fbs=newmat('fade34'); fbs.inputs['Base Color'].default_value=(0,0,0,1); fbs.inputs['Roughness'].default_value=1.0
    fbs.inputs['Specular IOR Level'].default_value=0.0
    keyv(fbs.inputs['Alpha'],[(0.0,0.0),(B4['fade'][0],0.0),(B4['fade'][1],1.0)])
    FADE34=fm
