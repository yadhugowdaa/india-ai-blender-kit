# shared Blender helpers: exec() after defining S, T, P, img
def nd(nt,t,**kw):
    n=nt.nodes.new(t)
    for k,v in kw.items(): setattr(n,k,v)
    return n
def newmat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree,m.node_tree.nodes['Principled BSDF']
def flat(name,col,rough=0.6,metal=0.0):
    m,nt,bs=newmat(name); bs.inputs['Base Color'].default_value=col; bs.inputs['Roughness'].default_value=rough; bs.inputs['Metallic'].default_value=metal; return m
def emis(name,col,stren,f=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    e=nd(nt,'ShaderNodeEmission'); e.inputs[0].default_value=col; e.inputs[1].default_value=stren
    if f: tx=nd(nt,'ShaderNodeTexImage'); tx.image=img(f); nt.links.new(tx.outputs[0],e.inputs[0])
    nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0]); return m
def texmat(name,f,rough=0.7,scale=(1,1,1),box=False,alpha=False,bump=0.0,metal=0.0,ext='REPEAT',hsv=None,geo=False):
    m,nt,bs=newmat(name); L=nt.links; bs.inputs['Roughness'].default_value=rough; bs.inputs['Metallic'].default_value=metal
    tx=nd(nt,'ShaderNodeTexImage'); tx.image=img(f); tx.interpolation='Cubic'; tx.extension=ext
    tc=nd(nt,'ShaderNodeTexCoord'); mp=nd(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale
    if box: tx.projection='BOX'; tx.projection_blend=0.15; L.new(tc.outputs['Object'],mp.inputs[0])
    elif geo: gg=nd(nt,'ShaderNodeNewGeometry'); L.new(gg.outputs['Position'],mp.inputs[0])
    else: L.new(tc.outputs['UV'],mp.inputs[0])
    L.new(mp.outputs[0],tx.inputs[0]); col=tx.outputs['Color']
    if hsv:
        hs=nd(nt,'ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=hsv[0]; hs.inputs['Value'].default_value=hsv[1]; L.new(col,hs.inputs['Color']); col=hs.outputs[0]
    L.new(col,bs.inputs['Base Color'])
    if alpha: L.new(tx.outputs['Alpha'],bs.inputs['Alpha'])
    if bump:
        bp=nd(nt,'ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; L.new(tx.outputs['Color'],bp.inputs['Height']); L.new(bp.outputs[0],bs.inputs['Normal'])
    return m
def box(name,loc,size,mat=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.name=name; o.scale=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if mat: o.data.materials.append(mat)
    return o
def plane(name,loc,w,h,mat=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_plane_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.name=name; o.scale=(w,h,1)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if mat: o.data.materials.append(mat)
    return o
def card(name,f,loc,w,rot=(0,0,0),rough=0.6):
    i=img(f); h=w*i.size[1]/i.size[0]
    return plane(name,loc,w,h,texmat('m_'+name,f,rough,alpha=True,ext='CLIP'),rot)
def cyl(name,loc,r,depth,mat=None,rot=(0,0,0),verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=depth,location=loc,rotation=rot,vertices=verts); o=bpy.context.object; o.name=name
    if mat: o.data.materials.append(mat)
    return o
def keyv(sock,keys):
    for t,v in keys: sock.default_value=v; sock.keyframe_insert('default_value',frame=T(t))
def kf(o,keys,attr='location'):
    for k in keys:
        setattr(o,attr,k[1:]); o.keyframe_insert(attr,frame=T(k[0]))
def hinge(name,loc):
    bpy.ops.object.empty_add(location=loc); e=bpy.context.object; e.name=name; return e
def cut(o,c,size):
    k=box('cut_'+o.name,c,size); m=o.modifiers.new('b','BOOLEAN'); m.object=k; m.operation='DIFFERENCE'; m.solver='EXACT'
    bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(k)
