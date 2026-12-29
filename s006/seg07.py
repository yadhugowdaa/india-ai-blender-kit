# SEG07  38.70-45.75 s (f1161-1372)  Germany's side of the hill, grey-red: pilots eat carrots day and night, then fly blind into black
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, kit, bmesh; importlib.reload(kit)
from kit import *
from mathutils import Vector

F0, F1 = 1161, 1372
reset()
random.seed(77)
R = 26.0
grass = mat('grass', (0.25, 0.22, 0.2), 0.9)
noise_color(grass, 5, (0.18, 0.16, 0.15), (0.32, 0.28, 0.25), 0.3)
soil = mat('soil', (0.1, 0.07, 0.05), 0.95)
P = planet(R, grass, soil, cut=False)
conc = mat('apron', (0.35, 0.33, 0.32), 0.8)
noise_color(conc, 20, (0.25, 0.24, 0.23), (0.4, 0.38, 0.36), 0.2)
for k in range(10):
    loc, rot = on_planet(R, 0, -2 + k * 2.0, 0.01)
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); a_ = bpy.context.object
    a_.scale = (12, 2.05, 1); a_.data.materials.append(conc)
# ---- long tables on the airfield
wood = mat('table', (0.36, 0.25, 0.15), 0.6)
plate_m = mat('plate', (0.85, 0.84, 0.8), 0.25)
orange = mat('carrot', (0.9, 0.3, 0.03), 0.45)
leaf = mat('leaf', (0.2, 0.45, 0.08), 0.6)
CA = carrot_src(orange, leaf, 0.24, 0.032)
bm = bmesh.new(); add_cone(bm, 0.13, 0.11, 0.025, T(0, 0, 0.012), seg=20); PL = mesh_obj('plate', bm, [plate_m]); hide_src(PL)
pilots = [figure('gp%d' % i, 'sit', 'coat', skin=(0.72, 0.55, 0.45), cloth=c, cloth2=(0.1, 0.1, 0.12), hat=h, hair=(0.25, 0.18, 0.1), height=1.7)
          for i, (c, h) in enumerate([((0.17, 0.2, 0.26), 'cap'), ((0.14, 0.16, 0.2), 'helmet'), ((0.2, 0.22, 0.27), 'cap')])]
CAR = []
for tx in (-4.5, -1.5, 1.5, 4.5):
    for k in range(9):
        yy = 1.0 + k * 0.85
        loc, rot = on_planet(R, tx, yy, 0)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(loc[0], loc[1], loc[2] + 0.76)); t_ = bpy.context.object
        t_.scale = (1.0, 0.86, 0.06); t_.rotation_euler = rot; t_.data.materials.append(wood)
        for sx in (-1, 1):
            if random.random() < 0.1:
                continue
            l2, r2 = on_planet(R, tx + sx * 0.85, yy, 0)
            p = inst(random.choice(pilots), l2, r2); p.rotation_euler.z = math.radians(90 if sx < 0 else -90)
            inst(PL, (tx + sx * 0.3, yy, loc[2] + 0.8))
            for c in range(3):
                o = inst(CA, (tx + sx * 0.3 + random.uniform(-.05, .05), yy + random.uniform(-.05, .05), loc[2] + 0.83), (math.radians(90), 0, random.uniform(0, 6.28)))
                CAR.append(o)
# carrots refill each "day": keep them; add crates of carrots
crate = mat('crate', (0.36, 0.25, 0.14), 0.8)
for i in range(10):
    x = random.uniform(-7, 7); y = random.uniform(9, 12)
    loc, rot = on_planet(R, x, y, 0.35)
    bpy.ops.mesh.primitive_cube_add(size=0.7, location=loc, rotation=rot); bpy.context.object.data.materials.append(crate)
# ---- planes waiting at the far edge, they take off 43.0 -> 45.5 into black fog
dark = mat('lw', (0.12, 0.13, 0.14), 0.5, 0.3)
BB = bomber_src(dark)
navr = emit_mat('navr', (1.0, 0.15, 0.1), 25); navg = emit_mat('navg', (0.2, 1.0, 0.3), 25)
for i in range(7):
    x = -6 + i * 2.0; y = 14.5
    loc, rot = on_planet(R, x, y, 0.4)
    b = inst(BB, loc, (rot.x, rot.y, math.radians(0)), 2.6)
    for sx, mm in ((-1, navr), (1, navg)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, location=(sx * 0.7, 0.06, 0)); n = bpy.context.object; n.data.materials.append(mm); n.parent = b
    t0 = 43.0 + i * 0.2
    b.keyframe_insert('location', frame=F(t0)); b.keyframe_insert('rotation_euler', frame=F(t0))
    b.location = (x + random.uniform(-2, 2), y + 26, loc[2] + 14 + random.uniform(-1, 2)); b.rotation_euler = (math.radians(18), 0, 0)
    b.keyframe_insert('location', frame=F(t0 + 2.6)); b.keyframe_insert('rotation_euler', frame=F(t0 + 2.6))
# ---- light: grey-red sky; sun and moon whip over 3 times on "day and night"
w, cr_sky, bg = gradient_world((0.32, 0.12, 0.1), (0.75, 0.42, 0.32), 1.1, z0=-0.02, z1=0.35)
S = sun((math.radians(55), 0, math.radians(30)), 3.0, (1.0, 0.78, 0.6), 3)
t = 40.9
for c in range(3):
    key_val(S.data, 'energy', t, 3.0); key_input(bg.inputs['Strength'], t, 1.1)
    key_val(S.data, 'energy', t + 0.3, 0.05); key_input(bg.inputs['Strength'], t + 0.3, 0.08)
    key_val(S.data, 'energy', t + 0.6, 3.0); key_input(bg.inputs['Strength'], t + 0.6, 1.1)
    t += 0.6
S.rotation_euler = (math.radians(55), 0, math.radians(30)); S.keyframe_insert('rotation_euler', frame=F(40.9))
S.rotation_euler = (math.radians(55), 0, math.radians(30 + 3 * 360)); S.keyframe_insert('rotation_euler', frame=F(42.7))
linear_keys(S)
key_val(S.data, 'energy', 43.2, 3.0); key_val(S.data, 'energy', 44.6, 0.0)
key_input(bg.inputs['Strength'], 43.2, 1.1); key_input(bg.inputs['Strength'], 44.6, 0.0)
lamp = area((0, 4, 6), (0, 0, 0), 0, 14, (1.0, 0.7, 0.5))
key_val(lamp.data, 'energy', 43.2, 0); key_val(lamp.data, 'energy', 43.21, 0)
hz, hv = haze_volume((80, 80, 30), 0.002, (0.8, 0.5, 0.4), (0, 30, 8))
key_input(hv.inputs['Density'], 43.8, 0.002); key_input(hv.inputs['Density'], 45.2, 0.09)
hv.inputs['Color'].default_value = (0.05, 0.05, 0.05, 1)
# ---- camera: arrives over the curve (from the British side, whip), drifts over the tables, follows the planes up into black
cam, tgt = camera(30, fstop=4.0)
cam_key(cam, tgt, 38.7, (-14.0, -6.0, 6.0), (-2.0, 6.0, 1.0), 30)
cam_key(cam, tgt, 39.6, (-3.0, -5.0, 3.2), (0.0, 6.0, 0.4), 30)
cam_key(cam, tgt, 42.8, (1.5, -2.5, 2.4), (0.0, 7.0, 0.3), 30)
cam_key(cam, tgt, 44.0, (0.5, 4.0, 3.6), (0.0, 22.0, 6.0), 30)
cam_key(cam, tgt, 45.75, (0.0, 9.0, 6.5), (0.0, 34.0, 14.0), 30)
ease_all()
setup_render(F0, F1, spp=28)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'frames')
run(F0, F1, OUT)
