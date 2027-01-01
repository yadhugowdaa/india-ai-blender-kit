# Ad Short scenes 06 + 07 (global frames 751-1104), one continuous shot with a 2D film burn at 865-870 (added in post).
# 06 (751-867): gold threads from the readers twist into one rope at the weaver's door, weave a gold banner that lifts
#     into the sky; camera tilts up after it; dawn -> night time-lapse, stars wheel = centuries pass.
# 07 (868-1104): stars settle; tilt down to a street of later-era shops, each shopkeeper puts up his own painted sign
#     (no text); a giant printing roller rolls in over the horizon like the sun (coin-sun behind it, dawn relight),
#     presses the shops flat and leaves ONE newspaper page over the planet; readers stand up on it; camera cranes over the
#     roller and glides down to ~3 m above the page (join to 08).
# Render:  FA=.. FB=.. RES=100 SPP=16 OUT=frames/ blender -b -P scene06_07.py   (laptop: GPU=OPTIX)
import sys, os, math, random
import bpy
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit30 as K
import adkit as A
import human_kit as H
import page_set as PS

sc, cam, cam_d = A.setup('06'); sc.frame_start = 751; sc.frame_end = 1104
random.seed(67)
T = lambda t: A.t2f(t)
P = A.Planet(150.0)
R = P.R
PART = os.environ.get('PART', 'all')   # 'egypt' skips the newspaper world, 'news' skips Egypt (faster builds per range)
FA = int(os.environ.get('FA', 751)); FB = int(os.environ.get('FB', 1104))
NEED_EGYPT = False  # scene 06 now lives in scene06.py (Egypt thread's set)
NEED_NEWS = FB >= 860

# ---------------- ground (planet) ----------------
# sand at Egypt dawn -> dark earth at night -> pale dusty street at the newspaper dawn
gm, gcm = K.streak_grass('ground', (0.10, 0.05, 0.02), (0.42, 0.25, 0.10), sx=30, sy=0.6, sheen=0.0, rough=0.9,
    keys_dark=[(790, (0.10, 0.05, 0.02, 1)), (850, (0.01, 0.01, 0.015, 1)), (880, (0.01, 0.01, 0.015, 1)), (915, (0.09, 0.06, 0.04, 1))],
    keys_light=[(790, (0.42, 0.25, 0.10, 1)), (850, (0.03, 0.03, 0.04, 1)), (880, (0.03, 0.03, 0.04, 1)), (915, (0.30, 0.22, 0.14, 1))])
P.obj.data.materials.append(gm)

# ---------------- sky + coin-sun ----------------
SUN_Y = 560.0
coin, cem, txts, age = A.coin_sun(Vector((0, SUN_Y, 0)), float(os.environ.get('SUNR', '260')), text=(), worn=float(os.environ.get('WORN', '0.08')), strength=float(os.environ.get('SUNS', '1.0')))
# banded sun look now lives in adkit.coin_sun (banded=True default)

age.default_value = 0.6
SZ = float(os.environ.get('SUNZ', '-95'))
DST = float(os.environ.get('DST', '235'))
for f, z in ((751, 30.0), (790, 24.0), (835, -500.0), (880, -500.0), (900, SZ - 190 + DST), (955, SZ - 175 + DST), (1000, SZ - 150), (1040, SZ - 60), (1104, SZ)):
    coin.location = (0, SUN_Y, z); coin.keyframe_insert('location', frame=f)
for f, h in ((840, False), (841, True), (884, True), (885, False)):
    coin.hide_render = h; coin.keyframe_insert('hide_render', frame=f)
sun_dir = Vector((0, SUN_Y, float(os.environ.get('KEYZ', '45'))))
key, fill = A.sun_lights(sun_dir, key_e=4.5)
for f, e in ((751, 4.5), (800, 3.0), (835, 0.15), (885, 0.15), (935, 2.5), (1010, 3.5), (1104, 4.5)):
    key.energy = e; key.keyframe_insert('energy', frame=f)
for f, e in ((751, 0.25), (835, 0.35), (960, 0.35), (1010, 0.45)):
    fill.energy = e; fill.keyframe_insert('energy', frame=f)
A.sky(sc, (0, 1, 0.06), [(790, A.DAWN), (845, A.NIGHT), (880, A.NIGHT), (915, A.DAWN)], nf=1104, clouds=0.0)
SUNLOC = Vector((0, SUN_Y, 60))
A.cloud_deck(160, 2400, SUNLOC, density=0.5, scale=5, stretch=3.5)
A.cloud_deck(70, 1400, SUNLOC, density=0.45, scale=9, stretch=4, lit_pow=9, center=(0, 250))
# soften the horizon -> mid sky join (hard band looked CG)
for n in sc.world.node_tree.nodes:
    if n.bl_idname == 'ShaderNodeMapRange' and abs(n.inputs['From Max'].default_value - 0.10) < 1e-4: n.inputs['From Max'].default_value = 0.28
    elif n.bl_idname == 'ShaderNodeMapRange' and abs(n.inputs['From Min'].default_value - 0.08) < 1e-4: n.inputs['From Min'].default_value = 0.15; n.inputs['From Max'].default_value = 0.6
# stars wheel: rotate the star lookup around the sky pole (fast in 06, settles in 07)
wn = sc.world.node_tree
vor = [n for n in wn.nodes if n.bl_idname == 'ShaderNodeTexVoronoi'][0]
tcw = [n for n in wn.nodes if n.bl_idname == 'ShaderNodeTexCoord'][0]
vr = wn.nodes.new('ShaderNodeVectorRotate'); vr.rotation_type = 'AXIS_ANGLE'; vr.inputs['Axis'].default_value = (0, 0.5, 0.86)
wn.links.new(tcw.outputs['Generated'], vr.inputs['Vector']); wn.links.new(vr.outputs[0], vor.inputs['Vector'])
ang = vr.inputs['Angle']
for f, a in ((790, 0.0), (820, 0.15), (850, 1.4), (867, 2.6), (868, 2.62), (888, 2.78)):
    ang.default_value = a; ang.keyframe_insert('default_value', frame=f)
# ease: fast spin in the middle of 06, settles after the burn
sil = K.silhouette_mat()
def hide_between(ob, a, b):
    """visible only in [a, b]"""
    for f, h in ((a - 1, True), (a, False), (b, False), (b + 1, True)):
        ob.hide_render = h; ob.keyframe_insert('hide_render', frame=f)

# =================== 06: weaver's door, gold threads -> banner ===================
DOOR = Vector((0.0, 6.0, 0.0))     # on the planet surface near y=6
def gold_mat(name, s=2.2):
    m, nt, out = K.node_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (1.0, 0.62, 0.2, 1)
    b.inputs['Metallic'].default_value = 1.0; b.inputs['Roughness'].default_value = 0.3
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (1.0, 0.62, 0.22, 1); e.inputs['Strength'].default_value = s
    ad = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(b.outputs[0], ad.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], out.inputs[0]); return m, e
egypt = []
if NEED_EGYPT:
    # street of mud-brick shops (stand-in until scene 05's set is shared), weaver shop warm
    def mud_mat(name, col, warm=0.0):
        m, nt, out = K.node_mat(name)
        tc = nt.nodes.new('ShaderNodeTexCoord')
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 8
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 6.0; br.inputs['Mortar Size'].default_value = 0.01
        br.inputs['Color1'].default_value = (*col, 1); br.inputs['Color2'].default_value = tuple(c * 0.8 for c in col) + (1,)
        br.inputs['Mortar'].default_value = tuple(c * 0.6 for c in col) + (1,)
        nt.links.new(tc.outputs['Object'], br.inputs['Vector'])
        mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 0.5
        nt.links.new(br.outputs['Color'], mx.inputs[1]); nt.links.new(nz.outputs['Color'], mx.inputs[2])
        b = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(mx.outputs[0], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = 0.95; b.inputs['Specular IOR Level'].default_value = 0.05
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.4
        nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
        nt.links.new(b.outputs[0], out.inputs[0]); return m
    mud = mud_mat('mud', (0.42, 0.26, 0.14))
    dark_in = K.emis('doorway', (0.0, 0.0, 0.0), 0.0)[0]
    warm_in, warm_e = K.emis('warm_in', (1.0, 0.55, 0.2), 3.0)
    def shop(x, y, w, d, h, face=1, warm=False):
        base = P.on(x, y)
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.active_object
        o.scale = (w, d, h); o.location = base + Vector((0, 0, h / 2 - 0.05)); o.data.materials.append(mud); egypt.append(o)
        bpy.ops.mesh.primitive_plane_add(size=1); dr = bpy.context.active_object
        dr.scale = (w * 0.32, h * 0.62, 1); dr.rotation_euler = (math.radians(90), 0, math.radians(90) * face)
        dr.location = base + Vector((-face * (w / 2 + 0.01), 0, h * 0.31))
        dr.data.materials.append(warm_in if warm else dark_in); egypt.append(dr)
        return o
    # the weaver shop faces the camera at DOOR
    bpy.ops.mesh.primitive_cube_add(size=1); ws = bpy.context.active_object
    ws.scale = (3.0, 2.2, 2.4); ws.location = P.on(0, DOOR.y + 1.1) + Vector((0, 0, 1.15)); ws.data.materials.append(mud); egypt.append(ws)
    bpy.ops.mesh.primitive_plane_add(size=1); wd = bpy.context.active_object
    wd.scale = (0.9, 1.5, 1); wd.rotation_euler = (math.radians(90), 0, 0); wd.location = P.on(0, DOOR.y - 0.01) + Vector((0, 0, 0.75))
    wd.data.materials.append(warm_in); egypt.append(wd)
    for i in range(14):
        sd = -1 if i % 2 else 1
        y = DOOR.y - 3 - (i // 2) * 2.4 + random.uniform(-0.3, 0.3)
        if i >= 12: continue
        shop(sd * random.uniform(3.2, 3.8), y, random.uniform(2.0, 2.6), random.uniform(1.8, 2.3), random.uniform(1.8, 2.8), face=sd)
    for i in range(10):  # shops behind the weaver to fill the horizon
        shop(random.uniform(-14, 14), DOOR.y + random.uniform(4, 16), random.uniform(2, 3), 2, random.uniform(1.6, 3.2), face=1)
    # readers scattered in the street, each with a gold thread to the door
    readers = []
    rcol = H.make_crowd_variants(10, seed=21, hidden=True)[1]
    pts = []
    for i in range(26):
        x = random.uniform(-3.0, 3.0); y = random.uniform(DOOR.y - 16, DOOR.y - 2.5)
        if abs(x) < 0.6 and y > DOOR.y - 5: continue
        src = random.choice(rcol)
        o = bpy.data.objects.new('rdr', src.data); sc.collection.objects.link(o)
        o.data.materials.clear() if False else None
        o.location = P.on(x, y); o.rotation_euler = (0, 0, random.uniform(0, 6.28)); o.scale = (0.6, 0.6, 0.6)
        for s in range(len(o.material_slots)): o.material_slots[s].link = 'OBJECT'; o.material_slots[s].material = sil
        egypt.append(o); pts.append(P.on(x, y, 0.75))
    # threads: bezier curves from each reader's hand to the door; they tighten into one rope, then the rope
    # climbs and becomes the banner
    gm_, gem = gold_mat('gold', 2.5)
    threads = []
    for i, p in enumerate(pts):
        cu = bpy.data.curves.new('th', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.012; cu.bevel_resolution = 2
        sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
        door = P.on(0, DOOR.y - 0.05, 0.9)
        mid = (p + door) / 2 + Vector((0, 0, 0.6 + random.uniform(0, 0.6)))
        for bp_, v in zip(sp.bezier_points, (p, mid, door)):
            bp_.co = v; bp_.handle_left_type = bp_.handle_right_type = 'AUTO'
        o = bpy.data.objects.new('thread', cu); sc.collection.objects.link(o); cu.materials.append(gm_)
        o.pass_index = 1; egypt.append(o); threads.append(o)
        # threads wind in: bevel_factor_start grows (thread is pulled into the door)
        cu.bevel_factor_start = 0.0; cu.keyframe_insert('bevel_factor_start', frame=751 + random.randint(0, 4))
        cu.bevel_factor_start = 1.0; cu.keyframe_insert('bevel_factor_start', frame=776 + random.randint(0, 6))
    # rope: twisted gold rising from the door; banner unfurls at its top
    cu = bpy.data.curves.new('rope', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.05; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); npt = 40; sp.points.add(npt - 1)
    door = P.on(0, DOOR.y - 0.05, 0.9)
    for i in range(npt):
        t = i / (npt - 1)
        v = door + Vector((0.10 * math.sin(t * 20), 0.6 * t, 7.5 * t))
        sp.points[i].co = (*v, 1)
    rope = bpy.data.objects.new('rope', cu); sc.collection.objects.link(rope); cu.materials.append(gm_); rope.pass_index = 1
    cu.bevel_factor_end = 0.0; cu.keyframe_insert('bevel_factor_end', frame=770)
    cu.bevel_factor_end = 1.0; cu.keyframe_insert('bevel_factor_end', frame=790)
    cu.bevel_factor_start = 0.0; cu.keyframe_insert('bevel_factor_start', frame=806)
    cu.bevel_factor_start = 1.0; cu.keyframe_insert('bevel_factor_start', frame=830)
    egypt.append(rope)
    # banner: woven gold cloth, unfurls then lifts into the sky
    bpy.ops.mesh.primitive_plane_add(size=1); bn = bpy.context.active_object
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=24); bpy.ops.object.mode_set(mode='OBJECT')
    bn.rotation_euler = (math.radians(90), 0, 0)
    wv = bn.modifiers.new('wave', 'WAVE'); wv.height = 0.18; wv.width = 1.2; wv.speed = 0.08; wv.use_normal = False
    bm, bnt, bout = K.node_mat('banner')
    tcb = bnt.nodes.new('ShaderNodeTexCoord')
    # woven gold: two crossing thread layers (checker of sine threads) + a darker border band + a few woven motifs
    mpb = bnt.nodes.new('ShaderNodeMapping'); mpb.inputs['Scale'].default_value = (60, 40, 1); bnt.links.new(tcb.outputs['UV'], mpb.inputs['Vector'])
    chk = bnt.nodes.new('ShaderNodeTexChecker'); chk.inputs['Scale'].default_value = 1.0
    chk.inputs['Color1'].default_value = (1, 1, 1, 1); chk.inputs['Color2'].default_value = (0.35, 0.35, 0.35, 1)
    bnt.links.new(mpb.outputs[0], chk.inputs['Vector'])
    wvx = bnt.nodes.new('ShaderNodeTexWave'); wvx.wave_profile = 'SIN'; wvx.inputs['Scale'].default_value = 60
    bnt.links.new(tcb.outputs['UV'], wvx.inputs['Vector'])
    sepb = bnt.nodes.new('ShaderNodeSeparateXYZ'); bnt.links.new(tcb.outputs['UV'], sepb.inputs[0])
    bxx = bnt.nodes.new('ShaderNodeMath'); bxx.operation = 'PINGPONG'; bxx.inputs[1].default_value = 0.5; bnt.links.new(sepb.outputs['X'], bxx.inputs[0])
    byy = bnt.nodes.new('ShaderNodeMath'); byy.operation = 'PINGPONG'; byy.inputs[1].default_value = 0.5; bnt.links.new(sepb.outputs['Y'], byy.inputs[0])
    bmn = bnt.nodes.new('ShaderNodeMath'); bmn.operation = 'MINIMUM'; bnt.links.new(bxx.outputs[0], bmn.inputs[0]); bnt.links.new(byy.outputs[0], bmn.inputs[1])
    bord = bnt.nodes.new('ShaderNodeMapRange'); bord.inputs['From Min'].default_value = 0.06; bord.inputs['From Max'].default_value = 0.075
    bord.inputs['To Min'].default_value = 0.35; bord.inputs['To Max'].default_value = 1.0; bnt.links.new(bmn.outputs[0], bord.inputs['Value'])
    mot = bnt.nodes.new('ShaderNodeTexVoronoi'); mot.inputs['Scale'].default_value = 5.0; bnt.links.new(tcb.outputs['UV'], mot.inputs['Vector'])
    motm = bnt.nodes.new('ShaderNodeMapRange'); motm.inputs['From Min'].default_value = 0.18; motm.inputs['From Max'].default_value = 0.22
    motm.inputs['To Min'].default_value = 0.55; motm.inputs['To Max'].default_value = 1.0; bnt.links.new(mot.outputs['Distance'], motm.inputs['Value'])
    m1 = bnt.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; bnt.links.new(chk.outputs['Fac'], m1.inputs[0]); m1.inputs[1].default_value = 1.0
    c1 = bnt.nodes.new('ShaderNodeMix'); c1.data_type = 'FLOAT'; c1.inputs[0].default_value = 0.5
    bnt.links.new(wvx.outputs['Fac'], c1.inputs[2]); bnt.links.new(chk.outputs['Color'], c1.inputs[3])
    m2 = bnt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; bnt.links.new(c1.outputs[0], m2.inputs[0]); bnt.links.new(bord.outputs[0], m2.inputs[1])
    m3 = bnt.nodes.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'; bnt.links.new(m2.outputs[0], m3.inputs[0]); bnt.links.new(motm.outputs[0], m3.inputs[1])
    cr = bnt.nodes.new('ShaderNodeValToRGB'); bnt.links.new(m3.outputs[0], cr.inputs[0])
    cr.color_ramp.elements[0].color = (0.18, 0.05, 0.01, 1); cr.color_ramp.elements[1].color = (1.0, 0.66, 0.22, 1)
    bb = bnt.nodes.new('ShaderNodeBsdfPrincipled'); bnt.links.new(cr.outputs[0], bb.inputs['Base Color'])
    bb.inputs['Metallic'].default_value = 0.3; bb.inputs['Roughness'].default_value = 0.5
    be = bnt.nodes.new('ShaderNodeEmission'); bnt.links.new(cr.outputs[0], be.inputs['Color']); be.inputs['Strength'].default_value = 0.7
    ba = bnt.nodes.new('ShaderNodeAddShader'); bnt.links.new(bb.outputs[0], ba.inputs[0]); bnt.links.new(be.outputs[0], ba.inputs[1])
    bnt.links.new(ba.outputs[0], bout.inputs[0]); bn.data.materials.append(bm); bn.pass_index = 1
    top = door + Vector((0, 0.6, 7.5))
    for f, loc, s in ((784, top, (0.01, 0.01, 0.01)), (800, top + Vector((0, 0, 1.6)), (5.5, 3.4, 1)),
                      (830, top + Vector((0, 10, 30)), (5.5, 3.4, 1)), (866, top + Vector((0, 40, 110)), (5.5, 3.4, 1))):
        bn.location = loc; bn.scale = s; bn.keyframe_insert('location', frame=f); bn.keyframe_insert('scale', frame=f)
    egypt.append(bn)
    for o in egypt: hide_between(o, 700, 870)

# =================== 07: shops with their own signs -> roller -> one page ===================
news = []
if NEED_NEWS:
    SHOP0 = 4.0   # first shop y
    brick = None
    def facade_mat(name, col):
        m, nt, out = K.node_mat(name)
        tc = nt.nodes.new('ShaderNodeTexCoord')
        br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 3.0; br.inputs['Mortar Size'].default_value = 0.02
        br.inputs['Color1'].default_value = (*col, 1); br.inputs['Color2'].default_value = tuple(c * 0.75 for c in col) + (1,)
        br.inputs['Mortar'].default_value = (0.12, 0.1, 0.08, 1)
        nt.links.new(tc.outputs['Object'], br.inputs['Vector'])
        b = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(br.outputs['Color'], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = 0.9
        nt.links.new(b.outputs[0], out.inputs[0]); return m
    facades = [facade_mat('brk%d' % i, c) for i, c in enumerate(((0.35, 0.12, 0.07), (0.28, 0.2, 0.14), (0.4, 0.32, 0.2), (0.2, 0.14, 0.1)))]
    win_m, wnt, wout = K.node_mat('shopwin')
    _tc = wnt.nodes.new('ShaderNodeTexCoord')
    _br = wnt.nodes.new('ShaderNodeTexBrick'); _br.inputs['Scale'].default_value = 1.0; _br.inputs['Mortar Size'].default_value = 0.06
    _br.inputs['Brick Width'].default_value = 0.33; _br.inputs['Row Height'].default_value = 0.5; _br.offset = 0.0
    _br.inputs['Color1'].default_value = (1.0, 0.52, 0.2, 1); _br.inputs['Color2'].default_value = (0.8, 0.38, 0.12, 1); _br.inputs['Mortar'].default_value = (0.0, 0.0, 0.0, 1)
    wnt.links.new(_tc.outputs['UV'], _br.inputs['Vector'])
    _e = wnt.nodes.new('ShaderNodeEmission'); wnt.links.new(_br.outputs['Color'], _e.inputs['Color']); _e.inputs['Strength'].default_value = 0.9
    wnt.links.new(_e.outputs[0], wout.inputs[0])
    sign_cols = [(0.22, 0.05, 0.03), (0.05, 0.08, 0.1), (0.07, 0.12, 0.06), (0.3, 0.18, 0.05), (0.12, 0.05, 0.04), (0.04, 0.035, 0.03)]
    sign_mats = []
    for i, c in enumerate(sign_cols):
        m, nt, out = K.node_mat('sign%d' % i)
        tc = nt.nodes.new('ShaderNodeTexCoord')
        # painted board: border + a simple icon blob in the middle (boot / loaf / key shapes read as pictures, no text)
        sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
        cxz = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(sep.outputs['X'], cxz.inputs[0]); nt.links.new(sep.outputs['Z'], cxz.inputs[1])
        vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 2.0; vo.inputs['Randomness'].default_value = 0.3
        vo.inputs['W'] if 'W' in vo.inputs else None
        mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 2.6, 1); mp.inputs['Location'].default_value = (-0.8, -1.3, i * 3.1)
        nt.links.new(cxz.outputs[0], mp.inputs['Vector'])
        ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; nt.links.new(mp.outputs[0], ln.inputs[0])
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3 + i; nz.inputs['Detail'].default_value = 1
        nt.links.new(tc.outputs['UV'], nz.inputs['Vector'])
        ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.35
        nt.links.new(nz.outputs['Fac'], ad.inputs[0]); nt.links.new(ln.outputs[0], ad.inputs[2])
        icon = nt.nodes.new('ShaderNodeMath'); icon.operation = 'LESS_THAN'; icon.inputs[1].default_value = 0.52
        nt.links.new(ad.outputs[0], icon.inputs[0])
        # border
        bx = nt.nodes.new('ShaderNodeMath'); bx.operation = 'PINGPONG'; bx.inputs[1].default_value = 0.5
        nt.links.new(sep.outputs['X'], bx.inputs[0])
        by = nt.nodes.new('ShaderNodeMath'); by.operation = 'PINGPONG'; by.inputs[1].default_value = 0.5
        nt.links.new(sep.outputs['Z'], by.inputs[0])
        bmn = nt.nodes.new('ShaderNodeMath'); bmn.operation = 'MINIMUM'; nt.links.new(bx.outputs[0], bmn.inputs[0]); nt.links.new(by.outputs[0], bmn.inputs[1])
        bd = nt.nodes.new('ShaderNodeMath'); bd.operation = 'LESS_THAN'; bd.inputs[1].default_value = 0.06; nt.links.new(bmn.outputs[0], bd.inputs[0])
        mk = nt.nodes.new('ShaderNodeMath'); mk.operation = 'MAXIMUM'; nt.links.new(icon.outputs[0], mk.inputs[0]); nt.links.new(bd.outputs[0], mk.inputs[1])
        mx = nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(mk.outputs[0], mx.inputs[0])
        mx.inputs[1].default_value = (*c, 1); mx.inputs[2].default_value = (0.75, 0.5, 0.18, 1)
        b = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(mx.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.6
        e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(mx.outputs[0], e.inputs['Color']); e.inputs['Strength'].default_value = 0.0
        a2 = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(b.outputs[0], a2.inputs[0]); nt.links.new(e.outputs[0], a2.inputs[1])
        nt.links.new(a2.outputs[0], out.inputs[0]); sign_mats.append(m)
    import street_set as ST
    _before = set(bpy.data.objects)
    shops = ST.build_street(P, sc)
    news += [o for o in bpy.data.objects if o not in _before]
    # ---------- printing roller, rolls in over the horizon like the sun ----------
    RR = 6.0; RL = 60.0
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=RR, depth=RL); rl = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    rl.rotation_mode = 'XYZ'
    m, nt, out = K.node_mat('roller')
    tc = nt.nodes.new('ShaderNodeTexCoord'); uvr = nt.nodes.new('ShaderNodeUVMap')
    mpr = nt.nodes.new('ShaderNodeMapping'); mpr.inputs['Scale'].default_value = (RL / PS.TILE, -2 * math.pi * RR / PS.TILE, 1)
    nt.links.new(uvr.outputs[0], mpr.inputs['Vector'])
    imr = nt.nodes.new('ShaderNodeTexImage'); imr.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'page_tile.jpg'))
    nt.links.new(mpr.outputs[0], imr.inputs['Vector'])
    bwr = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(imr.outputs['Color'], bwr.inputs[0])
    inkm = nt.nodes.new('ShaderNodeMapRange'); inkm.inputs['From Min'].default_value = 0.3; inkm.inputs['From Max'].default_value = 0.7
    inkm.inputs['To Min'].default_value = 1.0; inkm.inputs['To Max'].default_value = 0.0
    nt.links.new(bwr.outputs[0], inkm.inputs['Value'])
    wear = nt.nodes.new('ShaderNodeTexNoise'); wear.inputs['Scale'].default_value = 4.0; wear.inputs['Detail'].default_value = 10
    nt.links.new(tc.outputs['Object'], wear.inputs['Vector'])
    scr = nt.nodes.new('ShaderNodeTexWave'); scr.bands_direction = 'X'; scr.inputs['Scale'].default_value = 40; scr.inputs['Distortion'].default_value = 3
    nt.links.new(tc.outputs['Object'], scr.inputs['Vector'])
    iron = nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(wear.outputs['Fac'], iron.inputs[0])
    iron.inputs[1].default_value = (0.035, 0.03, 0.028, 1); iron.inputs[2].default_value = (0.11, 0.085, 0.06, 1)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Metallic'].default_value = 0.85
    mixc = nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(inkm.outputs[0], mixc.inputs[0])
    nt.links.new(iron.outputs[0], mixc.inputs[1]); mixc.inputs[2].default_value = (0.008, 0.007, 0.007, 1)
    nt.links.new(mixc.outputs[0], b.inputs['Base Color'])
    rgh = nt.nodes.new('ShaderNodeMapRange'); rgh.inputs['To Min'].default_value = 0.42; rgh.inputs['To Max'].default_value = 0.12
    nt.links.new(inkm.outputs[0], rgh.inputs['Value']); nt.links.new(rgh.outputs[0], b.inputs['Roughness'])
    bpr = nt.nodes.new('ShaderNodeBump'); bpr.inputs['Strength'].default_value = 0.25
    nt.links.new(scr.outputs['Fac'], bpr.inputs['Height']); nt.links.new(bpr.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0]); rl.data.materials.append(m)
    # gold end rings + axle (they catch the sun)
    gm2, _ = gold_mat('gold_r', 0.6)
    rparts = [rl]
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=RR * 1.02, minor_radius=0.22, major_segments=96, minor_segments=12)
        t = bpy.context.active_object; t.rotation_euler = (0, math.radians(90), 0); t.location = (sx * RL / 2, 0, 0)
        t.data.materials.append(gm2); rparts.append(t)
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.5, depth=3.0); ax = bpy.context.active_object
        ax.rotation_euler = (0, math.radians(90), 0); ax.location = (sx * (RL / 2 + 1.4), 0, 0); ax.data.materials.append(gm2); rparts.append(ax)
    rroot = bpy.data.objects.new('roller', None); sc.collection.objects.link(rroot)
    for p in rparts: p.parent = rroot
    rl.rotation_mode = 'ZYX'; rl.rotation_euler = (0, math.radians(90), 0)
    # path (global frames): far beyond the horizon -> passes under the camera -> behind it
    RY = [(955, 75.0), (990, 45.0), (1020, 16.0), (1052, -14.0), (1072, -34.0)]
    for f, y in RY:
        rroot.location = P.on(0, y, RR - 0.02)
        up = P.up(0, y); rroot.rotation_euler = Vector((0, 0, 1)).rotation_difference(up).to_euler()
        rroot.keyframe_insert('location', frame=f); rroot.keyframe_insert('rotation_euler', frame=f)
    # spin to match rolling toward the camera
    spin = bpy.data.objects.new('spin', None); sc.collection.objects.link(spin)
    # simpler: rotate the cylinder about its own axis by distance / radius
    for f, y in RY:
        rl.rotation_euler = (0, math.radians(90), 0)
    def roll_y(f):
        for i in range(len(RY) - 1):
            (fa, ya), (fb, yb) = RY[i], RY[i + 1]
            if fa <= f <= fb: return ya + (yb - ya) * K.smooth((f - fa) / (fb - fa))
        return RY[0][1] if f < RY[0][0] else RY[-1][1]
    news += rparts + [rroot]
    # ---------- the page + readers ----------
    page, pfront = PS.build_page(P, front0=200.0)
    REAL = os.environ.get('REALPEOPLE', '1') == '1'
    HEROX = float(os.environ.get('HEROX', '-1.3')); HEROY = float(os.environ.get('HEROY', '-2.5'))
    if REAL:
        import human_real as HR
        PS.HERO_BUILDER = HR.hero_builder
        _rs = random.Random(11); SPOTS = []
        _yaws = [180, 180, 175, 190, 120, 240, 150, 210, 95, 265, 180, 160, 200, 135]
        for _i in range(int(os.environ.get('NREAL', '16'))):
            for _t in range(50):
                _x = _rs.choice((-1, 1)) * _rs.uniform(1.9, 4.6); _y = _rs.uniform(-3.5, 8.0)
                if all((_x - a) ** 2 + (_y - b) ** 2 > 1.1 ** 2 for a, b, _ in SPOTS) and not (abs(_x - HEROX) < 1.2 and abs(_y - HEROY) < 1.2): break
            SPOTS.append((_x, _y, _yaws[_i % len(_yaws)] + _rs.uniform(-8, 8)))
        for _x, _y, _ in SPOTS: PS.EXTRA_CLEAR.append(((_x - 0.55, _x + 0.55), (_y - 0.6, _y + 0.6)))
    readers, rmd = PS.build_readers(P, n=int(os.environ.get('NREAD', '9000')), front0=200.0, ymin=-20, ymax=75)
    news += [page, readers]
    hero = PS.hero_reader(P, float(os.environ.get('HEROX', '-1.3')), float(os.environ.get('HEROY', '-2.5')), h=1.0)
    news.append(hero)
    if REAL:
        news += PS.near_readers(P, SPOTS, seed=1)
    # page front follows the roller's trailing edge (page appears behind it), readers stand up after it
    keys = []
    for f in range(950, 1075, 3):
        keys.append((f, roll_y(f) + RR * 0.2))
    PS.key_front(pfront, rmd, keys)
    # shops are pressed flat as the roller reaches them (their signs become the page's ads)
    press_end = {}
    for root, y in shops:
        fpress = next((f for f in range(950, 1075) if roll_y(f) < y + RR * 0.6), 1074)
        root.scale = (1, 1, 1); root.keyframe_insert('scale', frame=fpress - 1)
        root.scale = (1, 1, 0.02); root.keyframe_insert('scale', frame=fpress + 3)
        press_end[root.name] = fpress + 4
    # roller roll: keyframe cylinder spin every 3 frames from path distance
    for f in range(950, 1075, 2):
        d = roll_y(950) - roll_y(f)
        rl.rotation_euler = (0, math.radians(90), -d / RR); rl.keyframe_insert('rotation_euler', frame=f)
    kids = {}
    for o in news:
        r = o
        while r.parent: r = r.parent
        kids[o.name] = press_end.get(r.name, 1200)
    for o in news: hide_between(o, 866, kids[o.name])

# ---------------- camera (one continuous move) ----------------
cam_d.lens = 22.0
# (frame, y, height above ground, pitch deg (90 = horizon), lens)
CK = [
    (751, DOOR.y - 7.0, 6.0, 55.0, 22.0),   # looking down ~35 deg at the door (join from 05)
    (772, DOOR.y - 7.5, 5.5, 58.0, 22.0),
    (800, DOOR.y - 8.0, 4.5, 100.0, 22.0),  # tilt up after the banner
    (835, DOOR.y - 8.5, 3.5, 136.0, 22.0),  # looking up into the wheeling stars
    (867, DOOR.y - 8.6, 3.5, 140.0, 22.0),
    # --- burn --- 07: same sky, now above the later-era street
    (868, -4.0, 3.2, 140.0, 22.0),
    (882, -4.0, 3.2, 136.0, 22.0),
    (905, -1.6, float(os.environ.get('STH', '0.75')), float(os.environ.get('STP', '106.0')), 22.0),           # street with shops, signs going up
    (955, 1.1, float(os.environ.get('STH', '0.75')), float(os.environ.get('STP', '106.0')), 22.0),
    (985, 1.0, 3.2, 86.0, 22.0),            # roller rising over the horizon, hold
    (1035, 1.0, 17.0, 62.0, 22.0),          # crane up over the incoming roller, page + readers
    (1070, -2.0, 7.0, 74.0, 22.0),
    (1104, PS.CAM_1104['y'], PS.CAM_1104['h'], PS.CAM_1104['pitch_deg'], PS.CAM_1104['lens']),
]
def cam_at(f):
    if f <= CK[0][0]: k = CK[0][1:]
    elif f >= CK[-1][0]: k = CK[-1][1:]
    else:
        for i in range(len(CK) - 1):
            a, b = CK[i], CK[i + 1]
            if a[0] <= f <= b[0]:
                if b[0] - a[0] <= 1: k = b[1:] if f == b[0] else a[1:]; break
                t = K.smooth((f - a[0]) / (b[0] - a[0]))
                k = [a[j] + (b[j] - a[j]) * t for j in range(1, 5)]; break
    y, h, pitch, lens = k
    return P.on(0, y, h), pitch, lens
for f in range(751, 1105):
    loc, pitch, lens = cam_at(f)
    cam.location = loc; cam.rotation_euler = (math.radians(pitch), 0, 0); cam_d.lens = lens
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cam_d.keyframe_insert('lens', frame=f)

cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = float(os.environ.get('FSTOP', '4.0'))
for f, dd in ((751, 9.0), (800, 12.0), (868, 30.0), (905, 6.5), (955, 5.5), (985, 18.0), (1030, 16.0), (1104, float(os.environ.get('FOC', '4.6')))):
    cam_d.dof.focus_distance = dd; cam_d.dof.keyframe_insert('focus_distance', frame=f)
A.finish(sc, haze=float(os.environ.get('HAZE', '0.6')), haze_col=(0.55, 0.32, 0.15), mist_start=6, mist_depth=60, glow_thr=0.8, glow_mix=-0.55)
