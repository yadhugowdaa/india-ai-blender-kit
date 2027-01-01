"""Reusable stylised human figures for Blender (no downloads, no licences).
Skin-modifier skeleton -> Subsurf -> applied mesh. Body + clothes are separate
material slots (skin / top / trousers / shoes / hair) so crowds get colour variety.

make_person(name, h=1.75, build=1.0, pose='stand'|'walk'|'raise', phase=0..1,
            coat=0.0..1.0 (0 = shirt, 1 = knee-length coat), skirt=False, seed=0)
make_crowd_variants(n) -> list of objects in a hidden collection 'people'
"""
import bpy, bmesh, math, random

PALETTE_TOP = [(0.10, 0.12, 0.16), (0.32, 0.12, 0.10), (0.42, 0.36, 0.28), (0.14, 0.20, 0.30),
               (0.45, 0.40, 0.36), (0.20, 0.24, 0.16), (0.50, 0.30, 0.14), (0.06, 0.06, 0.07)]
PALETTE_LEG = [(0.05, 0.05, 0.06), (0.12, 0.13, 0.17), (0.25, 0.22, 0.18), (0.18, 0.19, 0.22)]
SKIN = [(0.42, 0.25, 0.16), (0.55, 0.36, 0.25), (0.30, 0.18, 0.11), (0.62, 0.45, 0.34)]
HAIR = [(0.02, 0.015, 0.01), (0.10, 0.06, 0.03), (0.25, 0.22, 0.20)]


def _mat(name, col, rough=0.7, sheen=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = 0.3
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen
    return m


def _limb(sd, pose, phase):
    """returns (hip_swing, knee_bend, arm_swing, elbow_bend) radians for a side"""
    if pose == 'walk':
        s = math.sin(2 * math.pi * phase + (0 if sd > 0 else math.pi))
        return 0.38 * s, 0.25 + 0.35 * max(0, -s), -0.45 * s, 0.25 + 0.15 * max(0, s)
    if pose == 'read':
        return 0.0, 0.03, 0.42, -1.45
    if pose == 'raise':
        return 0.0, 0.03, (-2.6 if sd > 0 else 0.1), (0.25 if sd > 0 else 0.15)
    return 0.0, 0.02, 0.04, 0.12


def make_person(name='person', h=1.75, build=1.0, pose='stand', phase=0.0, coat=0.0, skirt=False, seed=0,
                apply=True, colours=None):
    rnd = random.Random(seed)
    k = h / 1.75
    bm = bmesh.new()
    V = {}
    R = {}

    def jv(n, x, y, z, r, rr=None):
        V[n] = bm.verts.new((x * k, y * k, z * k)); R[n] = (r * k, (rr if rr else r * 0.8) * k)

    w = build
    jv('pelvis', 0, 0, 0.98, 0.14 * w, 0.11 * w)
    jv('waist', 0, 0.0, 1.10, 0.13 * w, 0.10 * w)
    jv('chest', 0, 0.01, 1.30, 0.155 * w, 0.115 * w)
    jv('neck', 0, 0.0, 1.50, 0.05, 0.05)
    jv('head', 0, -0.01, 1.62, 0.088, 0.10)
    jv('crown', 0, 0.0, 1.71, 0.075, 0.08)
    for sd in (-1, 1):
        hs, kb, asw, eb = _limb(sd, pose, phase)
        # leg chain in the y-z plane (y = forward)
        hip = (0.085 * sd * w, 0, 0.93)
        thigh = 0.45; shin = 0.43
        kx = hip[0] + 0.01 * sd
        ky = hip[1] - thigh * math.sin(hs)
        kz = hip[2] - thigh * math.cos(hs)
        ay = ky - shin * math.sin(hs - kb)
        az = kz - shin * math.cos(hs - kb)
        jv('hip%d' % sd, *hip, 0.085 * w, 0.08 * w)
        jv('knee%d' % sd, kx, ky, kz, 0.058, 0.055)
        jv('ank%d' % sd, kx + 0.005 * sd, ay, az, 0.042, 0.04)
        jv('toe%d' % sd, kx + 0.01 * sd, ay - 0.15, az - 0.04, 0.045, 0.035)
        # arm chain
        sh = (0.185 * sd * w, 0.0, 1.42)
        up = 0.30; fo = 0.27
        ex = sh[0] + 0.035 * sd
        ey = sh[1] - up * math.sin(asw)
        ez = sh[2] - up * math.cos(asw)
        wy = ey - fo * math.sin(asw - eb)
        wz = ez - fo * math.cos(asw - eb)
        jv('sh%d' % sd, *sh, 0.06 * w, 0.055 * w)
        jv('elb%d' % sd, ex, ey, ez, 0.045, 0.042)
        jv('wr%d' % sd, ex + 0.01 * sd, wy, wz, 0.035, 0.03)
        jv('hand%d' % sd, ex + 0.012 * sd, wy - 0.03 * math.sin(asw - eb), wz - 0.08 * math.cos(asw - eb), 0.042, 0.022)
    E = [('pelvis', 'waist'), ('waist', 'chest'), ('chest', 'neck'), ('neck', 'head'), ('head', 'crown')]
    for sd in (-1, 1):
        E += [('pelvis', 'hip%d' % sd), ('hip%d' % sd, 'knee%d' % sd), ('knee%d' % sd, 'ank%d' % sd),
              ('ank%d' % sd, 'toe%d' % sd), ('chest', 'sh%d' % sd), ('sh%d' % sd, 'elb%d' % sd),
              ('elb%d' % sd, 'wr%d' % sd), ('wr%d' % sd, 'hand%d' % sd)]
    for a, b in E:
        bm.edges.new((V[a], V[b]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.modifiers.new('skin', 'SKIN')
    names = list(V.keys())
    for i, n in enumerate(names):
        me.skin_vertices[0].data[i].radius = R[n]
    me.skin_vertices[0].data[names.index('pelvis')].use_root = True
    sub = ob.modifiers.new('sub', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    if not apply:
        return ob
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear(); old = ob.data; ob.data = me2; bpy.data.meshes.remove(old)
    me2.name = name
    # material zones by height (in local units of k)
    c = colours or {}
    top = c.get('top', rnd.choice(PALETTE_TOP)); leg = c.get('leg', rnd.choice(PALETTE_LEG))
    skin = c.get('skin', rnd.choice(SKIN)); hair = c.get('hair', rnd.choice(HAIR))
    mats = [_mat('skin_%d' % SKIN.index(skin) if skin in SKIN else 'skin_c', skin, 0.55),
            _mat('top_%s' % str(top), top, 0.8, 0.3), _mat('leg_%s' % str(leg), leg, 0.75, 0.2),
            _mat('shoe', (0.03, 0.025, 0.02), 0.4), _mat('hair_%s' % str(hair), hair, 0.6)]
    for m in mats: me2.materials.append(m)
    coat_bottom = 0.95 - 0.45 * coat  # top garment reaches down to here
    for p in me2.polygons:
        z = p.center.z / k; x = abs(p.center.x / k)
        if z > 1.52:
            p.material_index = 4 if (z > 1.63 and p.center.y / k > -0.06) or z > 1.69 else 0
        elif z > 1.47:
            p.material_index = 0
        elif x > 0.2 and z < 1.0 and z > 0.75 and (pose != 'raise'):
            p.material_index = 0  # hands
        elif z > coat_bottom:
            p.material_index = 1
        elif z < 0.12:
            p.material_index = 3
        else:
            p.material_index = 2
        p.use_smooth = True
    if coat > 0.3 or skirt:
        # flare the lower garment a little so it reads as a coat/skirt, not legs
        for v in me2.vertices:
            z = v.co.z / k
            if coat_bottom < z < 0.98:
                f = (0.98 - z) / max(0.98 - coat_bottom, 0.01)
                v.co.x *= 1 + 0.25 * f
                v.co.y *= 1 + 0.15 * f
    return ob


def make_crowd_variants(n=16, seed=1, hidden=True):
    col = bpy.data.collections.get('people') or bpy.data.collections.new('people')
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        pose = rnd.choice(['walk', 'walk', 'stand', 'walk', 'raise'] if i % 5 else ['stand'])
        o = make_person('p%02d' % i, h=rnd.uniform(1.6, 1.88), build=rnd.uniform(0.9, 1.15), pose=pose,
                        phase=rnd.random(), coat=rnd.choice([0, 0, 0.5, 1.0]), seed=seed * 100 + i)
        for c in o.users_collection: c.objects.unlink(o)
        col.objects.link(o)
        out.append(o)
    if hidden:
        col.hide_render = False
        lc = bpy.context.view_layer.layer_collection.children.get(col.name)
        if lc: lc.exclude = True
    return col, out
