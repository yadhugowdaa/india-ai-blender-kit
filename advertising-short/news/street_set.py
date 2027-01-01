# Scene 07a: "For a long time, shop owners had to do this themselves."
# A curved street of 1830s shopfronts at first light; every owner hangs HIS OWN trade sign (boot, loaf, key, spectacles,
# teapot, top hat, watch, scissors, barber pole) from an iron bracket. Signs face the camera, backlit by the low
# coin-sun at the end of the street, so each reads as a clear shape. Owners on ladders / reaching up, a few passers-by.
import math, random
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
    m, nt, b = _m('cobbles', (0.16, 0.13, 0.11), 0.35, spec=0.5)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 14.0
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    vc = nt.nodes.new('ShaderNodeTexVoronoi'); vc.inputs['Scale'].default_value = 14.0; nt.links.new(tc.outputs['Object'], vc.inputs['Vector'])
    ed = nt.nodes.new('ShaderNodeMapRange'); ed.inputs['From Max'].default_value = 0.08; nt.links.new(vo.outputs['Distance'], ed.inputs['Value'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(vc.outputs['Color'], cr.inputs[0])
    cr.color_ramp.elements[0].color = (0.10, 0.08, 0.07, 1); cr.color_ramp.elements[1].color = (0.30, 0.25, 0.2, 1)
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1.0
    nt.links.new(cr.outputs[0], mul.inputs[6]); nt.links.new(ed.outputs[0], mul.inputs[7])
    nt.links.new(mul.outputs[2], b.inputs['Base Color'])
    # wet in the gaps -> catches the sun and the windows
    rg = nt.nodes.new('ShaderNodeMapRange'); rg.inputs['To Min'].default_value = 0.25; rg.inputs['To Max'].default_value = 0.7
    nt.links.new(ed.outputs[0], rg.inputs['Value']); nt.links.new(rg.outputs[0], b.inputs['Roughness'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.8; bp.inputs['Distance'].default_value = 0.03
    nt.links.new(ed.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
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

def build_street(P, sc, y0=4.0, n=18, seed=71):
    rnd = random.Random(seed)
    cols = [(0.42, 0.30, 0.22), (0.36, 0.22, 0.16), (0.48, 0.40, 0.30), (0.30, 0.24, 0.20), (0.44, 0.34, 0.24)]
    walls = [plaster('wall%d' % i, c) for i, c in enumerate(cols)]
    wood, _, _ = _m('wood', (0.08, 0.05, 0.03), 0.6)
    iron, _, _ = _m('iron', (0.02, 0.02, 0.02), 0.45, metal=0.8)
    gold, _, _ = _m('gilt', (0.9, 0.62, 0.25), 0.3, metal=1.0)
    paints = [_m('paint%d' % i, c, 0.5)[0] for i, c in enumerate(((0.22, 0.05, 0.03), (0.05, 0.08, 0.06), (0.05, 0.06, 0.1), (0.03, 0.03, 0.03)))]
    glass, gnt, gb = _m('shopglass', (0.9, 0.55, 0.25), 0.15, emit=(1.0, 0.55, 0.22), es=1.6)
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
    kinds = ['boot', 'loaf', 'key', 'specs', 'teapot', 'hat', 'watch', 'scissors', 'boot', 'loaf', 'hat', 'key']
    kv = []
    for i in range(6):
        o = H2.make_figure('keeper%d' % i, rnd.choice(['shop', 'shop', 'worker', 'gent']), h=1.0, pose=rnd.choice(['reach', 'stand', 'offer']),
                           seed=40 + i, rim=0.5)
        for c in o.users_collection: c.objects.unlink(o)
        kv.append(o)
    for i in range(n):
        sd = -1 if i % 2 else 1
        y = y0 + (i // 2) * 3.0 + rnd.uniform(-0.2, 0.2)
        x = sd * 3.4
        w = rnd.uniform(2.6, 3.0); h = rnd.uniform(2.6, 3.6); dpt = 2.6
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
        win = box('window', (0.03, w * 0.55, 1.2), (-sd * 0.02, -w * 0.12, 1.2), glass)
        for k in range(1, 4):
            box('bar', (0.05, 0.03, 1.2), (-sd * 0.04, -w * 0.12 - w * 0.275 + k * w * 0.1375, 1.2), wood)
        box('barh', (0.05, w * 0.55, 0.03), (-sd * 0.04, -w * 0.12, 1.2), wood)
        box('door', (0.06, 0.7, 1.75), (-sd * 0.03, w * 0.33, 0.88), wood)
        # upper windows
        for k in (-1, 1):
            box('uwin', (0.03, 0.55, 0.75), (-sd * 0.02, k * w * 0.22, 2.9), glass if rnd.random() < 0.4 else roof)
        # iron bracket + the owner's own trade sign, facing the camera (-Y), swinging out
        hinge = bpy.data.objects.new('hinge', None); sc.collection.objects.link(hinge); parts.append(hinge)
        hinge.location = (0, -w * 0.45, min(h - 0.1, 3.0))
        br = box('bracket', (1.9, 0.05, 0.05), (-sd * 0.95, 0, 0), iron); br.parent = hinge
        br2 = box('brace', (1.2, 0.035, 0.035), (-sd * 0.5, 0, -0.32), iron); br2.rotation_euler = (0, math.radians(-30 * sd), 0); br2.parent = hinge
        sg = trade_sign(kinds[i % len(kinds)], 1.25, gold, paints[(i + 1) % len(paints)])
        sg.parent = hinge; sg.location = (-sd * 1.35, 0, -0.75)
        for ch in ([hinge, br, br2, sg] + list(sg.children)): pass
        for p in parts:
            if p.parent is None: p.parent = root
        # shopkeeper under his sign, reaching up / on the doorstep
        kp = bpy.data.objects.new('keeper', kv[i % len(kv)].data); sc.collection.objects.link(kp)
        kp.parent = root; kp.location = (-sd * 0.7, -w * 0.3, 0); kp.rotation_euler = (0, 0, math.radians(-90 * sd))
        shops.append((root, y))
        # sign swings out one after another (global frames)
        t_up = 900 + i * 3 + rnd.randint(0, 2)
        for f, rz, sc_ in ((t_up, 88 * sd, 0.05), (t_up + 7, -10 * sd, 1.0), (t_up + 11, 4 * sd, 1.0), (t_up + 14, 0, 1.0)):
            hinge.rotation_euler = (0, 0, math.radians(rz)); hinge.scale = (1, 1, 1) if sc_ > 0.5 else (0.05, 0.05, 0.05)
            hinge.keyframe_insert('rotation_euler', frame=f); hinge.keyframe_insert('scale', frame=f)
    # passers-by
    for j in range(10):
        o = H2.make_figure('walker%d' % j, rnd.choice(['gent', 'lady', 'worker']), h=1.0, pose='walk', phase=rnd.random(), seed=60 + j, rim=0.5)
        x = rnd.uniform(-2.2, 2.2); y = rnd.uniform(y0 - 2, y0 + 24)
        o.location = P.on(x, y); o.rotation_euler = (0, 0, math.pi if rnd.random() < 0.6 else 0)
        shops.append((o, y))
    return shops
