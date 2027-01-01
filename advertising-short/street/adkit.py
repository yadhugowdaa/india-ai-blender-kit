# Shared pieces for the Advertising Short (S008?), vertical 1080x1920, 30 fps.
# Every scene script: import adkit as A; sc, cam, cam_d = A.setup(scene_id) ... A.finish(sc)
# Render any frame range on any computer:  FA=.. FB=.. RES=100 SPP=16 [GPU=OPTIX] blender -b -P sceneXX.py
# Frames are GLOBAL video frames (1 = first frame of the voice), so ranges from different computers just line up.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Matrix
import kit30 as K

FPS = 30
# scene id -> (first global frame, last global frame), from script + measured pauses (estimates, +-3 frames)
SCENES = {
    '01': (1, 105),      # 0.0-3.5  $1.3 trillion planet, coin-sun rises
    '02': (106, 186),    # 3.5-6.2  screens switch off in a wave, relight to dawn
    '03': (187, 450),    # 6.2-15.0 Egypt street, runaway, notice + coin
    '04': (451, 621),    # 15.0-20.7 notice line glows, weaver shop relights warm
    '05': (622, 750),    # 20.7-25.0 readers, gold threads to the shop
    '06': (751, 867),    # 25.0-28.9 threads weave a banner, sky time-lapse, film burn
    '07': (868, 1104),   # 28.9-36.8 shopkeepers paste signs, printing roller, one page
    '08': (1105, 1416),  # 36.8-47.2 Palmer 1841, ad cards, 25% coin
    '09': (1417, 1503),  # 47.2-50.1 V. B. PALMER lit office, 2.5 s hold
    '10': (1504, 1701),  # 50.1-56.7 page fills with ads, bends into planet, coin-sun again
}
def t2f(t): return 1 + round(t * FPS)

def setup(scene_id):
    a, b = SCENES[scene_id]
    sc, cam, cam_d = K.setup(b)
    sc.frame_start = a; sc.frame_end = b
    sc.render.resolution_x = 1080; sc.render.resolution_y = 1920
    # look: Standard + Medium High Contrast (AgX washed the sun/coin and desaturated screens)
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'Medium High Contrast'
    sc.render.image_settings.color_mode = 'RGB'
    sc.cycles.samples = K.SPP
    cam_d.sensor_fit = 'HORIZONTAL'
    return sc, cam, cam_d

# ---------------- planet ----------------
class Planet:
    def __init__(self, R=150.0):
        self.R = R
        self.obj = K.planet(R)
    def hz(self, x, y):
        R = self.R; return math.sqrt(max(R * R - x * x - y * y, 0)) - R
    def up(self, x, y):
        return Vector((x, y, self.hz(x, y) + self.R)).normalized()
    def on(self, x, y, lift=0.0):
        return Vector((x, y, self.hz(x, y))) + self.up(x, y) * lift
    def true_surface(self, x0=-400, x1=400, y0=-200, y1=1000, cell=2.5):
        """FIX for floating props: the UV sphere's top is a low-poly cone (R3000/128 rings = 73 m per ring), so the
        rendered ground sits up to ~0.2 m BELOW hz() near the camera. This adds a fine grid lying exactly on the
        sphere over the area the camera sees, parented to the planet (same material, moves with it)."""
        import bmesh
        nx, ny = int((x1 - x0) / cell) + 1, int((y1 - y0) / cell) + 1
        bm = bmesh.new(); vs = []
        for j in range(ny):
            for i in range(nx):
                x, y = x0 + i * cell, y0 + j * cell
                vs.append(bm.verts.new((x, y, self.hz(x, y) + self.R)))   # planet object sits at z = -R
        for j in range(ny - 1):
            for i in range(nx - 1):
                k = j * nx + i; bm.faces.new((vs[k], vs[k + 1], vs[k + 1 + nx], vs[k + nx]))
        me = bpy.data.meshes.new('ground_true'); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        g = bpy.data.objects.new('ground_true', me); bpy.context.scene.collection.objects.link(g)
        g.parent = self.obj; g.matrix_parent_inverse.identity()
        for m in self.obj.data.materials: me.materials.append(m)
        # sink the coarse sphere a little so it never pokes through the fine grid
        return g


# ---------------- molten flow (shared by the sun and the coin face) ----------------
def molten_flow(nt, vec_socket, r, t_keys=((1, 0.0), (1800, 4.0)), cream=(1.0, 0.88, 0.66), rust=(0.60, 0.25, 0.09), stretch=2.2):
    """Big smeared molten blotches like his sun: 2 octaves of distorted noise, stretched sideways, sharp two-tone ramp.
    Returns a colour output socket."""
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0 / r, stretch / r, 1.0 / r)
    nt.links.new(vec_socket, mp.inputs['Vector'])
    warp = nt.nodes.new('ShaderNodeTexNoise'); warp.noise_dimensions = '4D'; warp.inputs['Scale'].default_value = 1.1
    warp.inputs['Detail'].default_value = 2; nt.links.new(mp.outputs[0], warp.inputs['Vector'])
    keyv(warp.inputs['W'], list(t_keys))
    wsub = nt.nodes.new('ShaderNodeVectorMath'); wsub.operation = 'SUBTRACT'; wsub.inputs[1].default_value = (0.5, 0.5, 0.5)
    nt.links.new(warp.outputs['Color'], wsub.inputs[0])
    wsc = nt.nodes.new('ShaderNodeVectorMath'); wsc.operation = 'SCALE'; wsc.inputs['Scale'].default_value = 1.6
    nt.links.new(wsub.outputs[0], wsc.inputs[0])
    wad = nt.nodes.new('ShaderNodeVectorMath'); wad.operation = 'ADD'
    nt.links.new(mp.outputs[0], wad.inputs[0]); nt.links.new(wsc.outputs[0], wad.inputs[1])
    n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.noise_dimensions = '4D'; n1.inputs['Scale'].default_value = 2.6
    n1.inputs['Detail'].default_value = 4; n1.inputs['Roughness'].default_value = 0.55; n1.inputs['Distortion'].default_value = 0.4
    nt.links.new(wad.outputs[0], n1.inputs['Vector']); keyv(n1.inputs['W'], [(f, v * 0.6) for f, v in t_keys])
    cr = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(n1.outputs['Fac'], cr.inputs[0])
    cr.color_ramp.elements[0].position = 0.47; cr.color_ramp.elements[0].color = (*rust, 1)
    e = cr.color_ramp.elements.new(0.53); e.color = (*[c * 0.92 + 0.08 for c in cream], 1)
    cr.color_ramp.elements[-1].position = 0.75; cr.color_ramp.elements[-1].color = (*cream, 1)
    return cr.outputs[0]

def keyv(sock, vals): return K.keyv(sock, vals)

def molten_sun(loc, r, strength=1.05):
    """Giant sun sphere with big molten flow + darker limb + halo (shared sun for every scene)."""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=128, ring_count=64)
    s = bpy.context.active_object; bpy.ops.object.shade_smooth()
    m, nt, out = K.node_mat('sun_molten')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    col = molten_flow(nt, tc.outputs['Object'], r * 0.55)
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.3
    limb = nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(lw.outputs['Facing'], limb.inputs[0])
    nt.links.new(col, limb.inputs[1]); limb.inputs[2].default_value = (0.9, 0.45, 0.18, 1)
    e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(limb.outputs[0], e.inputs['Color']); e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], out.inputs[0]); s.data.materials.append(m); s.visible_shadow = False; s.pass_index = 1
    cam = bpy.context.scene.camera
    hp, hmu = K.halo(Vector(loc), r * 1.1, cam.location if cam else Vector((0, -50, 5)), (1.0, 0.6, 0.3), 2.0)
    hp.pass_index = 1
    return s, e


# ---------------- layered cloud decks (depth in the sky) ----------------
def cloud_deck(z, size, sun_loc, dark=(0.03, 0.035, 0.07), lit=(1.0, 0.55, 0.28), density=0.55, scale=6.0, stretch=3.0,
               lit_pow=6.0, strength=1.0, drift=(0.0, 0.0), nf=1800, center=(0, 0)):
    """Big camera-only emissive plane at height z with stretched noise clouds. Lit warm toward the sun, navy elsewhere.
    Stack 2-3 at different heights/scales for depth."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(center[0], center[1], z)); p = bpy.context.active_object
    p.scale = (size, size, 1)
    m, nt, out = K.node_mat('clouds%d' % int(z))
    m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale / size, scale * stretch / size, 1)
    nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])
    K.keyv(mp.inputs['Location'], [(1, (0, 0, 0)), (nf, (drift[0], drift[1], 0))])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.0; n.inputs['Detail'].default_value = 7
    n.inputs['Roughness'].default_value = 0.6; n.inputs['Distortion'].default_value = 0.5
    nt.links.new(mp.outputs[0], n.inputs['Vector'])
    al = nt.nodes.new('ShaderNodeMapRange'); al.inputs['From Min'].default_value = 1.0 - density; al.inputs['From Max'].default_value = 1.0 - density + 0.22
    nt.links.new(n.outputs['Fac'], al.inputs['Value'])
    # edge fade so the plane's border never shows
    tc = nt.nodes.new('ShaderNodeTexCoord'); gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    gm = nt.nodes.new('ShaderNodeMapping'); gm.inputs['Scale'].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs['Object'], gm.inputs['Vector']); nt.links.new(gm.outputs[0], gr.inputs['Vector'])
    fm = nt.nodes.new('ShaderNodeMath'); fm.operation = 'MULTIPLY'
    nt.links.new(al.outputs[0], fm.inputs[0]); nt.links.new(gr.outputs['Fac'], fm.inputs[1])
    # warm toward the sun: dot(view dir, sun dir)
    vd = nt.nodes.new('ShaderNodeVectorMath'); vd.operation = 'SUBTRACT'; vd.inputs[1].default_value = tuple(sun_loc)
    nt.links.new(geo.outputs['Position'], vd.inputs[0])
    ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; nt.links.new(vd.outputs[0], ln.inputs[0])
    dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = size * 0.35
    nt.links.new(ln.outputs['Value'], dv.inputs[0])
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; inv.use_clamp = True
    nt.links.new(dv.outputs[0], inv.inputs[1])
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = lit_pow / 3.0
    nt.links.new(inv.outputs[0], pw.inputs[0])
    # cloud body shading: thicker = darker underside, thin edges catch light
    sh = nt.nodes.new('ShaderNodeMapRange'); sh.inputs['From Min'].default_value = 0.5; sh.inputs['From Max'].default_value = 0.9
    sh.inputs['To Min'].default_value = 1.0; sh.inputs['To Max'].default_value = 0.45; nt.links.new(n.outputs['Fac'], sh.inputs['Value'])
    cm = nt.nodes.new('ShaderNodeMix'); cm.data_type = 'RGBA'; nt.links.new(pw.outputs[0], cm.inputs['Factor'])
    cm.inputs[6].default_value = (*dark, 1); cm.inputs[7].default_value = (*lit, 1)
    cs = nt.nodes.new('ShaderNodeMix'); cs.data_type = 'RGBA'; cs.blend_type = 'MULTIPLY'; cs.inputs['Factor'].default_value = 1.0
    nt.links.new(cm.outputs[2], cs.inputs[6]); nt.links.new(sh.outputs[0], cs.inputs[7])
    e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(cs.outputs[2], e.inputs['Color']); e.inputs['Strength'].default_value = strength
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(fm.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    p.data.materials.append(m)
    p.visible_shadow = False; p.visible_diffuse = False; p.visible_glossy = False; p.visible_transmission = False
    p.pass_index = 1
    return p, cm

# ---------------- coin-sun (the motif) ----------------
def banded_sun(coin, r, bandx=0.3, bands=2.4, blo=0.42, rimk=0.55, calm_text=None):
    """THE shared sun look (1 Jan, newspaper 1104 v4): creamy face with clear horizontal molten bands, no bead ring, one thin plain rim."""
    # 07 look: no bead ring (read as rivets/arch), thin dim rim, full molten bands on the face (no calm text disc)
    for ch in list(coin.children):
        if ch.type == 'MESH' and ch.data.name.startswith('Sphere'): bpy.data.objects.remove(ch)
    _tori = [ch for ch in coin.children if ch.type == 'MESH' and ch.data.name.startswith('Torus')]
    for ch in sorted(_tori, key=lambda o: o.dimensions.x)[:-1]: bpy.data.objects.remove(ch)   # drop the inner ring (double arch)
    for ch in [c for c in coin.children if c.type == 'MESH' and c.data.name.startswith('Torus')]:
        _mat = ch.data.materials[0]; _loc = ch.location.copy(); bpy.data.objects.remove(ch)
        bpy.ops.mesh.primitive_torus_add(major_radius=r * 0.975, minor_radius=r * 0.022, major_segments=192, minor_segments=12)
        _t = bpy.context.active_object; bpy.ops.object.shade_smooth(); _t.parent = coin; _t.location = _loc; _t.pass_index = 1; _t.visible_shadow = False
        _t.data.materials.append(_mat)
    _cm = coin.data.materials[0].node_tree
    for n in _cm.nodes:
        if n.type == 'MAP_RANGE' and abs(n.inputs['From Min'].default_value - 0.55) < 1e-3 and not calm_text: n.inputs['To Min'].default_value = 0.0
    for n in _cm.nodes:
        if n.type == 'MAPPING' and abs(n.inputs['Scale'].default_value[0] * r * 0.5 - 1) < 0.05:
            n.inputs['Scale'].default_value = (bandx / (r * 0.5), bands / (r * 0.5), 1.0 / (r * 0.5))
        if n.type == 'VALTORGB' and len(n.color_ramp.elements) == 3 and abs(n.color_ramp.elements[0].position - 0.47) < 1e-3:
            el = n.color_ramp.elements; el[0].position = blo; el[0].color = (0.96, 0.52, 0.22, 1); el[1].position = 0.56; el[2].position = 0.78
    for n in _cm.nodes:   # no dark inner ring line on the face
        if n.type == 'VALTORGB':
            for e in n.color_ramp.elements:
                if abs(e.position - 0.83) < 1e-3: e.color = (1.0, 1.0, 1.0, 1)
    _rims = [c for c in coin.children if c.type == 'MESH' and c.data.name.startswith('Torus')]
    _rm = _rims[0].data.materials[0] if _rims else None
    if _rm:
        for n in _rm.node_tree.nodes:
            if n.type == 'EMISSION': n.inputs['Strength'].default_value *= rimk
            if n.type == 'VALTORGB': n.color_ramp.elements[-1].color = (0.98, 0.70, 0.36, 1); n.color_ramp.elements[0].color = (0.30, 0.09, 0.01, 1)

def coin_sun(loc, r, strength=1.35, text=(('$1.3', 0.62, 0.20), ('TRILLION', 0.25, -0.36)), ancient=None, worn=0.0, soft=True, banded=True):
    """Gold coin that IS the sun. Faces -Y (the camera side). Creamy banded flow on the face
    (fix for yesterday's 'blotchy' sun), minted rim rings, stamped serif text in relief.
    ancient: keyable face swap is done by hiding text objects and raising 'age' (0 modern -> 1 worn/ancient).
    Returns (coin_obj, emission_node, text_objs, age_socket)."""
    WORN = worn
    bpy.ops.mesh.primitive_cylinder_add(vertices=192, radius=r, depth=r * 0.12, location=loc)
    coin = bpy.context.active_object; coin.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.shade_smooth()
    m, nt, out = K.node_mat('coin')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    # banded flow: wave rings distorted by slow 4D noise = creamy molten surface
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 1.2 / r * 10
    nz.inputs['Detail'].default_value = 3; nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    K.keyv(nz.inputs['W'], [(1, 0.0), (1800, 6.0)])
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'RINGS'; wv.inputs['Scale'].default_value = 0.9 / r * 10
    wv.inputs['Distortion'].default_value = 2.5; wv.inputs['Detail'].default_value = 3; wv.inputs['Detail Roughness'].default_value = 0.4
    ad = nt.nodes.new('ShaderNodeVectorMath'); ad.operation = 'ADD'
    nt.links.new(tc.outputs['Object'], ad.inputs[0]); nt.links.new(nz.outputs['Color'], ad.inputs[1])
    nt.links.new(ad.outputs[0], wv.inputs['Vector'])
    fine = nt.nodes.new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = 60 / r * 10; fine.inputs['Detail'].default_value = 8
    nt.links.new(tc.outputs['Object'], fine.inputs['Vector'])
    wsoft = nt.nodes.new('ShaderNodeMapRange'); wsoft.inputs['To Min'].default_value = 0.38; wsoft.inputs['To Max'].default_value = 0.62
    nt.links.new(wv.outputs['Fac'], wsoft.inputs['Value'])
    nz2 = nt.nodes.new('ShaderNodeMixRGB'); nz2.inputs[0].default_value = 0.5
    nt.links.new(wsoft.outputs[0], nz2.inputs[1]); nt.links.new(nz.outputs['Fac'], nz2.inputs[2])
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.inputs[0].default_value = 0.04
    nt.links.new(nz2.outputs[0], mx.inputs[1]); nt.links.new(fine.outputs['Fac'], mx.inputs[2])
    mcol = molten_flow(nt, tc.outputs['Object'], r * 0.5, cream=((1.0, 0.88, 0.62) if soft else (1.0, 0.84, 0.48)), rust=((0.93, 0.60, 0.30) if soft else (0.80, 0.38, 0.09)), stretch=1.6)
    # calm the flow behind the lettering: inner disc blends toward smooth warm gold
    calm = nt.nodes.new('ShaderNodeMapRange'); calm.interpolation_type = 'SMOOTHSTEP'
    calm.inputs['From Min'].default_value = 0.55; calm.inputs['From Max'].default_value = 0.82
    calm.inputs['To Min'].default_value = 0.72; calm.inputs['To Max'].default_value = 0.0
    _len = nt.nodes.new('ShaderNodeVectorMath'); _len.operation = 'LENGTH'
    _sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], _sep.inputs[0])
    _cmb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(_sep.outputs['X'], _cmb.inputs[0]); nt.links.new(_sep.outputs['Y'], _cmb.inputs[1])
    nt.links.new(_cmb.outputs[0], _len.inputs[0])
    _rr = nt.nodes.new('ShaderNodeMath'); _rr.operation = 'DIVIDE'; _rr.inputs[1].default_value = r
    nt.links.new(_len.outputs['Value'], _rr.inputs[0]); nt.links.new(_rr.outputs[0], calm.inputs['Value'])
    cmix = nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(calm.outputs[0], cmix.inputs[0])
    nt.links.new(mcol, cmix.inputs[1]); cmix.inputs[2].default_value = (1.0, 0.74, 0.36, 1)
    class _C: pass
    cr = _C(); cr.outputs = [cmix.outputs[0]]
    # rim rings by radius
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    cmb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(sep.outputs['X'], cmb.inputs[0]); nt.links.new(sep.outputs['Y'], cmb.inputs[1])
    ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; nt.links.new(cmb.outputs[0], ln.inputs[0])
    rr = nt.nodes.new('ShaderNodeMath'); rr.operation = 'DIVIDE'; rr.inputs[1].default_value = r
    nt.links.new(ln.outputs['Value'], rr.inputs[0])
    ring = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(rr.outputs[0], ring.inputs[0])
    ring.color_ramp.elements[0].position = 0.80; ring.color_ramp.elements[0].color = (1, 1, 1, 1)
    for p, v in ((0.83, 0.6), (0.86, 1.0), (0.93, 1.12)):
        e = ring.color_ramp.elements.new(p); e.color = (v, v, v, 1)
    ring.color_ramp.elements[-1].position = 1.0; ring.color_ramp.elements[-1].color = (0.75, 0.75, 0.75, 1)
    mul = nt.nodes.new('ShaderNodeMixRGB'); mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1.0
    nt.links.new(cr.outputs[0], mul.inputs[1]); nt.links.new(ring.outputs[0], mul.inputs[2])
    # worn: patina blotches + fine scratches (old gold, not a fresh yellow disc)
    if worn > 0:
        pat = nt.nodes.new('ShaderNodeTexNoise'); pat.inputs['Scale'].default_value = 1.2 / r * 10; pat.inputs['Detail'].default_value = 3
        nt.links.new(tc.outputs['Object'], pat.inputs['Vector'])
        pr = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(pat.outputs['Fac'], pr.inputs[0])
        pr.color_ramp.elements[0].position = 0.42; pr.color_ramp.elements[0].color = (0.55, 0.34, 0.16, 1)
        pr.color_ramp.elements[1].position = 0.62; pr.color_ramp.elements[1].color = (1, 1, 1, 1)
        scm = nt.nodes.new('ShaderNodeMapping'); scm.inputs['Scale'].default_value = (14 / r * 10, 0.6 / r * 10, 1); scm.inputs['Rotation'].default_value = (0, 0, 0.5)
        nt.links.new(tc.outputs['Object'], scm.inputs['Vector'])
        scr = nt.nodes.new('ShaderNodeTexNoise'); scr.inputs['Scale'].default_value = 1.0; scr.inputs['Detail'].default_value = 2
        nt.links.new(scm.outputs[0], scr.inputs['Vector'])
        sr = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(scr.outputs['Fac'], sr.inputs[0])
        sr.color_ramp.elements[0].position = 0.60; sr.color_ramp.elements[0].color = (1, 1, 1, 1)
        sr.color_ramp.elements[1].position = 0.66; sr.color_ramp.elements[1].color = (0.7, 0.55, 0.4, 1)
        w1 = nt.nodes.new('ShaderNodeMixRGB'); w1.blend_type = 'MULTIPLY'; w1.inputs[0].default_value = worn * 1.6
        nt.links.new(mul.outputs[0], w1.inputs[1]); nt.links.new(pr.outputs[0], w1.inputs[2])
        w2 = nt.nodes.new('ShaderNodeMixRGB'); w2.blend_type = 'MULTIPLY'; w2.inputs[0].default_value = min(1.0, worn * 1.4)
        nt.links.new(w1.outputs[0], w2.inputs[1]); nt.links.new(sr.outputs[0], w2.inputs[2])
        mul = w2
    # age: 0 modern bright mint -> 1 ancient worn (darker, redder, more noise)
    age = nt.nodes.new('ShaderNodeValue'); age.outputs[0].default_value = 0.0
    worn = nt.nodes.new('ShaderNodeMixRGB'); worn.blend_type = 'MULTIPLY'
    nt.links.new(age.outputs[0], worn.inputs[0]); nt.links.new(mul.outputs[0], worn.inputs[1])
    worn.inputs[2].default_value = (1.0, 0.62, 0.32, 1)
    em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(worn.outputs[0], em.inputs['Color'])
    em.inputs['Strength'].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    coin.data.materials.append(m); coin.visible_shadow = False; coin.pass_index = 1  # 1 = no haze
    # stamped text
    tm, tnt, tout = K.node_mat('cointxt')
    te = tnt.nodes.new('ShaderNodeEmission'); te.inputs['Color'].default_value = (0.32, 0.08, 0.01, 1); te.inputs['Strength'].default_value = strength * 0.4
    tlw = tnt.nodes.new('ShaderNodeLayerWeight'); tlw.inputs['Blend'].default_value = 0.45
    te2 = tnt.nodes.new('ShaderNodeEmission'); te2.inputs['Color'].default_value = (1.0, 0.92, 0.65, 1); te2.inputs['Strength'].default_value = strength * 1.6
    tmx = tnt.nodes.new('ShaderNodeMixShader'); tnt.links.new(tlw.outputs['Facing'], tmx.inputs[0])
    tnt.links.new(te.outputs[0], tmx.inputs[1]); tnt.links.new(te2.outputs[0], tmx.inputs[2]); tnt.links.new(tmx.outputs[0], tout.inputs[0])
    txts = []
    for body, size, yoff in (text or ()):
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = body
        cu.font = bpy.data.fonts.load(SERIF); cu.size = r * size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
        cu.extrude = r * size * 0.04; cu.bevel_depth = r * size * 0.012
        o = bpy.data.objects.new('cointxt', cu); bpy.context.scene.collection.objects.link(o)
        o.parent = coin; o.location = (r * 0.012 * (1 if yoff > 0 else -1) * WORN * 2, r * yoff, r * 0.061)
        o.rotation_euler = (0, 0, math.radians(-2.5 * WORN * 2 if yoff > 0 else 1.5 * WORN * 2))
        o.data.materials.append(tm); o.visible_shadow = False; o.pass_index = 1; txts.append(o)
    bpy.ops.mesh.primitive_torus_add(major_radius=r * 0.955, minor_radius=r * 0.04, major_segments=192, minor_segments=16)
    rim = bpy.context.active_object; bpy.ops.object.shade_smooth()
    rim.parent = coin; rim.location = (0, 0, r * 0.06); rim.pass_index = 1; rim.visible_shadow = False
    bpy.ops.mesh.primitive_torus_add(major_radius=r * 0.80, minor_radius=r * 0.012, major_segments=192, minor_segments=12)
    rim2 = bpy.context.active_object; bpy.ops.object.shade_smooth()
    rim2.parent = coin; rim2.location = (0, 0, r * 0.06); rim2.pass_index = 1; rim2.visible_shadow = False
    rm, rnt, rout = K.node_mat('coinrim')
    geo = rnt.nodes.new('ShaderNodeNewGeometry')
    dl = rnt.nodes.new('ShaderNodeVectorMath'); dl.operation = 'DOT_PRODUCT'; dl.inputs[1].default_value = (-0.5, -0.6, 0.62)
    rnt.links.new(geo.outputs['Normal'], dl.inputs[0])
    rmp = rnt.nodes.new('ShaderNodeValToRGB'); rnt.links.new(dl.outputs['Value'], rmp.inputs[0])
    rmp.color_ramp.elements[0].position = 0.0; rmp.color_ramp.elements[0].color = (0.35, 0.10, 0.01, 1)
    rmp.color_ramp.elements[1].position = 0.75; rmp.color_ramp.elements[1].color = ((0.95, 0.80, 0.52, 1) if soft else (1.0, 0.92, 0.62, 1))
    rem = rnt.nodes.new('ShaderNodeEmission'); rnt.links.new(rmp.outputs[0], rem.inputs['Color']); rem.inputs['Strength'].default_value = strength * (0.7 if soft else 1.2)
    rnt.links.new(rem.outputs[0], rout.inputs[0])
    rim.data.materials.append(rm); rim2.data.materials.append(rm)
    # period-style bead ring (like old minted coins)
    if WORN > 0:
        import random as _r
        rg = _r.Random(5)
        for i in range(72):
            ang = 2 * math.pi * i / 72
            bpy.ops.mesh.primitive_uv_sphere_add(radius=r * 0.016 * rg.uniform(0.8, 1.15), segments=10, ring_count=6,
                                                 location=(math.cos(ang) * r * 0.875, math.sin(ang) * r * 0.875, r * 0.06))
            bd = bpy.context.active_object; bd.parent = coin; bd.pass_index = 1; bd.visible_shadow = False
            bd.data.materials.append(rm)
            if soft: bd.scale = (0.8, 0.8, 0.8)
    # soft glow halo behind the coin (in 3D, so backlit silhouettes stay black)
    cam = bpy.context.scene.camera
    hp, hmu = K.halo(Vector(loc), r * 1.15, cam.location if cam else Vector((0, -50, 5)), (1.0, 0.45, 0.12), 3.0)
    hp.pass_index = 1; hp.parent = coin; hp.matrix_parent_inverse = coin.matrix_world.inverted()
    if banded: banded_sun(coin, r, calm_text=bool(text))
    return coin, em, txts, age.outputs[0]

SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
if not os.path.exists(SERIF):  # laptop (Windows)
    SERIF = 'C:/Windows/Fonts/georgiab.ttf'

# ---------------- sky presets (navy depth + stars, warm only near the sun) ----------------
DUSK_BLUE = dict(grad=[(0.16, 0.09, 0.07), (0.035, 0.045, 0.10), (0.004, 0.008, 0.03)], glow=(0.55, 0.26, 0.08), stars=1.6)
HAZE_DUSK = (0.24, 0.15, 0.14)
NIGHT = dict(grad=[(0.10, 0.045, 0.03), (0.02, 0.018, 0.045), (0.002, 0.003, 0.014)], glow=(0.22, 0.08, 0.02), stars=2.5)
DAWN = dict(grad=[(0.55, 0.28, 0.10), (0.16, 0.10, 0.10), (0.02, 0.03, 0.07)], glow=(0.9, 0.45, 0.12), stars=0.0)
def sky(sc, sun_dir, keys, glow_pow=40.0, clouds=0.35, cloud_col=(0.09, 0.05, 0.05), nf=1800):
    """keys = [(frame, preset_dict)] -> relight in one shot by keying between presets"""
    return K.sky(sc, tuple(Vector(sun_dir).normalized()), [(f, p['grad']) for f, p in keys], [(f, p['glow']) for f, p in keys],
                 glow_pow=glow_pow, clouds=clouds, cloud_col=cloud_col, stars_keys=[(f, p['stars']) for f, p in keys], nf=nf)

def sun_lights(sun_dir, key_e=2.5, key_col=(1.0, 0.72, 0.42), fill_e=0.25, fill_col=(0.5, 0.6, 1.0)):
    """Key from BEHIND (from the sun toward camera) + weak cool fill from camera side."""
    sc = bpy.context.scene
    k = bpy.data.lights.new('key', 'SUN'); k.energy = key_e; k.color = key_col; k.angle = math.radians(4)
    ko = bpy.data.objects.new('key', k); sc.collection.objects.link(ko)
    ko.rotation_euler = (-Vector(sun_dir).normalized()).to_track_quat('-Z', 'Y').to_euler()
    f = bpy.data.lights.new('fill', 'SUN'); f.energy = fill_e; f.color = fill_col
    fo = bpy.data.objects.new('fill', f); sc.collection.objects.link(fo); fo.rotation_euler = (math.radians(60), 0, 0)
    return k, f

def silhouette_mat(): return K.silhouette_mat()

# ---------------- finishing: haze over ground (not sky), soft glow, slight barrel ----------------
def _out(node, *names):
    for n in names:
        if n in node.outputs: return node.outputs[n]
    raise KeyError(names)

def finish(sc, haze=0.45, haze_col=(0.09, 0.045, 0.045), mist_start=8, mist_depth=110, barrel=0.06, glow_thr=1.2, glow_mix=-0.8):
    """Works on Blender 4.2 (cloud, old) and 5.x (laptop + cloud 5.3.0 = the standard now)."""
    sc.render.film_transparent = True
    vl = sc.view_layers[0]; vl.use_pass_mist = True; vl.use_pass_environment = True; vl.use_pass_object_index = True
    sc.world.mist_settings.start = mist_start; sc.world.mist_settings.depth = mist_depth; sc.world.mist_settings.falloff = 'LINEAR'
    B5 = bpy.app.version >= (5, 0, 0)
    if B5:
        ct = bpy.data.node_groups.new('comp', 'CompositorNodeTree'); sc.compositing_node_group = ct
        ct.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        MATH = 'ShaderNodeMath'
    else:
        sc.use_nodes = True; ct = sc.node_tree; ct.nodes.clear(); MATH = 'CompositorNodeMath'
    rl = ct.nodes.new('CompositorNodeRLayers'); rl.scene = sc
    def math(op, a_, b_):
        n = ct.nodes.new(MATH); n.operation = op
        for k, v in enumerate((a_, b_)):
            if isinstance(v, (int, float)): n.inputs[k].default_value = v
            else: ct.links.new(v, n.inputs[k])
        return n.outputs[0]
    f = math('MULTIPLY', _out(rl, 'Mist'), haze)
    f = math('MULTIPLY', f, _out(rl, 'Alpha'))
    idm = ct.nodes.new('CompositorNodeIDMask')
    if B5: idm.inputs['Index'].default_value = 1
    else: idm.index = 1
    ct.links.new(_out(rl, 'IndexOB', 'Object Index'), idm.inputs[0])
    f = math('MULTIPLY', f, math('SUBTRACT', 1.0, idm.outputs[0]))
    if B5:
        mx = ct.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        ct.links.new(f, mx.inputs['Factor']); ct.links.new(_out(rl, 'Image'), mx.inputs[6]); mx.inputs[7].default_value = (*haze_col, 1)
        mix_out = mx.outputs[2]
    else:
        mx = ct.nodes.new('CompositorNodeMixRGB'); mx.inputs[2].default_value = (*haze_col, 1)
        ct.links.new(f, mx.inputs[0]); ct.links.new(_out(rl, 'Image'), mx.inputs[1]); mix_out = mx.outputs[0]
    sa = ct.nodes.new('CompositorNodeSetAlpha'); ct.links.new(mix_out, sa.inputs['Image']); ct.links.new(_out(rl, 'Alpha'), sa.inputs['Alpha'])
    ao = ct.nodes.new('CompositorNodeAlphaOver')
    if B5:
        ct.links.new(_out(rl, 'Env', 'Environment'), ao.inputs['Background']); ct.links.new(sa.outputs[0], ao.inputs['Foreground'])
    else:
        ct.links.new(_out(rl, 'Env', 'Environment'), ao.inputs[1]); ct.links.new(sa.outputs[0], ao.inputs[2])
    gl = ct.nodes.new('CompositorNodeGlare')
    if B5:
        gl.inputs['Type'].default_value = 'Fog Glow'; gl.inputs['Quality'].default_value = 'High'
        gl.inputs['Threshold'].default_value = glow_thr; gl.inputs['Size'].default_value = 0.5
        gl.inputs['Strength'].default_value = max(0.0, 1.0 + glow_mix)  # old mix -0.8 ~ strength 0.2
    else:
        gl.glare_type = 'FOG_GLOW'; gl.quality = 'HIGH'; gl.threshold = glow_thr; gl.size = 9; gl.mix = glow_mix
    ct.links.new(ao.outputs[0], gl.inputs['Image'])
    ld = ct.nodes.new('CompositorNodeLensdist'); ld.inputs['Distortion'].default_value = barrel; ld.inputs['Dispersion'].default_value = 0.004
    if B5: ld.inputs['Fit'].default_value = True
    else: ld.use_fit = True
    ct.links.new(gl.outputs[0], ld.inputs['Image'])
    if B5:
        go = ct.nodes.new('NodeGroupOutput'); ct.links.new(ld.outputs[0], go.inputs[0])
    else:
        co = ct.nodes.new('CompositorNodeComposite'); ct.links.new(ld.outputs[0], co.inputs[0])
    if os.environ.get('SAVEBLEND'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVEBLEND'])
    K.render(sc, os.environ.get('OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'frames', '')))
