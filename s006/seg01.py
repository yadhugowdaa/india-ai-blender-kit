# SEG01  0.00-5.97 s  (f0-179)  sunny curved carrot field -> pull back + sink -> carrot-bombs in the soil -> dive into soil
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, kit, bmesh; importlib.reload(kit)
from kit import *
from mathutils import Vector

F0, F1 = 0, 179
reset()
R = 26.0
grass = mat('grass', (0.2, 0.45, 0.08), 0.9)
noise_color(grass, 5, (0.10, 0.26, 0.04), (0.40, 0.60, 0.14), 0.3)
soil = mat('soil', (0.1, 0.06, 0.03), 0.95)
noise_color(soil, 2.5, (0.035, 0.022, 0.014), (0.13, 0.075, 0.045), 0.5)
P = planet(R, grass, soil, cut=True)
# the planet's own cut face is replaced by the cell slab
_bm = bmesh.new(); _bm.from_mesh(P.data)
bmesh.ops.delete(_bm, geom=[f for f in _bm.faces if f.material_index == 1], context='FACES_ONLY')
_bm.to_mesh(P.data); _bm.free()
# grass only near the crest
vg = P.vertex_groups.new(name='top')
vg.add([v.index for v in P.data.vertices if v.co.z > R - 9 and v.co.y > -0.1], 1.0, 'REPLACE')
if not os.environ.get('NOGRASS') and grass_hair(P, grass, 400000, 0.11):
    P.particle_systems[0].vertex_group_density = 'top'

leaf = mat('leaf', (0.22, 0.55, 0.08), 0.55)
orange = mat('carrot', (0.85, 0.25, 0.02), 0.45)
TU = tuft_src(leaf)
CA = carrot_src(orange, leaf, 0.42, 0.055)
paint = mat('bombpaint', (0.78, 0.2, 0.02), 0.38, 0.35)
finm = mat('fin', (0.32, 0.12, 0.03), 0.5, 0.5)
BO = bomb_src(paint, finm)

# ---- the cut: a soil slab with lit cells (rooms), one bomb hanging in each, like the reference's underclass block
SL = 1.6   # slab depth into the planet
bpy.ops.mesh.primitive_cylinder_add(vertices=256, radius=R + 0.005, depth=SL, location=(0, SL / 2 - 0.001, -R), rotation=(math.radians(90), 0, 0))
slab = bpy.context.object; slab.name = 'slab'
slab.data.materials.append(soil)
cells = []
TOP = -1.25           # first ceiling below the grass
TIERS = [(-1.25, 2.3), (-3.75, 2.2), (-6.15, 2.1), (-8.45, 2.0), (-10.65, 1.9), (-12.75, 1.8), (-14.75, 1.7)]
CW = 1.55
bpy.ops.mesh.primitive_cube_add(size=1); cutter = bpy.context.object; cutter.name = 'cutter'
cbm = bmesh.new()
for (zt, hgt) in TIERS:
    x = -R
    while x < R:
        cw = random.uniform(1.25, 2.1)
        xa, xb = x + 0.1, x + cw - 0.1
        x += cw
        za, zb = zt - hgt + 0.13, zt - 0.13
        ok = all((xx * xx + (zz + R) ** 2) < (R - 0.55) ** 2 for xx in (xa, xb) for zz in (za, zb))
        if not ok:
            continue
        add_box(cbm, xb - xa, SL - 0.25 + 0.2, zb - za, T((xa + xb) / 2, (SL - 0.25) / 2 - 0.1, (za + zb) / 2))
        cells.append(((xa + xb) / 2, za, zb, xb - xa))
cbm.to_mesh(cutter.data); cbm.free()
bo = slab.modifiers.new('cells', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cutter
try:
    bo.solver = 'EXACT'
except Exception:
    pass
bpy.context.view_layer.objects.active = slab
bpy.ops.object.modifier_apply(modifier='cells')
bpy.data.objects.remove(cutter)
for p in slab.data.polygons:
    p.use_smooth = False
# warm lamps in the cells, light keyed on at "war lie"
lamp_m = emit_mat('lampbulb', (1.0, 0.62, 0.3), 0)
LAMPS = []
cable = mat('cable', (0.02, 0.02, 0.02), 0.6)
crate = mat('crate', (0.35, 0.24, 0.13), 0.8)
noise_color(crate, 30, (0.25, 0.16, 0.08), (0.42, 0.3, 0.17), 0.2)
DARK = set(random.sample(range(len(cells)), len(cells) // 5))
for k, (cx, za, zb, cwid) in enumerate(cells):
    h = zb - za
    s = min(1.0, h / 2.1)
    nb = 2 if cwid > 1.75 else 1
    for j in range(nb):
        bx = cx + (j - (nb - 1) / 2) * 0.75 + random.uniform(-0.1, 0.1)
        inst(BO, (bx, 0.7, zb - 0.12 - random.uniform(0, 0.15)), (random.uniform(-.06, .06), 0, random.uniform(0, 6.28)), 0.8 * s * random.uniform(0.9, 1.05))
    if k in DARK:
        continue
    if random.random() < 0.6:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(cx + random.choice((-0.5, 0.5)), 1.0, za + 0.16))
        c = bpy.context.object; c.scale = (0.34, 0.34, 0.3); c.data.materials.append(crate); c.rotation_euler.z = random.uniform(-.3, .3)
    p = point((cx + random.uniform(-0.45, 0.45), 0.55, zb - 0.18), 0, random.choice([(1.0, 0.55, 0.25), (1.0, 0.65, 0.35), (1.0, 0.45, 0.2)]), 0.05)
    LAMPS.append(p)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=p.location); bpy.context.object.data.materials.append(lamp_m)
# front row of leaf tops along the cut edge
for i in range(-14, 15):
    x = i * 0.7 + random.uniform(-0.05, 0.05)
    loc, rot = on_planet(R, x, 0.25, -0.02)
    o = inst(TU, loc, rot, random.uniform(1.4, 1.7)); o.rotation_euler.z += random.random() * 6.28
# carrot rows on the field
for row in range(1, 72):
    y = 0.12 + row * 0.42
    for i in range(-30, 31):
        x = i * 0.42 + random.uniform(-0.05, 0.05)
        if x * x + y * y > (R * 0.8) ** 2 or random.random() < 0.06:
            continue
        # keep a footpath clear from the camera up to the mom
        ax, ay, bx_, by_ = -2.2, 16.0, 0.2, 1.6
        tq = max(0, min(1, ((x - ax) * (bx_ - ax) + (y - ay) * (by_ - ay)) / ((bx_ - ax) ** 2 + (by_ - ay) ** 2)))
        if math.hypot(x - (ax + tq * (bx_ - ax)), y - (ay + tq * (by_ - ay))) < 0.55 and y > 1.9:
            continue
        loc, rot = on_planet(R, x, y, -0.02)
        o = inst(TU, loc, rot, random.uniform(1.1, 1.4))
        o.rotation_euler.z += random.random() * 6.28

# mom + kid on the crest (stylised 3D figures)
MOM = figure('mom', 'point', 'dress', skin=(0.5, 0.31, 0.2), cloth=(0.55, 0.06, 0.08), cloth2=(0.35, 0.05, 0.06), hat='bun', height=1.6)
KID = figure('kid', 'stand', 'none', skin=(0.5, 0.31, 0.2), cloth=(0.95, 0.78, 0.25), cloth2=(0.12, 0.2, 0.42), height=1.05)
ml, mr = on_planet(R, -0.2, 1.4); kl, kr = on_planet(R, 0.75, 1.4)
mom = inst(MOM, ml, mr); kid = inst(KID, kl, kr)
mom.rotation_euler.z = math.radians(95); kid.rotation_euler.z = math.radians(-80)
# the carrot mom pulls up (0.4 -> 1.7 s) and holds out
hx, hy = 0.18, 1.4
pc = inst(CA, (hx, hy, surf_z(R, hx, hy) - 0.2), (0, 0, 0), 1.25)
pc.keyframe_insert('location', frame=F(0.4))
pc.location = (hx + 0.12, hy, surf_z(R, hx, hy) + 1.3)
pc.keyframe_insert('location', frame=F(1.7))
pc.rotation_euler = (0, 0, 0); pc.keyframe_insert('rotation_euler', frame=F(0.4))
pc.rotation_euler = (0, math.radians(-80), 0); pc.keyframe_insert('rotation_euler', frame=F(1.9))
# 1940 workers inside some cells
WK = [figure('wk%d' % i, p, 'coat', skin=(0.55, 0.4, 0.3), cloth=c, hat='cap', height=1.25)
      for i, (p, c) in enumerate([('carry', (0.22, 0.24, 0.26)), ('reach', (0.3, 0.27, 0.2)), ('stand', (0.18, 0.2, 0.25)), ('point', (0.25, 0.23, 0.2))])]
for k, (cx, za, zb, cwid) in enumerate(cells):
    if k not in DARK and random.random() < 0.5:
        w_ = random.choice(WK)
        o = inst(w_, (cx + random.choice((-0.48, 0.48)), 0.85, za + 0.0), (0, 0, random.uniform(-0.6, 0.6)), min(1.0, (zb - za) / 2.0))
# clouds behind the horizon
for i in range(14):
    cloud_card((random.uniform(-45, 45), random.choice((-1, 1)) * random.uniform(60, 110), random.uniform(4, 16)), (random.uniform(30, 55), random.uniform(7, 12)), 0, i, (1.0, 0.92, 0.84), 1.3, 0.9)

# warm sunrise clouds BEHIND the crest (the opening looks this way)
for i in range(12):
    cloud_card((random.uniform(-70, 80), random.uniform(-80, -140), random.uniform(14, 40)), (random.uniform(25, 45), random.uniform(5, 9)), 0, 40 + i, (1.0, 0.78, 0.6), 1.6, 0.85)
# ---- light: morning backlight -> cold 1940 underground on "war lie"
w, cr_sky, bg = gradient_world((0.1, 0.24, 0.62), (1.0, 0.6, 0.32), 1.6, z0=-0.02, z1=0.62)
# low golden sun BEHIND the crest (backlight): long shadows toward the camera, rim light on mom + kid
S = sun((math.radians(77), 0, math.radians(13)), 4.5, (1.0, 0.72, 0.42), 1.5)
glow_ball((34, -148, 38), 6.0, (1.0, 0.9, 0.7), 25, 4.0, 'suncore')
glow_ball((34, -148, 38), 40, (1.0, 0.62, 0.32), 1.5, 2.5, 'sunhalo')
key_val(S.data, 'energy', 3.55, 4.5); key_val(S.data, 'energy', 4.55, 1.3)
key_input(bg.inputs['Strength'], 3.55, 1.0); key_input(bg.inputs['Strength'], 4.55, 0.6)
FL = area((0, -9, -6), (math.radians(90), 0, 0), 0, 18, (0.5, 0.62, 1.0))
key_val(FL.data, 'energy', 3.4, 0); key_val(FL.data, 'energy', 4.5, 90)
FF = area((0, -4, 4), (math.radians(30), 0, 0), 45, 8, (1.0, 0.85, 0.7))  # soft front fill for the field
key_val(FF.data, 'energy', 3.55, 45); key_val(FF.data, 'energy', 4.4, 0)
for k, p in enumerate(LAMPS):
    tt = 3.75 + (k % 9) * 0.07
    key_val(p.data, 'energy', tt, 0.0); key_val(p.data, 'energy', tt + 0.12, random.uniform(120, 170))
    lin = p.data.animation_data
KY = area((0, -7, -8.5), (math.radians(75), 0, 0), 0, 10, (1.0, 0.6, 0.35))
key_val(KY.data, 'energy', 3.6, 0); key_val(KY.data, 'energy', 4.6, 60)
haze_volume((140, 200, 30), 0.0022, (1.0, 0.85, 0.7), (0, -20, 10))

# dive target: a cell in tier 3 near the centre
c3 = min([c for i_, c in enumerate(cells) if -7.0 < c[2] < -5.0 and i_ not in DARK], key=lambda c: abs(c[0]))
CELLX, CELLZ = c3[0] + 0.45, (c3[1] + c3[2]) / 2
# ---- camera
cam, tgt = camera(30, fstop=2.8)
zc = surf_z(R, 0.3, 1.4)
zb14 = surf_z(R, -2.2, 15.0)
cam_key(cam, tgt, 0.0, (-2.2, 15.0, zb14 + 1.7), (0.3, 1.4, zc + 1.0), 36)
cam_key(cam, tgt, 1.6, (-1.9, 12.3, surf_z(R, -1.9, 12.3) + 1.6), (0.3, 1.4, zc + 1.0), 36)
cam_key(cam, tgt, 3.3, (-1.5, 9.6, surf_z(R, -1.5, 9.6) + 1.5), (0.3, 1.4, zc + 1.0), 36)
cam_key(cam, tgt, 3.85, (-0.6, 4.5, 2.6), (0.2, 0.0, -0.5), 32)
cam_key(cam, tgt, 4.25, (0.0, -6.0, 2.6), (0.0, 1.0, -3.6), 30)
cam_key(cam, tgt, 4.6, (0.0, -19.0, 0.6), (0.0, 2.0, -4.6), 32)
cam_key(cam, tgt, 5.5, (0.15, -10.5, -4.6), (0.1, 0.0, -5.7), 30)
cam_key(cam, tgt, 5.97, (CELLX, -0.6, CELLZ), (CELLX, 3.0, CELLZ), 30)
ease_all()
cam.data.dof.aperture_fstop = 2.8
cam.data.dof.keyframe_insert('aperture_fstop', frame=F(3.3))
cam.data.dof.aperture_fstop = 8.0
cam.data.dof.keyframe_insert('aperture_fstop', frame=F(4.4))

BUILD_ONLY = bool(os.environ.get('S006_BUILD_ONLY'))
if not BUILD_ONLY:
    setup_render(F0, F1, spp=28)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'frames')
if not BUILD_ONLY:
    run(F0, F1, OUT)
