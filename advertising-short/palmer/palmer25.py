# Palmer street v2 STILL: the 25% moment in front of V. B. Palmer's office (global frame ~1372).
# Built on the approved page standard (scene06_07 frame 1104): giant sunk coin-sun at the end of the street,
# key light from behind it -> long raking shadows toward camera, warm haze, readable page print on the street.
# Layout: two rows of 1840s shops; the street end is OPEN to the page horizon (crowd + coin-sun).
# Left last shop = Palmer's office (gilded hanging sign faces the camera); right last = the newspaper press house.
# Action: the publisher holds the worn coin; its quarter is split off and handed to Palmer (glowing).
# Env: RES (%), SPP, OUT, CAMY, CAMH, LENS, FOC, FSTOP
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'scene08_09.py')).read()
src = src.split('# ---------------- the street ----------------')[0]          # materials + helpers + page
os.environ.setdefault('NREAD', '2200')
exec(compile(src, 'scene08_09_prefix', 'exec'))
import human_real as HR
FONT = os.path.join(HERE, 'fonts', 'OldStandard-Bold.ttf')
TEXD = os.path.join(HERE, 'tex', 'interiors') if os.path.isdir(os.path.join(HERE, 'tex', 'interiors')) else os.path.join(HERE, 'tex')
if not os.path.exists(FONT): FONT = A.SERIF
random.seed(25)

# ---------------- materials v2 ----------------
def img_mat(name, path, strength=1.6, scale=(0.8, 1.0), z0=0.68, zh=1.34, tint=(1.0, 0.9, 0.8), glass=True, uoff=0.0):
    """lamp-lit interior picture behind the glass: object coords (x along facade, z up), repeats along x"""
    m, nt, out = K.node_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    u = nt.nodes.new('ShaderNodeMath'); u.operation = 'MULTIPLY_ADD'; u.inputs[1].default_value = scale[0]; u.inputs[2].default_value = uoff; nt.links.new(sp.outputs['X'], u.inputs[0])
    v0 = nt.nodes.new('ShaderNodeMath'); v0.operation = 'SUBTRACT'; v0.inputs[1].default_value = z0; nt.links.new(sp.outputs['Z'], v0.inputs[0])
    v = nt.nodes.new('ShaderNodeMath'); v.operation = 'DIVIDE'; v.inputs[1].default_value = zh; nt.links.new(v0.outputs[0], v.inputs[0])
    cb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(u.outputs[0], cb.inputs[0]); nt.links.new(v.outputs[0], cb.inputs[1])
    it = nt.nodes.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(path); it.extension = 'REPEAT'; nt.links.new(cb.outputs[0], it.inputs[0])
    hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.6; nt.links.new(it.outputs[0], hs.inputs['Color'])
    mu = nt.nodes.new('ShaderNodeMixRGB'); mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1.0; mu.inputs[2].default_value = (*tint, 1)
    nt.links.new(hs.outputs[0], mu.inputs[1])
    e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(mu.outputs[0], e.inputs['Color']); e.inputs['Strength'].default_value = strength
    g = nt.nodes.new('ShaderNodeBsdfPrincipled'); g.inputs['Base Color'].default_value = (0.01, 0.012, 0.016, 1); g.inputs['Roughness'].default_value = 0.06
    g.inputs['Specular IOR Level'].default_value = 0.7
    ad = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(e.outputs[0], ad.inputs[0]); nt.links.new(g.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], out.inputs[0]); return m

def gold_mat(name, col=(1.0, 0.66, 0.26), rough=0.32, worn=0.5, emit=0.0):
    m, nt, out = K.node_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Metallic'].default_value = 1.0
    tc = nt.nodes.new('ShaderNodeTexCoord')
    n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 45; n1.inputs['Detail'].default_value = 10; nt.links.new(tc.outputs['Object'], n1.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(n1.outputs['Fac'], cr.inputs[0])
    cr.color_ramp.elements[0].position = 0.3; cr.color_ramp.elements[0].color = (col[0] * 0.6, col[1] * 0.45, col[2] * 0.3, 1)
    cr.color_ramp.elements[1].position = 0.35 + 0.4 * (1 - worn); cr.color_ramp.elements[1].color = (*col, 1)
    nt.links.new(cr.outputs[0], b.inputs['Base Color'])
    rr = nt.nodes.new('ShaderNodeMapRange'); nt.links.new(n1.outputs['Fac'], rr.inputs['Value']); rr.inputs['To Min'].default_value = rough + 0.25; rr.inputs['To Max'].default_value = rough - 0.12
    nt.links.new(rr.outputs[0], b.inputs['Roughness'])
    sc_ = nt.nodes.new('ShaderNodeTexNoise'); sc_.inputs['Scale'].default_value = 140; sc_.inputs['Detail'].default_value = 4; nt.links.new(tc.outputs['Object'], sc_.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.002
    nt.links.new(sc_.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    if emit:
        b.inputs['Emission Color'].default_value = (1.0, 0.6, 0.22, 1); b.inputs['Emission Strength'].default_value = emit
    nt.links.new(b.outputs[0], out.inputs[0]); return m, b

def wood_mat(name, col=(0.16, 0.10, 0.06), planks=6.0):
    m, nt, out = K.node_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.8
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 14)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    gr = nt.nodes.new('ShaderNodeTexNoise'); gr.inputs['Scale'].default_value = 4; gr.inputs['Detail'].default_value = 8; nt.links.new(mp.outputs[0], gr.inputs['Vector'])
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = planks; wv.wave_profile = 'SAW'; nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 0.7; mx.inputs[1].default_value = (*col, 1)
    nt.links.new(gr.outputs['Color'], mx.inputs[2]); nt.links.new(mx.outputs[0], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.4; nt.links.new(wv.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0]); return m

INT_SHOP = [img_mat('int_shop%d' % i, os.path.join(TEXD, 'int_shop%d.jpg' % i), strength=1.5) for i in range(4)]
INT_ROOM = [img_mat('int_room%d' % i, os.path.join(TEXD, 'int_room%d.jpg' % i), strength=0.75, scale=(0.5, 1.0), z0=2.97, zh=1.0, tint=(1.0, 0.85, 0.7)) for i in range(2)]
M_GOLD, _ = gold_mat('gilt', worn=0.35)
M_GOLDL, _ = gold_mat('gilt_letters', rough=0.22, worn=0.15, emit=0.25)
M_BOARD = worn_paint('board_green', (0.012, 0.04, 0.028), rough=0.45)
M_WOOD = wood_mat('crate_wood'); M_BARREL = wood_mat('barrel_wood', (0.14, 0.075, 0.04), planks=24)
M_HOOP = worn_paint('hoop', (0.03, 0.028, 0.03), rough=0.4)
M_POSTER = None

# ---------------- the street (same rows as v1, last pair = office + press house, end OPEN) ----------------
XR, XL = 2.6, -2.6
rows_r = [(2.4, 5.0), (5.2, 7.9), (8.1, 10.9), (11.0, 13.6)]
rows_l = [(2.2, 4.9), (5.1, 8.0), (8.2, 11.0), (11.2, 13.9)]
SHOPS = []
def set_windows():
    global M_SHOPWIN, M_UPWIN, M_DARKWIN
    M_SHOPWIN = random.choice(INT_SHOP); M_UPWIN = random.choice(INT_ROOM)
    M_DARKWIN = random.choice(INT_ROOM) if random.random() < 0.5 else M_DARKWIN
for side, xf, rows in ((1, XR, rows_r), (-1, XL, rows_l)):
    for i, (a, b) in enumerate(rows):
        w = b - a; c = (a + b) / 2; h = random.choice([3.8, 4.4, 4.9, 5.3]) + random.uniform(-0.15, 0.15)
        set_windows()
        e, o = shop(xf, c, side, w, h, d=4.5, gable=random.random() < 0.35, extra=shopfront(w, 0.0))
        SHOPS.append((side, xf, c, w, h, e))
    for i, (a, b) in enumerate(rows):
        c = (a + b) / 2; w = b - a; set_windows()
        shop(xf + side * 4.8, c, side, w + 0.2, random.uniform(5.5, 7.5), d=4.0, awning=False, gable=random.random() < 0.5, extra=[])

# Palmer's office: left row, y 14.1..17.7, front faces +x (the street), two storeys, lit
OFF_Y, OFF_W, OFF_H = 15.9, 3.6, 5.9
set_windows(); M_SHOPWIN = INT_SHOP[2]
off_items = shopfront(OFF_W, 0.0)
e_off, o_off = shop(XL, OFF_Y, -1, OFF_W, OFF_H, d=5.0, awning=False, paper=FACADES[0], extra=off_items)
shop(XL - 4.8, OFF_Y, -1, OFF_W, 7.8, d=4.0, awning=False, extra=[])
# the newspaper press house: right row, y 13.8..19.6, taller, glowing press door, rollers on the roof
NP_Y, NP_W, NP_H = 16.7, 5.8, 7.4
M_SHOPWIN = M_PRESS; S_PRESS.default_value = 0.7
M_PRESS = img_mat('pressdoor', os.path.join(TEXD, 'int_press.jpg'), strength=0.55, tint=(1.0, 0.8, 0.6), scale=(0.5, 1.0), uoff=0.5, z0=0.0, zh=3.35)
np_items = [(-1.2, -0.06, 0, 1.2, 0.03, 3.55, M_TRIM), (-1.0, -0.09, 0.0, 1.0, 0.0, 3.35, M_PRESS), (-2.95, -0.12, 3.75, 2.95, 0.0, 3.98, M_TRIM)]
for i in range(4):
    cx = -2.1 + i * 1.4
    np_items += [(cx - 0.42, -0.05, 4.35, cx + 0.42, 0.02, 6.55, M_TRIM), (cx - 0.35, -0.07, 4.42, cx + 0.35, 0.0, 6.48, INT_ROOM[1])]
e_np, o_np = shop(XR, NP_Y, 1, NP_W, NP_H, d=7.0, awning=False, upper=False, paper=FACADES[4], extra=np_items)
for k, (rx, rz, rr) in enumerate(((-1.0, NP_H + 0.95, 0.62), (0.7, NP_H + 0.85, 0.5))):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=rr, depth=4.6)
    ro = bpy.context.active_object; bpy.ops.object.shade_smooth(); ro.data.materials.append(M_INK)
    child(ro, e_np, Matrix.Translation((rx, 3.0, rz)) @ Matrix.Rotation(math.radians(90), 4, 'Y'))
for cx in (-2.4, 2.2):
    st = boxes_mesh('chimney', [(cx - 0.3, 4.6, NP_H, cx + 0.3, 5.2, NP_H + 2.4, M_INK)]); child(st, e_np)
pl = bpy.data.lights.new('pressglow', 'AREA'); pl.energy = 50; pl.size = 1.8; pl.color = (1.0, 0.62, 0.3)
plo = bpy.data.objects.new('pressglow', pl); sc.collection.objects.link(plo); child(plo, e_np, Matrix.Translation((0, -0.4, 1.6)) @ Matrix.Rotation(math.radians(90), 4, 'X'))

# ---------------- signs: gilded fascia borders + hanging trade signs (emblems, no words) + Palmer's sign ----------------
def text_obj(body, size, mat, extrude=0.012):
    cu = bpy.data.curves.new('txt', 'FONT'); cu.body = body; cu.font = bpy.data.fonts.load(FONT)
    cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = extrude; cu.bevel_depth = extrude * 0.35
    o = bpy.data.objects.new('txt', cu); sc.collection.objects.link(o); o.data.materials.append(mat); return o
def bracket(parent, zt, out=1.1):
    """wrought iron bracket sticking out of the facade (local -y), sign hangs under it"""
    it = [(-0.025, -out, zt - 0.025, 0.025, 0.0, zt + 0.025, M_INK), (-0.02, -0.5, zt - 0.5, 0.02, 0.0, zt - 0.46, M_INK)]
    b = boxes_mesh('bracket', it); child(b, parent)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.22, minor_radius=0.012); sc_ = bpy.context.active_object; sc_.data.materials.append(M_INK)
    child(sc_, parent, Matrix.Translation((0, -0.32, zt - 0.2)) @ Matrix.Rotation(math.radians(90), 4, 'Y'))
def emblem(kind, parent, loc):
    """gilded trade emblem hanging from a bracket: boot / key / hat / watch / mortar / spectacles"""
    made = []
    if kind == 'key':
        bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.04); made.append(bpy.context.active_object); made[-1].location = (0, 0, 0.2); made[-1].rotation_euler = (0, math.radians(90), 0)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=0.55); made.append(bpy.context.active_object); made[-1].location = (0, 0, -0.18)
        bpy.ops.mesh.primitive_cube_add(size=1); made.append(bpy.context.active_object); made[-1].scale = (0.04, 0.16, 0.1); made[-1].location = (0, -0.08, -0.38)
    elif kind == 'watch':
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.26, depth=0.08); made.append(bpy.context.active_object); made[-1].rotation_euler = (0, math.radians(90), 0)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.02); made.append(bpy.context.active_object); made[-1].location = (0, 0, 0.3); made[-1].rotation_euler = (0, math.radians(90), 0)
    elif kind == 'hat':
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.3, depth=0.03); made.append(bpy.context.active_object); made[-1].location = (0, 0, -0.2)
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.17, depth=0.38); made.append(bpy.context.active_object); made[-1].location = (0, 0, 0.0)
    elif kind == 'boot':
        bpy.ops.mesh.primitive_cube_add(size=1); made.append(bpy.context.active_object); made[-1].scale = (0.12, 0.14, 0.42); made[-1].location = (0, 0.05, 0.05)
        bpy.ops.mesh.primitive_cube_add(size=1); made.append(bpy.context.active_object); made[-1].scale = (0.12, 0.36, 0.12); made[-1].location = (0, -0.08, -0.2)
        for o in made: o.modifiers.new('b', 'BEVEL').width = 0.04
    else:  # mortar + pestle (apothecary)
        bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=0.14, radius2=0.24, depth=0.3); made.append(bpy.context.active_object)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=0.45); made.append(bpy.context.active_object); made[-1].location = (0, 0.06, 0.2); made[-1].rotation_euler = (0.4, 0, 0)
    for o in made:
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth()
        o.data.materials.append(M_GOLD)
        child(o, parent, Matrix.Translation(loc) @ o.matrix_basis)
EMB = ['key', 'watch', 'hat', 'boot', 'mortar', 'key', 'hat', 'watch']
for k, (side, xf, c, w, h, e) in enumerate(SHOPS):
    if random.random() < 0.75:
        bracket(e, 3.35); emblem(EMB[k % len(EMB)], e, Vector((0, -0.85, 2.8)))
    # gilt border around each fascia board + a small lamp over it
    fb = boxes_mesh('gilt', [(-w / 2 + 0.12, -0.13, 2.46, w / 2 - 0.12, -0.11, 2.5, M_GOLD), (-w / 2 + 0.12, -0.13, 2.88, w / 2 - 0.12, -0.11, 2.92, M_GOLD)])
    child(fb, e)
# Palmer's sign: big hanging blade sign facing the camera (down the street), gilded raised letters, lit by a lamp
BW_, BH_ = 2.0, 0.62
hs = bpy.data.objects.new('palmer_sign', None); sc.collection.objects.link(hs)
child(hs, e_off, Matrix.Translation((-0.7, -0.05, 0)))
arm = boxes_mesh('arm', [(-0.03, -1.6 - BW_ / 2 - 0.2, 3.62, 0.03, 0.0, 3.68, M_INK), (-0.02, -0.5, 3.1, 0.02, 0.0, 3.14, M_INK)]); child(arm, hs)
for yy in (-0.35, -0.35 - BW_ + 0.1):
    ch_ = boxes_mesh('chain', [(-0.008, yy - 0.008, 3.62 - 0.2, 0.008, yy + 0.008, 3.62, M_INK)]); child(ch_, hs)
# board: spans local y (out from the facade), faces local -x/+x -> rotate so its face looks down the street (-y world)
brd = boxes_mesh('board', [(-0.03, -0.3 - BW_, 3.42 - BH_, 0.03, -0.3, 3.42, M_BOARD),
                           (-0.045, -0.3 - BW_, 3.42 - 0.035, 0.045, -0.3, 3.42, M_GOLD), (-0.045, -0.3 - BW_, 3.42 - BH_, 0.045, -0.3, 3.42 - BH_ + 0.035, M_GOLD),
                           (-0.045, -0.3 - BW_, 3.42 - BH_, 0.045, -0.3 - BW_ + 0.035, 3.42, M_GOLD), (-0.045, -0.335, 3.42 - BH_, 0.045, -0.3, 3.42, M_GOLD)])
child(brd, hs)
# the board's face toward the camera is the -x local side of the office hinge? office front faces +x world (side -1: yaw +90):
# local x -> world +y (down the street), local -y -> world +x (street). So the board plane (local x thin) faces world -y: the camera.
for sgn in (-1, 1):
    t = text_obj('V. B. PALMER', 0.3, M_GOLDL, extrude=0.01)
    child(t, brd, Matrix.Translation((sgn * 0.045, -0.3 - BW_ / 2, 3.42 - BH_ / 2 + 0.02)) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(90 * sgn), 4, 'Y')
          @ Matrix.Rotation(math.radians(0), 4, 'Z'))
    t.pass_index = 1
sl = bpy.data.lights.new('signlamp', 'SPOT'); sl.energy = 60; sl.spot_size = math.radians(70); sl.color = (1.0, 0.7, 0.38); sl.shadow_soft_size = 0.1
slo = bpy.data.objects.new('signlamp', sl); sc.collection.objects.link(slo)
child(slo, hs, Matrix.Translation((-1.1, -0.3 - BW_ / 2, 4.3)) @ Matrix.Rotation(math.radians(-40), 4, 'Y'))
# office fascia: gilt border only (the hanging sign carries the name)
fb = boxes_mesh('gilt', [(-OFF_W / 2 + 0.12, -0.13, 2.46, OFF_W / 2 - 0.12, -0.11, 2.5, M_GOLD), (-OFF_W / 2 + 0.12, -0.13, 2.88, OFF_W / 2 - 0.12, -0.11, 2.92, M_GOLD)]); child(fb, e_off)

# ---------------- street props ----------------
def barrel(x, y, r=0.28, h=0.8):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r, depth=h); o = bpy.context.active_object
    for v in o.data.vertices:
        t = v.co.z / (h / 2); v.co.x *= 1 + 0.12 * (1 - t * t); v.co.y *= 1 + 0.12 * (1 - t * t)
    o.modifiers.new('ss', 'SUBSURF').levels = 1; bpy.ops.object.shade_smooth(); o.data.materials.append(M_BARREL)
    o.matrix_world = mat_at(x, y, random.uniform(0, 6), h / 2)
    for zz in (-0.3, 0.3):
        bpy.ops.mesh.primitive_torus_add(major_radius=r * (1 + 0.12 * (1 - (zz / 0.4) ** 2 * 0.5)) * 1.01, minor_radius=0.012); hp = bpy.context.active_object
        hp.data.materials.append(M_HOOP); hp.matrix_world = mat_at(x, y, 0, h / 2 + zz * h / 0.8)
def crate(x, y, s=0.5, yaw=0.0, z=0.0):
    o = boxes_mesh('crate', [(-s / 2, -s / 2, 0, s / 2, s / 2, s * 0.8, M_WOOD)]); o.matrix_world = mat_at(x, y, yaw, z)
    o.modifiers.new('b', 'BEVEL').width = 0.015
def sack(x, y):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22); o = bpy.context.active_object; o.scale = (1, 0.8, 1.25); bpy.ops.object.shade_smooth()
    o.data.materials.append(canvas('sack', (0.32, 0.26, 0.17), (0.28, 0.22, 0.14), n=40)); o.matrix_world = mat_at(x, y, random.uniform(0, 3), 0.24) @ Matrix.Diagonal((1, 0.8, 1.2, 1))
for (x, y) in ((1.95, 6.2), (2.05, 6.75), (-2.05, 9.4)): barrel(x, y)
for (x, y, s, yw, z) in ((-1.95, 12.2, 0.55, 0.2, 0), (-1.9, 12.75, 0.45, -0.3, 0), (-1.95, 12.4, 0.4, 0.5, 0.44), (2.0, 11.3, 0.5, 0.1, 0)): crate(x, y, s, yw, z)
for (x, y) in ((1.9, 10.6), (2.1, 10.2), (-2.0, 5.6)): sack(x, y)
# a handcart with a bundle of papers outside the press house
cart = boxes_mesh('cart', [(-0.45, -0.7, 0.45, 0.45, 0.7, 0.5, M_WOOD), (-0.45, -0.7, 0.5, -0.41, 0.7, 0.75, M_WOOD), (0.41, -0.7, 0.5, 0.45, 0.7, 0.75, M_WOOD),
                           (-0.03, 0.7, 0.45, 0.03, 1.6, 0.5, M_WOOD), (-0.35, -0.5, 0.5, 0.35, 0.4, 0.75, M_CARD)])
cart.matrix_world = mat_at(1.9, 20.6, 0.25)
for sgn in (-1, 1):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.36, minor_radius=0.03); wh = bpy.context.active_object; wh.data.materials.append(M_INK)
    wh.matrix_world = mat_at(1.9, 20.6, 0.25) @ Matrix.Translation((sgn * 0.5, 0.0, 0.38)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
# bill posters pasted on the side walls (crops of the page print = real period ad copy)
pimg = bpy.data.images.load(os.path.join(HERE, 'page_tile.jpg'))
def poster(e, x0, z0, w, h, u0, v0, sc_=0.18):
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((x0, -0.075, z0), (x0 + w, -0.075, z0), (x0 + w, -0.075, z0 + h), (x0, -0.075, z0 + h))]
    f = bm.faces.new(vs); uv = bm.loops.layers.uv.new()
    for l, (a, b) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = (u0 + a * w * sc_, v0 + b * h * sc_)
    me = bpy.data.meshes.new('poster'); bm.to_mesh(me); bm.free()
    m, nt, out = K.node_mat('poster%d' % random.randint(0, 99999)); it = nt.nodes.new('ShaderNodeTexImage'); it.image = pimg
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.85
    mu = nt.nodes.new('ShaderNodeMixRGB'); mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; mu.inputs[2].default_value = (0.85, 0.75, 0.6, 1)
    nt.links.new(it.outputs[0], mu.inputs[1]); nt.links.new(mu.outputs[0], b.inputs['Base Color']); nt.links.new(b.outputs[0], out.inputs[0])
    me.materials.append(m); o = bpy.data.objects.new('poster', me); sc.collection.objects.link(o); child(o, e)
for (k, u, v) in ((1, 0.12, 0.3), (5, 0.4, 0.55), (6, 0.66, 0.2)):
    side, xf, c, w, h, e = SHOPS[k]; poster(e, -w / 2 + 0.25, 3.0, 0.55, 0.8, u, v)

M_PIPE = worn_paint('pipe', (0.025, 0.028, 0.03), rough=0.45)
for k, (side, xf, c, w, h, e) in enumerate(SHOPS + [(-1, XL, OFF_Y, OFF_W, OFF_H, e_off), (1, XR, NP_Y, NP_W, NP_H, e_np)]):
    xe = (w / 2 - 0.05) * (1 if k % 2 == 0 else -1)
    pp_ = boxes_mesh('pipe', [(xe - 0.035, -0.1, 0.0, xe + 0.035, -0.03, h + 0.1, M_PIPE), (xe - 0.06, -0.12, h - 0.35, xe + 0.06, -0.02, h - 0.1, M_PIPE),
                              (xe - 0.05, -0.2, 0.0, xe + 0.05, -0.03, 0.08, M_PIPE)] + [(xe - 0.05, -0.11, zz, xe + 0.05, -0.02, zz + 0.04, M_PIPE) for zz in (0.8, 1.9, 3.0, 4.1) if zz < h])
    child(pp_, e)
for (x0, z0, w_, h_, u, v) in ((1.35, 0.5, 0.7, 1.0, 0.2, 0.62), (2.15, 0.9, 0.6, 0.85, 0.52, 0.35), (-2.75, 0.6, 0.75, 1.05, 0.75, 0.7), (1.4, 1.75, 0.55, 0.7, 0.33, 0.15)):
    poster(e_np, x0, z0, w_, h_, u, v)
# ---------------- gas lamps ----------------
M_LAMP, _lb = plain('lampglass', (1.0, 0.8, 0.5), emit=(1.0, 0.62, 0.28), estr=3.5)
M_IRON = worn_paint('iron', (0.02, 0.022, 0.025), rough=0.5)
for x, y in ((1.95, 3.6), (-1.95, 6.3), (1.95, 13.1), (-1.95, 10.6), (-1.95, 17.9), (1.95, 19.9)):
    it = [(-0.05, -0.05, 0, 0.05, 0.05, 2.9, M_IRON), (-0.11, -0.11, 0, 0.11, 0.11, 0.35, M_IRON),
          (-0.15, -0.15, 2.9, 0.15, 0.15, 2.96, M_IRON), (-0.12, -0.12, 2.96, 0.12, 0.12, 3.32, M_LAMP),
          (-0.17, -0.17, 3.32, 0.17, 0.17, 3.4, M_IRON), (-0.05, -0.05, 3.4, 0.05, 0.05, 3.55, M_IRON)]
    lo = boxes_mesh('lamp', it); lo.matrix_world = mat_at(x, y, 0.0)
    pl = bpy.data.lights.new('gas', 'POINT'); pl.energy = 45; pl.color = (1.0, 0.6, 0.28); pl.shadow_soft_size = 0.12
    plo = bpy.data.objects.new('gas', pl); sc.collection.objects.link(plo); plo.matrix_world = mat_at(x, y, 0, 3.14)

# ---------------- people ----------------
def place(o, x, y, yaw_deg):
    o.matrix_world = mat_at(x, y, math.radians(yaw_deg)); return o
# make_real faces -Y. street +y = toward the sun. yaw: 0 -> faces -y (camera), 180 -> faces the sun, 90 -> faces +x, -90 -> faces -x
PX, PY = float(os.environ.get('PX', '-1.2')), float(os.environ.get('PY', '15.2'))
palmer = place(HR.make_real('palmer', 'gent', 'reach', h=1.82, seed=3, build=0.93, rim=0.3, beard=True), PX, PY, 95)
pub = place(HR.make_real('publisher', 'shop', 'reach', h=1.74, seed=8, build=1.0, rim=0.3, cols=dict(vest=(0.05, 0.045, 0.04), apron=(0.42, 0.40, 0.35))), PX + 1.72, PY + 0.15, -85)
# a shopkeeper handing an ad card to a gent further back, and readers on the pavements
k1 = place(HR.make_real('keeper1', 'shop', 'offer', h=1.7, seed=21, rim=0.3), -1.9, 11.0, 70)
g1 = place(HR.make_real('client1', 'gent', 'stand', h=1.78, seed=22, rim=0.3), -1.05, 11.35, -110)
rd = HR.make_readers(5, seed=4)
for o, (x, y, yw) in zip(rd, ((1.7, 8.6, 160), (2.0, 18.2, -120), (-1.6, 19.5, 170), (0.9, 21.0, 185), (-0.4, 23.5, 175))): place(o, x, y, yw)
# card in the keeper's hand
card = boxes_mesh('card', [(-0.11, -0.005, -0.075, 0.11, 0.005, 0.075, M_CARD)])
card.matrix_world = mat_at(-1.9, 11.0, math.radians(70)) @ Matrix.Translation((0.1, -0.55, 1.18)) @ Matrix.Rotation(0.3, 4, 'Z')

# ---------------- the split coin: publisher keeps 3/4, the quarter goes to Palmer ----------------
CR = float(os.environ.get('CR', '0.48')); CT = CR * 0.11
def sector(name, a0, a1, mat, n=48):
    bm = bmesh.new(); ring_t, ring_b = [], []
    c_t = bm.verts.new((0, CT / 2, 0)); c_b = bm.verts.new((0, -CT / 2, 0))
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        ring_t.append(bm.verts.new((CR * math.cos(a), CT / 2, CR * math.sin(a)))); ring_b.append(bm.verts.new((CR * math.cos(a), -CT / 2, CR * math.sin(a))))
    for i in range(n):
        bm.faces.new((c_t, ring_t[i + 1], ring_t[i])); bm.faces.new((c_b, ring_b[i], ring_b[i + 1]))
        bm.faces.new((ring_t[i], ring_t[i + 1], ring_b[i + 1], ring_b[i]))
    bm.faces.new((c_t, ring_t[0], ring_b[0], c_b)); bm.faces.new((c_t, c_b, ring_b[-1], ring_t[-1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = CT * 0.25; bv.segments = 3; bv.limit_method = 'ANGLE'
    for p in me.polygons: p.use_smooth = True
    return o
def rim_deco(parent, a0, a1, mat, dots=True):
    """raised rim ring + beaded dots on both faces of a sector"""
    n = int(abs(a1 - a0) / (2 * math.pi) * 64)
    for side in (-1, 1):
        bm = bmesh.new()
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / max(n, 1)
            for rr, rad in ((0.93, 0.014), (0.8, 0.0)):
                if rad == 0 and not dots: continue
                if rad == 0 and i % 1 == 0:
                    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=CR * 0.022, matrix=Matrix.Translation((CR * 0.86 * math.cos(a), side * CT / 2, CR * 0.86 * math.sin(a))))
        me = bpy.data.meshes.new('dots'); bm.to_mesh(me); bm.free(); me.materials.append(mat)
        o = bpy.data.objects.new('dots', me); sc.collection.objects.link(o); child(o, parent)
        bm = bmesh.new(); prev = None
        vs = [bm.verts.new((CR * 0.95 * math.cos(a0 + (a1 - a0) * i / n), side * CT / 2, CR * 0.95 * math.sin(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
        for a, b in zip(vs, vs[1:]): bm.edges.new((a, b))
        me = bpy.data.meshes.new('rim'); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new('rim', me); sc.collection.objects.link(o); child(o, parent)
        sk = o.modifiers.new('sk', 'SKIN')
        for v in me.skin_vertices[0].data: v.radius = (CR * 0.03, CR * 0.03)
        o.modifiers.new('ss', 'SUBSURF').levels = 1; me.materials.append(mat)
def inner_ring(parent, a0, a1, mat, rr=0.62):
    n = int(abs(a1 - a0) / (2 * math.pi) * 96)
    for side in (-1, 1):
        bm = bmesh.new()
        vs = [bm.verts.new((CR * rr * math.cos(a0 + (a1 - a0) * i / n), side * CT / 2, CR * rr * math.sin(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
        for a, b in zip(vs, vs[1:]): bm.edges.new((a, b))
        me = bpy.data.meshes.new('iring'); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new('iring', me); sc.collection.objects.link(o); child(o, parent)
        o.modifiers.new('sk', 'SKIN')
        for v in me.skin_vertices[0].data: v.radius = (CR * 0.018, CR * 0.018)
        o.modifiers.new('ss', 'SUBSURF').levels = 1; me.materials.append(mat)
M_COIN, _cb = gold_mat('coin_worn', col=(0.95, 0.62, 0.25), rough=0.35, worn=0.6)
M_QUART, QB = gold_mat('coin_quarter', col=(1.0, 0.72, 0.32), rough=0.25, worn=0.3, emit=float(os.environ.get('QEMIT', '0.35')))
# the coin stands on edge in the publisher's hands, facing the camera (face normal = world -y)
big = sector('coin34', math.radians(-135), math.radians(135), M_COIN)   # 3/4: from 135 deg round to 45 deg (gap = upper right quarter)
big_r = big.modifiers  # noqa
rim_deco(big, math.radians(-135), math.radians(135), M_COIN)
inner_ring(big, math.radians(-135), math.radians(135), M_COIN)
q = sector('coin14', math.radians(135), math.radians(225), M_QUART)
rim_deco(q, math.radians(135), math.radians(225), M_QUART)
inner_ring(q, math.radians(135), math.radians(225), M_QUART)
M_STAMP, _ = plain('stamp', (0.035, 0.012, 0.004), rough=0.55)
t25 = text_obj('25%', CR * 0.36, M_STAMP, extrude=CT * 0.25); t25.pass_index = 1
child(t25, q, Matrix.Translation((-CR * 0.56, -CT / 2 - CT * 0.15, 0.0)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
# crack edges glow: thin emissive strips along the two cut faces of the quarter
M_CRACK, _ = plain('crack', (1, 0.7, 0.3), emit=(1.0, 0.66, 0.3), estr=1.0)
for a in (math.radians(135), math.radians(225)):
    s_ = boxes_mesh('crackglow', [(0.0, -CT * 0.6, -0.004, CR, CT * 0.6, 0.004, M_CRACK)]); child(s_, q, Matrix.Rotation(-a, 4, 'Y'))
    s_.visible_shadow = False; s_.pass_index = 1
# positions: 3/4 in the publisher's hands, quarter held out between the two men, a little higher, tilted
COIN_Z = float(os.environ.get('COINZ', '1.22'))
big.matrix_world = mat_at(PX + 1.25, PY + 0.05, 0.0, COIN_Z) @ Matrix.Rotation(math.radians(8), 4, 'Z')
q.matrix_world = mat_at(PX + 1.25 - 0.1, PY - 0.08, 0.0, COIN_Z + 0.06) @ Matrix.Rotation(math.radians(-4), 4, 'Z')
ql = bpy.data.lights.new('quarter', 'POINT'); ql.energy = 8; ql.color = (1.0, 0.66, 0.32); ql.shadow_soft_size = 0.15
qlo = bpy.data.objects.new('quarter', ql); sc.collection.objects.link(qlo); qlo.matrix_world = mat_at(PX + 0.75, PY - 0.3, 0, COIN_Z + 0.1)

# ---------------- sun + sky (the approved standard) ----------------
SUN_Y = 560.0
coin_s, cem, txts, age = A.coin_sun(Vector((0, SUN_Y, float(os.environ.get('SUNZ', '-95')))), float(os.environ.get('SUNR', '260')), text=(), worn=float(os.environ.get('WORN', '0.08')), strength=float(os.environ.get('SUNS', '1.0')))
age.default_value = float(os.environ.get('AGE', '0.6'))
key, fill = A.sun_lights(Vector((0, SUN_Y, float(os.environ.get('KEYZ', '45')))), key_e=float(os.environ.get('KEYE', '4.5')))
fill.energy = 0.35
A.sky(sc, (0, 1, 0.06), [(1, A.DAWN)], nf=2000, clouds=0.0)
SUNLOC = Vector((0, SUN_Y, 60))
A.cloud_deck(160, 2400, SUNLOC, density=0.5, scale=5, stretch=3.5)
A.cloud_deck(70, 1400, SUNLOC, density=0.45, scale=9, stretch=4, lit_pow=9, center=(0, 250))
A.cloud_deck(110, 1900, SUNLOC, density=0.4, scale=7, stretch=4.5, lit_pow=6)
A.cloud_deck(42, 900, SUNLOC, density=0.35, scale=12, stretch=5, lit_pow=12, center=(0, 300))
P.true_surface(x0=-40, x1=40, y0=-20, y1=240, cell=1.0)
for n in sc.world.node_tree.nodes:
    if n.bl_idname == 'ShaderNodeMapRange' and abs(n.inputs['From Max'].default_value - 0.10) < 1e-4: n.inputs['From Max'].default_value = 0.28
    elif n.bl_idname == 'ShaderNodeMapRange' and abs(n.inputs['From Min'].default_value - 0.08) < 1e-4: n.inputs['From Min'].default_value = 0.15; n.inputs['From Max'].default_value = 0.6

# ---------------- camera ----------------
cam_d.lens = float(os.environ.get('LENS', '26'))
CY = float(os.environ.get('CAMY', '11.6')); CH = float(os.environ.get('CAMH', '1.55'))
cam.location = W(float(os.environ.get('CAMX', '0.2')), CY, CH)
K.look_at(cam, W(float(os.environ.get('TX', '-0.9')), CY + 20, CH + float(os.environ.get('TZ', '1.9'))))
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = float(os.environ.get('FSTOP', '2.8'))
cam_d.dof.focus_distance = float(os.environ.get('FOC', str(round(PY - CY, 2))))
sc.render.resolution_x = 1080; sc.render.resolution_y = 1920; sc.render.resolution_percentage = int(os.environ.get('RES', '50'))
sc.cycles.samples = int(os.environ.get('SPP', '16'))
if os.environ.get('ANIM'):
    exec(compile(open(os.path.join(HERE, 'palmer_anim.py')).read(), 'palmer_anim', 'exec'))
else:
    os.environ.setdefault('ONLY', '1372')
os.environ.setdefault('OUT', '/home/user/fr/p25/s_')
if os.environ.get('SAVE'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVE'])
sc.frame_set(1372)
A.finish(sc, haze=float(os.environ.get('HAZE', '0.6')), haze_col=(0.55, 0.32, 0.15), mist_start=6, mist_depth=60, glow_thr=0.8, glow_mix=-0.55)
