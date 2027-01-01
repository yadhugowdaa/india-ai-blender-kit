"""human_kit2: better small figures for the ad Short (1 Jan 2027). No downloads.
One joined mesh per figure (so walk phases can be swapped by visibility), material slots per garment.
Figures read at 150-400 px tall: what matters is the SILHOUETTE (coat skirt, tails, collar, hat brim, boots,
hands, tapering limbs) + warm edge light so they separate from a dark background.

make_figure(name, kind, h=1.78, pose='stand'|'walk'|'offer'|'carry'|'reach'|'read', phase=0..1, seed=0, cols=None)
  kind: 'gent'     1840s man, knee-length frock coat, trousers, boots, top hat   (Volney Palmer)
        'shop'     shopkeeper: waistcoat + shirt sleeves, apron, flat cap or bare head
        'lady'     1840s woman: fitted bodice, full long skirt, shawl, bonnet
        'worker'   short jacket, cap, trousers, boots
        'robe'     Egypt: long linen robe (kalasiris), bare arms, head cloth / bare head
Returns the object (origin at the feet, facing -Y).
edge=True adds a warm fake rim (Layer Weight) so dark clothes catch light at the edges.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

RIM_COL = (1.0, 0.62, 0.32)

def _mat(name, col, rough=0.75, sheen=0.4, spec=0.3, rim=0.35, emit=None):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Sheen Weight'].default_value = sheen
    b.inputs['Sheen Roughness'].default_value = 0.35
    # cloth weave noise so garments are not flat plastic
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 40; nz.inputs['Detail'].default_value = 4
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 0.35
    mx.inputs[1].default_value = (*col, 1); nt.links.new(nz.outputs['Color'], mx.inputs[2]); nt.links.new(mx.outputs[0], b.inputs['Base Color'])
    last = b.outputs[0]
    if rim > 0:
        lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.12
        pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 4.0
        nt.links.new(lw.outputs['Fresnel'], pw.inputs[0])
        sc_ = nt.nodes.new('ShaderNodeMath'); sc_.operation = 'MULTIPLY'; sc_.inputs[1].default_value = rim
        nt.links.new(pw.outputs[0], sc_.inputs[0])
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*RIM_COL, 1); nt.links.new(sc_.outputs[0], e.inputs['Strength'])
        ad = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(last, ad.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[1]); last = ad.outputs[0]
    nt.links.new(last, out.inputs[0])
    return m

def set_rim(strength):
    """key all figure rims at once (e.g. brighter at dusk)"""
    for m in bpy.data.materials:
        if m.name.startswith('hk2_') and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == 'MATH' and n.operation == 'MULTIPLY' and n.inputs[1].default_value in (0.35, 0.2, 0.5):
                    n.inputs[1].default_value = strength

# ---------------- geometry helpers ----------------
def _lathe(bm, profile, n=20, mi=0, open_back=None, cx=0.0, cy=0.0, lean=0.0):
    """profile: [(z, rx, ry, dy)] top->bottom; ellipse rings. open_back=(angle) cuts a vent at the back (coat tails)."""
    rings = []
    for z, rx, ry, dy in profile:
        ring = []
        for i in range(n):
            a = 2 * math.pi * i / n
            x = cx + rx * math.sin(a); y = cy + dy + ry * -math.cos(a) + lean * (profile[0][0] - z)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            if open_back is not None and (i == n // 2 - 1 or i == n // 2) and r1 is rings[-1]:
                continue   # vent at the back in the last band
            f = bm.faces.new((r0[i], r0[j], r1[j], r1[i])); f.material_index = mi; f.smooth = True
    return rings

def _ellipsoid(bm, c, r, mi, seg=12, rings=8):
    res = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    for v in res['verts']:
        v.co = Vector((c[0] + v.co.x * r[0], c[1] + v.co.y * r[1], c[2] + v.co.z * r[2]))
    for f in {f for v in res['verts'] for f in v.link_faces}: f.material_index = mi; f.smooth = True

def _tube(bm, a, b, ra, rb, mi, n=10):
    a = Vector(a); b = Vector(b); d = (b - a); L = d.length
    if L < 1e-4: return
    q = d.normalized().to_track_quat('Z', 'Y')
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=ra, radius2=rb, depth=L)
    M = Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4()
    for v in res['verts']: v.co = M @ v.co
    for f in {f for v in res['verts'] for f in v.link_faces}: f.material_index = mi; f.smooth = True

def _box(bm, c, s, mi, rot=0.0):
    res = bmesh.ops.create_cube(bm, size=1.0)
    R = Matrix.Rotation(rot, 4, 'X')
    for v in res['verts']: v.co = Vector(c) + (R @ Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2])))
    for f in {f for v in res['verts'] for f in v.link_faces}: f.material_index = mi


def _skin(points, edges, mi, sub=2):
    """continuous skin-modifier tube through joints. points: [(co, r)] ; returns bmesh-ready mesh data (applied)."""
    me = bpy.data.meshes.new('skin_tmp'); me.from_pydata([tuple(p[0]) for p in points], edges, []); me.update()
    o = bpy.data.objects.new('skin_tmp', me); bpy.context.scene.collection.objects.link(o)
    o.modifiers.new('sk', 'SKIN')
    for i, (co, r) in enumerate(points):
        rr = r if isinstance(r, (tuple, list)) else (r, r)
        me.skin_vertices[0].data[i].radius = rr
    me.skin_vertices[0].data[0].use_root = True
    ss = o.modifiers.new('ss', 'SUBSURF'); ss.levels = sub; ss.render_levels = sub
    dg = bpy.context.evaluated_depsgraph_get(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(me)
    for p in m2.polygons: p.material_index = mi; p.use_smooth = True
    return m2

def _append(bm, me, mi=None):
    """append mesh data into bm keeping material index"""
    tmp = bmesh.new(); tmp.from_mesh(me)
    if mi is not None:
        for f in tmp.faces: f.material_index = mi
    tmp.verts.ensure_lookup_table()
    vmap = [bm.verts.new(v.co) for v in tmp.verts]
    for f in tmp.faces:
        try:
            nf = bm.faces.new([vmap[v.index] for v in f.verts]); nf.material_index = f.material_index; nf.smooth = True
        except ValueError:
            pass
    tmp.free(); bpy.data.meshes.remove(me)

def _lathe_sub(profile, mi, n=20, open_back=None, sub=1):
    b2 = bmesh.new(); _lathe(b2, profile, n=n, mi=mi, open_back=open_back)
    me = bpy.data.meshes.new('lathe_tmp'); b2.to_mesh(me); b2.free()
    o = bpy.data.objects.new('lathe_tmp', me); bpy.context.scene.collection.objects.link(o)
    ss = o.modifiers.new('ss', 'SUBSURF'); ss.levels = sub; ss.render_levels = sub
    so = o.modifiers.new('so', 'SOLIDIFY'); so.thickness = 0.012
    dg = bpy.context.evaluated_depsgraph_get(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(me)
    for p in m2.polygons: p.material_index = mi
    return m2

# ---------------- pose ----------------
def _legs(pose, phase, sd, k=1.0):
    """(hip swing fwd +, knee bend) radians; forward = -Y"""
    if pose in ('walk', 'carry'):
        s = math.sin(2 * math.pi * phase + (0 if sd > 0 else math.pi))
        c = math.cos(2 * math.pi * phase + (0 if sd > 0 else math.pi))
        return 0.42 * k * s, 0.08 + 0.55 * k * max(0.0, c) * (0.5 + 0.5 * max(0, -s))
    if pose == 'read':
        return (0.05 if sd > 0 else -0.06), 0.06
    return (0.03 if sd > 0 else -0.05), 0.04

def _arms(pose, phase, sd):
    """(shoulder swing fwd +, shoulder out, elbow bend) radians"""
    if pose == 'walk':
        s = math.sin(2 * math.pi * phase + (math.pi if sd > 0 else 0))
        return 0.38 * s, 0.03, 0.25 + 0.2 * max(0, s)
    if pose == 'carry':   # left arm (sd<0) holds a stack against the body, right arm swings
        if sd < 0: return 0.45, 0.18, 1.55
        s = math.sin(2 * math.pi * phase + math.pi); return 0.32 * s, 0.08, 0.3 + 0.15 * max(0, s)
    if pose == 'offer':   # right arm held out forward, slightly up (handing a card)
        if sd > 0: return 1.25, 0.12, 0.25
        return 0.05, 0.08, 0.3
    if pose == 'reach':   # both hands forward (receiving)
        return 0.95, 0.15, 0.45
    if pose == 'read':    # both hands hold a paper in front of the chest
        return 0.55, 0.22, 1.75
    return 0.04, 0.02, 0.32

def make_figure(name='fig', kind='gent', h=1.78, pose='stand', phase=0.0, seed=0, cols=None, rim=0.18, build=1.0, subsurf=1, prop=None):
    rnd = random.Random(seed)
    k = h / 1.78; w = build
    C = dict(coat=rnd.choice([(0.025, 0.025, 0.03), (0.045, 0.03, 0.025), (0.03, 0.04, 0.05), (0.06, 0.05, 0.04)]),
             trous=rnd.choice([(0.08, 0.07, 0.06), (0.04, 0.04, 0.045), (0.12, 0.10, 0.08), (0.2, 0.17, 0.13)]),
             shirt=(0.55, 0.52, 0.46), vest=rnd.choice([(0.15, 0.05, 0.04), (0.08, 0.08, 0.06), (0.2, 0.15, 0.08)]),
             skin=rnd.choice([(0.45, 0.28, 0.18), (0.55, 0.37, 0.26), (0.32, 0.19, 0.12)]),
             hat=(0.015, 0.015, 0.018), boot=(0.02, 0.016, 0.014), apron=(0.45, 0.42, 0.36),
             dress=rnd.choice([(0.12, 0.04, 0.05), (0.05, 0.07, 0.10), (0.22, 0.17, 0.10), (0.07, 0.09, 0.06)]),
             shawl=rnd.choice([(0.30, 0.24, 0.16), (0.08, 0.06, 0.05), (0.25, 0.1, 0.06)]),
             robe=(0.62, 0.56, 0.44), hair=(0.03, 0.02, 0.015))
    if cols: C.update(cols)
    names = ['skin', 'coat', 'trous', 'boot', 'hat', 'shirt', 'vest', 'apron', 'dress', 'shawl', 'robe', 'hair']
    MI = {n: i for i, n in enumerate(names)}
    mats = [_mat('hk2_%s_%s' % (n, '%.3f_%.3f_%.3f' % C[n]), C[n], rough=(0.4 if n == 'boot' else 0.8),
                 sheen=(0.0 if n in ('skin', 'boot') else 0.5), spec=(0.5 if n == 'boot' else 0.25), rim=(rim * 0.6 if n == 'skin' else rim)) for n in names]
    bm = bmesh.new()
    V = lambda x, y, z: Vector((x * k, y * k, z * k))
    # ---------- legs: one continuous skin chain each (hip -> knee -> ankle), boots separate ----------
    legm = MI['robe'] if kind == 'robe' else MI['trous']
    for sd in (-1, 1):
        hs, kb = _legs(pose, phase, sd, 0.5 if kind == 'lady' else 1.0)
        hip = Vector((0.085 * sd * w, 0.0, 0.93))
        knee = hip + Vector((0.004 * sd, -0.44 * math.sin(hs), -0.44 * math.cos(hs)))
        ank = knee + Vector((0.0, -0.44 * math.sin(hs - kb), -0.44 * math.cos(hs - kb)))
        if ank.z < 0.085: d = 0.085 - ank.z; ank.z += d; knee.z += d * 0.5
        mid1 = hip.lerp(knee, 0.45); mid2 = knee.lerp(ank, 0.4)
        flare = 0.062 if kind == 'gent' else 0.05
        pts = [(hip * k, (0.092 * k * w, 0.088 * k * w)), (mid1 * k, (0.078 * k, 0.075 * k)), (knee * k, (0.056 * k, 0.058 * k)),
               (mid2 * k, (0.056 * k, 0.06 * k)), (ank * k, (flare * k, flare * k))]
        _append(bm, _skin(pts, [(0, 1), (1, 2), (2, 3), (3, 4)], legm))
        # boot: heel -> toe, continuous
        toe = ank + Vector((0.0, -0.16 if kind != 'lady' else -0.12, -0.055))
        heel = ank + Vector((0.0, 0.03, -0.055))
        _append(bm, _skin([(Vector((ank.x, ank.y, ank.z + 0.04)) * k, 0.044 * k), (heel * k, (0.045 * k, 0.03 * k)), (toe * k, (0.045 * k, 0.028 * k))],
                          [(0, 1), (1, 2)], MI['boot']))
    # ---------- torso core: pelvis -> chest -> neck (skin chain under the clothes) ----------
    topm = {'gent': MI['coat'], 'worker': MI['coat'], 'shop': MI['vest'], 'lady': MI['dress'], 'robe': MI['robe']}[kind]
    pts = [(V(0, 0, 0.95), (0.15 * k * w, 0.11 * k * w)), (V(0, 0.0, 1.1), (0.135 * k * w, 0.1 * k * w)),
           (V(0, -0.005, 1.3), (0.16 * k * w, 0.11 * k * w)), (V(0, 0.0, 1.42), (0.15 * k * w, 0.095 * k * w)),
           (V(0.15 * w, 0.0, 1.41), (0.06 * k, 0.055 * k)), (V(-0.15 * w, 0.0, 1.41), (0.06 * k, 0.055 * k))]
    _append(bm, _skin(pts, [(0, 1), (1, 2), (2, 3), (3, 4), (3, 5)], topm))
    # ---------- arms: shoulder -> elbow -> wrist continuous (sleeve), hand = skin mitten ----------
    sleeve = {'gent': MI['coat'], 'worker': MI['coat'], 'shop': MI['shirt'], 'lady': MI['dress'], 'robe': MI['skin']}[kind]
    for sd in (-1, 1):
        sw, out_, eb = _arms(pose, phase, sd)
        sh = Vector((0.145 * sd * w, 0.0, 1.415))
        dir1 = Vector((math.sin(out_) * sd, -math.sin(sw) * math.cos(out_), -math.cos(sw) * math.cos(out_))).normalized()
        el = sh + dir1 * 0.3 + Vector((0.025 * sd, 0, 0))
        a2 = sw + eb
        dir2 = Vector((math.sin(out_ * 0.6) * sd * 0.5, -math.sin(a2), -math.cos(a2))).normalized()
        if pose == 'read' or (pose == 'carry' and sd < 0): dir2 = Vector((-sd * 0.55, -0.75, 0.15)).normalized()
        wr = el + dir2 * 0.25
        _append(bm, _skin([(sh * k, 0.06 * k * w), (sh.lerp(el, 0.5) * k, 0.05 * k), (el * k, 0.042 * k), (el.lerp(wr, 0.5) * k, 0.04 * k), (wr * k, (0.034 * k, 0.031 * k))], [(0, 1), (1, 2), (2, 3), (3, 4)], sleeve))
        hand = wr + dir2 * 0.075
        thumb = wr + dir2 * 0.035 + Vector((-sd * 0.025, -0.02, 0))
        _append(bm, _skin([(wr * k, 0.03 * k), (hand * k, (0.024 * k, 0.034 * k)), (thumb * k, 0.014 * k)], [(0, 1), (0, 2)], MI['skin'], sub=1))
    # ---------- neck + head (one chain: neck -> chin -> crown), nose ----------
    _append(bm, _skin([(V(0, 0, 1.45), 0.05 * k), (V(0, -0.005, 1.56), 0.045 * k), (V(0, -0.012, 1.64), (0.078 * k, 0.092 * k)),
                       (V(0, -0.005, 1.7), (0.07 * k, 0.08 * k))], [(0, 1), (1, 2), (2, 3)], MI['skin']))
    _ellipsoid(bm, V(0, -0.098, 1.635), (0.014 * k, 0.022 * k, 0.026 * k), MI['skin'], 6, 4)
    _ellipsoid(bm, V(0, 0.015, 1.69), (0.08 * k, 0.085 * k, 0.065 * k), MI['hair'], 12, 8)
    # ---------- clothes (continuous lathe shells) ----------
    L = lambda prof, mi, **kw: _append(bm, _lathe_sub([(z * k, rx * k * w, ry * k * w, dy * k) for z, rx, ry, dy in prof], mi, **kw))
    sway = 0.025 * math.sin(2 * math.pi * phase) if pose in ('walk', 'carry') else 0.0
    if kind == 'gent':   # frock coat: fitted body, skirt to the knee with a back vent, high collar
        L([(1.5, 0.08, 0.075, 0), (1.46, 0.165, 0.115, 0), (1.3, 0.172, 0.125, -0.005), (1.1, 0.15, 0.115, 0), (0.98, 0.165, 0.125, 0),
           (0.78, 0.205, 0.16, sway), (0.52, 0.24, 0.19, 2 * sway)], MI['coat'], n=22, open_back=True)
        L([(1.58, 0.06, 0.062, 0.0), (1.5, 0.095, 0.085, 0.0)], MI['coat'], n=14)
        _ellipsoid(bm, V(0, -0.118, 1.38), (0.045 * k, 0.02 * k, 0.085 * k), MI['shirt'], 8, 6)
        _ellipsoid(bm, V(0, -0.11, 1.47), (0.042 * k, 0.025 * k, 0.025 * k), MI['hat'], 8, 6)
    elif kind == 'worker':
        L([(1.5, 0.08, 0.075, 0), (1.46, 0.165, 0.115, 0), (1.3, 0.172, 0.125, -0.005), (1.1, 0.15, 0.115, 0), (0.86, 0.17, 0.13, sway)], MI['coat'], n=20)
    elif kind == 'shop':
        L([(1.56, 0.055, 0.055, 0.0), (1.48, 0.09, 0.08, 0.0)], MI['shirt'], n=12)
        L([(1.44, 0.16, 0.11, 0), (1.3, 0.168, 0.122, -0.005), (1.08, 0.148, 0.113, 0), (0.98, 0.152, 0.117, 0)], MI['vest'], n=20)
        L([(1.12, 0.155, 0.12, -0.01), (0.8, 0.185, 0.14, -0.02), (0.42, 0.2, 0.15, -0.03)], MI['apron'], n=20)
    elif kind == 'lady':
        L([(1.05, 0.13, 0.1, 0), (0.92, 0.24, 0.2, 0), (0.55, 0.32, 0.28, 0.01), (0.2, 0.36, 0.32, 0.0), (0.04, 0.37, 0.33, 0.0)], MI['dress'], n=24)
        L([(1.52, 0.09, 0.085, 0), (1.42, 0.205, 0.14, 0), (1.2, 0.195, 0.14, -0.01)], MI['shawl'], n=20)
    elif kind == 'robe':
        L([(1.46, 0.16, 0.11, 0), (1.25, 0.17, 0.12, 0), (1.0, 0.16, 0.115, 0), (0.55, 0.21, 0.16, 0.01), (0.08, 0.25, 0.19, 0.0)], MI['robe'], n=22)
    # ---------- hats ----------
    if kind == 'gent':
        _tube(bm, V(0, 0.005, 1.715), V(0, 0.005, 1.728), 0.165 * k, 0.168 * k, MI['hat'], 28)
        _tube(bm, V(0, 0.005, 1.722), V(0, 0.005, 1.935), 0.09 * k, 0.098 * k, MI['hat'], 24)
    elif kind in ('shop', 'worker') and rnd.random() < 0.7:
        _ellipsoid(bm, V(0, 0.0, 1.725), (0.095 * k, 0.105 * k, 0.045 * k), MI['hat'], 14, 7)
        _ellipsoid(bm, V(0, -0.095, 1.71), (0.075 * k, 0.045 * k, 0.01 * k), MI['hat'], 10, 4)
    elif kind == 'lady':
        _ellipsoid(bm, V(0, 0.03, 1.68), (0.098 * k, 0.11 * k, 0.1 * k), MI['shawl'], 14, 8)
        _tube(bm, V(0, -0.05, 1.67), V(0, -0.085, 1.68), 0.105 * k, 0.115 * k, MI['shawl'], 18)
    elif kind == 'robe' and rnd.random() < 0.6:
        _ellipsoid(bm, V(0, 0.03, 1.665), (0.092 * k, 0.1 * k, 0.095 * k), MI['robe'], 12, 8)
    if prop in ('paper', 'card', 'stack'):
        # a newspaper held open in both hands / an ad card in the right hand / a stack under the left arm
        mats.append(_mat('hk2_paper', (0.75, 0.72, 0.64), rough=0.7, sheen=0.2, rim=rim * 0.8)); pmi = len(mats) - 1
        if prop == 'paper': _box(bm, V(0, -0.33, 1.3), (0.42 * k, 0.012 * k, 0.3 * k), pmi, rot=0.25)
        elif prop == 'card': _box(bm, V(0.16, -0.62, 1.38), (0.2 * k, 0.01 * k, 0.14 * k), pmi, rot=0.3)
        else: _box(bm, V(-0.2, -0.18, 1.12), (0.1 * k, 0.24 * k, 0.16 * k), pmi)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob

def sheet(path=None):
    """debug: line-up of all kinds and poses"""
    xs = 0
    for kind in ('gent', 'shop', 'lady', 'worker', 'robe'):
        for pose in ('stand', 'walk', 'offer', 'read'):
            o = make_figure('%s_%s' % (kind, pose), kind, pose=pose, phase=0.25, seed=xs)
            o.location = (xs * 0.7, 0, 0); xs += 1
    return xs
