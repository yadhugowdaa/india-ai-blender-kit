# Scene 07a: "For a long time, shop owners had to do this themselves."
# A curved street of 1830s shopfronts at first light; every owner hangs HIS OWN trade sign (boot, loaf, key, spectacles,
# teapot, top hat, watch, scissors, barber pole) from an iron bracket. Signs face the camera, backlit by the low
# coin-sun at the end of the street, so each reads as a clear shape. Owners on ladders / reaching up, a few passers-by.
import math, random, os
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import kit30 as K
import human_kit2 as H2

def _m(name, col, rough=0.8, metal=0.0, spec=0.3, emit=None, es=0.0, sheen=0.0):
    m, nt, out = K.node_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Sheen Weight'].default_value = sheen
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    nt.links.new(b.outputs[0], out.inputs[0]); return m, nt, b

def plaster(name, col):
    m, nt, b = _m(name, col, 0.9, spec=0.15)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.5; nz.inputs['Detail'].default_value = 10
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 7.0; br.inputs['Mortar Size'].default_value = 0.012
    br.inputs['Color1'].default_value = (*col, 1); br.inputs['Color2'].default_value = tuple(c * 0.82 for c in col) + (1,)
    br.inputs['Mortar'].default_value = tuple(c * 0.55 for c in col) + (1,)
    nt.links.new(tc.outputs['Object'], br.inputs['Vector'])
    # plaster patches over brick
    pm = nt.nodes.new('ShaderNodeMapRange'); pm.inputs['From Min'].default_value = 0.48; pm.inputs['From Max'].default_value = 0.52
    nt.links.new(nz.outputs['Fac'], pm.inputs['Value'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(pm.outputs[0], mx.inputs[0])
    nt.links.new(br.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = tuple(min(1, c * 1.25) for c in col) + (1,)
    dirt = nt.nodes.new('ShaderNodeMix'); dirt.data_type = 'RGBA'; dirt.blend_type = 'MULTIPLY'
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    dr = nt.nodes.new('ShaderNodeMapRange'); dr.inputs['From Max'].default_value = 0.35; dr.inputs['To Min'].default_value = 0.55
    nt.links.new(sep.outputs['Z'], dr.inputs['Value'])
    nt.links.new(dr.outputs[0], dirt.inputs[0]); nt.links.new(mx.outputs[2], dirt.inputs[6]); dirt.inputs[7].default_value = (0.5, 0.42, 0.35, 1)
    dirt.inputs[0].default_value = 1.0
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; nt.links.new(dr.outputs[0], inv.inputs[1])
    nt.links.new(inv.outputs[0], dirt.inputs[0])
    nt.links.new(dirt.outputs[2], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35
    nt.links.new(br.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def cobbles():
    m, nt, b = _m('cobbles', (0.16, 0.13, 0.11), 0.6, spec=0.4)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0, 1.0, 1.0); mp.inputs['Rotation'].default_value = (0, 0, 0)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    wn = nt.nodes.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 3.0; nt.links.new(tc.outputs['Object'], wn.inputs['Vector'])
    wmx = nt.nodes.new('ShaderNodeMix'); wmx.data_type = 'VECTOR'; wmx.inputs[0].default_value = 0.03
    nt.links.new(mp.outputs[0], wmx.inputs[4]); nt.links.new(wn.outputs['Color'], wmx.inputs[5])
    br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = 0.15; br.inputs['Row Height'].default_value = 0.12
    br.inputs['Mortar Size'].default_value = 0.014; br.inputs['Mortar Smooth'].default_value = 0.9; br.offset = 0.5
    br.inputs['Color1'].default_value = (0.22, 0.18, 0.14, 1); br.inputs['Color2'].default_value = (0.09, 0.085, 0.08, 1); br.inputs['Mortar'].default_value = (0.04, 0.035, 0.03, 1)
    br.inputs['Bias'].default_value = 0.0
    nt.links.new(wmx.outputs[1], br.inputs['Vector'])
    ed = nt.nodes.new('ShaderNodeMapRange'); ed.inputs['From Min'].default_value = 1.0; ed.inputs['From Max'].default_value = 0.0
    nt.links.new(br.outputs['Fac'], ed.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 0.35
    gn = nt.nodes.new('ShaderNodeTexNoise'); gn.inputs['Scale'].default_value = 40.0; nt.links.new(tc.outputs['Object'], gn.inputs['Vector'])
    nt.links.new(br.outputs['Color'], mul.inputs[6]); nt.links.new(gn.outputs['Color'], mul.inputs[7])
    rg = nt.nodes.new('ShaderNodeMapRange'); rg.inputs['To Min'].default_value = 0.35; rg.inputs['To Max'].default_value = 0.75
    nt.links.new(ed.outputs[0], rg.inputs['Value'])
    pn = nt.nodes.new('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value = 0.45; pn.inputs['Detail'].default_value = 3
    nt.links.new(tc.outputs['Object'], pn.inputs['Vector'])
    pm = nt.nodes.new('ShaderNodeMapRange'); pm.inputs['From Min'].default_value = 0.55; pm.inputs['From Max'].default_value = 0.64
    nt.links.new(pn.outputs['Fac'], pm.inputs['Value'])
    rmix = nt.nodes.new('ShaderNodeMix'); rmix.data_type = 'FLOAT'; nt.links.new(pm.outputs[0], rmix.inputs[0])
    nt.links.new(rg.outputs[0], rmix.inputs[2]); rmix.inputs[3].default_value = 0.05
    nt.links.new(rmix.outputs[0], b.inputs['Roughness'])
    dk = nt.nodes.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; nt.links.new(pm.outputs[0], dk.inputs[0])
    nt.links.new(mul.outputs[2], dk.inputs[6]); dk.inputs[7].default_value = (0.55, 0.55, 0.6, 1); nt.links.new(dk.outputs[2], b.inputs['Base Color'])
    # rounded tops: brick Fac (mortar) softened, flattened where the puddles lie
    sm = nt.nodes.new('ShaderNodeMath'); sm.operation = 'POWER'; sm.inputs[1].default_value = 0.35; nt.links.new(ed.outputs[0], sm.inputs[0])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = 0.01
    nt.links.new(sm.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    bs = nt.nodes.new('ShaderNodeMath'); bs.operation = 'SUBTRACT'; bs.inputs[0].default_value = 0.5; nt.links.new(pm.outputs[0], bs.inputs[1])
    bsm = nt.nodes.new('ShaderNodeMath'); bsm.operation = 'MAXIMUM'; bsm.inputs[1].default_value = 0.05; nt.links.new(bs.outputs[0], bsm.inputs[0])
    nt.links.new(bsm.outputs[0], bp.inputs['Strength'])
    return m

def _ext(name, pts, depth, mat):
    """extruded flat shape in the XZ plane (faces -Y), pts in metres"""
    bm = bmesh.new()
    vs = [bm.verts.new((x, 0, z)) for x, z in pts]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.y += depth
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat)
    bev = o.modifiers.new('bev', 'BEVEL'); bev.width = depth * 0.3; bev.segments = 2
    return o

def _circle(cx, cz, r, n=24, a0=0, a1=2 * math.pi):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cz + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + (0 if a1 - a0 >= 6.28 else 1))]

def trade_sign(kind, s, gold, paint):
    """returns an empty with the sign parts, ~s metres across, facing -Y"""
    root = bpy.data.objects.new('sign_' + kind, None); bpy.context.scene.collection.objects.link(root)
    parts = []
    d = 0.06 * s
    if kind == 'boot':
        pts = [(-0.2, 0.5), (0.1, 0.5), (0.1, -0.15), (0.45, -0.25), (0.5, -0.4), (-0.22, -0.4)]
        parts.append(_ext('boot', [(x * s, z * s) for x, z in pts], d, paint))
    elif kind == 'loaf':
        pts = _circle(0, 0, 0.5, 30, 0, math.pi) + [(-0.5, -0.12), (0.5, -0.12)][::-1]
        parts.append(_ext('loaf', [(x * s, z * s * 0.7) for x, z in pts], d * 2, gold))
    elif kind == 'key':
        parts.append(_ext('keyring', [(x * s, z * s) for x, z in _circle(-0.3, 0, 0.2, 24)], d, gold))
        parts.append(_ext('keyshaft', [(x * s, z * s) for x, z in [(-0.12, 0.05), (0.5, 0.05), (0.5, -0.05), (-0.12, -0.05)]], d, gold))
        parts.append(_ext('keybit', [(x * s, z * s) for x, z in [(0.32, -0.05), (0.45, -0.05), (0.45, -0.22), (0.32, -0.22)]], d, gold))
    elif kind == 'specs':
        for sx in (-1, 1):
            parts.append(_ext('lens', [(x * s, z * s) for x, z in _circle(sx * 0.24, 0, 0.2, 24)], d, gold))
        parts.append(_ext('bridge', [(x * s, z * s) for x, z in [(-0.06, 0.06), (0.06, 0.06), (0.06, 0.02), (-0.06, 0.02)]], d, gold))
    elif kind == 'teapot':
        parts.append(_ext('pot', [(x * s, z * s) for x, z in _circle(0, 0, 0.3, 30)], d * 2, paint))
        parts.append(_ext('spout', [(x * s, z * s) for x, z in [(0.25, 0.0), (0.55, 0.25), (0.58, 0.2), (0.3, -0.1)]], d, paint))
        parts.append(_ext('lid', [(x * s, z * s) for x, z in [(-0.12, 0.28), (0.12, 0.28), (0.04, 0.4), (-0.04, 0.4)]], d, gold))
    elif kind == 'hat':
        parts.append(_ext('crown', [(x * s, z * s) for x, z in [(-0.2, -0.2), (0.2, -0.2), (0.22, 0.4), (-0.22, 0.4)]], d * 2, paint))
        parts.append(_ext('brim', [(x * s, z * s) for x, z in [(-0.42, -0.26), (0.42, -0.26), (0.38, -0.18), (-0.38, -0.18)]], d * 2, paint))
    elif kind == 'watch':
        parts.append(_ext('case', [(x * s, z * s) for x, z in _circle(0, 0, 0.38, 36)], d * 1.5, gold))
        parts.append(_ext('crownw', [(x * s, z * s) for x, z in [(-0.05, 0.36), (0.05, 0.36), (0.05, 0.48), (-0.05, 0.48)]], d, gold))
    elif kind == 'scissors':
        for sx in (-1, 1):
            parts.append(_ext('ring', [(x * s, z * s) for x, z in _circle(sx * 0.15, -0.3, 0.12, 20)], d, gold))
            parts.append(_ext('blade', [(x * s, z * s) for x, z in [(sx * 0.1, -0.2), (sx * 0.16, -0.18), (-sx * 0.12, 0.5), (-sx * 0.15, 0.48)]], d, gold))
    else:  # barber pole stub / mortar: default pretzel-like ring
        parts.append(_ext('ring', [(x * s, z * s) for x, z in _circle(0, 0, 0.35, 30)], d, gold))
    for p in parts: p.parent = root
    return root

PH = float(os.environ.get('STREETPH', '1.6'))
SIGN_SIZE = float(os.environ.get('SIGNSIZE', '2.0'))
SIGN_Z = float(os.environ.get('SIGNZ', '3.45'))
HERO_SHOPS = (0, 3)
STREETX = float(os.environ.get('STREETX', '2.7'))
def rod(p0, p1, r, mat, parent):
    from mathutils import Vector as _V
    p0, p1 = _V(p0), _V(p1); d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=8)
    o = bpy.context.active_object; o.location = (p0 + p1) / 2; o.rotation_euler = _V((0, 0, 1)).rotation_difference(d).to_euler()
    o.data.materials.append(mat); o.parent = parent; return o
HERO_SIGN_Z = float(os.environ.get('HEROSIGNZ', '4.3'))
HERO_LADDER = float(os.environ.get('HEROLADDER', '2.45'))
SIGN_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex')
_SIGN_MATS = {}
def iron_sign(kind, mirror, size=2.0):
    """flat wrought-iron bracket + emblem (alpha texture), wall edge at local x=0, extends to -x (mirror: +x), top at z=0, faces -Y"""
    key_ = (kind, mirror)
    if key_ not in _SIGN_MATS:
        m = bpy.data.materials.new('sign_%s_%d' % key_); m.use_nodes = True; nt = m.node_tree
        b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.018, 0.016, 0.015, 1)
        b.inputs['Metallic'].default_value = 0.7; b.inputs['Roughness'].default_value = 0.45
        tc = nt.nodes.new('ShaderNodeTexCoord'); im = nt.nodes.new('ShaderNodeTexImage')
        im.image = bpy.data.images.load(os.path.join(SIGN_DIR, 'sign_%s.png' % kind), check_existing=True)
        mp = nt.nodes.new('ShaderNodeMapping')
        if mirror: mp.inputs['Scale'].default_value = (-1, 1, 1); mp.inputs['Location'].default_value = (1, 0, 0)
        nt.links.new(tc.outputs['UV'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], im.inputs['Vector'])
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
        ath = nt.nodes.new('ShaderNodeMath'); ath.operation = 'GREATER_THAN'; ath.inputs[1].default_value = 0.5; nt.links.new(im.outputs['Alpha'], ath.inputs[0])
        nt.links.new(ath.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2])
        nt.links.new(im.outputs['Color'], b.inputs['Base Color'])
        gm = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(im.outputs['Color'], gm.inputs[0])   # gold trim is metallic + catches the dawn
        nt.links.new(gm.outputs[0], b.inputs['Metallic'])
        out = nt.nodes['Material Output']; nt.links.new(mx.outputs[0], out.inputs['Surface'])
        _SIGN_MATS[key_] = m
    w, h = size, size * 900 / 1024
    x0, x1 = (0, w) if mirror else (-w, 0)
    me = bpy.data.meshes.new('sign'); me.from_pydata([(x0, 0, -h), (x1, 0, -h), (x1, 0, 0), (x0, 0, 0)], [], [(0, 1, 2, 3)]); me.update()
    uv = me.uv_layers.new(); 
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
    o = bpy.data.objects.new('sign_' + kind, me); bpy.context.scene.collection.objects.link(o); me.materials.append(_SIGN_MATS[key_])
    o.visible_shadow = True
    return o

def _wrap(o, sc_):
    # the roller presses each shops entry by keying its scale: wrap loose objects in an empty so their own scale survives
    e = bpy.data.objects.new(o.name + '_w', None); sc_.collection.objects.link(e); e.location = o.location.copy()
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy(); o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted(); o.matrix_world = mw
    return e

def paint_pot(nm, paint, iron, wood, brush=False):
    # battered tin pot: body, rolled rim, wire bail handle, paint surface inside, drips down the side, a brush
    root = bpy.data.objects.new(nm, None); bpy.context.scene.collection.objects.link(root)
    tin, _, _ = _m(nm + '_tin', (0.22, 0.2, 0.18), 0.45, metal=0.8)
    def add(o):
        o.parent = root; return o
    bpy.ops.mesh.primitive_cylinder_add(radius=0.085, depth=0.16, vertices=28, location=(0, 0, 0.08)); add(bpy.context.active_object).data.materials.append(tin)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.085, minor_radius=0.007, location=(0, 0, 0.16)); add(bpy.context.active_object).data.materials.append(tin)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.079, depth=0.004, vertices=28, location=(0, 0, 0.145)); add(bpy.context.active_object).data.materials.append(paint)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.085, minor_radius=0.0025, major_segments=32, location=(0, 0, 0.16), rotation=(math.pi / 2, 0, 0.4))
    hd = add(bpy.context.active_object); hd.data.materials.append(iron); hd.scale = (1, 1.35, 1)
    for k in range(4):   # drips over the rim
        a = 0.7 + k * 1.4; ln = 0.03 + 0.02 * (k % 2)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.008, location=(math.cos(a) * 0.087, math.sin(a) * 0.087, 0.16 - ln / 2), segments=8, ring_count=6)
        dp = add(bpy.context.active_object); dp.scale = (1, 1, ln / 0.016); dp.data.materials.append(paint)
    if brush:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.009, depth=0.26, vertices=10, location=(0.02, 0, 0.24), rotation=(0, 0.35, 0)); add(bpy.context.active_object).data.materials.append(wood)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.02, 0, 0.12), rotation=(0, 0.35, 0)); bz = add(bpy.context.active_object); bz.scale = (0.035, 0.012, 0.05); bz.data.materials.append(paint)
    return root

def build_street(P, sc, y0=4.0, n=18, seed=71):
    rnd = random.Random(seed)
    cols = [(0.42, 0.30, 0.22), (0.36, 0.22, 0.16), (0.48, 0.40, 0.30), (0.30, 0.24, 0.20), (0.44, 0.34, 0.24)]
    walls = [plaster('wall%d' % i, c) for i, c in enumerate(cols)]
    wood, _, _ = _m('wood', (0.08, 0.05, 0.03), 0.6)
    iron, _, _ = _m('iron', (0.02, 0.02, 0.02), 0.45, metal=0.8)
    gold, _, _ = _m('gilt', (0.9, 0.62, 0.25), 0.3, metal=1.0)
    paints = [_m('paint%d' % i, c, 0.5)[0] for i, c in enumerate(((0.22, 0.05, 0.03), (0.05, 0.08, 0.06), (0.05, 0.06, 0.1), (0.03, 0.03, 0.03)))]
    glass, gnt, gb = _m('shopglass', (0.9, 0.55, 0.25), 0.15, emit=(1.0, 0.55, 0.22), es=0.35)
    shopwin = []
    for k in range(4):
        m_, nt_, b_ = _m('shopwin%d' % k, (0.05, 0.04, 0.03), 0.08, spec=0.6)
        tc_ = nt_.nodes.new('ShaderNodeTexCoord'); sp_ = nt_.nodes.new('ShaderNodeSeparateXYZ'); nt_.links.new(tc_.outputs['Generated'], sp_.inputs[0])
        cb_ = nt_.nodes.new('ShaderNodeCombineXYZ'); nt_.links.new(sp_.outputs['Y'], cb_.inputs[0]); nt_.links.new(sp_.outputs['Z'], cb_.inputs[1])
        im_ = nt_.nodes.new('ShaderNodeTexImage'); im_.image = bpy.data.images.load(os.path.join(SIGN_DIR, 'interiors', 'int_shop%d.jpg' % k), check_existing=True)
        nt_.links.new(cb_.outputs[0], im_.inputs['Vector'])
        hs_ = nt_.nodes.new('ShaderNodeHueSaturation'); hs_.inputs['Saturation'].default_value = 0.4; hs_.inputs['Value'].default_value = 0.85
        nt_.links.new(im_.outputs['Color'], hs_.inputs['Color']); nt_.links.new(hs_.outputs[0], b_.inputs['Emission Color']); b_.inputs['Emission Strength'].default_value = float(os.environ.get('WINE', '0.55'))
        shopwin.append(m_)
    roof, _, _ = _m('slate', (0.05, 0.05, 0.06), 0.7)
    # street ground: cobbles strip
    verts, faces = [], []
    XS = [-3.3 + k * 0.6 for k in range(12)]
    nxr = len(XS)
    for j in range(60):
        y = -12 + j * 1.2
        for x in XS: verts.append(tuple(P.on(x, y, 0.015)))
    for j in range(59):
        for k in range(nxr - 1):
            a_ = j * nxr + k; faces.append((a_, a_ + 1, a_ + nxr + 1, a_ + nxr))
    me = bpy.data.meshes.new('road'); me.from_pydata(verts, [], faces); me.update()
    road = bpy.data.objects.new('road', me); sc.collection.objects.link(road); me.materials.append(cobbles())
    shops = [(road, -100.0)]
    kinds = ['boot', 'key', 'pretzel', 'hat', 'scissors', 'teapot', 'specs', 'anvil', 'umbrella', 'key', 'boot', 'hat']
    kv = []
    import human_real as HR
    for i in range(6):
        o = HR.make_real('keeper%d' % i, ['shop', 'gent', 'shop', 'lady', 'shop', 'gent'][i], 'lookup', h=PH * rnd.uniform(0.95, 1.04), seed=40 + i)
        for c in o.users_collection: c.objects.unlink(o)
        kv.append(o)
    for i in range(n):
        sd = -1 if i % 2 else 1
        y = y0 + (i // 2) * 3.0 + rnd.uniform(-0.2, 0.2)
        x = sd * STREETX
        w = rnd.uniform(2.6, 3.0); h = rnd.uniform(4.4, 5.6) if i else 5.4; dpt = 2.6
        up = P.up(x, y)
        root = bpy.data.objects.new('shop%d' % i, None); sc.collection.objects.link(root)
        root.location = P.on(x, y); root.rotation_euler = Vector((0, 0, 1)).rotation_difference(up).to_euler()
        parts = []
        def box(nm, size, loc, mat):
            bpy.ops.mesh.primitive_cube_add(size=1); b = bpy.context.active_object; b.name = nm
            b.scale = size; b.location = loc; b.data.materials.append(mat)
            bv = b.modifiers.new('bev', 'BEVEL'); bv.width = 0.02; bv.segments = 2
            parts.append(b); return b
        # house body (street face at x = 0 local, body extends away from the street)
        box('body', (dpt, w, h), (sd * dpt / 2, 0, h / 2), walls[i % len(walls)])
        # pitched slate roof + chimney
        rh = dpt * 0.38; x0_, x1_ = -0.12 * sd, (dpt + 0.12) * sd; xm = sd * dpt / 2
        rv = []
        for yy_ in (-w / 2 - 0.06, w / 2 + 0.06):
            rv += [(x0_, yy_, h), (x1_, yy_, h), (xm, yy_, h + rh)]
        rme = bpy.data.meshes.new('roof'); rme.from_pydata(rv, [], [(0, 2, 5, 3), (1, 4, 5, 2), (0, 1, 2), (3, 5, 4), (0, 3, 4, 1)]); rme.update()
        rf = bpy.data.objects.new('roof', rme); sc.collection.objects.link(rf); rme.materials.append(roof); parts.append(rf)
        box('chimney', (0.35, 0.35, 0.9), (sd * dpt * 0.7, rnd.uniform(-w / 3, w / 3), h + 0.6), walls[(i + 2) % len(walls)])
        # shopfront: timber frame, big lit display window with glazing bars, door, fascia board, cornice
        box('fascia', (0.08, w * 0.95, 0.35), (-sd * 0.03, 0, 2.05), paints[i % len(paints)])
        box('cornice', (0.18, w, 0.08), (-sd * 0.06, 0, 2.25), wood)
        box('sill', (0.14, w * 0.62, 0.08), (-sd * 0.05, -w * 0.12, 0.55), wood)
        win = box('window', (0.03, w * 0.55, 1.2), (-sd * 0.02, -w * 0.12, 1.2), shopwin[i % len(shopwin)])
        for k in range(1, 4):
            box('bar', (0.05, 0.03, 1.2), (-sd * 0.04, -w * 0.12 - w * 0.275 + k * w * 0.1375, 1.2), wood)
        box('barh', (0.05, w * 0.55, 0.03), (-sd * 0.04, -w * 0.12, 1.2), wood)
        box('door', (0.06, 0.7, 1.75), (-sd * 0.03, w * 0.33, 0.88), wood)
        # upper windows
        for k in (-1, 1):
            box('uwin', (0.03, 0.55, 0.9), (-sd * 0.02, k * w * 0.22, 3.1), glass if rnd.random() < 0.4 else roof)
        # iron bracket + the owner's own trade sign, facing the camera (-Y), swinging out
        hinge = bpy.data.objects.new('hinge', None); sc.collection.objects.link(hinge); parts.append(hinge)
        hinge.location = (0, -w * 0.45, min(h - 0.15, SIGN_Z if i else HERO_SIGN_Z))
        sg = iron_sign(kinds[i % len(kinds)], mirror=(sd < 0), size=SIGN_SIZE); sg.parent = hinge
        for p in parts:
            if p.parent is None: p.parent = root
        # shopkeeper under his sign, reaching up / on the doorstep
        kp = bpy.data.objects.new('keeper', kv[i % len(kv)].data); sc.collection.objects.link(kp); kp.scale = kv[i % len(kv)].scale
        kp.parent = root; kp.location = (-sd * 0.45, w * 0.33 - 0.55, 0); kp.rotation_euler = (0, 0, math.radians(-90 * sd + 25 * sd))
        if i in HERO_SHOPS:   # the owner up an A-frame step-ladder, hanging his own sign
            _sx = -sd * (1.15 if i else 0.5); _sy = -w * 0.45 + (-0.42 if i else 0.42); top = 1.55 if i else HERO_LADDER
            for xx in (-0.24, 0.24):
                rod((_sx + xx, _sy - 0.42, 0), (_sx + xx * 0.7, _sy, top), 0.025, wood, root)
                rod((_sx + xx, _sy + 0.38, 0), (_sx + xx * 0.7, _sy, top), 0.025, wood, root)
            if not i:
                box('laddertop', (0.5, 0.36, 0.05), (_sx, _sy, top), wood).parent = root
            for k in range(1, 6 if not i else 5):
                f = k / (6.0 if not i else 5.0); zz = top * f; yy = _sy - 0.42 * (1 - f)
                rod((_sx - 0.24 + 0.072 * f, yy, zz), (_sx + 0.24 - 0.072 * f, yy, zz), 0.02, wood, root)
            hk = HR.make_real('hanger%d' % i, 'shop', 'reach' if i else 'hang', h=PH, seed=90 + i)
            hk.parent = root; hk.location = (_sx, _sy - (0.1 if i else 0.0), top * 0.82 if i else top + 0.03); hk.rotation_euler = (0, 0, math.radians((180 + 35 * sd) if i else (-25 * sd)))
            if i == 0:   # warm lantern hung on the ladder + soft bounce so the owner, his hands and the sign read on a phone
                lm, _, _ = _m('lanternglass', (1.0, 0.7, 0.35), 0.2, emit=(1.0, 0.62, 0.28), es=4.0)
                bpy.ops.mesh.primitive_cube_add(size=1); ln = bpy.context.active_object; ln.name = 'lantern'; ln.scale = (0.14, 0.14, 0.2)
                ln.data.materials.append(lm); ln.parent = root; ln.location = (_sx + sd * 0.34, _sy - 0.36, top * 0.55)
                bpy.ops.mesh.primitive_cone_add(radius1=0.11, depth=0.1); lc = bpy.context.active_object; lc.data.materials.append(iron); lc.parent = root; lc.location = (_sx + sd * 0.34, _sy - 0.36, top * 0.55 + 0.15)
                ll = bpy.data.lights.new('lantern', 'POINT'); ll.energy = float(os.environ.get('LANTERN', '22')); ll.color = (1.0, 0.62, 0.3); ll.shadow_soft_size = 0.12
                lo = bpy.data.objects.new('lantern_l', ll); sc.collection.objects.link(lo); lo.parent = root; lo.location = (_sx + sd * 0.34, _sy - 0.5, top * 0.55)
                bb = bpy.data.lights.new('bounce', 'AREA'); bb.energy = float(os.environ.get('BOUNCE', '45')); bb.size = 2.5; bb.color = (1.0, 0.78, 0.55)
                bo_ = bpy.data.objects.new('bounce_l', bb); sc.collection.objects.link(bo_); bo_.parent = root
                bo_.location = (-sd * 2.2, _sy - 3.5, 1.6); bo_.rotation_euler = (math.radians(80), 0, math.radians(-35 * sd))
                for L_, e_ in ((ll, ll.energy), (bb, bb.energy)):
                    L_.keyframe_insert('energy', frame=985); L_.energy = 0.0; L_.keyframe_insert('energy', frame=996); L_.energy = e_
        shops.append((root, y))
        # sign swings out one after another (global frames)
        t_up = 903 + i * 4 + rnd.randint(0, 2)
        for f, rz, sc_ in ((t_up, 88 * sd, 0.05), (t_up + 7, -10 * sd, 1.0), (t_up + 11, 4 * sd, 1.0), (t_up + 14, 0, 1.0)):
            hinge.rotation_euler = (0, 0, math.radians(rz)); hinge.scale = (1, 1, 1) if sc_ > 0.5 else (0.05, 0.05, 0.05)
            hinge.keyframe_insert('rotation_euler', frame=f); hinge.keyframe_insert('scale', frame=f)
    # near reader, back to camera, paper open (ties the street to the newspaper)
    nr = HR.make_real('street_reader', 'gent', 'read', h=PH, seed=7)
    nr.location = P.on(-1.35, y0 + 3.0); nr.rotation_euler = (Vector((0, 0, 1)).rotation_difference(P.up(-1.35, y0 + 3.0)) @ Euler((0, 0, math.radians(172))).to_quaternion()).to_euler()
    shops.append((_wrap(nr, sc), y0 + 3.0))
    # the sign-maker's yard in the near ground: half-painted board on trestles, paint pots, crates, straw, tools
    ymk = lambda x, y: P.on(x, y)
    def prop(nm, size, x, y, z, mat, rot=0.0, kind='cube'):
        if kind == 'cube': bpy.ops.mesh.primitive_cube_add(size=1)
        else: bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.5, depth=1)
        o = bpy.context.active_object; o.name = nm; o.scale = size; o.data.materials.append(mat)
        q = Vector((0, 0, 1)).rotation_difference(P.up(x, y)); o.location = P.on(x, y, z)
        o.rotation_euler = (q @ Euler((0, 0, rot)).to_quaternion()).to_euler(); shops.append((_wrap(o, sc), y)); return o
    cream, _, _ = _m('signboard', (0.75, 0.66, 0.5), 0.6)
    straw, _, _ = _m('straw', (0.2, 0.14, 0.05), 0.95, sheen=0.2)
    pcols = [_m('paintpot%d' % k, c, 0.3)[0] for k, c in enumerate(((0.28, 0.05, 0.03), (0.05, 0.12, 0.07), (0.45, 0.3, 0.08), (0.03, 0.03, 0.03)))]
    YD = y0 - 2.2
    for dx in (-0.55, 0.55):   # trestles
        for dy in (-0.25, 0.25):
            prop('trestle', (0.04, 0.04, 0.55), 1.35 + dx * 0.65, YD + 0.5 + dy, 0.27, wood)
    bm_, bnt_, bb_ = _m('board_boot', (0.8, 0.7, 0.5), 0.55)
    bim = bnt_.nodes.new('ShaderNodeTexImage'); bim.image = bpy.data.images.load(os.path.join(SIGN_DIR, 'board_boot.png'))
    bnt_.links.new(bim.outputs['Color'], bb_.inputs['Base Color'])
    bme = bpy.data.meshes.new('board'); bme.from_pydata([(-0.6, 0, 0), (0.6, 0, 0), (0.6, 0, 1.2), (-0.6, 0, 1.2)], [], [(0, 1, 2, 3)]); bme.update()
    buv = bme.uv_layers.new()
    for k_, c_ in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): buv.data[k_].uv = c_
    bo = bpy.data.objects.new('board', bme); sc.collection.objects.link(bo); bme.materials.append(bm_)
    so_ = bo.modifiers.new('so', 'SOLIDIFY'); so_.thickness = 0.04
    qb = Vector((0, 0, 1)).rotation_difference(P.up(1.35, YD)); bo.location = P.on(1.35, YD + 0.5, 0.5); bo.scale = (0.72, 0.72, 0.72)
    bo.rotation_euler = (qb @ Euler((math.radians(-14), 0, math.radians(-28))).to_quaternion()).to_euler(); shops.append((_wrap(bo, sc), YD))
    for k, (px, py) in enumerate(((0.15, YD - 0.9), (0.45, YD - 0.55), (2.35, YD + 0.6), (1.4, YD - 0.8))):
        pp = paint_pot('pot%d' % k, pcols[k], iron, wood, brush=(k % 2 == 0))
        q = Vector((0, 0, 1)).rotation_difference(P.up(px, py)); pp.location = P.on(px, py, 0.0)
        pp.rotation_euler = (q @ Euler((0, 0, k * 1.3)).to_quaternion()).to_euler(); shops.append((_wrap(pp, sc), py))
    prop('crate', (0.55, 0.55, 0.5), 2.2, YD + 1.3, 0.25, wood, rot=0.3)
    prop('crate2', (0.45, 0.45, 0.4), 2.25, YD + 1.35, 0.7, wood, rot=-0.2)
    for nm_, sz_, sx_, sy_ in (('straw', (0.55, 0.42, 0.09), -1.9, YD + 0.6), ('straw2', (0.4, 0.3, 0.07), 2.3, YD - 0.6)):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1); so = bpy.context.active_object; so.name = nm_; so.scale = sz_
        dtx = bpy.data.textures.new(nm_, 'CLOUDS'); dtx.noise_scale = 0.08; dm = so.modifiers.new('d', 'DISPLACE'); dm.texture = dtx; dm.strength = 0.25
        so.data.materials.append(straw); so.location = P.on(sx_, sy_, 0.02); shops.append((_wrap(so, sc), sy_))
    prop('crateL', (0.6, 0.5, 0.5), -2.1, YD + 1.6, 0.25, wood, rot=-0.15)
    prop('hammer', (0.28, 0.03, 0.03), 1.2, YD + 0.1, 0.8, iron, rot=0.7)
    # a few birds crossing the dawn sky above the rooftops
    bird_m, _, _ = _m('bird', (0.01, 0.01, 0.01), 0.8)
    rb = random.Random(33)
    for j in range(9):
        bme = bpy.data.meshes.new('bird'); bme.from_pydata([(0, 0.05, 0), (-0.32, -0.02, 0.06), (0, -0.05, 0), (0.32, -0.02, 0.06), (0, 0.16, 0.0)], [], [(0, 1, 2), (0, 2, 3), (0, 4, 2)]); bme.update()
        bo2 = bpy.data.objects.new('bird', bme); sc.collection.objects.link(bo2); bme.materials.append(bird_m); bme.transform(Matrix.Scale(1.8, 4))
        x0 = rb.uniform(-9, 3); z0 = rb.uniform(7, 11); yb = rb.uniform(10, 20); sp_ = rb.uniform(0.05, 0.09)
        for f in range(868, 1000, 3):
            bo2.location = (x0 + (f - 868) * sp_, yb, z0 + 0.6 * math.sin(f * 0.05 + j)); bo2.rotation_euler = (0, 0, math.radians(-90))
            bo2.scale = (1, 1, 1 if (f // 3 + j) % 2 else -0.6)
            bo2.keyframe_insert('location', frame=f); bo2.keyframe_insert('rotation_euler', frame=f); bo2.keyframe_insert('scale', frame=f)
        bo2.hide_render = False; bo2.keyframe_insert('hide_render', frame=994); bo2.hide_render = True; bo2.keyframe_insert('hide_render', frame=995)
    # straw scattered on the cobbles
    for j in range(14):
        sx_, sy_ = rb.uniform(-2.2, 2.2), rb.uniform(y0 - 3.5, y0 + 6)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.004, depth=rb.uniform(0.12, 0.3), vertices=5); sw_ = bpy.context.active_object
        sw_.data.materials.append(straw); q = Vector((0, 0, 1)).rotation_difference(P.up(sx_, sy_))
        sw_.location = P.on(sx_, sy_, 0.006); sw_.rotation_euler = (q @ Euler((math.pi / 2, 0, rb.uniform(0, 6.28))).to_quaternion()).to_euler()
        shops.append((_wrap(sw_, sc), sy_))
    # passers-by
    for j in range(10):
        if j < 6:
            import human_real as HR
            o = HR.make_real('walker%d' % j, rnd.choice(['gent', 'lady', 'shop', 'gent']), 'walk', phase=rnd.random(), h=PH, seed=60 + j)
        else:
            o = H2.make_figure('walker%d' % j, rnd.choice(['gent', 'lady', 'worker']), h=PH, pose='walk', phase=rnd.random(), seed=60 + j, rim=0.5)
        x = rnd.choice((-1, 1)) * rnd.uniform(0.9, 2.2); y = rnd.uniform(y0 + 7, y0 + 26)
        o.location = P.on(x, y); o.rotation_euler = (0, 0, math.pi if rnd.random() < 0.6 else 0)
        shops.append((_wrap(o, sc), y))
    return shops
