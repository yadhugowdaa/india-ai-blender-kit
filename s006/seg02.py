# SEG02  5.97-10.75 s (f180-322)  out of the soil into a German mess hall under the field: pilots eat carrots, the pile grows
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, kit, bmesh; importlib.reload(kit)
from kit import *
from mathutils import Vector

F0, F1 = 180, 322
reset()
random.seed(22)
# ---- hall: 12 m wide, 40 m long (along +Y), 5 m high
soilw = mat('wall', (0.42, 0.1, 0.07), 0.9)
noise_color(soilw, 1.6, (0.22, 0.05, 0.035), (0.48, 0.12, 0.07), 0.6)
conc = mat('floor', (0.3, 0.28, 0.27), 0.7)
noise_color(conc, 4, (0.17, 0.16, 0.16), (0.34, 0.32, 0.3), 0.15)
beam = mat('beam', (0.22, 0.14, 0.08), 0.8)
noise_color(beam, 25, (0.15, 0.09, 0.05), (0.3, 0.2, 0.11), 0.2)
HW, HL, HH = 12.0, 42.0, 5.0
bm = bmesh.new()
add_box(bm, HW, HL, HH, T(0, HL / 2, HH / 2))
bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
hall = mesh_obj('hall', bm, [soilw])
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, HL / 2, 0.01)); fl = bpy.context.object
fl.scale = (HW, HL, 1); fl.data.materials.append(conc)
# ceiling beams + posts
for i in range(14):
    y = 1.5 + i * 3.0
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y, HH - 0.2)); b_ = bpy.context.object
    b_.scale = (HW, 0.3, 0.35); b_.data.materials.append(beam)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * (HW / 2 - 0.3), y, HH / 2)); p_ = bpy.context.object
        p_.scale = (0.3, 0.3, HH); p_.data.materials.append(beam)
# skylight shaft at the far end (camera exits up through it in seg03)
SKY_Y = 36.0
# long tables + benches
wood = mat('table', (0.4, 0.27, 0.15), 0.6)
noise_color(wood, 18, (0.28, 0.18, 0.1), (0.48, 0.33, 0.19), 0.1)
plate_m = mat('plate', (0.85, 0.84, 0.8), 0.25)
orange = mat('carrot', (0.88, 0.27, 0.02), 0.45)
leaf = mat('leaf', (0.16, 0.48, 0.07), 0.6)
CA = carrot_src(orange, leaf, 0.24, 0.032)
bm = bmesh.new(); add_cone(bm, 0.13, 0.11, 0.025, T(0, 0, 0.012), seg=20); PL = mesh_obj('plate', bm, [plate_m]); hide_src(PL)
pilots = [figure('pil%d' % i, 'sit', 'coat', skin=(0.72, 0.55, 0.45), cloth=c, cloth2=(0.1, 0.1, 0.12), hair=(0.25, 0.18, 0.1), hat=h, height=1.7)
          for i, (c, h) in enumerate([((0.17, 0.2, 0.26), 'cap'), ((0.14, 0.16, 0.2), 'helmet'), ((0.2, 0.22, 0.27), 'cap')])]
for tx in (-3.2, 0.0, 3.2):
    for seg in range(3):
        y0 = 3.0 + seg * 9.5
        bpy.ops.mesh.primitive_cube_add(size=1, location=(tx, y0 + 4.0, 0.76)); t_ = bpy.context.object
        t_.scale = (1.0, 8.0, 0.06); t_.data.materials.append(wood)
        for sx in (-1, 1):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(tx + sx * 0.85, y0 + 4.0, 0.45)); bn = bpy.context.object
            bn.scale = (0.32, 8.0, 0.05); bn.data.materials.append(wood)
        for k in range(10):
            yy = y0 + 0.4 + k * 0.8
            for sx in (-1, 1):
                if random.random() < 0.12:
                    continue
                p = inst(random.choice(pilots), (tx + sx * 0.85, yy, 0.0), (0, 0, math.radians(90 if sx < 0 else -90)), random.uniform(0.95, 1.05))
                # sitting figure faces -Y in its own frame; rotate to face the table
                inst(PL, (tx + sx * 0.3, yy, 0.8))
                for c in range(random.randint(2, 4)):
                    inst(CA, (tx + sx * 0.3 + random.uniform(-.05, .05), yy + random.uniform(-.05, .05), 0.83), (math.radians(90), 0, random.uniform(0, 6.28)), 1.0)
# ---- the carrot pile at the end, growing 8.3 -> 10.4 s
PILE_Y = 37.5
pile_parts = []
N = 900
for i in range(N):
    u = i / N
    h = 3.4 * (u ** 0.5)          # height where this carrot sits (pile grows upward)
    rmax = 3.6 * (1 - h / 3.6)
    r = rmax * math.sqrt(random.random())
    a = random.uniform(0, 6.28)
    o = inst(CA, (r * math.cos(a), PILE_Y + r * math.sin(a), max(0.05, h - (r / max(rmax, 0.01)) * 0.4 * h)),
             (random.uniform(0, 6.28), random.uniform(0, 6.28), random.uniform(0, 6.28)), random.uniform(2.6, 3.4))
    pile_parts.append(o)
for i, o in enumerate(pile_parts):
    t_on = 8.3 + 2.1 * (i / N) ** 1.4
    show(o, t_on)
# crates around the pile
crate = mat('crate', (0.36, 0.25, 0.14), 0.8)
noise_color(crate, 30, (0.25, 0.16, 0.08), (0.42, 0.3, 0.17), 0.2)
for i in range(16):
    a = i / 16 * 6.28
    bpy.ops.mesh.primitive_cube_add(size=1, location=(4.4 * math.cos(a), PILE_Y + 4.0 * math.sin(a), 0.35))
    c = bpy.context.object; c.scale = (0.7, 0.7, 0.7); c.rotation_euler.z = a + random.uniform(-.2, .2); c.data.materials.append(crate)
# ---- lights: warm hanging lamps over tables, red-grey mood
bulb = emit_mat('bulb', (1.0, 0.65, 0.35), 12)
shade = mat('shade', (0.08, 0.1, 0.09), 0.4, 0.6)
for tx in (-3.2, 0.0, 3.2):
    for i in range(6):
        y = 4.0 + i * 5.5
        bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.32, radius2=0.08, depth=0.25, location=(tx, y, 3.4)); sh = bpy.context.object; sh.data.materials.append(shade)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(tx, y, 3.27)); bb = bpy.context.object; bb.data.materials.append(bulb)
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.01, depth=HH - 3.5, location=(tx, y, 3.5 + (HH - 3.5) / 2)); bpy.context.object.data.materials.append(shade)
        point((tx, y, 3.1), 110, (1.0, 0.58, 0.3), 0.15)
spot((0, PILE_Y, HH - 0.3), (0, 0, 0), 900, (1.0, 0.75, 0.5), 55, 0.6)  # pile light from the skylight
area((0, 18, HH - 0.5), (0, 0, 0), 150, 10, (0.6, 0.65, 0.8))
haze_volume((HW - 0.2, HL - 0.2, HH - 0.2), 0.012, (1.0, 0.7, 0.55), (0, HL / 2, HH / 2))
gradient_world((0.0, 0.0, 0.0), (0.0, 0.0, 0.0), 0.0)
# ---- camera: comes out of the soil wall at the near end, glides down the middle aisle at eye level, rises to the pile
cam, tgt = camera(30, fstop=4.0)
cam_key(cam, tgt, 5.97, (1.6, -0.6, 3.6), (1.6, 6.0, 3.2), 30)       # inside the wall (dark)
cam_key(cam, tgt, 6.4, (1.6, 1.2, 3.0), (1.0, 10.0, 1.4), 30)
cam_key(cam, tgt, 8.0, (1.6, 7.5, 2.2), (0.8, 18.0, 1.0), 30)
cam_key(cam, tgt, 9.6, (1.2, 21.0, 2.4), (0.0, PILE_Y, 1.8), 32)
cam_key(cam, tgt, 10.4, (0.6, 28.5, 2.8), (0.0, PILE_Y, 2.4), 32)
cam_key(cam, tgt, 10.75, (0.3, 31.5, 3.9), (0.0, SKY_Y, 9.0), 30)
ease_all()
setup_render(F0, F1, spp=48)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'frames')
run(F0, F1, OUT)
