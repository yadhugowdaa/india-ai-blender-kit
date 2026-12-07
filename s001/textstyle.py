# Shared S001 text style: HEAT glow for all lines, red BURN (flaming letters) for highlights.
HEATC=(1.0,0.6,0.16)
def _fire_mat(name):
    m=img_mat(name,os.path.join(IMG,'03_flame.png'),flow=(0.08,0.0,4,1.2))
    nt=m.node_tree
    for tcn in [n for n in nt.nodes if n.bl_idname=='ShaderNodeTexCoord']:
        for lk in list(tcn.outputs['UV'].links):
            nt.links.new(tcn.outputs['Generated'],lk.to_socket); nt.links.remove(lk)
    tex=[n for n in nt.nodes if n.bl_idname=='ShaderNodeTexImage'][0]
    em=[n for n in nt.nodes if n.bl_idname=='ShaderNodeEmission'][0]
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1.0
    nt.links.new(tex.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(1.0,0.32,0.16,1)
    nt.links.new(mx.outputs[2],em.inputs[0])
    nt.nodes['bright'].outputs[0].default_value=3.2
    return m
def say(name,body,size,y,t_in,t_out,hl=False,x=0.0,maxw=8.4,pop=True):
    cu=bpy.data.curves.new(name,'FONT'); cu.body=body; cu.font=F_HEAT; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.size=size
    o=link(bpy.data.objects.new(name,cu)); o.parent=rig; o.location=(x,y,10)
    try:
        bpy.context.view_layer.update(); w=o.dimensions.x
        if w>maxw: cu.size=size*maxw/w
    except Exception: pass
    m=_fire_mat('m_'+name) if hl else color_mat('m_'+name,HEATC,2.2)
    cu.materials.append(m)
    key_opacity(m,[(F(t_in)-1,0),(F(t_in),1),(F(t_out)-1,1),(F(t_out),0)])
    layers=[('_sh',(0,0,0),0.0,0.04,(0.04,-0.07),-0.05,0.85)]
    if not hl: layers.append(('_halo',HEATC,0.8,0.08,(0,0),-0.1,0.28))
    else: layers.append(('_halo',(1.0,0.15,0.05),1.0,0.08,(0,0),-0.1,0.35))
    for suf,rgb,st,off,d,dz,a in layers:
        c2=cu.copy(); c2.materials.clear(); c2.offset=off
        g=link(bpy.data.objects.new(name+suf,c2)); g.parent=rig; g.location=(x+d[0],y+d[1],10+dz)
        gm=color_mat('m_'+name+suf,rgb,st); c2.materials.append(gm)
        key_opacity(gm,[(F(t_in)-1,0),(F(t_in)+2,a),(F(t_out)-1,a),(F(t_out),0)])
        if pop: g.scale=(1.15,1.15,1); g.keyframe_insert('scale',frame=F(t_in)); g.scale=(1,1,1); g.keyframe_insert('scale',frame=F(t_in)+4)
    if pop: o.scale=(1.15,1.15,1); o.keyframe_insert('scale',frame=F(t_in)); o.scale=(1,1,1); o.keyframe_insert('scale',frame=F(t_in)+4)
    return o
