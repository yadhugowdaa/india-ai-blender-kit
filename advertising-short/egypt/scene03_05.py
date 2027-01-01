# Ad Short, scenes 3-5 (global frames 187-750, 6.2-25.0 s): Egypt street at dawn.
# 03 (187-450) street rises from the sand under the coin-sun, empty rope, slave runs over the curve,
#    papyrus notice unrolls, gold coin lands on it.  04 (451-621) loom line glows, only the weaver's shop
#    turns warm, red cloth unrolls down the street, camera cranes to ~12 m.  05 (622-750) copies of the
#    notice on every wall, a gold thread from each reader's copy to the shop door; camera ~35 deg down.
# Render any range:  FA=187 FB=260 RES=100 SPP=16 OUT=frames/ blender -b -P scene03_05.py   (laptop: GPU=OPTIX)
# Other scenes can reuse the set:  import scene03_05 as E; E.build(sc) (set env NOCAM=1 NORENDER=1 to skip camera/render)
import sys, os, math, random
import bpy, bmesh
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit30 as K
import adkit as A
import human_kit as HK

R = float(os.environ.get('PR', '120'))          # planet radius: must equal scene 02's
def hz(x, y): return math.sqrt(max(R * R - x * x - y * y, 0)) - R
def upv(x, y): return Vector((x, y, hz(x, y) + R)).normalized()
def frame_at(x, y, yaw=0.0):
    """4x4 matrix: origin on the ground at (x,y), z = local up, y ~ world +y, rotated by yaw about up"""
    u = upv(x, y); ay = (Vector((0, 1, 0)) - u * u.y).normalized(); ax = ay.cross(u).normalized()
    m = Matrix((ax, ay, u)).transposed().to_4x4()
    m = m @ Matrix.Rotation(yaw, 4, 'Z')
    m.translation = Vector((x, y, hz(x, y))); return m

def mat_principled(name, col, rough=0.8, spec=0.3, sheen=0.0, emit=None, emit_s=0.0):
    m, nt, out = K.node_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    if sheen: b.inputs['Sheen Weight'].default_value = sheen
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = emit_s
    nt.links.new(b.outputs[0], out.inputs[0]); return m, b

def mud_mat(name, c1, c2):
    """weathered mud-brick plaster: blotchy ochre, damp/dirty base band, fine hair cracks, patches of
    exposed brick, lumpy bump. Object coords (house origin = shop-front foot)."""
    m, nt, out = K.node_mat(name)
    L = nt.links.new
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); tc = nt.nodes.new('ShaderNodeTexCoord')
    n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 0.9; n1.inputs['Detail'].default_value = 7; n1.inputs['Roughness'].default_value = 0.62
    L(tc.outputs['Object'], n1.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); L(n1.outputs['Fac'], cr.inputs[0])
    cr.color_ramp.elements[0].position = 0.38; cr.color_ramp.elements[0].color = (*c1, 1)
    cr.color_ramp.elements[1].position = 0.66; cr.color_ramp.elements[1].color = (*c2, 1)
    # exposed brick where plaster fell off
    br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 2.2; br.inputs['Mortar Size'].default_value = 0.025
    br.inputs['Color1'].default_value = (c1[0] * 0.8, c1[1] * 0.7, c1[2] * 0.6, 1); br.inputs['Color2'].default_value = (c1[0] * 0.65, c1[1] * 0.55, c1[2] * 0.5, 1)
    br.inputs['Mortar'].default_value = (*c2, 1); br.offset = 0.5
    bsep = nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], bsep.inputs[0])
    bcmb = nt.nodes.new('ShaderNodeCombineXYZ'); L(bsep.outputs['Y'], bcmb.inputs[0]); L(bsep.outputs['Z'], bcmb.inputs[1])
    L(bcmb.outputs[0], br.inputs['Vector'])
    pn = nt.nodes.new('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value = 1.6; pn.inputs['Detail'].default_value = 8; pn.inputs['Roughness'].default_value = 0.7
    L(tc.outputs['Object'], pn.inputs['Vector'])
    pm = nt.nodes.new('ShaderNodeMapRange'); pm.inputs['From Min'].default_value = 0.60; pm.inputs['From Max'].default_value = 0.63
    L(pn.outputs['Fac'], pm.inputs['Value'])
    c_a = nt.nodes.new('ShaderNodeMixRGB'); L(pm.outputs[0], c_a.inputs[0]); L(cr.outputs[0], c_a.inputs[1]); L(br.outputs['Color'], c_a.inputs[2])
    # cracks: voronoi edges on warped coords, only in some patches
    wn = nt.nodes.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 3.0; L(tc.outputs['Object'], wn.inputs['Vector'])
    wadd = nt.nodes.new('ShaderNodeVectorMath'); wadd.operation = 'MULTIPLY_ADD'; wadd.inputs[1].default_value = (0.25, 0.25, 0.25)
    L(wn.outputs['Color'], wadd.inputs[0]); L(tc.outputs['Object'], wadd.inputs[2])
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 5.5
    L(wadd.outputs[0], vo.inputs['Vector'])
    ck = nt.nodes.new('ShaderNodeMapRange'); ck.inputs['From Min'].default_value = 0.0; ck.inputs['From Max'].default_value = 0.012
    ck.inputs['To Min'].default_value = 1.0; ck.inputs['To Max'].default_value = 0.0; L(vo.outputs['Distance'], ck.inputs['Value'])
    cmk = nt.nodes.new('ShaderNodeTexNoise'); cmk.inputs['Scale'].default_value = 0.7; L(tc.outputs['Object'], cmk.inputs['Vector'])
    cmr = nt.nodes.new('ShaderNodeMapRange'); cmr.inputs['From Min'].default_value = 0.56; cmr.inputs['From Max'].default_value = 0.64
    L(cmk.outputs['Fac'], cmr.inputs['Value'])
    crk = nt.nodes.new('ShaderNodeMath'); crk.operation = 'MULTIPLY'; L(ck.outputs[0], crk.inputs[0]); L(cmr.outputs[0], crk.inputs[1])
    c_b = nt.nodes.new('ShaderNodeMixRGB'); c_b.blend_type = 'MULTIPLY'; L(crk.outputs[0], c_b.inputs[0]); L(c_a.outputs[0], c_b.inputs[1])
    c_b.inputs[2].default_value = (0.25, 0.18, 0.12, 1)
    # damp, dirty base band (height in object z) + soot darkening high up near doors
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sep.inputs[0])
    bnz = nt.nodes.new('ShaderNodeTexNoise'); bnz.inputs['Scale'].default_value = 2.5; L(tc.outputs['Object'], bnz.inputs['Vector'])
    badd = nt.nodes.new('ShaderNodeMath'); badd.operation = 'MULTIPLY_ADD'; badd.inputs[1].default_value = 0.5
    L(bnz.outputs['Fac'], badd.inputs[0]); L(sep.outputs['Z'], badd.inputs[2])
    bmr = nt.nodes.new('ShaderNodeMapRange'); bmr.inputs['From Min'].default_value = 0.35; bmr.inputs['From Max'].default_value = 0.95
    bmr.inputs['To Min'].default_value = 1.0; bmr.inputs['To Max'].default_value = 0.0; L(badd.outputs[0], bmr.inputs['Value'])
    c_c = nt.nodes.new('ShaderNodeMixRGB'); c_c.blend_type = 'MULTIPLY'; L(c_b.outputs[0], c_c.inputs[1])
    bfac = nt.nodes.new('ShaderNodeMath'); bfac.operation = 'MULTIPLY'; bfac.inputs[1].default_value = 0.7; L(bmr.outputs[0], bfac.inputs[0])
    L(bfac.outputs[0], c_c.inputs[0]); c_c.inputs[2].default_value = (0.55, 0.45, 0.36, 1)
    L(c_c.outputs[0], b.inputs['Base Color'])
    # lumpy hand-plastered bump + crack grooves
    n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 7; n2.inputs['Detail'].default_value = 10; n2.inputs['Roughness'].default_value = 0.65
    L(tc.outputs['Object'], n2.inputs['Vector'])
    h1 = nt.nodes.new('ShaderNodeMath'); h1.operation = 'MULTIPLY_ADD'; h1.inputs[1].default_value = -0.6
    L(crk.outputs[0], h1.inputs[0]); L(n2.outputs['Fac'], h1.inputs[2])
    h2 = nt.nodes.new('ShaderNodeMath'); h2.operation = 'MULTIPLY_ADD'; h2.inputs[1].default_value = -0.5
    L(pm.outputs[0], h2.inputs[0]); L(h1.outputs[0], h2.inputs[2])
    h3 = nt.nodes.new('ShaderNodeMath'); h3.operation = 'MULTIPLY_ADD'; h3.inputs[1].default_value = 0.25
    L(br.outputs['Fac'], h3.inputs[0]); L(h2.outputs[0], h3.inputs[2])
    bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.55; bu.inputs['Distance'].default_value = 0.03
    L(h3.outputs[0], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.95; b.inputs['Specular IOR Level'].default_value = 0.12
    b.inputs['Sheen Weight'].default_value = 0.35; b.inputs['Sheen Roughness'].default_value = 0.5
    L(b.outputs[0], out.inputs[0]); return m

def sand_mat(name):
    """bright warm sand: soft tone variation + wind ripples + grain (Dhruv's DeepCent dunes)"""
    m, nt, out = K.node_mat(name); L = nt.links.new
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); tc = nt.nodes.new('ShaderNodeTexCoord')
    n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 0.15; n1.inputs['Detail'].default_value = 4
    L(tc.outputs['Object'], n1.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); L(n1.outputs['Fac'], cr.inputs[0])
    cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[0].color = (0.42, 0.22, 0.09, 1)
    cr.color_ramp.elements[1].position = 0.7; cr.color_ramp.elements[1].color = (0.62, 0.38, 0.17, 1)
    # trodden street: darker, flatter band near x = 0
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sep.inputs[0])
    ab = nt.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L(sep.outputs['X'], ab.inputs[0])
    sn = nt.nodes.new('ShaderNodeTexNoise'); sn.inputs['Scale'].default_value = 0.8; L(tc.outputs['Object'], sn.inputs['Vector'])
    sa = nt.nodes.new('ShaderNodeMath'); sa.operation = 'MULTIPLY_ADD'; sa.inputs[1].default_value = 1.2
    L(sn.outputs['Fac'], sa.inputs[0]); L(ab.outputs[0], sa.inputs[2])
    st = nt.nodes.new('ShaderNodeMapRange'); st.inputs['From Min'].default_value = 2.6; st.inputs['From Max'].default_value = 3.8
    st.inputs['To Min'].default_value = 1.0; st.inputs['To Max'].default_value = 0.0; L(sa.outputs[0], st.inputs['Value'])
    cmix = nt.nodes.new('ShaderNodeMixRGB'); cmix.blend_type = 'MULTIPLY'; L(cr.outputs[0], cmix.inputs[1])
    stf = nt.nodes.new('ShaderNodeMath'); stf.operation = 'MULTIPLY'; stf.inputs[1].default_value = 0.6; L(st.outputs[0], stf.inputs[0])
    L(stf.outputs[0], cmix.inputs[0]); cmix.inputs[2].default_value = (0.72, 0.6, 0.5, 1)
    L(cmix.outputs[0], b.inputs['Base Color'])
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 2.2; wv.inputs['Distortion'].default_value = 9
    wv.inputs['Detail'].default_value = 4; wv.inputs['Detail Scale'].default_value = 1.5; wv.bands_direction = 'X'
    L(tc.outputs['Object'], wv.inputs['Vector'])
    rm = nt.nodes.new('ShaderNodeMath'); rm.operation = 'MULTIPLY'; L(wv.outputs['Fac'], rm.inputs[0])
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L(st.outputs[0], inv.inputs[1])
    L(inv.outputs[0], rm.inputs[1])   # no ripples on the trodden street
    gn = nt.nodes.new('ShaderNodeTexNoise'); gn.inputs['Scale'].default_value = 90; gn.inputs['Detail'].default_value = 2
    L(tc.outputs['Object'], gn.inputs['Vector'])
    hh = nt.nodes.new('ShaderNodeMath'); hh.operation = 'MULTIPLY_ADD'; hh.inputs[1].default_value = 0.15
    L(gn.outputs['Fac'], hh.inputs[0]); L(rm.outputs[0], hh.inputs[2])
    # cart ruts (two grooves at |x| ~ 0.75) + trodden footprint dimples, only on the street
    rd = nt.nodes.new('ShaderNodeMath'); rd.operation = 'SUBTRACT'; L(ab.outputs[0], rd.inputs[0]); rd.inputs[1].default_value = 0.75
    rn = nt.nodes.new('ShaderNodeTexNoise'); rn.inputs['Scale'].default_value = 1.3; L(tc.outputs['Object'], rn.inputs['Vector'])
    rw = nt.nodes.new('ShaderNodeMath'); rw.operation = 'MULTIPLY_ADD'; rw.inputs[1].default_value = 0.18; L(rn.outputs['Fac'], rw.inputs[0]); L(rd.outputs[0], rw.inputs[2])
    rwa = nt.nodes.new('ShaderNodeMath'); rwa.operation = 'ABSOLUTE'; L(rw.outputs[0], rwa.inputs[0])
    rut = nt.nodes.new('ShaderNodeMapRange'); rut.inputs['From Min'].default_value = 0.09; rut.inputs['From Max'].default_value = 0.2
    rut.inputs['To Min'].default_value = 0.0; rut.inputs['To Max'].default_value = 1.0; L(rwa.outputs[0], rut.inputs['Value'])
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 7.0; L(tc.outputs['Object'], vo.inputs['Vector'])
    vo.inputs['Randomness'].default_value = 1.0
    fp = nt.nodes.new('ShaderNodeMapRange'); fp.inputs['From Min'].default_value = 0.05; fp.inputs['From Max'].default_value = 0.13
    fp.inputs['To Min'].default_value = 0.6; fp.inputs['To Max'].default_value = 1.0; L(vo.outputs['Distance'], fp.inputs['Value'])
    rf = nt.nodes.new('ShaderNodeMath'); rf.operation = 'MULTIPLY'; L(rut.outputs[0], rf.inputs[0]); L(fp.outputs[0], rf.inputs[1])
    # street mask st (1 on street): height *= mix(1, rf, st)
    om = nt.nodes.new('ShaderNodeMath'); om.operation = 'SUBTRACT'; om.inputs[0].default_value = 1.0; L(rf.outputs[0], om.inputs[1])
    om2 = nt.nodes.new('ShaderNodeMath'); om2.operation = 'MULTIPLY'; L(om.outputs[0], om2.inputs[0]); L(st.outputs[0], om2.inputs[1])
    # only where the town stands (y -32..46) and only once it has risen (key 'rutamt' 200 -> 240)
    ya = nt.nodes.new('ShaderNodeMapRange'); L(sep.outputs['Y'], ya.inputs['Value']); ya.inputs['From Min'].default_value = 40.0; ya.inputs['From Max'].default_value = 48.0
    ya.inputs['To Min'].default_value = 1.0; ya.inputs['To Max'].default_value = 0.0
    yb = nt.nodes.new('ShaderNodeMapRange'); L(sep.outputs['Y'], yb.inputs['Value']); yb.inputs['From Min'].default_value = -34.0; yb.inputs['From Max'].default_value = -28.0
    ra = nt.nodes.new('ShaderNodeValue'); ra.name = 'rutamt'; ra.outputs[0].default_value = 1.0
    m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; L(ya.outputs[0], m1.inputs[0]); L(yb.outputs[0], m1.inputs[1])
    m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L(m1.outputs[0], m2.inputs[0]); L(ra.outputs[0], m2.inputs[1])
    om2b = nt.nodes.new('ShaderNodeMath'); om2b.operation = 'MULTIPLY'; L(om2.outputs[0], om2b.inputs[0]); L(m2.outputs[0], om2b.inputs[1])
    om2 = om2b
    hh2 = nt.nodes.new('ShaderNodeMath'); hh2.operation = 'MULTIPLY_ADD'; hh2.inputs[1].default_value = -0.6
    L(om2.outputs[0], hh2.inputs[0]); L(hh.outputs[0], hh2.inputs[2])
    if os.environ.get('RUTOFF'): hh2.inputs[1].default_value = 0.0
    # ruts + prints a touch darker (damp, compacted)
    dk = nt.nodes.new('ShaderNodeMixRGB'); dk.blend_type = 'MULTIPLY'; L(om2.outputs[0], dk.inputs[0])
    L(cmix.outputs[0], dk.inputs[1]); dk.inputs[2].default_value = (0.72, 0.62, 0.55, 1); L(dk.outputs[0], b.inputs['Base Color'])
    bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.6; bu.inputs['Distance'].default_value = 0.03
    L(hh2.outputs[0], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.95; b.inputs['Specular IOR Level'].default_value = 0.15
    b.inputs['Sheen Weight'].default_value = 0.4
    L(b.outputs[0], out.inputs[0])
    return m, b

def obj_from_bm(name, bm_, mats, mw=None):
    me = bpy.data.meshes.new(name); bm_.to_mesh(me); bm_.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for m in mats: me.materials.append(m)
    if mw is not None: o.matrix_world = mw
    return o

def bm_box(bm_, c, size, mi=0, rot=None):
    r = bmesh.ops.create_cube(bm_, size=1.0)
    vs = r['verts']
    S = Matrix.Diagonal((*size, 1.0))
    M = Matrix.Translation(c) @ (rot.to_4x4() if rot else Matrix.Identity(4)) @ S
    bmesh.ops.transform(bm_, matrix=M, verts=vs)
    for f in {f for v in vs for f in v.link_faces}: f.material_index = mi
    return vs

def _fcs(idb):
    """fcurves of an ID's action on Blender 4.x and 5.x (layered actions)"""
    ad = getattr(idb, 'animation_data', None)
    if not ad or not ad.action: return []
    act = ad.action
    if hasattr(act, 'fcurves') and not hasattr(act, 'layers'): return list(act.fcurves)
    out = []
    for ly in act.layers:
        for st in ly.strips:
            for cb in st.channelbags: out += list(cb.fcurves)
    if not out and hasattr(act, 'fcurves'): out = list(act.fcurves)
    return out

def make_palm(x, y, h, lean, seed):
    trunk_m = bpy.data.materials['palmtrunk']; leaf_m = bpy.data.materials['palmleaf']
    rnd = random.Random(seed)
    bm_ = bmesh.new()
    segs = 10; pts = []
    for i in range(segs + 1):
        t = i / segs
        pts.append(Vector((lean * t * t * h * 0.25, 0, t * h)))
    for i in range(segs):
        a, b = pts[i], pts[i + 1]; c = (a + b) / 2; dv = (b - a)
        rot = Vector((0, 0, 1)).rotation_difference(dv.normalized()).to_matrix()
        r = 0.19 - 0.07 * (i / segs)
        bm_box(bm_, c, (r, r, dv.length * 1.08), 0, rot)
    top = pts[-1]
    for k in range(11):
        ang = k / 11 * 2 * math.pi + rnd.uniform(-0.2, 0.2)
        L = rnd.uniform(2.2, 3.2); droop = rnd.uniform(0.5, 1.0)
        dirv = Vector((math.cos(ang), math.sin(ang), 0))
        side_v = Vector((-dirv.y, dirv.x, 0))
        prev = None
        n = 8
        ring = []
        for j in range(n + 1):
            t = j / n
            p = top + dirv * (L * t) + Vector((0, 0, 0.6 * t - droop * 1.6 * t * t))
            wdt = 0.32 * math.sin(math.pi * min(t * 1.15, 1.0)) + 0.02
            ring.append((bm_.verts.new(p - side_v * wdt + Vector((0, 0, 0.06 * (1 - t)))), bm_.verts.new(p), bm_.verts.new(p + side_v * wdt + Vector((0, 0, 0.06 * (1 - t))))))
        for j in range(n):
            a, b = ring[j], ring[j + 1]
            for s in (0, 1):
                f = bm_.faces.new((a[s], a[s + 1], b[s + 1], b[s])); f.material_index = 1
    o = obj_from_bm('palm', bm_, [trunk_m, leaf_m], frame_at(x, y, rnd.uniform(0, 6.28)))
    return o


def rise(o, f0, f1, depth):
    """object sinks 'depth' along its own local up before f0, rises to place by f1"""
    mw = o.matrix_world.copy(); u = (mw.to_3x3() @ Vector((0, 0, 1))).normalized()
    base = mw.translation.copy()
    o.location = base - u * depth; o.keyframe_insert('location', frame=f0)
    o.location = base; o.keyframe_insert('location', frame=f1)
    for fc in _fcs(o):
        for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'; kp.easing = 'EASE_IN_OUT'

# ---------------- world layout ----------------
STREET = 3.0             # half width of the street (shop fronts at x = -3 / +3)
WEAVER = dict(y0=-7.0, y1=-0.5, d=5.0, h=3.4)
DOOR = Vector((-STREET, -4.0, 0))          # weaver door centre (local), width 1.0, height 1.95
NOTICE_Y, NOTICE_Z, NW, NH = -2.15, 1.55, 0.9, 1.2
RISE0, RISE1 = 190, 246

def build(sc, with_story=True):
    random.seed(31)
    P = {}
    # ---------- ground: continues scene 02's sand, dries from wet-look to dry sand ----------
    pl = K.planet(R)
    gm, gcm = K.streak_grass('ground', (0.16, 0.085, 0.035), (0.55, 0.34, 0.15), sx=30, sy=0.6, sheen=0.0, SPEC=0.4, rough=0.35)
    bsdf = [n for n in gm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    sm, sb = sand_mat('sandtmp')
    nt = gm.node_tree; outn = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    # copy the sand node tree into the ground material and blend 02's wet look -> dry sand (190 -> 236)
    snt = sm.node_tree; mp = {}
    for n in snt.nodes:
        if n.type == 'OUTPUT_MATERIAL': continue
        c = nt.nodes.new(n.bl_idname)
        for attr in ('operation', 'blend_type', 'feature', 'bands_direction', 'wave_type', 'noise_dimensions', 'use_clamp'):
            if hasattr(n, attr):
                try: setattr(c, attr, getattr(n, attr))
                except Exception: pass
        for i, inp in enumerate(n.inputs):
            if hasattr(inp, 'default_value'):
                try: c.inputs[i].default_value = inp.default_value
                except Exception: pass
        if n.type == 'VALTORGB':
            for j, e in enumerate(n.color_ramp.elements):
                if j >= len(c.color_ramp.elements): c.color_ramp.elements.new(e.position)
                c.color_ramp.elements[j].position = e.position; c.color_ramp.elements[j].color = e.color
        mp[n.name] = c
    for l in snt.links:
        if l.to_node.type == 'OUTPUT_MATERIAL': continue
        fi = list(l.from_node.outputs).index(l.from_socket); ti = list(l.to_node.inputs).index(l.to_socket)
        nt.links.new(mp[l.from_node.name].outputs[fi], mp[l.to_node.name].inputs[ti])
    sand_b = [mp[n.name] for n in snt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    bpy.data.materials.remove(sm)
    old_sh = outn.inputs[0].links[0].from_socket
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(old_sh, mx.inputs[1]); nt.links.new(sand_b.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], outn.inputs[0])
    K.keyv(mx.inputs[0], [(190, 0.0), (236, 1.0)])
    K.keyv(mp['rutamt'].outputs[0], [(200, 0.0), (240, 1.0)])
    pl.data.materials.append(gm); P['ground'] = pl
    _tp = A.Planet.__new__(A.Planet); _tp.R = R; _tp.obj = pl
    P['ground_true'] = _tp.true_surface(-45, 45, -40, 70, 0.5)

    wall_mats = [mud_mat('mudA', (0.36, 0.22, 0.12), (0.50, 0.33, 0.19)), mud_mat('mudB', (0.42, 0.30, 0.18), (0.58, 0.43, 0.27)),
                 mud_mat('mudC', (0.30, 0.18, 0.10), (0.44, 0.28, 0.16))]
    dark, _ = mat_principled('opening', (0.012, 0.008, 0.006), 1.0, 0.0)
    wood, _ = mat_principled('wood', (0.11, 0.06, 0.03), 0.8, 0.2)
    cloth_cols = [(0.55, 0.05, 0.03), (0.06, 0.10, 0.30), (0.62, 0.42, 0.10), (0.75, 0.70, 0.58), (0.30, 0.38, 0.12)]
    cloth_m = [mat_principled('cloth%d' % i, c, 0.9, 0.1, sheen=0.6)[0] for i, c in enumerate(cloth_cols)]
    # warm interior glow for the weaver (keyed in scene 04)
    glow_m, glow_b = mat_principled('doorglow', (0.02, 0.01, 0.005), 1.0, 0.0, emit=(1.0, 0.38, 0.10), emit_s=0.0)
    P['doorglow'] = glow_b

    houses = []
    doors = []
    roofs = []
    def house(side, y0, y1, d, h, mi, weaver=False, upper=None, awning=None):
        """side -1 = left (front faces +x at x=-3), +1 = right. Built in the local frame at the shop front centre."""
        yc = (y0 + y1) / 2; w = y1 - y0
        x = side * STREET
        mw = frame_at(x, yc, 0.0)
        bm_ = bmesh.new()
        fx = -side   # local +x direction of the front normal (points into the street)
        # body (sunk 0.4 so the curved ground never shows a gap)
        bm_box(bm_, Vector((-fx * d / 2, 0, (h - 0.4) / 2)), (d, w, h + 0.4), 0)
        # parapet lip
        bm_box(bm_, Vector((-fx * d / 2, 0, h + 0.08)), (d + 0.12, w + 0.12, 0.16), 0)
        # door (dark opening, slightly proud so it never z-fights) and small high windows
        dy = (DOOR.y - yc) if weaver else random.uniform(-w / 2 + 0.8, w / 2 - 0.8)
        dh = 1.95 if weaver else random.uniform(1.6, 1.95)
        bm_box(bm_, Vector((fx * 0.01, dy, dh / 2 - 0.05)), (0.04, 1.0 if weaver else random.uniform(0.75, 1.0), dh), 1 if not weaver else 3)
        for k in range(random.randint(1, 3) if not weaver else 0):
            wy = random.uniform(-w / 2 + 0.4, w / 2 - 0.4)
            if abs(wy - dy) < 0.9: continue
            bm_box(bm_, Vector((fx * 0.01, wy, h * random.uniform(0.6, 0.75))), (0.04, 0.35, 0.28), 1)
        # roof beams sticking out of the front (palm-log vigas)
        for k in range(int(w / 0.7)):
            by = -w / 2 + 0.35 + k * 0.7
            bm_box(bm_, Vector((fx * 0.15, by, h - 0.25)), (0.5, 0.09, 0.09), 2)
        if upper:
            uw, ud, uh = upper
            bm_box(bm_, Vector((-fx * (d - ud / 2 - 0.3), random.uniform(-w / 4, w / 4), h + uh / 2)), (ud, uw, uh), 0)
        # doorstep + worn threshold
        bm_box(bm_, Vector((fx * 0.25, dy, 0.06)), (0.5, 1.3, 0.2), 0)
        mats = [wall_mats[mi], dark, wood, glow_m]
        o = obj_from_bm('house', bm_, mats, mw)
        bv = o.modifiers.new('bev', 'BEVEL'); bv.width = 0.07; bv.segments = 3; bv.limit_method = 'ANGLE'
        dm = o.modifiers.new('tri', 'TRIANGULATE')
        doors.append((side, yc + dy)); roofs.append((mw, d, w, h, fx))
        houses.append((o, yc, side, h))
        if awning is not None:
            # cloth awning on two poles, sagging slightly
            bm2 = bmesh.new()
            aw_y0, aw_y1, ci = awning
            L = aw_y1 - aw_y0
            gr = bmesh.ops.create_grid(bm2, x_segments=6, y_segments=10, size=0.5)
            S = Matrix.Diagonal((1.6, L, 1, 1))
            for v in gr['verts']:
                p = S @ v.co.to_4d(); xx = p.x + 0.8  # 0 at the wall, 1.6 out
                yy = p.y + (aw_y0 + aw_y1) / 2 - yc
                sag = -0.08 * math.sin(math.pi * ((p.y / L) + 0.5)) - 0.25 * (xx / 1.6)
                v.co = Vector((fx * xx, yy, 2.35 + sag))
            for f in bm2.faces: f.material_index = 0
            for yy in (aw_y0 - yc + 0.1, aw_y1 - yc - 0.1):
                bm_box(bm2, Vector((fx * 1.55, yy, 1.05)), (0.05, 0.05, 2.1), 1)
            a = obj_from_bm('awning', bm2, [cloth_m[ci], wood], mw)
            houses.append((a, yc, side, 2.4))
        return o

    # ---------- the weaver's shop (left, near the camera) ----------
    wv_o = house(-1, WEAVER['y0'], WEAVER['y1'], WEAVER['d'], WEAVER['h'], 1, weaver=True, upper=(2.4, 2.2, 1.6), awning=(-7.0, -4.6, 0))
    P['weaver'] = wv_o
    # ---------- the rest of the street: both sides, from behind the camera to over the curve ----------
    for side in (-1, 1):
        y = -30.0 if side == -1 else -30.5
        while y < 40:
            w = random.uniform(3.0, 5.5)
            y0, y1 = y, y + w
            if side == -1 and y1 > WEAVER['y0'] - 0.3 and y0 < WEAVER['y1'] + 0.3:
                y = WEAVER['y1'] + random.uniform(0.2, 0.8); continue
            h = random.uniform(2.6, 4.6)
            up = (random.uniform(1.6, 2.6), random.uniform(1.8, 2.6), random.uniform(1.3, 1.8)) if random.random() < 0.35 else None
            aw = (y0 + 0.3, y0 + min(w - 0.3, random.uniform(1.8, 2.8)), random.choice([0, 1, 2, 3, 3, 4])) if (random.random() < 0.3 and not (side == 1 and y0 < -4)) else None
            house(side, y0, y1, random.uniform(4, 6), h, random.randint(0, 2), upper=up, awning=aw)
            y = y1 + random.choice([0.0, 0.0, 0.15, 0.6, 1.2])
    # back rows: taller silhouettes for a layered skyline
    for side in (-1, 1):
        y = -25.0
        while y < 45:
            w = random.uniform(3.5, 7); h = random.uniform(4.0, 7.0); d = random.uniform(4, 7)
            xo = side * (STREET + random.uniform(6.5, 9.0))
            mw = frame_at(xo, y + w / 2)
            bm_ = bmesh.new(); bm_box(bm_, Vector((0, 0, (h - 0.4) / 2)), (d, w, h + 0.4), 0)
            bm_box(bm_, Vector((0, 0, h + 0.08)), (d + 0.12, w + 0.12, 0.16), 0)
            o = obj_from_bm('backhouse', bm_, [wall_mats[random.randint(0, 2)]], mw)
            bv = o.modifiers.new('bev', 'BEVEL'); bv.width = 0.1; bv.segments = 2; bv.limit_method = 'ANGLE'
            houses.append((o, y + w / 2, side, h))
            y += w + random.uniform(0.5, 3.0)

    # ---------- palms ----------
    leaf_m, _ = mat_principled('palmleaf', (0.05, 0.07, 0.025), 0.7, 0.2)
    trunk_m = mud_mat('palmtrunk', (0.12, 0.08, 0.05), (0.2, 0.14, 0.09))
    def palm(x, y, h, lean, seed):
        o = make_palm(x, y, h, lean, seed); houses.append((o, y, 0, h))
    for (x, y, h, ln) in ((-9.5, -3, 7.5, 1.0), (8.5, 4, 8.5, -1.2), (-10.5, 14, 9.0, 0.6), (11, 22, 7.0, 1.0),
                          (9.5, -12, 6.5, 0.8), (-12, 30, 8.0, -0.6), (4.2, 33, 7.5, 0.5), (-5.5, -18, 7.0, -0.7)):
        palm(x, y, h, ln, int(abs(x * 10 + y)))
    # ---------- pyramids on the far curve, next to the sun ----------
    stone = mud_mat('stone', (0.35, 0.24, 0.13), (0.52, 0.38, 0.22))
    for (x, y, s) in ((-14, 50, 20), (12, 56, 15), (27, 46, 10)):
        bm_ = bmesh.new()
        v = [bm_.verts.new(p) for p in ((-s, -s, -3), (s, -s, -3), (s, s, -3), (-s, s, -3), (0, 0, s * 1.25))]
        for f in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)): bm_.faces.new([v[i] for i in f])
        o = obj_from_bm('pyramid', bm_, [stone], frame_at(x, y, 0.35))
        houses.append((o, y, 0, s * 1.3))

    # ---------- clutter by the doors: clay jars, baskets, straw bundles ----------
    clay = mud_mat('clay', (0.36, 0.16, 0.07), (0.50, 0.26, 0.12))
    straw_m, _ = mat_principled('straw', (0.55, 0.40, 0.16), 0.9, 0.1, sheen=0.5)
    def jar(seed):
        rnd = random.Random(seed); bm_ = bmesh.new()
        prof = [(0.02, 0.0), (0.13, 0.03), (0.19, 0.18), (0.17, 0.34), (0.09, 0.44), (0.07, 0.5), (0.09, 0.53)]
        k = rnd.uniform(0.8, 1.3); prof = [(r * k * rnd.uniform(0.95, 1.05), z * k) for r, z in prof]
        vs = [bm_.verts.new((r, 0, z)) for r, z in prof]
        for i in range(len(vs) - 1): bm_.edges.new((vs[i], vs[i + 1]))
        bmesh.ops.spin(bm_, geom=bm_.verts[:] + bm_.edges[:], cent=(0, 0, 0), axis=(0, 0, 1), angle=math.tau, steps=20, use_duplicate=False)
        bmesh.ops.remove_doubles(bm_, verts=bm_.verts, dist=1e-4)
        me = bpy.data.meshes.new('jar'); bm_.to_mesh(me); bm_.free()
        for p in me.polygons: p.use_smooth = True
        me.materials.append(clay); return me
    jars = [jar(i) for i in range(4)]
    bm_ = bmesh.new(); bmesh.ops.create_cone(bm_, cap_ends=True, segments=16, radius1=0.2, radius2=0.26, depth=0.22)
    bmesh.ops.translate(bm_, verts=bm_.verts, vec=(0, 0, 0.11))
    basket = bpy.data.meshes.new('basket'); bm_.to_mesh(basket); bm_.free(); basket.materials.append(straw_m)
    bm_ = bmesh.new(); bmesh.ops.create_cone(bm_, cap_ends=True, segments=12, radius1=0.28, radius2=0.12, depth=0.5)
    bmesh.ops.translate(bm_, verts=bm_.verts, vec=(0, 0, 0.25))
    straw = bpy.data.meshes.new('straw'); bm_.to_mesh(straw); bm_.free(); straw.materials.append(straw_m)
    for (side, yd) in doors:
        for k in range(random.randint(1, 4)):
            me = random.choice(jars + jars + [basket, straw])
            o = bpy.data.objects.new('clutter', me); sc.collection.objects.link(o)
            yy = yd + random.choice([-1, 1]) * random.uniform(0.75, 1.6)
            xx = side * (STREET - random.uniform(0.2, 0.55))
            o.matrix_world = frame_at(xx, yy, random.uniform(0, 6.28))
            if me is straw: o.matrix_world = o.matrix_world @ Matrix.Rotation(random.uniform(-0.3, 0.3), 4, 'X')
            houses.append((o, yy, side, 0.7))

    # roof clutter: jars, straw, crates, drying cloth (flat empty roofs read as CG)
    crate = bpy.data.meshes.new('crate'); bm_ = bmesh.new(); bm_box(bm_, Vector((0, 0, 0.2)), (0.5, 0.4, 0.4), 0); bm_.to_mesh(crate); bm_.free(); crate.materials.append(wood)
    for (mw, d, w, h, fx) in roofs:
        for k in range(random.randint(1, 5)):
            me = random.choice(jars + [basket, straw, crate, crate])
            o = bpy.data.objects.new('roofstuff', me); sc.collection.objects.link(o)
            o.matrix_world = mw @ Matrix.Translation((-fx * random.uniform(0.5, d - 0.5), random.uniform(-w / 2 + 0.4, w / 2 - 0.4), h + 0.16)) @ Matrix.Rotation(random.uniform(0, 6.28), 4, 'Z')
            houses.append((o, mw.translation.y, 0, h + 1.0))
        if random.random() < 0.3:   # cloth drying on a line between two poles
            bm2 = bmesh.new(); L_ = random.uniform(1.2, 2.2); xo = -fx * random.uniform(1.0, d - 1.0)
            for yy in (-L_ / 2, L_ / 2): bm_box(bm2, Vector((xo, yy, h + 0.75)), (0.05, 0.05, 1.2), 1)
            g = bmesh.ops.create_grid(bm2, x_segments=2, y_segments=6, size=0.5)
            for v in g['verts']: v.co = Vector((xo + 0.02 * math.sin(v.co.y * 7), v.co.y * L_ * 0.9, h + 1.3 - (v.co.x + 0.5) * 0.7))
            for f_ in bm2.faces:
                if f_.material_index == 0 and len(f_.verts) == 4 and abs(f_.calc_center_median().z - (h + 0.95)) < 0.4 and f_.calc_area() < 0.5: pass
            o = obj_from_bm('roofcloth', bm2, [cloth_m[random.randint(0, 4)], wood], mw)
            houses.append((o, mw.translation.y, 0, h + 1.5))

    # ---------- walkers in the street (slow, far enough that static poses read as people) ----------
    wk = []
    linen0 = [(0.62, 0.56, 0.46), (0.50, 0.44, 0.34), (0.70, 0.64, 0.52), (0.38, 0.22, 0.12), (0.22, 0.14, 0.09)]
    vari = []
    for i in range(0 if os.environ.get('HERO', '1') != '0' else 12):
        vari.append(HK.make_person('wv%d' % i, h=random.uniform(1.5, 1.82), build=random.uniform(0.9, 1.12), pose='walk', phase=random.random(),
                                   coat=random.choice([0.5, 1.0]), skirt=True, seed=500 + i,
                                   colours=dict(top=random.choice(linen0), leg=random.choice(linen0[:3]))))
    for v in vari: v.hide_render = True; v.hide_viewport = True
    for i in range(0 if os.environ.get('HERO', '1') != '0' else 70):
        v = random.choice(vari); o = bpy.data.objects.new('walker', v.data); sc.collection.objects.link(o)
        x0 = random.uniform(-2.2, 2.2); y0 = random.uniform(3.0, 38.0); dirn = random.choice([-1, 1])
        spd = random.uniform(0.6, 1.1)
        for fr in (187, 750):
            yy = y0 + dirn * spd * (fr - 187) / 30.0 * 0.5
            o.matrix_world = frame_at(x0, yy, 0 if dirn > 0 else math.pi)
            o.keyframe_insert('location', frame=fr); o.keyframe_insert('rotation_euler', frame=fr)
        for fc in _fcs(o):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        o.hide_render = True; o.keyframe_insert('hide_render', frame=187)
        o.hide_render = False; o.keyframe_insert('hide_render', frame=236 + random.randint(0, 20))
        wk.append(o)
    P['walkers'] = wk

    # ---------- dust motes catching the sun (one mesh, slow drift) ----------
    bm_ = bmesh.new()
    for i in range(900):
        x = random.uniform(-3.0, 3.0); y = random.uniform(-9, 16); hh = random.uniform(0.2, 4.0)
        c = Vector((x, y, hz(x, y) + hh)); r = random.uniform(0.003, 0.007)
        bmesh.ops.create_icosphere(bm_, subdivisions=1, radius=r, matrix=Matrix.Translation(c))
    mote_m, _ = K.emis('mote', (1.0, 0.72, 0.42), 1.2)
    motes = obj_from_bm('motes', bm_, [mote_m]); motes.visible_shadow = False
    motes.location = (0, 0, 0); motes.keyframe_insert('location', frame=187)
    motes.location = (0.6, 1.8, 0.35); motes.keyframe_insert('location', frame=750)
    for fc in _fcs(motes):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

    P['roofs'] = roofs; P['doors'] = doors; P['houses'] = houses
    if os.environ.get('HERO', '1') != '0':
        import egypt_hero
        egypt_hero.add(sc, P, sys.modules[__name__])
        for k in range(len(houses)):
            o = houses[k][0]
            if o.name.startswith('palm') and o not in [h_[0] for h_ in houses[:k]]: pass
    # ---------- rise from the sand (mirror of scene 02's sinking city) ----------
    for (o, yc, side, h) in houses:
        t = max(0.0, min(1.0, (yc + 30) / 100.0))
        f0 = RISE0 + int(18 * t) + random.randint(0, 6)
        rise(o, f0, f0 + 38 + random.randint(0, 10), h + 3.0)
    P['houses'] = houses

    # ---------- street people (villagers); they become the readers in scene 05 ----------
    people = []
    linen = [(0.62, 0.56, 0.46), (0.50, 0.44, 0.34), (0.70, 0.64, 0.52), (0.38, 0.22, 0.12)]
    spots = []
    for side in (-1, 1):
        y = -9.0 if side == 1 else 2.5
        while y < 34:
            spots.append((side, y)); y += random.uniform(1.6, 3.0)
    import human_real as HR
    _vil = []
    for k in range(8):
        _o = HR.make_egypt('vilv%d' % k, ('read', 'stand')[k % 2], seed=300 + k, h=random.uniform(1.6, 1.8))
        _o.hide_render = True; _o.hide_viewport = True; _vil.append(_o)
    for i, (side, y) in enumerate(spots):
        _v = _vil[i % len(_vil)]; o = bpy.data.objects.new('villager%d' % i, _v.data); sc.collection.objects.link(o)
        x = side * (STREET - 0.75)
        o.matrix_world = frame_at(x, y, (math.pi / 2) * side)   # face the wall
        people.append((o, side, y))
        rise(o, RISE0 + 30 + int(10 * (y + 10) / 45), RISE0 + 62 + int(10 * (y + 10) / 45), 2.2)
    P['people'] = people
    P['spots'] = spots
    if not with_story: return P

    # ---------- weaver props: loom, hanging cloths, rope post ----------
    bm_ = bmesh.new()
    lx, ly = -STREET + 0.9, -6.0
    for yy in (-0.55, 0.55):
        bm_box(bm_, Vector((0, yy, 0.75)), (0.07, 0.07, 1.5), 0)
    for zz in (0.25, 1.45):
        bm_box(bm_, Vector((0, 0, zz)), (0.07, 1.25, 0.07), 0)
    for k in range(22):
        bm_box(bm_, Vector((0, -0.5 + k * 1.0 / 21, 0.85)), (0.008, 0.008, 1.2), 1)
    bm_box(bm_, Vector((0, 0, 0.52)), (0.02, 1.0, 0.5), 2)   # woven part
    loom = obj_from_bm('loom', bm_, [wood, cloth_m[3], cloth_m[0]], frame_at(lx, ly, math.pi / 2))
    rise(loom, RISE0 + 20, RISE0 + 58, 2.5)
    # line of hanging cloths under the awning
    for k, ci in enumerate((0, 1, 2, 0)):
        bm_ = bmesh.new()
        gr = bmesh.ops.create_grid(bm_, x_segments=4, y_segments=8, size=0.5)
        for v in gr['verts']:
            v.co = Vector((0.02 * math.sin(v.co.y * 9), v.co.x * 0.5, 0.5 + v.co.y * 1.1))
        for f in bm_.faces: f.material_index = 0
        cl = obj_from_bm('hangcloth', bm_, [cloth_m[ci]], frame_at(-STREET + 0.55 + k * 0.0, -6.9 + k * 0.62, 0))
        cl.matrix_world = cl.matrix_world @ Matrix.Translation((0, 0, 1.35))
        rise(cl, RISE0 + 20, RISE0 + 58, 3.2)
    # rope post by the door + the empty rope lying on the doorstep
    bm_ = bmesh.new(); bm_box(bm_, Vector((0, 0, 0.35)), (0.12, 0.12, 0.8), 0)
    post = obj_from_bm('ropepost', bm_, [wood], frame_at(-STREET + 0.45, -5.0))
    rise(post, RISE0 + 20, RISE0 + 58, 1.0)
    rope_m, _ = mat_principled('rope', (0.32, 0.22, 0.11), 0.9, 0.1)
    cu = bpy.data.curves.new('rope', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.022; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY')
    pts = [(0, 0, 0.62), (0.04, 0.04, 0.5)]
    for k in range(18):   # coil on the ground, then the loose empty loop
        a = k * 0.55; r = 0.16 + 0.01 * k
        pts.append((0.15 + r * math.cos(a), 0.2 + r * math.sin(a), 0.03))
    pts += [(0.55, 0.6, 0.025), (0.95, 0.75, 0.025), (1.25, 0.62, 0.025), (1.38, 0.78, 0.025), (1.28, 0.95, 0.025), (1.12, 0.85, 0.025)]
    sp.points.add(len(pts) - 1)
    for p_, c in zip(sp.points, pts): p_.co = (*c, 1)
    rope = bpy.data.objects.new('rope', cu); sc.collection.objects.link(rope); cu.materials.append(rope_m)
    rope.matrix_world = frame_at(-STREET + 0.45, -5.0)
    rise(rope, RISE0 + 20, RISE0 + 58, 1.0)

    # ---------- the runaway (8-phase run cycle swapped per frame) ----------
    run = []
    for k in range(8):
        import human_real as HR
        o = HR.make_egypt('runner%d' % k, 'run', phase=k / 8, seed=77, h=1.7)
        run.append(o)
    path = [(-2.6, -4.2), (-1.0, -2.0), (-0.2, 2.0), (0.3, 10.0), (0.5, 24.0)]
    def along(t):  # t 0..1 along the polyline
        L = [0]
        for i in range(1, len(path)): L.append(L[-1] + math.dist(path[i - 1], path[i]))
        s = t * L[-1]
        for i in range(1, len(path)):
            if s <= L[i]:
                f = (s - L[i - 1]) / (L[i] - L[i - 1]); a, b = path[i - 1], path[i]
                return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, math.atan2(b[0] - a[0], b[1] - a[1])
        return path[-1][0], path[-1][1], 0.0
    RUN0, RUN1 = 262, 372
    for fr in range(RUN0 - 2, RUN1 + 3):
        t = K.smooth((fr - RUN0) / (RUN1 - RUN0)) * 0.35 + 0.65 * max(0, min(1, (fr - RUN0) / (RUN1 - RUN0)))
        x, y, yaw = along(t)
        ph = (fr // 2) % 8
        for k, o in enumerate(run):
            vis = (k == ph) and RUN0 <= fr <= RUN1
            o.hide_render = not vis; o.keyframe_insert('hide_render', frame=fr)
            if vis:
                o.matrix_world = frame_at(x, y, -yaw + math.pi)
                o.keyframe_insert('location', frame=fr); o.keyframe_insert('rotation_euler', frame=fr)
    for o in run:
        if o.animation_data:
            for fc in _fcs(o):
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    P['runner'] = run

    # ---------- papyrus notice: unrolls top -> bottom, loom line glows (scene 04) ----------
    img = bpy.data.images.load(os.path.join(HERE, 'tex', 'papyrus.png'))
    msk = bpy.data.images.load(os.path.join(HERE, 'tex', 'loom_mask.png')); msk.colorspace_settings.name = 'Non-Color'
    m, nt, out = K.node_mat('papyrus'); m.blend_method = 'HASHED'
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img
    mk = nt.nodes.new('ShaderNodeTexImage'); mk.image = msk
    uvn = nt.nodes.new('ShaderNodeUVMap'); nt.links.new(uvn.outputs[0], tx.inputs[0]); nt.links.new(uvn.outputs[0], mk.inputs[0])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.8; b.inputs['Specular IOR Level'].default_value = 0.2
    b.inputs['Emission Color'].default_value = (1, 1, 1, 1)
    # faint self light so the notice reads in the raking dawn (papyrus colour x 0.25)
    sl = nt.nodes.new('ShaderNodeEmission'); nt.links.new(tx.outputs['Color'], sl.inputs['Color'])
    sls = nt.nodes.new('ShaderNodeValue'); sls.outputs[0].default_value = 0.22; nt.links.new(sls.outputs[0], sl.inputs['Strength'])
    ge = nt.nodes.new('ShaderNodeEmission'); ge.inputs['Color'].default_value = (1.0, 0.62, 0.18, 1)
    gs = nt.nodes.new('ShaderNodeMath'); gs.operation = 'MULTIPLY'; nt.links.new(mk.outputs['Color'], gs.inputs[0])
    gsv = nt.nodes.new('ShaderNodeValue'); gsv.outputs[0].default_value = 0.0; nt.links.new(gsv.outputs[0], gs.inputs[1])
    nt.links.new(gs.outputs[0], ge.inputs['Strength'])
    a1 = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(b.outputs[0], a1.inputs[0]); nt.links.new(sl.outputs[0], a1.inputs[1])
    a2 = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(a1.outputs[0], a2.inputs[0]); nt.links.new(ge.outputs[0], a2.inputs[1])
    # reveal: visible where v > T (T 1 -> 0 while unrolling), times the frayed alpha
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uvn.outputs[0], sep.inputs[0])
    T = nt.nodes.new('ShaderNodeValue'); T.outputs[0].default_value = 1.0
    gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'
    nt.links.new(sep.outputs['Y'], gt.inputs[0]); nt.links.new(T.outputs[0], gt.inputs[1])
    am = nt.nodes.new('ShaderNodeMath'); am.operation = 'MULTIPLY'; nt.links.new(gt.outputs[0], am.inputs[0]); nt.links.new(tx.outputs['Alpha'], am.inputs[1])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(am.outputs[0], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(a2.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=1)
    no = bpy.context.active_object; no.name = 'notice'
    no.data.transform(Matrix.Diagonal((NW, NH, 1, 1)))
    no.data.materials.append(m)
    wall_mw = frame_at(-STREET, NOTICE_Y)
    # plane: local x -> world -y? place facing +x: rotate plane normal (0,0,1) to +x, its y up
    R3 = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0))).transposed()   # columns: plane x->+y, plane y->+z, plane z->+x (faces the street)
    no.matrix_world = wall_mw @ Matrix.Translation((0.012, 0, NOTICE_Z)) @ R3.to_4x4()
    no.pass_index = 1
    UNR0, UNR1 = 318, 368
    K.keyv(T.outputs[0], [(UNR0, 1.0), (UNR1, 0.0)])
    K.keyv(gsv.outputs[0], [(462, 0.0), (478, 9.0), (492, 4.0), (560, 4.0), (600, 2.5)])
    P['notice'] = no; P['notice_T'] = T
    # the roll travelling down with the reveal edge
    roll_m, _ = mat_principled('roll', (0.62, 0.50, 0.30), 0.8, 0.2)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.035, depth=NW * 1.04)
    roll = bpy.context.active_object; roll.data.materials.append(roll_m)
    roll.rotation_euler = (0, math.radians(90), 0)
    roll.parent = no
    for fr, v in ((UNR0 - 20, 1.0), (UNR0, 1.0), (UNR1, 0.0)):
        roll.location = (0, NH * (v - 0.5), 0.04); roll.keyframe_insert('location', frame=fr)
    roll.scale = (0.001, 0.001, 0.001); roll.keyframe_insert('scale', frame=UNR0 - 21)
    roll.scale = (1, 1, 1); roll.keyframe_insert('scale', frame=UNR0 - 14)
    roll.scale = (1.5, 1.5, 1); roll.keyframe_insert('scale', frame=UNR0)
    roll.scale = (0.75, 0.75, 1); roll.keyframe_insert('scale', frame=UNR1)
    for fc in _fcs(roll):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

    # ---------- the gold coin: spins in and presses onto the notice (lower right), glint ----------
    gold_m, nt2, out2 = K.node_mat('goldcoin')
    gb = nt2.nodes.new('ShaderNodeBsdfPrincipled'); gb.inputs['Base Color'].default_value = (1.0, 0.70, 0.28, 1)
    gb.inputs['Metallic'].default_value = 1.0; gb.inputs['Roughness'].default_value = 0.34
    gb.inputs['Emission Color'].default_value = (1.0, 0.55, 0.15, 1); gb.inputs['Emission Strength'].default_value = 0.35
    tcn = nt2.nodes.new('ShaderNodeTexCoord'); wr = nt2.nodes.new('ShaderNodeTexVoronoi')
    wr.inputs['Scale'].default_value = 60.0
    nt2.links.new(tcn.outputs['Object'], wr.inputs['Vector'])
    # stamped face (gold sign + bead ring) from a height map, projected on the coin's flat face
    fsep = nt2.nodes.new('ShaderNodeSeparateXYZ'); nt2.links.new(tcn.outputs['Object'], fsep.inputs[0])
    fm1 = nt2.nodes.new('ShaderNodeMath'); fm1.operation = 'MULTIPLY_ADD'; fm1.inputs[1].default_value = 1 / 0.17; fm1.inputs[2].default_value = 0.5
    fm2 = nt2.nodes.new('ShaderNodeMath'); fm2.operation = 'MULTIPLY_ADD'; fm2.inputs[1].default_value = -1 / 0.17; fm2.inputs[2].default_value = 0.5
    nt2.links.new(fsep.outputs['X'], fm1.inputs[0]); nt2.links.new(fsep.outputs['Z'], fm2.inputs[0])
    fcb = nt2.nodes.new('ShaderNodeCombineXYZ'); nt2.links.new(fm1.outputs[0], fcb.inputs[0]); nt2.links.new(fm2.outputs[0], fcb.inputs[1])
    fti = nt2.nodes.new('ShaderNodeTexImage'); fti.image = bpy.data.images.load(os.path.join(HERE, 'tex', 'coin_face.png'))
    fti.image.colorspace_settings.name = 'Non-Color'; fti.extension = 'CLIP'
    nt2.links.new(fcb.outputs[0], fti.inputs[0])
    fh = nt2.nodes.new('ShaderNodeMath'); fh.operation = 'MULTIPLY_ADD'; fh.inputs[1].default_value = 0.08
    nt2.links.new(wr.outputs['Distance'], fh.inputs[0]); nt2.links.new(fti.outputs['Color'], fh.inputs[2])
    bu2 = nt2.nodes.new('ShaderNodeBump'); bu2.inputs['Strength'].default_value = 0.9; bu2.inputs['Distance'].default_value = 0.004
    nt2.links.new(fh.outputs[0], bu2.inputs['Height']); nt2.links.new(bu2.outputs[0], gb.inputs['Normal'])
    # recesses darker (dirt in the stamp) = reads as a real minted face
    fdk = nt2.nodes.new('ShaderNodeMapRange'); fdk.inputs['From Min'].default_value = 0.2; fdk.inputs['From Max'].default_value = 0.8
    fdk.inputs['To Min'].default_value = 0.55; fdk.inputs['To Max'].default_value = 1.0; nt2.links.new(fti.outputs['Color'], fdk.inputs['Value'])
    fcol = nt2.nodes.new('ShaderNodeMixRGB'); fcol.blend_type = 'MULTIPLY'; fcol.inputs[0].default_value = 1.0
    fcol.inputs[1].default_value = (1.0, 0.70, 0.28, 1); nt2.links.new(fdk.outputs[0], fcol.inputs[2])
    nt2.links.new(fcol.outputs[0], gb.inputs['Base Color'])
    nt2.links.new(gb.outputs[0], out2.inputs[0])
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.085, depth=0.014)
    coin = bpy.context.active_object; coin.name = 'goldcoin'; coin.data.materials.append(gold_m)
    bpy.ops.object.shade_smooth()
    bev = coin.modifiers.new('bev', 'BEVEL'); bev.width = 0.004; bev.segments = 2
    coin.pass_index = 1
    coin.parent = no   # notice local: x across (-> -y world), y up, z out of the wall
    C_REST = Vector((NW * 0.27, -NH * 0.33, 0.012))
    C0, C1 = 398, 418
    for fr, pos, rot in ((C0 - 1, C_REST + Vector((0.05, 1.3, 0.6)), (1.2, 0.0, 0.0)), (C0, C_REST + Vector((0.05, 1.3, 0.6)), (1.2, 0.0, 0.0)),
                         (C1 - 6, C_REST + Vector((0.01, 0.2, 0.25)), (math.radians(90) + 6.0, 0.6, 0)),
                         (C1, C_REST, (math.radians(90) + 2 * math.pi * 1.0 + 6.28 * 0.0, 0, 0)),
                         (C1 + 4, C_REST + Vector((0, 0, 0.012)), (math.radians(90) + 6.28, 0, 0)), (C1 + 8, C_REST, (math.radians(90) + 6.28, 0, 0))):
        coin.location = pos; coin.rotation_euler = rot
        coin.keyframe_insert('location', frame=fr); coin.keyframe_insert('rotation_euler', frame=fr)
    coin.hide_render = True; coin.keyframe_insert('hide_render', frame=C0 - 1)
    coin.hide_render = False; coin.keyframe_insert('hide_render', frame=C0)
    # cylinder axis = local Z; at rest its axis must be the notice normal (z): rotation x = 90 deg puts axis on y,
    # so use a child empty trick: simpler -> apply a -90 deg X to the mesh so rot 90 = flat on the paper
    coin.data.transform(Matrix.Rotation(math.radians(-90), 4, 'X'))
    P['coin'] = coin
    # glint: star sprite at the coin edge
    gm_, gnt, gout = K.node_mat('glint')
    gtc = gnt.nodes.new('ShaderNodeTexCoord'); gsepx = gnt.nodes.new('ShaderNodeSeparateXYZ'); gnt.links.new(gtc.outputs['Generated'], gsepx.inputs[0])
    def bar(a, b):
        # 1/(1+k*(a-.5)^2 ...) approx with map range on abs
        s1 = gnt.nodes.new('ShaderNodeMath'); s1.operation = 'SUBTRACT'; s1.inputs[1].default_value = 0.5; gnt.links.new(a, s1.inputs[0])
        s2 = gnt.nodes.new('ShaderNodeMath'); s2.operation = 'SUBTRACT'; s2.inputs[1].default_value = 0.5; gnt.links.new(b, s2.inputs[0])
        a1_ = gnt.nodes.new('ShaderNodeMath'); a1_.operation = 'ABSOLUTE'; gnt.links.new(s1.outputs[0], a1_.inputs[0])
        a2_ = gnt.nodes.new('ShaderNodeMath'); a2_.operation = 'ABSOLUTE'; gnt.links.new(s2.outputs[0], a2_.inputs[0])
        m1 = gnt.nodes.new('ShaderNodeMapRange'); m1.inputs['From Min'].default_value = 0.0; m1.inputs['From Max'].default_value = 0.012
        m1.inputs['To Min'].default_value = 1; m1.inputs['To Max'].default_value = 0; gnt.links.new(a1_.outputs[0], m1.inputs['Value'])
        m2 = gnt.nodes.new('ShaderNodeMapRange'); m2.inputs['From Min'].default_value = 0.0; m2.inputs['From Max'].default_value = 0.5
        m2.inputs['To Min'].default_value = 1; m2.inputs['To Max'].default_value = 0; gnt.links.new(a2_.outputs[0], m2.inputs['Value'])
        p2 = gnt.nodes.new('ShaderNodeMath'); p2.operation = 'POWER'; p2.inputs[1].default_value = 3; gnt.links.new(m2.outputs[0], p2.inputs[0])
        mu = gnt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; gnt.links.new(m1.outputs[0], mu.inputs[0]); gnt.links.new(p2.outputs[0], mu.inputs[1])
        return mu.outputs[0]
    bx = bar(gsepx.outputs['X'], gsepx.outputs['Y']); by = bar(gsepx.outputs['Y'], gsepx.outputs['X'])
    gad = gnt.nodes.new('ShaderNodeMath'); gad.operation = 'ADD'; gnt.links.new(bx, gad.inputs[0]); gnt.links.new(by, gad.inputs[1])
    gms = gnt.nodes.new('ShaderNodeMath'); gms.operation = 'MULTIPLY'; gms.inputs[1].default_value = 30.0
    gnt.links.new(gad.outputs[0], gms.inputs[0])
    gem = gnt.nodes.new('ShaderNodeEmission'); gem.inputs['Color'].default_value = (1.0, 0.85, 0.55, 1)
    gnt.links.new(gms.outputs[0], gem.inputs['Strength'])
    gtr = gnt.nodes.new('ShaderNodeBsdfTransparent'); gsum = gnt.nodes.new('ShaderNodeAddShader')
    gnt.links.new(gem.outputs[0], gsum.inputs[0]); gnt.links.new(gtr.outputs[0], gsum.inputs[1]); gnt.links.new(gsum.outputs[0], gout.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=0.5)
    gl = bpy.context.active_object; gl.data.materials.append(gm_); gl.pass_index = 1
    gl.visible_shadow = False; gl.visible_diffuse = False; gl.visible_glossy = False
    gl.parent = no; gl.location = C_REST + Vector((0.05, 0.05, 0.03))
    for fr, s, r in ((C1 - 1, 0.001, 0.0), (C1 + 3, 1.0, 0.3), (C1 + 12, 0.001, 0.9)):
        gl.scale = (s, s, s); gl.rotation_euler = (0, 0, r); gl.keyframe_insert('scale', frame=fr); gl.keyframe_insert('rotation_euler', frame=fr)

    # ---------- scene 04: the weaver shop alone turns warm; red cloth unrolls down the street ----------
    K.keyv(glow_b.inputs['Emission Strength'], [(187, 0.0), (250, 0.35), (530, 0.35), (590, 0.9)])
    la = bpy.data.lights.new('shopwarm', 'AREA'); la.shape = 'RECTANGLE'; la.size = 6.0; la.size_y = 3.0; la.color = (1.0, 0.62, 0.32)
    lo = bpy.data.objects.new('shopwarm', la); sc.collection.objects.link(lo)
    lo.matrix_world = frame_at(-STREET + 3.2, -3.8) @ Matrix.Translation((0, 0, 3.2)) @ Matrix.Rotation(math.radians(-58), 4, 'Y')
    K.keyv(la, []) if False else None
    la.energy = 0.0; la.keyframe_insert('energy', frame=530); la.energy = 650.0; la.keyframe_insert('energy', frame=592)
    pd = bpy.data.lights.new('doorlamp', 'POINT'); pd.color = (1.0, 0.55, 0.25); pd.shadow_soft_size = 0.3
    po = bpy.data.objects.new('doorlamp', pd); sc.collection.objects.link(po)
    po.matrix_world = frame_at(-STREET - 0.6, DOOR.y) @ Matrix.Translation((0, 0, 1.3))
    pd.energy = 0.0; pd.keyframe_insert('energy', frame=530); pd.energy = 120.0; pd.keyframe_insert('energy', frame=590)
    # notice bounce light (so it reads in the close-up), fades as we crane up
    nb = bpy.data.lights.new('noticefill', 'AREA'); nb.size = 1.5; nb.color = (1.0, 0.8, 0.6)
    nbo = bpy.data.objects.new('noticefill', nb); sc.collection.objects.link(nbo)
    nbo.matrix_world = frame_at(-STREET + 2.5, NOTICE_Y + 1.5) @ Matrix.Translation((0, 0, 2.6)) @ \
        Matrix(((0, 0, 0), (0, 0, 0), (0, 0, 0))).to_4x4() if False else frame_at(-STREET + 2.5, NOTICE_Y + 1.0)
    nbo.location = nbo.matrix_world.translation + upv(-1, -1) * 2.4
    K.look_at(nbo, Vector((-STREET, NOTICE_Y, hz(-STREET, NOTICE_Y) + NOTICE_Z)))
    nb.energy = 0.0; nb.keyframe_insert('energy', frame=330); nb.energy = 14.0; nb.keyframe_insert('energy', frame=400)
    nb.keyframe_insert('energy', frame=560); nb.energy = 0.0; nb.keyframe_insert('energy', frame=640)

    # red cloth strip (unrolling via a travelling mask + a roll at its front)
    cpath = [(-STREET + 0.1, DOOR.y), (-1.6, DOOR.y + 0.2), (-0.5, DOOR.y + 1.4), (0.0, 0.5), (0.0, 44.0)]
    import itertools
    samp = []
    for i in range(1, len(cpath)):
        a, b = Vector(cpath[i - 1]), Vector(cpath[i]); n = max(2, int((b - a).length / 0.25))
        for k in range(n): samp.append(a.lerp(b, k / n))
    samp.append(Vector(cpath[-1]))
    # smooth corners
    for _ in range(3):
        samp = [samp[0]] + [(samp[i - 1] + samp[i] * 2 + samp[i + 1]) / 4 for i in range(1, len(samp) - 1)] + [samp[-1]]
    S = [0.0]
    for i in range(1, len(samp)): S.append(S[-1] + (samp[i] - samp[i - 1]).length)
    bm_ = bmesh.new(); prev = None; W2 = 0.55
    uvs = []
    for i, p in enumerate(samp):
        t = (samp[min(i + 1, len(samp) - 1)] - samp[max(i - 1, 0)]).normalized()
        nrm2 = Vector((-t.y, t.x))
        pa = p + nrm2 * W2; pb = p - nrm2 * W2
        va = bm_.verts.new(Vector((pa.x, pa.y, hz(pa.x, pa.y))) + upv(pa.x, pa.y) * 0.025)
        vb = bm_.verts.new(Vector((pb.x, pb.y, hz(pb.x, pb.y))) + upv(pb.x, pb.y) * 0.025)
        if prev:
            f = bm_.faces.new((prev[0], prev[1], vb, va)); uvs.append((f, S[i - 1], S[i]))
        prev = (va, vb)
    uvl = bm_.loops.layers.uv.new('UVMap')
    for f, s0, s1 in uvs:
        for l, uvv in zip(f.loops, ((s0, 1), (s0, 0), (s1, 0), (s1, 1))): l[uvl].uv = uvv
    rc_m, rnt, rout = K.node_mat('redcloth'); rc_m.blend_method = 'HASHED'
    rb = rnt.nodes.new('ShaderNodeBsdfPrincipled'); rb.inputs['Base Color'].default_value = (0.45, 0.02, 0.02, 1)
    rb.inputs['Roughness'].default_value = 0.75; rb.inputs['Sheen Weight'].default_value = 0.8; rb.inputs['Sheen Tint'].default_value = (1.0, 0.5, 0.4, 1)
    ruv = rnt.nodes.new('ShaderNodeUVMap'); rsep = rnt.nodes.new('ShaderNodeSeparateXYZ'); rnt.links.new(ruv.outputs[0], rsep.inputs[0])
    # woven stripes along the edges (gold borders)
    edge = rnt.nodes.new('ShaderNodeMath'); edge.operation = 'PINGPONG'; edge.inputs[1].default_value = 0.5
    rnt.links.new(rsep.outputs['Y'], edge.inputs[0])
    eb = rnt.nodes.new('ShaderNodeMath'); eb.operation = 'LESS_THAN'; eb.inputs[1].default_value = 0.06
    rnt.links.new(edge.outputs[0], eb.inputs[0])
    cm = rnt.nodes.new('ShaderNodeMixRGB'); rnt.links.new(eb.outputs[0], cm.inputs[0])
    cm.inputs[1].default_value = (0.45, 0.02, 0.02, 1); cm.inputs[2].default_value = (0.8, 0.5, 0.12, 1)
    rnt.links.new(cm.outputs[0], rb.inputs['Base Color'])
    Lk = rnt.nodes.new('ShaderNodeValue'); Lk.outputs[0].default_value = 0.0
    rlt = rnt.nodes.new('ShaderNodeMath'); rlt.operation = 'LESS_THAN'
    rnt.links.new(rsep.outputs['X'], rlt.inputs[0]); rnt.links.new(Lk.outputs[0], rlt.inputs[1])
    rtr = rnt.nodes.new('ShaderNodeBsdfTransparent'); rmx = rnt.nodes.new('ShaderNodeMixShader')
    rnt.links.new(rlt.outputs[0], rmx.inputs[0]); rnt.links.new(rtr.outputs[0], rmx.inputs[1]); rnt.links.new(rb.outputs[0], rmx.inputs[2])
    rnt.links.new(rmx.outputs[0], rout.inputs[0])
    rc = obj_from_bm('redcloth', bm_, [rc_m])
    rc.hide_render = True; rc.keyframe_insert('hide_render', frame=187); rc.hide_render = False; rc.keyframe_insert('hide_render', frame=544)
    CL0, CL1 = 548, 618
    Ltot = S[-1]
    def clen(fr): return Ltot * K.smooth((fr - CL0) / (CL1 - CL0)) if fr > CL0 else 0.0
    Lk.outputs[0].default_value = 0.0; Lk.outputs[0].keyframe_insert('default_value', frame=CL0)
    # roll at the front
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.16, depth=W2 * 2.05)
    croll = bpy.context.active_object; croll.data.materials.append(rc_m if False else cloth_m[0])
    croll.hide_render = True; croll.keyframe_insert('hide_render', frame=CL0 - 1)
    croll.hide_render = False; croll.keyframe_insert('hide_render', frame=CL0)
    def at_len(s):
        for i in range(1, len(S)):
            if S[i] >= s:
                f = (s - S[i - 1]) / max(S[i] - S[i - 1], 1e-6); p = samp[i - 1].lerp(samp[i], f)
                t = (samp[i] - samp[i - 1]).normalized(); return p, t
        return samp[-1], (samp[-1] - samp[-2]).normalized()
    for fr in range(CL0, CL1 + 1, 2):
        s = clen(fr); Lk.outputs[0].default_value = s; Lk.outputs[0].keyframe_insert('default_value', frame=fr)
        p, t = at_len(s); rr = 0.16 * (1 - 0.6 * s / Ltot) + 0.04
        u = upv(p.x, p.y)
        ax_ = Vector((-t.y, t.x, 0))   # roll axis across the cloth
        croll.matrix_world = Matrix.Translation(Vector((p.x, p.y, hz(p.x, p.y))) + u * rr) @ \
            Vector((0, 0, 1)).rotation_difference(ax_).to_matrix().to_4x4() @ Matrix.Diagonal((rr / 0.16, rr / 0.16, 1, 1))
        croll.keyframe_insert('location', frame=fr); croll.keyframe_insert('rotation_euler', frame=fr); croll.keyframe_insert('scale', frame=fr)
    P['cloth_len'] = Ltot

    # ---------- scene 05: a copy of the notice on every wall, gold thread from each copy to the door ----------
    cm_, cnt, cout = K.node_mat('copy')
    ctx = cnt.nodes.new('ShaderNodeTexImage'); ctx.image = img
    cb = cnt.nodes.new('ShaderNodeBsdfPrincipled'); cnt.links.new(ctx.outputs['Color'], cb.inputs['Base Color'])
    cb.inputs['Roughness'].default_value = 0.8
    cse = cnt.nodes.new('ShaderNodeEmission'); cnt.links.new(ctx.outputs['Color'], cse.inputs['Color']); cse.inputs['Strength'].default_value = 0.6
    cad = cnt.nodes.new('ShaderNodeAddShader'); cnt.links.new(cb.outputs[0], cad.inputs[0]); cnt.links.new(cse.outputs[0], cad.inputs[1])
    cnt.links.new(cad.outputs[0], cout.inputs[0])
    th_m, tnt, tout = K.node_mat('thread')
    te = tnt.nodes.new('ShaderNodeEmission'); te.inputs['Color'].default_value = (1.0, 0.52, 0.10, 1); te.inputs['Strength'].default_value = float(os.environ.get('THRE', '3.0'))
    tnt.links.new(te.outputs[0], tout.inputs[0])
    dot_m, _ = K.emis('coindot', (1.0, 0.7, 0.25), 6.0)
    door_pt = Vector((-STREET + 0.05, DOOR.y, hz(-STREET, DOOR.y) + 1.25))
    threads = []
    for i, (o, side, y) in enumerate(P['people']):
        if y < -2 and side == -1: continue
        x = side * STREET
        mw = frame_at(x, y)
        bpy.ops.mesh.primitive_plane_add(size=1)
        cp = bpy.context.active_object; cp.data.materials.append(cm_)
        cp.data.transform(Matrix.Diagonal((0.42, 0.56, 1, 1)))
        Rr = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0))).transposed() if side == -1 else Matrix(((0, -1, 0), (0, 0, 1), (-1, 0, 0))).transposed()
        cp.matrix_world = mw @ Matrix.Translation((-side * 0.012, 0, 1.55)) @ Rr.to_4x4()
        f0 = 622 + int(i * 1.3) + random.randint(0, 6)
        cp.scale = (0.001, 0.001, 0.001); cp.keyframe_insert('scale', frame=f0)
        cp.scale = (1.12, 1.12, 1.12); cp.keyframe_insert('scale', frame=f0 + 5)
        cp.scale = (1, 1, 1); cp.keyframe_insert('scale', frame=f0 + 8)
        cp.pass_index = 1
        cp.hide_render = True; cp.keyframe_insert('hide_render', frame=f0 - 1); cp.hide_render = False; cp.keyframe_insert('hide_render', frame=f0)
        # thread from the copy's coin spot to the weaver's door, arching over the street
        start = mw @ Vector((-side * 0.03, 0, 1.36))
        start = Vector(start[:3])
        mid = (start + door_pt) / 2 + upv(0, y / 2) * (1.2 + 0.09 * (start - door_pt).length)
        cu = bpy.data.curves.new('thr', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = float(os.environ.get('THRW', '0.007')); cu.bevel_resolution = 1
        cu.use_fill_caps = True
        sp = cu.splines.new('POLY'); N = 40; sp.points.add(N - 1)
        for k in range(N):
            t = k / (N - 1); p = (1 - t) ** 2 * start + 2 * (1 - t) * t * mid + t * t * door_pt
            sp.points[k].co = (*p, 1)
        th = bpy.data.objects.new('thread', cu); sc.collection.objects.link(th); cu.materials.append(th_m); th.pass_index = 1
        th.visible_shadow = False
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.045, depth=0.008, location=start[:3], rotation=(0, math.pi / 2, 0))
        cd_ = bpy.context.active_object; cd_.data.materials.append(dot_m); cd_.pass_index = 1
        cd_.hide_render = True; cd_.keyframe_insert('hide_render', frame=f0 + 6); cd_.hide_render = False; cd_.keyframe_insert('hide_render', frame=f0 + 8)
        g0 = f0 + 14 + random.randint(0, 8); g1 = g0 + 38 + random.randint(0, 14)
        cu.bevel_factor_mapping_end = 'SPLINE'
        cu.bevel_factor_end = 0.0; cu.keyframe_insert('bevel_factor_end', frame=g0)
        cu.bevel_factor_end = 1.0; cu.keyframe_insert('bevel_factor_end', frame=min(g1, 740))
        th.hide_render = True; th.keyframe_insert('hide_render', frame=g0 - 1)
        th.hide_render = False; th.keyframe_insert('hide_render', frame=g0)
        threads.append(th)
    P['threads'] = threads; P['door_pt'] = door_pt
    return P


def camera_and_lights(sc, cam, cam_d, P):
    # sun = coin-sun exactly where scene 02 leaves it (frame 187)
    CR = float(os.environ.get('CR', '150')); CY = 560.0
    coin, cem, txts, age = A.coin_sun(Vector((0, CY, float(os.environ.get('CZ2', '5')))), CR, worn=0.08, strength=float(os.environ.get('COINS', '1.0')))
    coin.scale = (1, 1, 1); coin.keyframe_insert('scale', frame=187); s_ = float(os.environ.get('SUNS', '1.35')); coin.scale = (s_, s_, s_); coin.keyframe_insert('scale', frame=262)
    age.default_value = 1.0
    for o in txts: o.scale = (0.001, 0.001, 0.001)
    sun_dir = Vector((0, CY, CR * 0.6))
    k, f = A.sun_lights(Vector((float(os.environ.get('KX', '0')), CY, float(os.environ.get('KZ', '150')))), key_e=float(os.environ.get('KEYE', '4.5')))
    # scene 04 relight: the town dims, only the weaver stays warm
    k.energy = 5.0; k.keyframe_insert('energy', frame=530); k.energy = 1.6; k.keyframe_insert('energy', frame=595)
    f.energy = float(os.environ.get('FILLE', '0.15')); f.keyframe_insert('energy', frame=530); f.energy = 0.12; f.keyframe_insert('energy', frame=595)
    DUST = dict(grad=[(0.75, 0.42, 0.17), (0.22, 0.15, 0.14), (0.02, 0.03, 0.08)], glow=(0.95, 0.5, 0.16), stars=0.0)
    w, _ = A.sky(sc, (0, 1, 0.06), [(187, A.DAWN), (262, DUST)], glow_pow=22.0, clouds=0.9, cloud_col=(0.05, 0.06, 0.11), nf=900)
    for n in w.node_tree.nodes:
        if n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - 0.9) < 1e-4:
            K.keyv(n.inputs[1], [(187, 0.9), (262, 0.0)])
    SUNLOC = Vector((0, CY, 60))
    for d_ in (A.cloud_deck(160, 2400, SUNLOC, density=0.5, scale=5, stretch=3.5), A.cloud_deck(70, 1400, SUNLOC, density=0.45, scale=9, stretch=4, lit_pow=9, center=(0, 250))):
        p_, cm_ = d_
        em_ = [n for n in p_.active_material.node_tree.nodes if n.type == 'EMISSION'][0]
        K.keyv(em_.inputs['Strength'], [(187, 0.0), (262, 1.0)])
    # dim the world light on the town (camera still sees the sky)
    ls = [n for n in w.node_tree.nodes if n.type == 'MATH' and n.operation == 'MULTIPLY_ADD'][-1]
    K.keyv(ls.inputs[1], [(530, 1.0 - K.AMB), (595, 1.0 - 0.1)]); K.keyv(ls.inputs[2], [(530, K.AMB), (595, 0.1)])

    for ob in sc.objects:
        if ob.type == 'LIGHT': ob.visible_camera = False
    sc.render.motion_blur_shutter = 0.3
    # ---------- one continuous camera: Bezier keys + look-at target ----------
    cam_d.lens = float(os.environ.get('LENS', '24'))
    # high-key like Dhruv's sunrise once we are in Egypt
    vs = sc.view_settings; vs.exposure = 0.0; vs.keyframe_insert('exposure', frame=187)
    vs.exposure = float(os.environ.get('EXPO', '0.0')); vs.keyframe_insert('exposure', frame=262)
    tgt = bpy.data.objects.new('camtarget', None); sc.collection.objects.link(tgt)
    tr = cam.constraints.new('TRACK_TO'); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
    cam_d.dof.use_dof = True; cam_d.dof.focus_object = tgt; cam_d.dof.aperture_fstop = 2.8
    def G(x, y, h): return Vector((x, y, hz(x, y) + h))
    c187 = G(0, -28, float(os.environ.get('CAMH', '17')))
    t187 = c187 + Vector((0, 100, -100 * math.tan(math.radians(90 - float(os.environ.get('PIT', '86.7'))))))
    NX = -STREET; NZ = hz(NX, NOTICE_Y) + NOTICE_Z
    keys = [
        (187, c187, t187),
        (252, G(0.2, -20.0, 6.0), G(-0.3, 20, 2.0)),
        (305, G(float(os.environ.get('C300X', '0.9')), float(os.environ.get('C300Y', '-13.5')), float(os.environ.get('C300H', '2.4'))), G(-0.7, 30, 2.0)),
        (352, G(-0.2, -11.5, 2.6), G(-1.6, 5, 1.6)),
        (398, Vector((-0.55, -3.7, NZ + 0.05)), Vector((NX, -2.55, NZ))),
        (440, Vector((NX + 0.78, NOTICE_Y, NZ)), Vector((NX, NOTICE_Y, NZ))),
        (530, Vector((NX + 0.70, NOTICE_Y, NZ)), Vector((NX, NOTICE_Y, NZ))),
        (566, G(-0.6, -3.4, 2.8), G(-2.9, -2.8, 1.4)),
        (621, G(1.6, -13.0, 10.0), G(-0.6, 8.0, 0.3)),
        (750, G(2.6, -15.0, 12.5), G(-1.8, 3.0, 0.4)),
    ]
    for fr, c, t in keys:
        cam.location = c; cam.keyframe_insert('location', frame=fr)
        tgt.location = t; tgt.keyframe_insert('location', frame=fr)
    for ob in (cam, tgt):
        for fc in _fcs(ob):
            for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
    # keep the notice hold steady: hold section linear-ish (both ends already clamp)
    return coin


if __name__ == '__main__' or os.environ.get('RUNSCENE'):
    sc, cam, cam_d = A.setup('03')
    sc.frame_start = 187; sc.frame_end = 750
    P = build(sc)
    camera_and_lights(sc, cam, cam_d, P)
    nr = os.environ.get('NORENDER'); os.environ['NORENDER'] = '1'
    A.finish(sc, haze=0.85, haze_col=A.HAZE_DUSK, mist_start=6, mist_depth=90, glow_thr=0.8, glow_mix=-0.55)
    if nr is None: del os.environ['NORENDER']
    B5 = bpy.app.version >= (5, 0, 0)
    ct = sc.compositing_node_group if B5 else sc.node_tree
    HZK = [(187, (*A.HAZE_DUSK, 1)), (262, (0.55, 0.32, 0.15, 1)), (530, (0.55, 0.32, 0.15, 1)), (600, (0.42, 0.24, 0.11, 1))]
    for n in ct.nodes:
        if B5 and n.bl_idname == 'ShaderNodeMix' and abs(n.inputs[7].default_value[0] - A.HAZE_DUSK[0]) < 1e-3:
            K.keyv(n.inputs[7], HZK)
        if (not B5) and n.bl_idname == 'CompositorNodeMixRGB' and abs(n.inputs[2].default_value[0] - A.HAZE_DUSK[0]) < 1e-3:
            K.keyv(n.inputs[2], HZK)
        if n.bl_idname in ('ShaderNodeMath', 'CompositorNodeMath') and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - 0.85) < 1e-4:
            K.keyv(n.inputs[1], [(187, 0.85), (262, float(os.environ.get('HAZE', '0.6')))])
    ms = sc.world.mist_settings
    for fr, st_, dp in ((187, 6.0, 90.0), (262, 4.0, float(os.environ.get('MISTD', '55'))), (560, 4.0, 55.0), (621, 6.0, 70.0)):
        ms.start = st_; ms.depth = dp; ms.keyframe_insert('start', frame=fr); ms.keyframe_insert('depth', frame=fr)
    if os.environ.get('SAVEBLEND'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVEBLEND'])
    K.render(sc, os.environ.get('OUT', os.path.join(HERE, 'frames', '')))
