"""human_real: realistic 1840s figures from Blender Studio's Human Base Meshes (CC0, download.blender.org
demo/asset-bundles/human-base-meshes v1.4.1). Body is rigged here (armature + automatic weights), posed, and dressed
with clothes cut from the body itself (inflated shells, so they follow the pose) + a coat skirt, a bell skirt, hats.
Fold detail = displacement + bump from stretched noise; wool / cotton weave in the shader.

    import human_real as HR
    o = HR.make_real('palmer', kind='gent'|'lady'|'shop', pose='stand'|'walk'|'read'|'offer', phase=0, h=1.8, seed=0)
    -> one object (applied mesh, all parts joined), origin at the feet, facing -Y.
Needs HBM_BLEND env var or the default path below.
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler

_HERE = os.path.dirname(os.path.abspath(__file__))
HBM = os.environ.get('HBM_BLEND') or next((p for p in (os.path.join(_HERE, 'hbm_bodies.blend'), '/home/user/dl/hbm/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend') if os.path.exists(p)), os.path.join(_HERE, 'hbm_bodies.blend'))

# joint landmarks measured on the base meshes (local coords, facing -Y, feet at z=0); male ~1.684 m, female ~1.64
J_M = dict(pelvis=(0, 0.0, 0.93), spine=(0, 0.0, 1.13), chest=(0, 0.0, 1.33), neck=(0, -0.015, 1.47), head=(0, -0.03, 1.56), top=(0, -0.02, 1.684),
           sh=(0.185, 0.0, 1.39), el=(0.30, 0.0, 1.11), wr=(0.37, -0.01, 0.87), ht=(0.42, -0.02, 0.73),
           hip=(0.09, 0.0, 0.92), kn=(0.12, 0.0, 0.49), an=(0.168, 0.055, 0.09), toe=(0.225, -0.12, 0.025))

def _load(name):
    with bpy.data.libraries.load(HBM, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n == name]
    o = dst.objects[0]; bpy.context.scene.collection.objects.link(o)
    o.location = (0, 0, 0); o.parent = None
    o.modifiers.clear()
    return o

def _rig(body, J, sx=1.0):
    arm = bpy.data.armatures.new('rig'); ao = bpy.data.objects.new('rig', arm); bpy.context.scene.collection.objects.link(ao)
    bpy.context.view_layer.objects.active = ao; ao.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.edit_bones
    def B(n, a, b, parent=None, conn=False):
        x = eb.new(n); x.head = Vector(a); x.tail = Vector(b)
        if parent: x.parent = eb[parent]; x.use_connect = conn
        return x
    B('pelvis', J['pelvis'], J['spine']); B('spine', J['spine'], J['chest'], 'pelvis', True); B('chest', J['chest'], J['neck'], 'spine', True)
    B('neck', J['neck'], J['head'], 'chest', True); B('head', J['head'], J['top'], 'neck', True)
    for s, sd in (('L', 1), ('R', -1)):
        f = lambda p: (p[0] * sd, p[1], p[2])
        B('clav.' + s, (0.02 * sd, -0.01, 1.40), f(J['sh']), 'chest')
        B('uarm.' + s, f(J['sh']), f(J['el']), 'clav.' + s, True); B('farm.' + s, f(J['el']), f(J['wr']), 'uarm.' + s, True)
        B('hand.' + s, f(J['wr']), f(J['ht']), 'farm.' + s, True)
        B('thigh.' + s, f(J['hip']), f(J['kn']), 'pelvis'); B('shin.' + s, f(J['kn']), f(J['an']), 'thigh.' + s, True)
        B('foot.' + s, f(J['an']), f(J['toe']), 'shin.' + s, True)
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active = ao
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    return ao

def _aim(ao, name, d):
    """rotate a pose bone (minimal rotation, no twist) so it points along d (armature space)"""
    pb = ao.pose.bones[name]; bpy.context.view_layer.update()
    M = pb.matrix.copy(); cur = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
    q = cur.rotation_difference(Vector(d).normalized())
    R3 = q.to_matrix() @ M.to_3x3()
    N = R3.to_4x4(); N.translation = M.translation
    pb.matrix = N; bpy.context.view_layer.update()

def _pose(ao, pose, phase, rnd=None, stride=1.0):
    rnd = rnd or random.Random(0)
    V = lambda x, y, z: Vector((x, y, z))
    ph = 2 * math.pi * phase
    leg = {}; arm = {}
    for s, sd, off in (('L', 1, 0.0), ('R', -1, math.pi)):
        if pose in ('walk', 'carry', 'run'):
            big = (1.6 if pose == 'run' else 1.0) * stride
            a = math.sin(ph + off); c = math.cos(ph + off)
            hs = 0.42 * big * a; kb = (0.1 + 0.75 * big * max(0.0, c) * (0.4 + 0.6 * max(0.0, -a)))
            leg[s] = (V(0.02 * sd, -math.sin(hs), -math.cos(hs)), V(0.0, -math.sin(hs - kb), -math.cos(hs - kb)))
            sw = -0.38 * big * a
            arm[s] = (V(0.07 * sd, -math.sin(sw), -math.cos(sw)), V(0.08 * sd, -math.sin(sw + 0.35 + (0.8 if pose == 'run' else 0)), -math.cos(sw + 0.35 + (0.8 if pose == 'run' else 0))))
        else:
            lean = 0.04 if s == 'L' else -0.02
            leg[s] = (V(0.03 * sd + lean * 0.3, 0.01 * sd, -1.0), V(0.0, 0.03 if s == 'R' else 0.0, -1.0))
            arm[s] = (V(0.07 * sd, 0.03, -1.0), V(0.03 * sd, -0.18, -1.0))
    if pose == 'read':
        for s, sd in (('L', 1), ('R', -1)):
            arm[s] = (V(0.18 * sd, -0.32, -1.0), V(-0.45 * sd, -0.85, 0.32))
    if pose == 'offer':
        arm['L'] = (V(0.15, -0.95, -0.45), V(0.05, -1.0, -0.05))
    if pose == 'jar':   # both hands up to a jar on the head
        for s, sd in (('L', 1), ('R', -1)):
            arm[s] = (V(0.55 * sd, 0.0, 0.75), V(-0.55 * sd, -0.05, 0.6))
    if pose == 'reach':
        for s, sd in (('L', 1), ('R', -1)):
            arm[s] = (V(0.12 * sd, -0.9, -0.5), V(0.02 * sd, -1.0, -0.1))
    if pose == 'hang':   # up a ladder hanging a sign: left hand up on the bracket, right hand forward on the chain
        arm['L'] = (V(0.06, -0.45, 0.89), V(0.02, -0.55, 0.83))
        arm['R'] = (V(-0.3, -0.92, 0.25), V(-0.25, -0.93, 0.27))
        _aim(ao, 'neck', V(0, -0.1, 1.0)); _aim(ao, 'head', V(-0.15, -0.25, 0.95))
    if pose == 'lookup':
        _aim(ao, 'neck', V(0, 0.12, 1.0)); _aim(ao, 'head', V(0, 0.45, 0.9))
    if pose == 'read':
        _aim(ao, 'neck', V(0, -0.28, 1.0)); _aim(ao, 'head', V(0, -0.35, 0.94))
    for s in ('L', 'R'):
        _aim(ao, 'thigh.' + s, leg[s][0]); _aim(ao, 'shin.' + s, leg[s][1])
        d = leg[s][1]; _aim(ao, 'foot.' + s, V(0.0, -0.95, -0.3) if pose not in ('walk', 'run') else V(0.0, -0.9, -0.3 + 0.4 * max(0.0, -d.y)))
        _aim(ao, 'uarm.' + s, arm[s][0]); _aim(ao, 'farm.' + s, arm[s][1])
        _aim(ao, 'hand.' + s, arm[s][1] + V(0, -0.1, -0.2))

def _mat(name, col, kind='wool', rough=0.8, rim=0.12):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = 0.3 if kind != 'leather' else 0.6
    b.inputs['Sheen Weight'].default_value = 0.6 if kind in ('wool', 'cotton') else 0.0; b.inputs['Sheen Roughness'].default_value = 0.3
    tc = nt.nodes.new('ShaderNodeTexCoord')
    # weave / pores
    wv = nt.nodes.new('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value = 260 if kind != 'skin' else 120; wv.inputs['Detail'].default_value = 3
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    # vertical folds: noise stretched along Z
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (14, 14, 2.5); nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    fo = nt.nodes.new('ShaderNodeTexNoise'); fo.inputs['Scale'].default_value = 1.0; fo.inputs['Detail'].default_value = 4; nt.links.new(mp.outputs[0], fo.inputs['Vector'])
    col_mix = nt.nodes.new('ShaderNodeMixRGB'); col_mix.blend_type = 'MULTIPLY'; col_mix.inputs[0].default_value = 0.35
    col_mix.inputs[1].default_value = (*col, 1); nt.links.new(fo.outputs['Color'], col_mix.inputs[2]); nt.links.new(col_mix.outputs[0], b.inputs['Base Color'])
    bm_ = nt.nodes.new('ShaderNodeBump'); bm_.inputs['Strength'].default_value = 0.35 if kind != 'skin' else 0.1; bm_.inputs['Distance'].default_value = 0.004
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; nt.links.new(wv.outputs['Fac'], ad.inputs[0]); nt.links.new(fo.outputs['Fac'], ad.inputs[1])
    nt.links.new(ad.outputs[0], bm_.inputs['Height']); nt.links.new(bm_.outputs[0], b.inputs['Normal'])
    if kind == 'skin':
        b.inputs['Subsurface Weight'].default_value = 0.2; b.inputs['Subsurface Radius'].default_value = (0.01, 0.004, 0.002)
    last = b.outputs[0]
    if rim > 0:
        lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.1
        pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 4.0; nt.links.new(lw.outputs['Fresnel'], pw.inputs[0])
        sc_ = nt.nodes.new('ShaderNodeMath'); sc_.operation = 'MULTIPLY'; sc_.inputs[1].default_value = rim; nt.links.new(pw.outputs[0], sc_.inputs[0])
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (1.0, 0.62, 0.32, 1); nt.links.new(sc_.outputs[0], e.inputs['Strength'])
        a2 = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(last, a2.inputs[0]); nt.links.new(e.outputs[0], a2.inputs[1]); last = a2.outputs[0]
    nt.links.new(last, out.inputs[0]); return m

def _fold_tex(name, scale=(0.08, 0.08, 0.5)):
    t = bpy.data.textures.get(name) or bpy.data.textures.new(name, 'CLOUDS')
    t.noise_scale = 0.06; t.noise_depth = 3
    return t

def _shell(body, name, keep, offset, mat, folds=0.0, fold_scale=0.06, smooth=0):
    """copy the posed body, keep vertices where keep(co, groups) is True, push out along normals"""
    o = body.copy(); o.data = body.data.copy(); o.name = name; bpy.context.scene.collection.objects.link(o)
    me = o.data; gi = {g.index: g.name for g in o.vertex_groups}
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    dl = bm.verts.layers.deform.active
    kill = []
    for v in bm.verts:
        groups = {gi[k]: w for k, w in v[dl].items()} if dl else {}
        if not keep(v.co, groups): kill.append(v)
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(me); bm.free()
    me.materials.clear(); me.materials.append(mat)
    d = o.modifiers.new('push', 'DISPLACE'); d.direction = 'NORMAL'; d.strength = offset; d.mid_level = 0.0
    if smooth == -1:
        sm = o.modifiers.new('lsm', 'LAPLACIANSMOOTH'); sm.lambda_factor = 3.0; sm.iterations = 30; sm.use_volume_preserve = True
    elif smooth:
        sm = o.modifiers.new('sm', 'SMOOTH'); sm.factor = 1.0; sm.iterations = smooth
    if folds > 0:
        f = o.modifiers.new('folds', 'DISPLACE'); f.direction = 'NORMAL'; f.strength = folds; f.texture = _fold_tex('folds_' + name); f.texture_coords = 'OBJECT'
        _fold_tex('folds_' + name).noise_scale = fold_scale
    # armature modifier must come first so shells follow the pose
    for m_ in list(o.modifiers):
        if m_.type == 'ARMATURE': o.modifiers.move(list(o.modifiers).index(m_), 0)
    s = o.modifiers.new('sol', 'SOLIDIFY'); s.thickness = 0.004; s.offset = 1.0
    return o

def _lathe_obj(name, profile, mat, n=32, vent=False, parent_rig=None, bone=None, folds=0.0, pleat=0.035):
    bm = bmesh.new(); rings = []
    z0, z1 = profile[0][0], profile[-1][0]
    for z, rx, ry, dy in profile:
        t = (z0 - z) / max(1e-6, z0 - z1)   # 0 at the waist, 1 at the hem: pleats grow toward the hem
        pl = lambda i: 1.0 + pleat * t * (math.sin(2 * math.pi * i * (n // 6) / n) + 0.4 * math.sin(2 * math.pi * i * (n // 4) / n + 1.3))
        rings.append([bm.verts.new((rx * pl(i) * math.sin(2 * math.pi * i / n), dy - ry * pl(i) * math.cos(2 * math.pi * i / n), z)) for i in range(n)])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            if vent and r1 is rings[-1] and i in (n // 2 - 1, n // 2): continue
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    ss = o.modifiers.new('ss', 'SUBSURF'); ss.levels = 2; ss.render_levels = 2
    if folds:
        f = o.modifiers.new('folds', 'DISPLACE'); f.direction = 'NORMAL'; f.strength = folds; t = _fold_tex('lf_' + name); t.noise_scale = 0.05; f.texture = t; f.texture_coords = 'OBJECT'
    so = o.modifiers.new('so', 'SOLIDIFY'); so.thickness = 0.006
    if parent_rig:
        o.parent = parent_rig; o.parent_type = 'BONE'; o.parent_bone = bone
        bb = parent_rig.data.bones[bone]
        o.matrix_parent_inverse = (parent_rig.matrix_world @ Matrix.Translation(bb.tail_local) @ bb.matrix_local.to_3x3().to_4x4()).inverted()
    return o

def _cyl(name, z0, z1, r0, r1, mat, y=0.0, n=40):
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r0, radius2=r1, depth=z1 - z0, location=(0, y, (z0 + z1) / 2))
    o = bpy.context.active_object; o.name = name; bpy.ops.object.shade_smooth(); o.data.materials.append(mat)
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = 0.004; bv.segments = 2
    return o

def _bake(objs, name):
    """evaluate every part (pose + modifiers) into one joined static mesh"""
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mats = []
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        me.transform(o.matrix_world)
        remap = []
        for m in me.materials:
            if m not in mats: mats.append(m)
            remap.append(mats.index(m))
        tmp = bmesh.new(); tmp.from_mesh(me)
        for f in tmp.faces: f.material_index = remap[f.material_index] if remap else 0
        tmp.verts.ensure_lookup_table(); vm = [bm.verts.new(v.co) for v in tmp.verts]
        for f in tmp.faces:
            try:
                nf = bm.faces.new([vm[v.index] for v in f.verts]); nf.material_index = f.material_index; nf.smooth = f.smooth
            except ValueError: pass
        tmp.free(); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    out = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(out)
    return out


def _boot(ao, s, mat, lady=False):
    """leather boot built around the posed shin/foot bones (skin modifier), hides the bare foot"""
    W = ao.matrix_world; sh = ao.pose.bones['shin.' + s]; ft = ao.pose.bones['foot.' + s]
    kn = W @ sh.head; an = W @ sh.tail; toe = W @ ft.tail
    up = (kn - an).normalized(); fwd = (toe - an); fwd.z = 0; fwd = fwd.normalized()
    top = an + up * (0.1 if lady else 0.2)
    heel = an - fwd * 0.045 - Vector((0, 0, 0.055))
    ball = an + fwd * 0.12 - Vector((0, 0, 0.058)); tip = an + fwd * 0.2 - Vector((0, 0, 0.068))
    heel = an - fwd * 0.06 - Vector((0, 0, 0.06))
    k = 0.85 if not lady else 1.0
    pts = [(top, 0.058 * k), (an, 0.058 * k), (heel, (0.052 * k, 0.047)), (ball, (0.055 * k, 0.04)), (tip, (0.034, 0.028))]
    me = bpy.data.meshes.new('boot'); me.from_pydata([tuple(p[0]) for p in pts], [(0, 1), (1, 2), (1, 3), (3, 4)], []); me.update()
    o = bpy.data.objects.new('boot_' + s, me); bpy.context.scene.collection.objects.link(o)
    o.modifiers.new('sk', 'SKIN')
    for i, (co, r) in enumerate(pts):
        rr = r if isinstance(r, tuple) else (r, r); me.skin_vertices[0].data[i].radius = rr
    me.skin_vertices[0].data[0].use_root = True
    ss = o.modifiers.new('ss', 'SUBSURF'); ss.levels = 2; ss.render_levels = 2
    me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    return o

def make_real(name='real', kind='gent', pose='stand', phase=0.0, h=1.8, seed=0, cols=None, rim=0.12, keep_parts=False, build=None, beard=False):
    rnd = random.Random(seed)
    src = 'GEO-body_female_realistic' if kind == 'lady' else 'GEO-body_male_realistic'
    body = _load(src); H0 = body.dimensions.z
    bw = build if build else rnd.uniform(0.88, 1.02)
    for v in body.data.vertices:
        v.co.y *= 0.5 + 0.5 * bw
        if abs(v.co.x) < 0.2 or v.co.z < 1.0: v.co.x *= bw
        else: v.co.x = math.copysign(0.2 * bw + (abs(v.co.x) - 0.2), v.co.x)
    J = J_M if kind != 'lady' else {k: (v[0] * 0.95, v[1], v[2] * 1.64 / 1.684) for k, v in J_M.items()}
    J = {k: ((v[0] * bw if abs(v[0]) < 0.2 or v[2] < 1.0 else math.copysign(0.2 * bw + abs(v[0]) - 0.2, v[0])), v[1] * (0.5 + 0.5 * bw), v[2]) for k, v in J.items()}
    C = dict(coat=rnd.choice([(0.03, 0.028, 0.03), (0.05, 0.035, 0.028), (0.03, 0.04, 0.055), (0.06, 0.05, 0.04)]),
             trous=rnd.choice([(0.12, 0.10, 0.08), (0.05, 0.05, 0.055), (0.18, 0.15, 0.11)]),
             skin=rnd.choice([(0.55, 0.36, 0.26), (0.42, 0.26, 0.17), (0.62, 0.45, 0.35)]), shirt=(0.62, 0.6, 0.55),
             vest=rnd.choice([(0.2, 0.06, 0.04), (0.1, 0.1, 0.07), (0.22, 0.17, 0.09)]), hat=(0.012, 0.012, 0.014), boot=(0.02, 0.015, 0.012),
             dress=rnd.choice([(0.14, 0.04, 0.05), (0.05, 0.08, 0.12), (0.25, 0.19, 0.11), (0.08, 0.1, 0.07)]),
             shawl=rnd.choice([(0.32, 0.26, 0.17), (0.1, 0.07, 0.06), (0.28, 0.11, 0.07)]), apron=(0.5, 0.47, 0.4), hair=(0.03, 0.02, 0.015),
             linen=rnd.choice([(0.66, 0.6, 0.48), (0.55, 0.42, 0.22), (0.6, 0.55, 0.45)]), jar=(0.32, 0.16, 0.08))
    if kind == 'robe': C['skin'] = rnd.choice([(0.22, 0.12, 0.07), (0.3, 0.17, 0.1), (0.18, 0.1, 0.06)])
    if cols: C.update(cols)
    M = {k: _mat('hr_%s_%s' % (k, '%.2f%.2f%.2f' % v), v, kind=('skin' if k == 'skin' else 'leather' if k in ('boot', 'hat') else 'wool'),
                 rough=(0.45 if k in ('boot',) else 0.55 if k == 'skin' else 0.8), rim=rim * (0.5 if k == 'skin' else 1.0)) for k, v in C.items()}
    body.data.materials.clear(); body.data.materials.append(M['skin'])
    ao = _rig(body, J)
    longr = kind == 'robe' and pose not in ('walk', 'run', 'carry', 'jar') and (seed % 2 == 0)
    _pose(ao, pose, phase, rnd, stride=0.55 if kind == 'lady' else 1.0)
    bpy.context.view_layer.update()
    parts = [body]
    G = lambda g, n: g.get(n, 0.0)
    hand = lambda g: G(g, 'hand.L') + G(g, 'hand.R')
    head = lambda g: G(g, 'head') + 0.6 * G(g, 'neck')
    if kind in ('gent', 'shop', 'modern'):
        parts.append(_shell(body, name + '_trous', lambda c, g: 0.1 < c.z < 1.0 and hand(g) < 0.3 and head(g) < 0.3 and abs(c.x) < 0.26, 0.009 if kind != 'shop' else 0.014, M['trous'], folds=0.006, smooth=6))
        parts.append(_shell(body, name + '_shirt', (lambda c, g: 1.28 < c.z < 1.47 and c.y < -0.04 and abs(c.x) < 0.07 and G(g, 'head') < 0.1 and G(g, 'neck') < 0.3) if kind in ('gent', 'modern') else (lambda c, g: 0.95 < c.z < 1.49 and hand(g) < 0.5 and G(g, 'head') < 0.05 and G(g, 'neck') < 0.4), 0.012, M['shirt']))
    if kind == 'gent':
        parts.append(_shell(body, name + '_coat', lambda c, g: 0.9 < c.z < 1.53 and hand(g) < 0.15 and G(g, 'head') < 0.1 and (G(g, 'farm.L') + G(g, 'farm.R') < 0.9 or c.z > 0.0) and (G(g, 'neck') < 0.5),
                            0.017, M['coat'], folds=0.007, smooth=4))
        parts.append(_lathe_obj(name + '_skirt', [(0.99, 0.155, 0.115, 0.005), (0.85, 0.18, 0.14, 0.0), (0.66, 0.2, 0.155, 0.006), (0.36, 0.225, 0.18, 0.016)],
                                M['coat'], vent=True, parent_rig=ao, bone='pelvis', folds=0.01))
        parts.append(_shell(body, name + '_collar', lambda c, g: 1.44 < c.z < 1.56 and G(g, 'head') < 0.35 and c.y > -0.06, 0.03, M['coat'], smooth=3))
    if kind == 'modern':   # long wool overcoat to the knee, no hat
        parts.append(_shell(body, name + '_coat', lambda c, g: 0.9 < c.z < 1.53 and hand(g) < 0.15 and G(g, 'head') < 0.1 and G(g, 'neck') < 0.5, 0.02, M['coat'], folds=0.008, smooth=4))
        parts.append(_lathe_obj(name + '_skirt', [(0.99, 0.16, 0.12, 0.0), (0.8, 0.19, 0.145, 0.0), (0.6, 0.21, 0.16, 0.006), (0.45, 0.22, 0.17, 0.012)], M['coat'], vent=True, parent_rig=ao, bone='pelvis', folds=0.01))
        parts.append(_shell(body, name + '_collar', lambda c, g: 1.42 < c.z < 1.55 and G(g, 'head') < 0.35, 0.035, M['coat'], smooth=3))
    if kind == 'robe':    # linen robe (ankle) or kilt (knee), bare arms; optional head cloth; optional jar on the head
        if longr: parts.append(_shell(body, name + '_top', lambda c, g: 0.95 < c.z < 1.42 and (G(g, 'uarm.L') + G(g, 'uarm.R') + G(g, 'farm.L') + G(g, 'farm.R') + hand(g)) < 0.3 and abs(c.x) < 0.2, 0.01, M['linen'], folds=0.006, smooth=3))
        parts.append(_lathe_obj(name + '_robe', [(1.03, 0.16, 0.125, 0.0), (0.9, 0.19, 0.15, 0.0), (0.72, 0.2, 0.16, 0.004)] + ([(0.35, 0.205, 0.165, 0.008), (0.06, 0.22, 0.175, 0.01)] if longr else [(0.55, 0.208, 0.165, 0.012)]),
                                M['linen'], n=48, parent_rig=ao, bone='pelvis', folds=0.012, pleat=0.05))
    if kind == 'shop':
        parts.append(_shell(body, name + '_vest', lambda c, g: 1.12 < c.z < 1.46 and (G(g, 'uarm.L') + G(g, 'uarm.R')) < 0.2 and hand(g) < 0.05 and head(g) < 0.15, 0.026, M['vest'], folds=0.003, smooth=10))
        parts.append(_lathe_obj(name + '_apron', [(1.13, 0.175, 0.14, -0.01), (0.95, 0.2, 0.165, -0.015), (0.8, 0.21, 0.17, -0.02), (0.42, 0.22, 0.18, -0.03)], M['apron'], parent_rig=ao, bone='pelvis', folds=0.008))
    if kind == 'lady':
        parts.append(_shell(body, name + '_bodice', lambda c, g: 0.9 < c.z < 1.5 and hand(g) < 0.4 and head(g) < 0.3, 0.016, M['dress'], folds=0.004, smooth=10))
        parts.append(_lathe_obj(name + '_skirt', [(1.0, 0.13, 0.1, 0.0), (0.88, 0.25, 0.21, 0.0), (0.5, 0.33, 0.29, 0.01), (0.2, 0.37, 0.33, 0.0), (0.02, 0.38, 0.34, 0.0)],
                                M['dress'], n=40, parent_rig=ao, bone='pelvis', folds=0.02))
        parts.append(_shell(body, name + '_shawl', lambda c, g: 1.22 < c.z < 1.47 and head(g) < 0.3 and hand(g) < 0.1, 0.03, M['shawl'], folds=0.01))
    if kind != 'robe': parts += [_boot(ao, 'L', M['boot'], kind == 'lady'), _boot(ao, 'R', M['boot'], kind == 'lady')]
    # hair (cap from the head) + hats
    parts.append(_shell(body, name + '_hair', lambda c, g: G(g, 'head') > 0.6 and (c.z > J['head'][2] + 0.06 or c.y > J['head'][1] + 0.02) and c.z > J['head'][2] - 0.04, 0.006, M['hair']))
    if beard:   # full beard + sideburns (1840s), from the posed head
        hz_, hy_ = J['head'][2], J['head'][1]
        parts.append(_shell(body, name + '_beard', lambda c, g: G(g, 'head') + G(g, 'neck') > 0.5 and ((hz_ - 0.085 < c.z < hz_ - 0.022 and c.y < hy_ - 0.02) or (abs(c.x) > 0.058 and hz_ - 0.05 < c.z < hz_ + 0.055 and hy_ - 0.075 < c.y < hy_ - 0.01)),
                            0.009, M['hair'], smooth=4))
    hd = ao.pose.bones['head']; hm = ao.matrix_world @ hd.matrix
    if kind == 'gent':
        brim = _cyl(name + '_brim', 0.0, 0.012, 0.16, 0.16, M['hat']); crown = _cyl(name + '_crown', 0.0, 0.2, 0.092, 0.099, M['hat'])
        for o, z in ((brim, 0.092), (crown, 0.19)):
            o.matrix_world = hm @ Matrix.Translation((0, z + 0.0, 0.0)) @ Matrix.Rotation(math.radians(-90), 4, 'X') @ Matrix.Rotation(0, 4, 'Z') @ Matrix.Translation(-Vector(o.location)) @ o.matrix_world
        parts += [brim, crown]
    elif kind == 'shop' and rnd.random() < 0.7:
        cap = _cyl(name + '_cap', 0.0, 0.05, 0.1, 0.095, M['hat'])
        cap.matrix_world = hm @ Matrix.Translation((0, 0.095, -0.01)) @ Matrix.Rotation(math.radians(-90), 4, 'X') @ Matrix.Translation(-Vector(cap.location)) @ cap.matrix_world
        parts.append(cap)
    if pose == 'jar':
        jar = _lathe_obj(name + '_jar', [(0.36, 0.045, 0.045, 0), (0.33, 0.05, 0.05, 0), (0.3, 0.06, 0.06, 0), (0.2, 0.14, 0.14, 0), (0.08, 0.15, 0.15, 0), (0.0, 0.07, 0.07, 0)], M['jar'], n=28)
        jar.matrix_world = hm @ Matrix.Translation((0, 0.13, 0.0)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
        parts.append(jar)
    if kind == 'lady':
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, segments=20, ring_count=12); bun = bpy.context.active_object; bpy.ops.object.shade_smooth()
        bun.data.materials.append(M['hair']); bun.matrix_world = hm @ Matrix.Translation((0, 0.08, 0.075))
        parts.append(bun)
    if pose in ('read', 'offer'):
        hl = ao.matrix_world @ ao.pose.bones['hand.L'].tail; hr = ao.matrix_world @ ao.pose.bones['hand.R'].tail
        pm = _mat('hr_paper', (0.78, 0.75, 0.66), kind='cotton', rough=0.7, rim=rim)
        if pose == 'read':
            c = (hl + hr) / 2 + Vector((0, -0.03, 0.08)); wdt = max((hl - hr).length + 0.12, 0.45)
            bpy.ops.mesh.primitive_plane_add(size=1); pp = bpy.context.active_object; pp.scale = (wdt, 0.34, 1)
            pp.location = c; pp.rotation_euler = (math.radians(70), 0, 0)
            bd = pp.modifiers.new('bend', 'SIMPLE_DEFORM'); bd.deform_method = 'BEND'; bd.angle = math.radians(35); bd.deform_axis = 'Y'
        else:
            bpy.ops.mesh.primitive_plane_add(size=1); pp = bpy.context.active_object; pp.scale = (0.2, 0.14, 1)
            pp.location = hl + Vector((0, -0.05, 0.04)); pp.rotation_euler = (math.radians(80), 0, 0)
        pp.data.materials.append(pm); so = pp.modifiers.new('so', 'SOLIDIFY'); so.thickness = 0.004
        parts.append(pp)
    bpy.context.view_layer.update()
    out = _bake(parts, name)
    s = h / H0; out.scale = (s, s, s)
    bpy.context.view_layer.update()
    if not keep_parts:
        for o in parts + [ao]:
            bpy.data.objects.remove(o, do_unlink=True)
    return out


# ---- ready-made helpers for the scene threads ----
def hero_builder(name='hero', h=1.8):
    """page_set.HERO_BUILDER hook: 1840s top-hat gent reading a paper; origin at the feet, facing -Y (turn 180 deg to see his back)"""
    return make_real(name, 'gent', 'read', h=h, seed=3, rim=0.3, build=0.93)

READER_MIX = [('gent', 'read'), ('gent', 'stand'), ('shop', 'read'), ('lady', 'read'), ('gent', 'read'), ('lady', 'stand'), ('shop', 'stand'), ('gent', 'lookup')]

def make_readers(n=8, seed=0, h=1.8, prefix='rd'):
    """n mid-distance 1840s readers, varied kind / pose / height / build; returns objects at the origin (place + rotate them yourself)"""
    rnd = random.Random(seed); out = []
    for i in range(n):
        kind, pose = READER_MIX[(i + seed) % len(READER_MIX)]
        hh = h * rnd.uniform(0.93, 1.06) * (0.92 if kind == 'lady' else 1.0)
        out.append(make_real('%s%d' % (prefix, i), kind, pose, h=hh, seed=seed * 31 + i, build=rnd.uniform(0.86, 1.03)))
    return out

def make_egypt(name, pose='stand', phase=0.0, seed=0, h=1.75):
    """Egypt worker: linen kilt (or ankle robe when standing / reading, even seeds), bare arms, dark skin.
    poses: stand, walk, run (phase 0-1, use 8 phases k/8), jar (jar on the head), read, reach"""
    return make_real(name, 'robe', pose, phase=phase, h=h, seed=seed)

def make_modern(name, pose='lookup', seed=0, h=1.8):
    """modern man in a long wool overcoat, no hat; 'lookup' = head tilted up (seen from behind for Times Square)"""
    return make_real(name, 'modern', pose, h=h, seed=seed)
