# Egypt street "hero" detail pass (scenes 03-05), modelled on what made Dhruv's Heaven sunrise read rich:
# big soft cumulus beside the sun, a dense fine layer on the ground (dry grass tufts + pebbles + straw),
# light/shadow bands across the street (camera-invisible palm casters), a dark framing element in the
# foreground, and busy rooftops (granaries, thatch shades, ladders). Called from scene03_05.build().
import math, random, os
import bpy, bmesh
from mathutils import Vector, Matrix
import kit30 as K

def _rv(node, mn, mx):
    for nm, v in (('Min', mn), ('Max', mx)):
        for i in node.inputs:
            if i.name == nm and i.type == 'VALUE' and i.enabled: i.default_value = v; break
        else:
            for i in node.inputs:
                if i.name == nm and i.type == 'VALUE': i.default_value = v; break
def _rv_out(node):
    for o in node.outputs:
        if o.type == 'VALUE' and o.enabled: return o
    return [o for o in node.outputs if o.type == 'VALUE'][0]


def fake_lit(name, lit, shade, ldir, edge_soft=0.6, strength=0.85):
    """emission-only painted shading (Heaven clouds): mix(shade, lit) by N.L x AO, soft transparent edges"""
    m, nt, out = K.node_mat(name); L = nt.links.new
    g = nt.nodes.new('ShaderNodeNewGeometry')
    dp = nt.nodes.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'; dp.inputs[1].default_value = Vector(ldir).normalized()
    L(g.outputs['Normal'], dp.inputs[0])
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 25; ao.samples = 8
    aom = nt.nodes.new('ShaderNodeMath'); aom.operation = 'MULTIPLY'; L(dp.outputs['Value'], aom.inputs[0]); L(ao.outputs['AO'], aom.inputs[1])
    aoa = nt.nodes.new('ShaderNodeMath'); aoa.operation = 'MULTIPLY_ADD'; aoa.inputs[1].default_value = 0.6
    L(ao.outputs['AO'], aoa.inputs[0]); L(aom.outputs[0], aoa.inputs[2])
    aos = nt.nodes.new('ShaderNodeMath'); aos.operation = 'SUBTRACT'; aos.inputs[1].default_value = 0.45; L(aoa.outputs[0], aos.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.3; mr.inputs['From Max'].default_value = 0.9
    L(aos.outputs[0], mr.inputs['Value'])
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'EASE'
    r.color_ramp.elements[0].color = (*shade, 1); r.color_ramp.elements[1].color = (*lit, 1)
    L(mr.outputs[0], r.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = strength; L(r.outputs[0], em.inputs[0])
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = edge_soft
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    rr = nt.nodes.new('ShaderNodeValToRGB'); rr.color_ramp.elements[0].position = 0.35; rr.color_ramp.elements[1].position = 0.95
    L(lw.outputs['Facing'], rr.inputs[0]); L(rr.outputs[0], mx.inputs[0]); L(em.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs[0])
    return m


def cumulus(sc, centre, W, H, seed, mat, n=34):
    rnd = random.Random(seed)
    mb = bpy.data.metaballs.new('cl%d' % seed); mb.resolution = W / 50; mb.render_resolution = W / 110; mb.threshold = 0.6
    ob = bpy.data.objects.new('cloudmb', mb); sc.collection.objects.link(ob); ob.location = centre
    for k in range(n):
        x = rnd.uniform(-0.45, 0.45) * W; prof = math.cos(x / W * math.pi) ** 0.7
        el = mb.elements.new(); el.co = (x, rnd.uniform(-0.12, 0.12) * W, rnd.uniform(0.0, 0.7) * H * prof)
        el.radius = rnd.uniform(0.16, 0.26) * W * (0.5 + 0.6 * prof)
    for k in range(int(n * 0.5)):
        x = rnd.uniform(-0.47, 0.47) * W; prof = math.cos(x / W * math.pi) ** 0.7
        el = mb.elements.new(); el.co = (x, rnd.uniform(-0.2, 0.05) * W, H * prof * rnd.uniform(0.45, 0.98))
        el.radius = rnd.uniform(0.09, 0.15) * W
    for k in range(10):
        el = mb.elements.new(); el.co = (rnd.uniform(-0.42, 0.42) * W, 0, H * 0.05); el.radius = 0.12 * W
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    co = bpy.data.objects.new('cloud', me); sc.collection.objects.link(co); co.location = ob.location
    bpy.data.objects.remove(ob)
    for pl in me.polygons: pl.use_smooth = True
    for nm, sc_, st in (('d', 0.05, 0.012), ('d2', 0.012, 0.006)):
        d = co.modifiers.new(nm, 'DISPLACE'); tx = bpy.data.textures.new('ctx', 'CLOUDS'); tx.noise_scale = W * sc_; tx.noise_depth = 3
        d.texture = tx; d.strength = W * st; d.mid_level = 0.5
    me.materials.append(mat)
    co.visible_shadow = False; co.visible_diffuse = False; co.visible_glossy = False
    co.pass_index = 1
    return co


def tuft_gn(patch, cam_pos, density, length, mat, seed=0, radius=0.0035):
    """dry grass blades on a patch mesh (hair_curves object so Cycles renders them)"""
    hc = bpy.data.hair_curves.new('tuftC'); hob = bpy.data.objects.new('tufts', hc); bpy.context.scene.collection.objects.link(hob)
    hc.materials.append(mat)
    mod = hob.modifiers.new('tufts', 'NODES')
    ng = bpy.data.node_groups.new('tuftGN', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    mod.node_group = ng; N = ng.nodes; Lk = ng.links.new
    go = N.new('NodeGroupOutput'); N.new('NodeGroupInput')
    oi = N.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = patch; oi.transform_space = 'RELATIVE'
    # clumpy density: noise mask so grass grows in tufts, not a lawn
    pos = N.new('GeometryNodeInputPosition')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; Lk(pos.outputs[0], nz.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.48; mr.inputs['From Max'].default_value = 0.62
    mr.inputs['To Max'].default_value = density; Lk(nz.outputs['Fac'], mr.inputs['Value'])
    dist = N.new('GeometryNodeDistributePointsOnFaces'); dist.distribute_method = 'RANDOM'; dist.inputs['Seed'].default_value = seed
    Lk(oi.outputs['Geometry'], dist.inputs['Mesh']); Lk(mr.outputs[0], dist.inputs['Density'])
    line = N.new('GeometryNodeCurvePrimitiveLine'); line.inputs['End'].default_value = (0, 0, 1)
    rs = N.new('GeometryNodeResampleCurve'); rs.inputs['Count'].default_value = 5; Lk(line.outputs[0], rs.inputs['Curve'])
    rot = N.new('FunctionNodeRandomValue'); rot.data_type = 'FLOAT_VECTOR'
    rot.inputs['Min'].default_value = (-0.6, -0.6, 0); rot.inputs['Max'].default_value = (0.6, 0.6, 6.283); rot.inputs['Seed'].default_value = seed + 1
    scl = N.new('FunctionNodeRandomValue'); scl.data_type = 'FLOAT'
    _rv(scl, 0.4 * length, 1.3 * length); scl.inputs['Seed'].default_value = seed + 2
    iop = N.new('GeometryNodeInstanceOnPoints')
    Lk(dist.outputs['Points'], iop.inputs['Points']); Lk(rs.outputs[0], iop.inputs['Instance'])
    Lk(rot.outputs[0], iop.inputs['Rotation']); Lk(_rv_out(scl), iop.inputs['Scale'])
    real = N.new('GeometryNodeRealizeInstances'); Lk(iop.outputs[0], real.inputs[0])
    # droop: blades bend over toward their tips
    spar = N.new('GeometryNodeSplineParameter')
    p2 = N.new('ShaderNodeMath'); p2.operation = 'POWER'; p2.inputs[1].default_value = 2.0; Lk(spar.outputs['Factor'], p2.inputs[0])
    pos3 = N.new('GeometryNodeInputPosition')
    nz2 = N.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 3.0; Lk(pos3.outputs[0], nz2.inputs['Vector'])
    sub = N.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = (0.5, 0.5, 0.62)
    Lk(nz2.outputs['Color'], sub.inputs[0])
    off = N.new('ShaderNodeVectorMath'); off.operation = 'SCALE'; Lk(sub.outputs[0], off.inputs[0])
    offs = N.new('ShaderNodeMath'); offs.operation = 'MULTIPLY'; offs.inputs[1].default_value = length * 1.1; Lk(p2.outputs[0], offs.inputs[0])
    Lk(offs.outputs[0], off.inputs['Scale'])
    setp = N.new('GeometryNodeSetPosition'); Lk(real.outputs[0], setp.inputs['Geometry']); Lk(off.outputs[0], setp.inputs['Offset'])
    tap = N.new('ShaderNodeMapRange'); tap.inputs['To Min'].default_value = radius; tap.inputs['To Max'].default_value = radius * 0.15
    Lk(spar.outputs['Factor'], tap.inputs['Value'])
    srad = N.new('GeometryNodeSetCurveRadius'); Lk(setp.outputs[0], srad.inputs['Curve']); Lk(tap.outputs[0], srad.inputs['Radius'])
    smat = N.new('GeometryNodeSetMaterial'); smat.inputs['Material'].default_value = mat; Lk(srad.outputs[0], smat.inputs['Geometry'])
    Lk(smat.outputs[0], go.inputs[0])
    return hob


def straw_blade_mat():
    m, nt, out = K.node_mat('dryblade'); L = nt.links.new
    hi = nt.nodes.new('ShaderNodeHairInfo')
    r = nt.nodes.new('ShaderNodeValToRGB'); cr = r.color_ramp
    cr.elements[0].color = (0.10, 0.07, 0.03, 1); cr.elements[1].color = (0.62, 0.46, 0.20, 1)
    e = cr.elements.new(0.5); e.color = (0.34, 0.26, 0.10, 1)
    L(hi.outputs['Intercept'], r.inputs[0])
    r2 = nt.nodes.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].color = (0.7, 0.8, 0.55, 1); r2.color_ramp.elements[1].color = (1.2, 1.0, 0.75, 1)
    L(hi.outputs['Random'], r2.inputs[0])
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1.0
    L(r.outputs[0], mul.inputs[6]); L(r2.outputs[0], mul.inputs[7])
    p = nt.nodes.new('ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value = 0.55; L(mul.outputs[2], p.inputs['Base Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); L(mul.outputs[2], tr.inputs[0])
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.45
    L(p.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
    return m


def add(sc, P, E):
    """E = the scene03_05 module (helpers + layout constants). Adds objects to P['houses'] so they rise with the street."""
    rnd = random.Random(77)
    hz, frame_at, upv = E.hz, E.frame_at, E.upv
    houses = P['houses']
    wood = bpy.data.materials['wood']; straw_m = bpy.data.materials['straw']
    mudB = bpy.data.materials['mudB']
    # ---------- cumulus beside the sun (warm lit side toward the coin-sun) ----------
    cmat = fake_lit('cumulus', (1.0, 0.86, 0.66), (0.66, 0.52, 0.52), ldir=(0.0, -0.3, 0.9), edge_soft=0.5, strength=1.0)
    for (x, y, z, W, H, s) in (() if os.environ.get('CUMULUS', '0') == '0' else ((-260, 430, 40, 380, 230, 1), (290, 450, 30, 420, 250, 2), (-120, 560, 150, 200, 80, 3),
                              (150, 580, 170, 180, 70, 4), (-420, 330, 20, 300, 160, 5), (440, 350, 10, 300, 150, 6))):
        c = cumulus(sc, Vector((x, y, z)), W, H, s, cmat, n=46)
        # clouds rise from behind the horizon with the town
        c.location.z = z - H * 2.2; c.keyframe_insert('location', frame=E.RISE0 + 4)
        c.location.z = z; c.keyframe_insert('location', frame=E.RISE0 + 70)
    # ---------- dry grass along every wall base and in clumps on the verges ----------
    bm_ = bmesh.new()
    for side in (-1, 1):
        y = -26.0
        while y < 40:
            L_ = rnd.uniform(0.6, 2.8); w_ = rnd.uniform(0.25, 0.6)
            x0 = side * (E.STREET - w_ / 2 - 0.02)
            for (yy0, yy1) in ((y, y + L_),):
                vs = []
                for (xx, yy) in ((x0 - w_ / 2, yy0), (x0 + w_ / 2, yy0), (x0 + w_ / 2, yy1), (x0 - w_ / 2, yy1)):
                    vs.append(bm_.verts.new(Vector((xx, yy, hz(xx, yy))) + upv(xx, yy) * 0.01))
                bm_.faces.new(vs)
            y += L_ + rnd.uniform(0.5, 3.0)
    # sparse clumps in the trodden street too (only at the edges of the path)
    for k in range(70):
        xx = rnd.choice([-1, 1]) * rnd.uniform(1.4, 2.7); yy = rnd.uniform(-20, 35); r = rnd.uniform(0.12, 0.3)
        vs = [bm_.verts.new(Vector((xx + r * math.cos(a), yy + r * math.sin(a), hz(xx, yy) + 0.01))) for a in [i * math.tau / 6 for i in range(6)]]
        bm_.faces.new(vs)
    patch = E.obj_from_bm('tuftpatch', bm_, [])
    patch.hide_render = False; patch.visible_camera = False; patch.visible_shadow = False; patch.visible_diffuse = False; patch.visible_glossy = False
    tufts = tuft_gn(patch, None, float(os.environ.get('TUFTD', '6000')), 0.3, straw_blade_mat(), seed=4)
    for _o in (patch,):   # GN reads the patch in relative space: move the PATCH, the blades follow
        _o.keyframe_insert('location', frame=E.RISE0 + 40)
        _o.location.z -= 1.0; _o.keyframe_insert('location', frame=E.RISE0)
        _o.location.z += 1.0
    tufts.hide_render = True; tufts.keyframe_insert('hide_render', frame=187)
    tufts.hide_render = False; tufts.keyframe_insert('hide_render', frame=E.RISE0 + 14)
    # ---------- pebbles, potsherds, straw bits, footprints of life on the street ----------
    stone_m, _ = E.mat_principled('pebble', (0.30, 0.20, 0.12), 0.9, 0.2)
    sherd_m, _ = E.mat_principled('sherd', (0.42, 0.18, 0.08), 0.8, 0.2)
    bm_ = bmesh.new()
    for k in range(int(os.environ.get('PEBBLES', '2200'))):
        xx = rnd.choice([-1, 1]) * (3.0 - abs(rnd.gauss(0, 0.9))); yy = rnd.uniform(-20, 20)
        r = rnd.uniform(0.006, 0.02) * (1.5 if rnd.random() < 0.06 else 1.0)
        c = Vector((xx, yy, hz(xx, yy))) - upv(xx, yy) * (r * 0.12)
        g = bmesh.ops.create_icosphere(bm_, subdivisions=1, radius=r, matrix=Matrix.Translation(c) @ Matrix.Diagonal((1.0, rnd.uniform(0.6, 1.4), 0.5, 1)))
        mi = 1 if rnd.random() < 0.15 else 0
        for f in {f for v in g['verts'] for f in v.link_faces}: f.material_index = mi
    for k in range(1800):   # straw bits
        xx = rnd.uniform(-3.0, 3.0); yy = rnd.uniform(-20, 20)
        c = Vector((xx, yy, hz(xx, yy) + 0.0005))
        rot = Matrix.Rotation(rnd.uniform(0, 6.28), 3, 'Z')
        E.bm_box(bm_, c, (rnd.uniform(0.04, 0.12), 0.005, 0.004), 2, rot @ Matrix.Rotation(rnd.uniform(-0.15, 0.15), 3, 'Y'))
    deb = E.obj_from_bm('debris', bm_, [stone_m, sherd_m, straw_m])
    deb.keyframe_insert('location', frame=E.RISE0 + 40); deb.location.z -= 0.5; deb.keyframe_insert('location', frame=E.RISE0); deb.location.z += 0.5
    # ---------- rooftops: granaries, palm-thatch shades, ladders, parapet steps ----------
    thatch_m = E.mud_mat('thatch', (0.30, 0.22, 0.10), (0.50, 0.38, 0.18))
    for (mw, d, w, h, fx) in P['roofs']:
        top = h + 0.16
        if rnd.random() < 0.45:   # conical mud granary / bread oven
            bm_ = bmesh.new(); r = rnd.uniform(0.45, 0.8)
            bmesh.ops.create_cone(bm_, cap_ends=True, segments=20, radius1=r, radius2=r * 0.55, depth=r * 1.5,
                                  matrix=Matrix.Translation((0, 0, r * 0.75)))
            bmesh.ops.create_uvsphere(bm_, u_segments=20, v_segments=10, radius=r * 0.58, matrix=Matrix.Translation((0, 0, r * 1.5)))
            o = E.obj_from_bm('granary', bm_, [mudB])
            o.matrix_world = mw @ Matrix.Translation((-fx * rnd.uniform(0.9, d - 0.9), rnd.uniform(-w / 2 + 0.8, w / 2 - 0.8), top))
            houses.append((o, mw.translation.y, 0, h + 2.0))
        if rnd.random() < 0.5:    # palm-thatch shade on four poles
            bm_ = bmesh.new(); sw, sd = rnd.uniform(1.4, 2.4), rnd.uniform(1.2, 2.0); sh = rnd.uniform(1.5, 1.9)
            cx = -fx * rnd.uniform(sd / 2 + 0.2, max(sd / 2 + 0.3, d - sd / 2 - 0.2)); cy = rnd.uniform(-w / 2 + sw / 2 + 0.1, max(-w / 2 + sw / 2 + 0.2, w / 2 - sw / 2 - 0.1))
            for (px, py) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                E.bm_box(bm_, Vector((cx + px * sd / 2, cy + py * sw / 2, top + sh / 2)), (0.06, 0.06, sh), 0)
            g = bmesh.ops.create_grid(bm_, x_segments=8, y_segments=8, size=0.5)
            for v in g['verts']:
                v.co = Vector((cx + v.co.x * (sd + 0.3) + rnd.uniform(-0.04, 0.04), cy + v.co.y * (sw + 0.3) + rnd.uniform(-0.04, 0.04),
                               top + sh + 0.05 - 0.12 * (v.co.x + 0.5) + rnd.uniform(-0.03, 0.03)))
            for f in {f for v in g['verts'] for f in v.link_faces}: f.material_index = 1
            o = E.obj_from_bm('shade', bm_, [wood, thatch_m], mw)
            houses.append((o, mw.translation.y, 0, h + 2.5))
        if rnd.random() < 0.35:   # ladder leaning on the street wall up to the roof
            bm_ = bmesh.new(); ly = rnd.uniform(-w / 2 + 0.5, w / 2 - 0.5); lean = 0.55
            for s in (-0.2, 0.2):
                a = Vector((fx * lean, ly + s, 0)); b = Vector((fx * 0.05, ly + s, h + 0.5)); c = (a + b) / 2
                rot = Vector((0, 0, 1)).rotation_difference((b - a).normalized()).to_matrix()
                E.bm_box(bm_, c, (0.05, 0.05, (b - a).length), 0, rot)
            for k in range(int(h / 0.32)):
                t = (k + 0.5) / int(h / 0.32)
                E.bm_box(bm_, Vector((fx * (lean - t * (lean - 0.05)), ly, t * (h + 0.5))), (0.035, 0.44, 0.035), 0)
            o = E.obj_from_bm('ladder', bm_, [wood], mw)
            houses.append((o, mw.translation.y, 0, h + 1.0))
    # ---------- foreground framing: near palm (left) + a line of cloths across the street ----------
    fg = E.make_palm(2.6, -11.0, 5.2, -0.7, 901); houses.append((fg, -11.0, 0, 9.0))
    fg.keyframe_insert('hide_render', frame=559); fg.hide_render = True; fg.keyframe_insert('hide_render', frame=560); fg.hide_render = False   # out before the crane-up
    line_y = -12.0
    bm_ = bmesh.new()
    for xx in (-E.STREET + 0.1, E.STREET - 0.1):
        pass
    cloth_ids = [0, 3, 1, 2]
    xs = [-2.45, -1.75, 1.6, 2.35]
    for i, xx in enumerate(xs):
        gbm = bmesh.new(); gr = bmesh.ops.create_grid(gbm, x_segments=4, y_segments=6, size=0.5)
        L_ = rnd.uniform(0.7, 1.05); wd_ = rnd.uniform(0.35, 0.55)
        for v in gr['verts']:
            v.co = Vector((v.co.x * wd_, 0.03 * math.sin(v.co.y * 8 + i), -(v.co.y + 0.5) * L_))
        o = E.obj_from_bm('linecloth', gbm, [bpy.data.materials['cloth%d' % cloth_ids[i]]])
        sag = 0.35 * (1 - ((xx / 2.8) ** 2))
        o.matrix_world = frame_at(xx, line_y) @ Matrix.Translation((0, 0, 5.2 - sag))
        houses.append((o, line_y, 0, 4.0))
    cu = bpy.data.curves.new('line', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.012
    sp = cu.splines.new('POLY'); sp.points.add(20)
    for k in range(21):
        t = k / 20; xx = -E.STREET + t * 2 * E.STREET; sag = 0.35 * (1 - ((xx / 2.8) ** 2))
        sp.points[k].co = (xx, line_y, hz(xx, line_y) + 5.2 - sag, 1)
    lo = bpy.data.objects.new('clothline', cu); sc.collection.objects.link(lo); cu.materials.append(bpy.data.materials['rope'] if 'rope' in bpy.data.materials else wood)
    houses.append((lo, line_y, 0, 4.0))
    # ---------- dappled light: camera-invisible palm casters on the sun side (left, behind the houses) ----------
    if hasattr(E, 'make_palm'):
        for k in range(7):
            o = E.make_palm(-E.STREET - rnd.uniform(4.0, 7.0), rnd.uniform(-18, 14), rnd.uniform(8, 11), rnd.uniform(-0.5, 0.5), 700 + k)
            o.visible_camera = False; houses.append((o, 0, 0, 11))
    import human_real as HR
    vari = []
    poses = ['walk', 'walk', 'walk', 'stand', 'jar', 'walk', 'read', 'stand']
    for i in range(int(os.environ.get('NVARI', '16'))):
        p_ = poses[i % len(poses)]
        o = HR.make_egypt('eg%d' % i, p_, phase=rnd.random(), seed=i, h=rnd.uniform(1.6, 1.82))
        o.hide_render = True; o.hide_viewport = True; vari.append(o)
    crowd = []
    NC = int(os.environ.get('CROWD', '260')); NFAR = int(os.environ.get('CROWDFAR', '140'))
    for i in range(NC + NFAR):
        far = i >= NC
        side = rnd.choice([-1, 1])
        if far:
            xx = side * rnd.uniform(0.2, 2.8); yy = rnd.uniform(28.0, 50.0)
        else:
            xx = side * rnd.uniform(0.6, 2.6); yy = rnd.uniform(-9.5, 42.0)
            if yy < -3.0: yy = rnd.uniform(-3.0, 30.0)   # thin out right at the camera
            if -8.0 < yy < 0.5 and xx < -0.9: xx = rnd.uniform(-0.3, 2.6)       # keep the weaver's doorstep clear
        v = rnd.choice(vari); o = bpy.data.objects.new('crowd', v.data) if v.type == 'MESH' else v.copy()
        o.hide_viewport = False; sc.collection.objects.link(o)
        u = rnd.random()
        if u < 0.5:   dirn, spd = rnd.uniform(-0.3, 0.3), rnd.uniform(0.3, 0.6)             # walking away, up the street
        elif u < 0.72: dirn, spd = math.pi + rnd.uniform(-0.3, 0.3), -rnd.uniform(0.25, 0.5)  # coming down
        else:          dirn, spd = side * -1 * math.pi / 2 + rnd.uniform(-0.5, 0.5), 0.0    # standing, facing across / chatting
        for fr in (187, 750):
            y2 = yy + spd * (fr - 187) / 30.0
            o.matrix_world = frame_at(xx, y2, dirn + math.pi)
            o.keyframe_insert('location', frame=fr); o.keyframe_insert('rotation_euler', frame=fr)
        for fc in E._fcs(o):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        o.hide_render = True; o.keyframe_insert('hide_render', frame=187)
        o.hide_render = False; o.keyframe_insert('hide_render', frame=E.RISE0 + 40 + int(max(0, min(yy, 42)) * 0.5))
        crowd.append(o)
    # ---------- the weaver himself at his door, under a small oil lamp ----------
    wv = HR.make_egypt('weaver', 'reach', phase=0.0, seed=3, h=1.72)
    wv.hide_viewport = False
    wv.matrix_world = frame_at(-1.45, -6.0, float(os.environ.get('WEAVYAW', '-1.07')))
    wv.hide_render = True; wv.keyframe_insert('hide_render', frame=187)
    wv.hide_render = False; wv.keyframe_insert('hide_render', frame=E.RISE0 + 50)
    P['weaver'] = wv
    lampm, _ = E.mat_principled('oillamp', (0.2, 0.08, 0.02), 0.5, 0.2, emit=(1.0, 0.55, 0.18), emit_s=6.0)
    bm_ = bmesh.new(); bmesh.ops.create_uvsphere(bm_, u_segments=10, v_segments=6, radius=0.05)
    lp = E.obj_from_bm('oillamp', bm_, [lampm], frame_at(-1.95, -5.35) @ Matrix.Translation((0, 0, 2.15)))
    lp.pass_index = 1; E.rise(lp, E.RISE0 + 20, E.RISE0 + 58, 3.0)
    pl = bpy.data.lights.new('lampwarm', 'POINT'); pl.energy = float(os.environ.get('LAMPE', '90')); pl.color = (1.0, 0.55, 0.22); pl.shadow_soft_size = 0.15
    plo = bpy.data.objects.new('lampwarm', pl); sc.collection.objects.link(plo)
    plo.matrix_world = frame_at(-1.75, -5.5) @ Matrix.Translation((0, 0, 2.0))
    pl.keyframe_insert('energy', frame=E.RISE0 + 56); pl.energy = 0.0; pl.keyframe_insert('energy', frame=E.RISE0 + 30)
    # dropped thread on the doorstep sand (red + indigo)
    for k, (mn, col) in enumerate((('thr_r', (0.55, 0.05, 0.03)), ('thr_b', (0.05, 0.07, 0.3)), ('thr_r2', (0.6, 0.12, 0.03)))):
        tm, _ = E.mat_principled(mn, col, 0.6, 0.3, sheen=0.5)
        cu = bpy.data.curves.new(mn, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.003
        sp = cu.splines.new('POLY'); npt = 14; sp.points.add(npt - 1)
        x0, y0 = rnd.uniform(-2.4, -1.5), rnd.uniform(-5.5, -2.5); ang = rnd.uniform(0, 6.28)
        for j in range(npt):
            ang += rnd.uniform(-0.9, 0.9); x0 += 0.07 * math.cos(ang); y0 += 0.07 * math.sin(ang)
            sp.points[j].co = (x0, y0, hz(x0, y0) + 0.002, 1)
        to = bpy.data.objects.new(mn, cu); sc.collection.objects.link(to); cu.materials.append(tm)
        houses.append((to, y0, 0, 0.3))
    # ---------- warm bounce: light off the sunlit sand/walls fills the shaded street faces ----------
    for sgn in (-1, 1):
        bl = bpy.data.lights.new('bounce', 'SUN'); bl.energy = float(os.environ.get('BOUNCE', '0.7')); bl.color = (1.0, 0.62, 0.38)
        bl.use_shadow = False; bl.angle = math.radians(30)
        bo = bpy.data.objects.new('bounce', bl); sc.collection.objects.link(bo)
        bo.rotation_euler = Vector((sgn, 0.25, -0.35)).normalized().to_track_quat('-Z', 'Y').to_euler()
    P['crowd'] = crowd
    return P
