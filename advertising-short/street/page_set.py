# Shared newspaper-page set (scenes 07 -> 08/09/10). Import after adkit.setup():
#   import page_set as PS
#   page, front = PS.build_page(P)              # P = adkit.Planet(150); front = keyable reveal Y (page shows where y > front)
#   readers, rfront = PS.build_readers(P, n=3000)  # tiny readers holding papers; rfront = keyable socket (same meaning)
#   PS.cam_1104(cam)                            # the camera at global frame 1104 (join 07 -> 08)
# Page: 48 m wide (x -24..24), y -40..140, columns (4 m) run along +Y to the horizon. Centre lane |x|<1.6 kept free of
# readers (the "page street"; x=0 is a column rule). Texture: page_tile.jpg next to this file (24 m tile, 256 px/m).
import os, math, random
import bpy
from mathutils import Vector, Euler, Matrix
import kit30 as K
import human_kit as H

HERE = os.path.dirname(os.path.abspath(__file__))
W = 48.0; Y0 = -40.0; Y1 = 140.0; TILE = 24.0; LIFT = 0.03; LANE = 1.6
READER_H = 0.8
V_OFF = float(os.environ.get('PAGEOFF', '9.0'))

def page_material(front0=-100.0):
    m, nt, out = K.node_mat('newsprint')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    uv = nt.nodes.new('ShaderNodeUVMap')
    im = nt.nodes.new('ShaderNodeTexImage')
    im.image = bpy.data.images.load(os.path.join(HERE, 'page_tile.jpg'))
    im.interpolation = 'Cubic'
    nt.links.new(uv.outputs[0], im.inputs['Vector'])
    # paper fibre + stains
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.15; nz.inputs['Detail'].default_value = 6
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.82; mr.inputs['To Max'].default_value = 1.08
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'SCALE'
    nt.links.new(im.outputs['Color'], mul.inputs[0]); nt.links.new(mr.outputs[0], mul.inputs['Scale'])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(mul.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.8; b.inputs['Specular IOR Level'].default_value = 0.15
    b.inputs['Sheen Weight'].default_value = 0.4; b.inputs['Sheen Roughness'].default_value = 0.3
    b.inputs['Subsurface Weight'].default_value = 0.0
    # ink is pressed in: tiny bump from the ink
    bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(im.outputs['Color'], bw.inputs[0])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.15; bp.inputs['Distance'].default_value = 0.002
    nt.links.new(bw.outputs[0], bp.inputs['Height'])
    # large soft wrinkles
    wz = nt.nodes.new('ShaderNodeTexNoise'); wz.inputs['Scale'].default_value = 0.06; wz.inputs['Detail'].default_value = 2
    nt.links.new(tc.outputs['Object'], wz.inputs['Vector'])
    bp2 = nt.nodes.new('ShaderNodeBump'); bp2.inputs['Strength'].default_value = 0.35; bp2.inputs['Distance'].default_value = 0.5
    nt.links.new(wz.outputs['Fac'], bp2.inputs['Height']); nt.links.new(bp2.outputs['Normal'], bp.inputs['Normal'])
    fb = nt.nodes.new('ShaderNodeTexNoise'); fb.inputs['Scale'].default_value = 900.0; fb.inputs['Detail'].default_value = 3
    fmap = nt.nodes.new('ShaderNodeMapping'); fmap.inputs['Scale'].default_value = (1.0, 0.25, 1.0)
    nt.links.new(tc.outputs['Object'], fmap.inputs['Vector']); nt.links.new(fmap.outputs[0], fb.inputs['Vector'])
    bpf = nt.nodes.new('ShaderNodeBump'); bpf.inputs['Strength'].default_value = 0.12; bpf.inputs['Distance'].default_value = 0.0005
    nt.links.new(fb.outputs['Fac'], bpf.inputs['Height']); nt.links.new(bpf.outputs['Normal'], bp2.inputs['Normal'])
    # fold creases every 30 m across the page (the page was folded once): soft shadow band + ridge
    sepf = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sepf.inputs[0])
    md = nt.nodes.new('ShaderNodeMath'); md.operation = 'PINGPONG'; md.inputs[1].default_value = 15.0
    ofs = nt.nodes.new('ShaderNodeMath'); ofs.operation = 'ADD'; ofs.inputs[1].default_value = 7.0
    nt.links.new(sepf.outputs['Y'], ofs.inputs[0]); nt.links.new(ofs.outputs[0], md.inputs[0])
    cr_ = nt.nodes.new('ShaderNodeMapRange'); cr_.inputs['From Min'].default_value = 0.0; cr_.inputs['From Max'].default_value = 0.25
    cr_.inputs['To Min'].default_value = 1.0; cr_.inputs['To Max'].default_value = 0.0
    nt.links.new(md.outputs[0], cr_.inputs['Value'])
    bp3 = nt.nodes.new('ShaderNodeBump'); bp3.inputs['Strength'].default_value = 0.6; bp3.inputs['Distance'].default_value = 0.3
    nt.links.new(cr_.outputs[0], bp3.inputs['Height']); nt.links.new(bp.outputs['Normal'], bp3.inputs['Normal'])
    nt.links.new(bp3.outputs['Normal'], b.inputs['Normal'])
    # ink smudges / foxing spots
    sm = nt.nodes.new('ShaderNodeTexNoise'); sm.inputs['Scale'].default_value = 0.6; sm.inputs['Detail'].default_value = 5
    nt.links.new(tc.outputs['Object'], sm.inputs['Vector'])
    smr = nt.nodes.new('ShaderNodeMapRange'); smr.inputs['From Min'].default_value = 0.62; smr.inputs['From Max'].default_value = 0.75
    smr.inputs['To Min'].default_value = 1.0; smr.inputs['To Max'].default_value = 0.72
    nt.links.new(sm.outputs['Fac'], smr.inputs['Value'])
    fm = nt.nodes.new('ShaderNodeMath'); fm.operation = 'MULTIPLY'
    nt.links.new(smr.outputs[0], fm.inputs[0]); nt.links.new(cr_.outputs[0], fm.inputs[1])
    fm2 = nt.nodes.new('ShaderNodeMapRange'); fm2.inputs['To Min'].default_value = 1.0; fm2.inputs['To Max'].default_value = 0.97
    nt.links.new(cr_.outputs[0], fm2.inputs['Value'])
    fm3 = nt.nodes.new('ShaderNodeMath'); fm3.operation = 'MULTIPLY'
    nt.links.new(smr.outputs[0], fm3.inputs[0]); nt.links.new(fm2.outputs[0], fm3.inputs[1])
    tint = nt.nodes.new('ShaderNodeVectorMath'); tint.operation = 'SCALE'
    nt.links.new(mul.outputs[0], tint.inputs[0]); nt.links.new(fm3.outputs[0], tint.inputs['Scale'])
    nt.links.new(tint.outputs[0], b.inputs['Base Color'])
    # reveal: page exists where object y > front
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    fr = nt.nodes.new('ShaderNodeValue'); fr.outputs[0].default_value = front0; fr.label = 'front'
    gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'
    nt.links.new(sep.outputs['Y'], gt.inputs[0]); nt.links.new(fr.outputs[0], gt.inputs[1])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(gt.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    m.blend_method = 'HASHED' if hasattr(m, 'blend_method') else None
    return m, fr.outputs[0]

def build_page(P, front0=-100.0, step=0.75):
    verts, faces, uvs = [], [], []
    nx = int(W / step) + 1; ny = int((Y1 - Y0) / step) + 1
    for j in range(ny):
        y = Y0 + j * step
        for i in range(nx):
            x = -W / 2 + i * step
            verts.append(tuple(P.on(x, y, LIFT)))
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i; faces.append((a, a + 1, a + nx + 1, a + nx))
    me = bpy.data.meshes.new('page'); me.from_pydata(verts, [], faces); me.update()
    uvl = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index; j, i = divmod(vi, nx)
            x = -W / 2 + i * step; y = Y0 + j * step
            uvl.data[li].uv = (x / TILE + 0.5, (y + V_OFF) / TILE)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('page', me); bpy.context.scene.collection.objects.link(o)
    m, front = page_material(front0); me.materials.append(m)
    # thin page edge (slight raise along the two long sides reads as paper thickness/curl)
    return o, front

def reader_variants(n=14, seed=5):
    global LAST_CLOTH
    col = bpy.data.collections.new('readers'); bpy.context.scene.collection.children.link(col)
    rnd = random.Random(seed)
    sil, snt, sout = K.node_mat('reader_cloth')
    sb = snt.nodes.new('ShaderNodeBsdfPrincipled'); sb.inputs['Base Color'].default_value = (0.018, 0.015, 0.014, 1)
    sb.inputs['Roughness'].default_value = 0.55; sb.inputs['Specular IOR Level'].default_value = 0.35
    sb.inputs['Sheen Weight'].default_value = 1.0; sb.inputs['Sheen Roughness'].default_value = 0.25
    sb.inputs['Sheen Tint'].default_value = (1.0, 0.7, 0.4, 1)
    snt.links.new(sb.outputs[0], sout.inputs[0])
    LAST_CLOTH = sil
    pm, pnt, pout = K.node_mat('heldpaper')
    pb = pnt.nodes.new('ShaderNodeBsdfPrincipled'); pb.inputs['Base Color'].default_value = (0.75, 0.68, 0.52, 1)
    pb.inputs['Roughness'].default_value = 0.7
    pb.inputs['Subsurface Weight'].default_value = 0.0
    # backlit paper glows a little (light through newsprint)
    pe = pnt.nodes.new('ShaderNodeBsdfTranslucent'); pe.inputs['Color'].default_value = (1.0, 0.75, 0.45, 1)
    pm2 = pnt.nodes.new('ShaderNodeMixShader'); pm2.inputs[0].default_value = 0.45
    pnt.links.new(pb.outputs[0], pm2.inputs[1]); pnt.links.new(pe.outputs[0], pm2.inputs[2]); pnt.links.new(pm2.outputs[0], pout.inputs[0])
    out = []
    import human_kit2 as H2
    kinds = ['gent', 'gent', 'lady', 'worker', 'gent', 'lady', 'shop', 'gent', 'worker', 'lady', 'gent', 'gent', 'lady', 'worker']
    for i in range(n):
        kd = kinds[i % len(kinds)]
        walk = (i % 5 == 4)
        o = H2.make_figure('rd%02d' % i, kd, h=READER_H * rnd.uniform(0.92, 1.08) * (0.94 if kd == 'lady' else 1.0),
                           pose=('walk' if walk else 'read'), phase=rnd.random(), seed=300 + i, rim=0.5,
                           prop=(None if walk else 'paper'))
        for c in o.users_collection: c.objects.unlink(o)
        col.objects.link(o); o.location = (0, 0, 0); out.append(o)
    # pairs sharing one paper + children beside a parent
    for j in range(4):
        a_ = out[(j * 2) % len(out)]; b_ = out[(j * 2 + 1) % len(out)]
        me = a_.data.copy(); o2 = bpy.data.objects.new('pair%d' % j, me); col.objects.link(o2)
        me2 = b_.data.copy(); tmp = bpy.data.objects.new('tmp', me2); col.objects.link(tmp)
        tmp.location = (0.34 * READER_H / 0.8, 0.05, 0); tmp.rotation_euler = (0, 0, math.radians(-25))
        o2.rotation_euler = (0, 0, math.radians(20))
        bpy.context.view_layer.update()
        for ob_ in (o2, tmp):
            ob_.data.transform(ob_.matrix_basis); ob_.matrix_basis = Matrix.Identity(4)
        o2.data = _join_meshes([o2.data, tmp.data]); bpy.data.objects.remove(tmp)
    for j in range(2):
        import human_kit2 as H2
        c = H2.make_figure('kid%d' % j, ('worker' if j else 'lady'), h=READER_H * 0.58, pose='stand', seed=900 + j, rim=0.5)
        c.data.transform(Matrix.Translation((0.3, 0.0, 0)))
        par = out[(j * 3 + 2) % len(out)]
        o3 = bpy.data.objects.new('withkid%d' % j, _join_meshes([par.data.copy(), c.data])); col.objects.link(o3)
        for cc in c.users_collection: cc.objects.unlink(c)
    lc = bpy.context.view_layer.layer_collection.children.get(col.name)
    if lc: lc.exclude = True
    return col

def _join_meshes(meshes):
    import bmesh
    bm = bmesh.new()
    mats = []
    for me in meshes:
        tmp = bmesh.new(); tmp.from_mesh(me)
        off = len(mats)
        for m_ in me.materials:
            if m_ not in mats: mats.append(m_)
        remap = [mats.index(m_) for m_ in me.materials]
        for f_ in tmp.faces: f_.material_index = remap[f_.material_index] if remap else 0
        me_t = bpy.data.meshes.new('t'); tmp.to_mesh(me_t); bm.from_mesh(me_t); bpy.data.meshes.remove(me_t); tmp.free()
    out = bpy.data.meshes.new('joined'); bm.to_mesh(out); bm.free()
    for m_ in mats: out.materials.append(m_)
    return out

def _sk(socks, name, typ):
    for x in socks:
        if x.name == name and x.type == typ: return x
    raise KeyError(name + typ)

def build_readers(P, n=3000, seed=9, front0=-100.0, ymin=-30.0, ymax=70.0, lane=LANE, clear=((-5.0, 7.0), (6.0, 24.0))):
    """clear = ((x0, x1), (y0, y1)) keep-out rect (scene 08 pop-up street), or None"""
    col = reader_variants()
    rnd = random.Random(seed)
    verts, rots, ys = [], [], []
    GX = float(os.environ.get('GRIDX', '1.05')); GY = float(os.environ.get('GRIDY', '1.2')); JIT = float(os.environ.get('GRIDJIT', '0.07'))
    nx_ = int((W - 1.6) / GX); ny_ = int((ymax - ymin) / GY)
    cells = [(i, j) for j in range(ny_) for i in range(nx_)]
    for gx, gy in cells:
        if len(verts) >= n: break
        if rnd.random() > 0.93: continue
        x = -W / 2 + 0.8 + gx * GX + rnd.uniform(-JIT, JIT); y = ymin + gy * GY + rnd.uniform(-JIT, JIT)
        if abs(x) < lane: continue
        if clear and clear[0][0] <= x <= clear[0][1] and clear[1][0] <= y <= clear[1][1]: continue
        if any(a_[0][0] <= x <= a_[0][1] and a_[1][0] <= y <= a_[1][1] for a_ in EXTRA_CLEAR): continue
        up = P.up(x, y)
        q = Vector((0, 0, 1)).rotation_difference(up)
        e = (q @ Euler((0, 0, math.pi + rnd.gauss(0, 0.12))).to_quaternion()).to_euler()
        verts.append(tuple(P.on(x, y, LIFT))); rots.append(tuple(e)); ys.append(y)
    me = bpy.data.meshes.new('readerpts'); me.from_pydata(verts, [], []); me.update()
    a = me.attributes.new('rot', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', [c for r in rots for c in r])
    b = me.attributes.new('py', 'FLOAT', 'POINT'); b.data.foreach_set('value', ys)
    ob = bpy.data.objects.new('readers', me); bpy.context.scene.collection.objects.link(ob)
    # geometry nodes: instance a random reader on each point; they stand up as the page front passes
    ng = bpy.data.node_groups.new('readersGN', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    fs = ng.interface.new_socket('Front', in_out='INPUT', socket_type='NodeSocketFloat')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; L = ng.links
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    m2p = N.new('GeometryNodeMeshToPoints'); L.new(gi.outputs[0], m2p.inputs['Mesh'])
    ci = N.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = col
    ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    rv = N.new('FunctionNodeRandomValue'); rv.data_type = 'INT'; _sk(rv.inputs, 'Min', 'INT').default_value = 0; _sk(rv.inputs, 'Max', 'INT').default_value = 100
    _sk(rv.inputs, 'Seed', 'INT').default_value = 4
    nr = N.new('GeometryNodeInputNamedAttribute'); nr.data_type = 'FLOAT_VECTOR'; nr.inputs['Name'].default_value = 'rot'
    e2r = N.new('FunctionNodeEulerToRotation'); L.new(nr.outputs['Attribute'], e2r.inputs[0])
    ny = N.new('GeometryNodeInputNamedAttribute'); ny.data_type = 'FLOAT'; ny.inputs['Name'].default_value = 'py'
    sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'
    fv = N.new('ShaderNodeValue'); fv.outputs[0].default_value = front0
    L.new(ny.outputs['Attribute'], sub.inputs[0]); L.new(fv.outputs[0], sub.inputs[1])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 2.5
    L.new(sub.outputs[0], mr.inputs['Value'])
    rs = N.new('FunctionNodeRandomValue'); rs.data_type = 'FLOAT'; _sk(rs.inputs, 'Min', 'VALUE').default_value = 0.85; _sk(rs.inputs, 'Max', 'VALUE').default_value = 1.15
    ms = N.new('ShaderNodeMath'); ms.operation = 'MULTIPLY'; L.new(mr.outputs[0], ms.inputs[0]); L.new(_sk(rs.outputs, 'Value', 'VALUE'), ms.inputs[1])
    iop = N.new('GeometryNodeInstanceOnPoints')
    L.new(m2p.outputs[0], iop.inputs['Points']); L.new(ci.outputs[0], iop.inputs['Instance'])
    iop.inputs['Pick Instance'].default_value = True
    L.new(_sk(rv.outputs, 'Value', 'INT'), iop.inputs['Instance Index'])
    L.new(e2r.outputs[0], iop.inputs['Rotation']); L.new(ms.outputs[0], iop.inputs['Scale'])
    L.new(iop.outputs[0], go.inputs[0])
    md = ob.modifiers.new('readers', 'NODES'); md.node_group = ng
    return ob, fv.outputs[0]

def key_front(page_front_sock, readers_md, keys):
    """keys [(frame, y)] -> page reveal + readers standing up, together"""
    for f, y in keys:
        for sk in (page_front_sock, readers_md):
            sk.default_value = y; sk.keyframe_insert('default_value', frame=f)

# camera at the 07 -> 08 join (global frame 1104): ~3 m above the page centre lane, looking along +Y, columns to the horizon
CAM_1104 = dict(x=0.0, y=float(os.environ.get('CAMY', '-6.0')), h=float(os.environ.get('CAMH', '3.0')), pitch_deg=float(os.environ.get('CAMP', '80.0')), lens=float(os.environ.get('CAMLENS', '22.0')))
def cam_1104(cam, P):
    c = CAM_1104
    cam.location = P.on(c['x'], c['y'], c['h'])
    cam.rotation_euler = (math.radians(c['pitch_deg']), 0, 0)
    cam.data.lens = c['lens']


EXTRA_CLEAR = []   # more keep-out rects for the GN crowd (where hand-placed realistic readers stand)
HERO_BUILDER = None   # swap in the realistic near figure: a function(name, h) -> object (origin at feet, facing -Y)

def hero_reader(P, x, y, yaw_deg=180.0, h=None):
    """one closer 1840s reader (back to the camera, reading), rim-lit; layout stays, figure is swappable"""
    import human_kit2 as H2
    h = h or READER_H * 1.2
    o = HERO_BUILDER('hero', h) if HERO_BUILDER else H2.make_figure('hero', 'gent', h=h, pose='read', seed=3, rim=0.5, prop='paper')
    up = P.up(x, y); q = Vector((0, 0, 1)).rotation_difference(up)
    o.location = P.on(x, y, LIFT); o.rotation_euler = (q @ Euler((0, 0, math.radians(yaw_deg))).to_quaternion()).to_euler()
    return o


def near_readers(P, spots, h=None, seed=1):
    """realistic mid-distance readers (human_real) at [(x, y, yaw_deg)], scaled to the page's people size"""
    import human_real as HR
    h = h or READER_H * 1.05
    objs = HR.make_readers(len(spots), seed=seed, h=h)
    for o, (x, y, yaw) in zip(objs, spots):
        up = P.up(x, y); q = Vector((0, 0, 1)).rotation_difference(up)
        o.location = P.on(x, y, LIFT); o.rotation_euler = (q @ Euler((0, 0, math.radians(yaw))).to_quaternion()).to_euler()
    return objs
