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

# ---------------- coin-sun (the motif) ----------------
def coin_sun(loc, r, strength=1.35, text=(('$1.3', 0.62, 0.20), ('TRILLION', 0.25, -0.36)), ancient=None, worn=0.0):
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
    cr = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(mx.outputs[0], cr.inputs[0])
    cr.color_ramp.elements[0].position = 0.40; cr.color_ramp.elements[0].color = (0.85, 0.36, 0.08, 1)
    e = cr.color_ramp.elements.new(0.50); e.color = (1.0, 0.70, 0.30, 1)
    cr.color_ramp.elements[-1].position = 0.9; cr.color_ramp.elements[-1].color = (1.0, 0.86, 0.50, 1)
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
    te = tnt.nodes.new('ShaderNodeEmission'); te.inputs['Color'].default_value = (0.55, 0.16, 0.02, 1); te.inputs['Strength'].default_value = strength * 0.45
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
    rmp.color_ramp.elements[1].position = 0.75; rmp.color_ramp.elements[1].color = (1.0, 0.92, 0.62, 1)
    rem = rnt.nodes.new('ShaderNodeEmission'); rnt.links.new(rmp.outputs[0], rem.inputs['Color']); rem.inputs['Strength'].default_value = strength * 1.2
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
    # soft glow halo behind the coin (in 3D, so backlit silhouettes stay black)
    cam = bpy.context.scene.camera
    hp, hmu = K.halo(Vector(loc), r * 1.15, cam.location if cam else Vector((0, -50, 5)), (1.0, 0.45, 0.12), 3.0)
    hp.pass_index = 1; hp.parent = coin; hp.matrix_parent_inverse = coin.matrix_world.inverted()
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
