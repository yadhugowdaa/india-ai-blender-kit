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
bpy.ops.mesh.primitive_cylinder_add(vertices=256, radius=R - 0.04, depth=SL, location=(0, SL / 2 - 0.001, -R), rotation=(math.radians(90), 0, 0))
slab = bpy.context.object; slab.name = 'slab'
slab.data.materials.append(soil)
cells = []
TOP = -1.25           # first ceiling below the grass
TIERS = [(-1.25, 2.3), (-3.75, 2.2), (-6.15, 2.1), (-8.45, 2.0), (-10.65, 1.9), (-12.75, 1.8), (-14.75, 1.7)]
CW = 1.55
bpy.ops.mesh.primitive_cube_add(size=1); cutter = bpy.context.object; cutter.name = 'cutter'
cbm = bmesh.new()
for (zt, hgt) in TIERS:
    n = int(2 * R / CW) + 2
    for i in range(-n // 2, n // 2 + 1):
        x0 = i * CW + (0.5 * CW if (len(cells) % 2) else 0) * 0
        xa, xb = x0 - CW / 2 + 0.11, x0 + CW / 2 - 0.11
        za, zb = zt - hgt + 0.13, zt - 0.13
        # keep the cell fully inside the circle with a 0.5 m rim
        ok = all((xx * xx + (zz + R) ** 2) < (R - 0.55) ** 2 for xx in (xa, xb) for zz in (za, zb))
        if not ok:
            continue
        add_box(cbm, xb - xa, SL - 0.25 + 0.2, zb - za, T((xa + xb) / 2, (SL - 0.25) / 2 - 0.1, (za + zb) / 2))
        cells.append(((xa + xb) / 2, za, zb))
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
for k, (cx, za, zb) in enumerate(cells):
    h = zb - za
    s = min(1.0, h / 2.1)
    inst(BO, (cx + random.uniform(-0.12, 0.12), 0.7, zb - 0.12), (0, 0, random.uniform(0, 6.28)), 0.82 * s)
    if random.random() < 0.6:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(cx + random.choice((-0.5, 0.5)), 1.0, za + 0.16))
        c = bpy.context.object; c.scale = (0.34, 0.34, 0.3); c.data.materials.append(crate); c.rotation_euler.z = random.uniform(-.3, .3)
    p = point((cx + random.uniform(-0.45, 0.45), 0.55, zb - 0.18), 0, (1.0, 0.55, 0.25), 0.05)
    LAMPS.append(p)
# front row of leaf tops along the cut edge
for i in range(-14, 15):
    x = i * 0.7 + random.uniform(-0.05, 0.05)
    loc, rot = on_planet(R, x, 0.25, -0.02)
    o = inst(TU, loc, rot, random.uniform(1.4, 1.7)); o.rotation_euler.z += random.random() * 6.28
# carrot rows on the field
for row in range(1, 46):
    y = 0.12 + row * 0.62
    for i in range(-17, 18):
        x = i * 0.7 + random.uniform(-0.07, 0.07)
        if x * x + y * y > (R * 0.8) ** 2 or random.random() < 0.06:
            continue
        loc, rot = on_planet(R, x, y, -0.02)
        o = inst(TU, loc, rot, random.uniform(1.25, 1.6))
        o.rotation_euler.z += random.random() * 6.28

# mom + kid on the crest (stylised 3D figures)
MOM = figure('mom', 'reach', 'dress', skin=(0.5, 0.31, 0.2), cloth=(0.55, 0.06, 0.08), cloth2=(0.35, 0.05, 0.06), hat='bun', height=1.6)
KID = figure('kid', 'stand', 'none', skin=(0.5, 0.31, 0.2), cloth=(0.95, 0.78, 0.25), cloth2=(0.12, 0.2, 0.42), height=1.05)
ml, mr = on_planet(R, 0.35, 6.0); kl, kr = on_planet(R, 1.55, 6.0)
mom = inst(MOM, ml, mr); kid = inst(KID, kl, kr)
mom.rotation_euler.z = math.radians(80); kid.rotation_euler.z = math.radians(-85)
# the carrot mom pulls up (0.4 -> 1.7 s) and holds out
hx, hy = 0.85, 5.95
pc = inst(CA, (hx, hy, surf_z(R, hx, hy) - 0.2), (0, 0, 0), 1.25)
pc.keyframe_insert('location', frame=F(0.4))
pc.location = (hx, hy, surf_z(R, hx, hy) + 0.95)
pc.keyframe_insert('location', frame=F(1.7))
pc.rotation_euler = (0, 0, 0); pc.keyframe_insert('rotation_euler', frame=F(0.4))
pc.rotation_euler = (0, math.radians(-70), 0); pc.keyframe_insert('rotation_euler', frame=F(1.9))
# 1940 workers inside some cells
WK = [figure('wk%d' % i, p, 'coat', skin=(0.55, 0.4, 0.3), cloth=c, hat='cap', height=1.25)
      for i, (p, c) in enumerate([('carry', (0.22, 0.24, 0.26)), ('reach', (0.3, 0.27, 0.2)), ('stand', (0.18, 0.2, 0.25)), ('point', (0.25, 0.23, 0.2))])]
for (cx, za, zb) in cells:
    if random.random() < 0.45:
        w_ = random.choice(WK)
        o = inst(w_, (cx + random.choice((-0.48, 0.48)), 0.85, za + 0.0), (0, 0, random.uniform(-0.6, 0.6)), min(1.0, (zb - za) / 2.0))
# clouds behind the horizon
for i in range(7):
    cloud_card((random.uniform(-45, 45), random.uniform(60, 110), random.uniform(4, 16)), (random.uniform(30, 55), random.uniform(7, 12)), 0, i, (1.0, 0.92, 0.84), 1.3, 0.9)

# ---- light: morning backlight -> cold 1940 underground on "war lie"
w, cr_sky, bg = gradient_world((0.16, 0.36, 0.9), (1.0, 0.74, 0.5), 1.5, z0=-0.03, z1=0.16)
S = sun((math.radians(-74), 0, math.radians(38)), 4.5, (1.0, 0.8, 0.58), 2)
key_val(S.data, 'energy', 3.55, 4.5); key_val(S.data, 'energy', 4.55, 3.0)
key_input(bg.inputs['Strength'], 3.55, 1.0); key_input(bg.inputs['Strength'], 4.55, 0.75)
FL = area((0, -9, -6), (math.radians(90), 0, 0), 0, 18, (0.5, 0.62, 1.0))
key_val(FL.data, 'energy', 3.4, 0); key_val(FL.data, 'energy', 4.5, 90)
FF = area((0, -4, 4), (math.radians(30), 0, 0), 120, 8, (1.0, 0.85, 0.7))  # soft front fill for the field
key_val(FF.data, 'energy', 3.55, 120); key_val(FF.data, 'energy', 4.4, 0)
for k, p in enumerate(LAMPS):
    tt = 3.75 + (k % 9) * 0.07
    key_val(p.data, 'energy', tt, 0.0); key_val(p.data, 'energy', tt + 0.12, random.uniform(35, 60))
    lin = p.data.animation_data
KY = area((0, -7, -8.5), (math.radians(75), 0, 0), 0, 10, (1.0, 0.6, 0.35))
key_val(KY.data, 'energy', 3.6, 0); key_val(KY.data, 'energy', 4.6, 60)
haze_volume((90, 90, 8), 0.0012, (1.0, 0.9, 0.8), (0, 45, -1))

# dive target: a cell in tier 3 near the centre
c3 = min([c for c in cells if -7.0 < c[2] < -5.0], key=lambda c: abs(c[0]))
CELLX, CELLZ = c3[0] + 0.45, (c3[1] + c3[2]) / 2
# ---- camera
cam, tgt = camera(30, fstop=2.8)
z6 = surf_z(R, 1, 6)
cam_key(cam, tgt, 0.0, (-1.3, 0.35, 1.05), (0.9, 6.0, z6 + 1.6), 30)
cam_key(cam, tgt, 1.6, (-1.0, 1.0, 1.0), (0.95, 6.0, z6 + 1.5), 30)
cam_key(cam, tgt, 3.25, (-0.8, 1.4, 0.98), (0.95, 6.0, z6 + 1.45), 30)
cam_key(cam, tgt, 3.9, (0.0, -5.5, 3.0), (0.5, 3.0, -0.8), 34)
cam_key(cam, tgt, 4.6, (0.0, -19.0, 0.6), (0.0, 2.0, -4.6), 32)
cam_key(cam, tgt, 5.5, (0.15, -10.5, -4.6), (0.1, 0.0, -5.7), 30)
cam_key(cam, tgt, 5.97, (CELLX, -0.6, CELLZ), (CELLX, 3.0, CELLZ), 30)
ease_all()
cam.data.dof.aperture_fstop = 2.8
cam.data.dof.keyframe_insert('aperture_fstop', frame=F(3.3))
cam.data.dof.aperture_fstop = 8.0
cam.data.dof.keyframe_insert('aperture_fstop', frame=F(4.4))

setup_render(F0, F1, spp=28)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'frames')
run(F0, F1, OUT)
