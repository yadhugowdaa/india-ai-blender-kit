# SEG10  60.70-66.60 s (f1821-1997)  the secret: hangar doors shut on the radar plane; then the crowd on the curved street cheers a giant carrot on a stage
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, kit, bmesh; importlib.reload(kit)
from kit import *
from mathutils import Vector

F0, F1 = 1821, 1997
reset()
random.seed(1010)
R = 26.0
grass = mat('grass', (0.05, 0.07, 0.06), 0.9)
soil = mat('soil', (0.05, 0.04, 0.03), 0.95)
P = planet(R, grass, soil, cut=False)
# ---- hangar at the near edge (y -3..3), doors facing -Y
corr = mat('corrugated', (0.28, 0.3, 0.28), 0.6, 0.6)
tc_ = corr.node_tree.nodes.new('ShaderNodeTexCoord'); wv = corr.node_tree.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 40
corr.node_tree.links.new(tc_.outputs['Object'], wv.inputs['Vector'])
bmp = corr.node_tree.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.4
corr.node_tree.links.new(wv.outputs['Fac'], bmp.inputs['Height']); corr.node_tree.links.new(bmp.outputs['Normal'], bsdf(corr).inputs['Normal'])
hz = surf_z(R, 0, -6.5)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=4.0, depth=9.0, location=(0, -11.0, hz), rotation=(math.radians(90), 0, 0)); hg = bpy.context.object
hg.data.materials.append(corr)
# open front: delete faces facing -Y
bm = bmesh.new(); bm.from_mesh(hg.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z > 0.9], context='FACES')
bm.to_mesh(hg.data); bm.free()
inner = mat('inner', (0.12, 0.12, 0.12), 0.8)
# a work lamp inside the hangar over the plane + a caged lamp over the doors: pools of warm light in the dark
wl = spot((0, -11.0, hz + 3.6), (0, 0, 0), 1800, (1.0, 0.72, 0.42), 70, 0.6)
key_val(wl.data, 'energy', 62.6, 1800); key_val(wl.data, 'energy', 63.0, 300)
lampb = emit_mat('cagelamp', (1.0, 0.75, 0.45), 20)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(0, -15.9, hz + 4.3)); bpy.context.object.data.materials.append(lampb)
dl_ = spot((0, -16.1, hz + 4.2), (math.radians(20), 0, 0), 1500, (1.0, 0.75, 0.45), 65, 0.7)
hzv, _hv = haze_volume((14, 10, 7), 0.03, (1.0, 0.85, 0.7), (0, -18.0, hz + 3.0))
show(hzv, 0, 64.0)
# the plane inside with a canvas cover dropping on the nose
body = mat('rafbody', (0.1, 0.11, 0.1), 0.4, 0.25)
FS = fighter_src(body)
FT = inst(FS, (0, -10.5, hz + 0.8), (0, 0, math.radians(180)), 5.0)
canvas = mat('canvas', (0.42, 0.38, 0.28), 0.95)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0, location=(0, -12.9, hz + 3.0)); cv = bpy.context.object
cv.scale = (0.6, 0.9, 0.5); cv.data.materials.append(canvas)
cv.keyframe_insert('location', frame=F(60.9)); cv.location = (0, -12.85, hz + 0.85); cv.keyframe_insert('location', frame=F(61.6))
# sliding doors with SECRET stencil
doorm = corr.copy(); doorm.name = 'door'
doors = []
for sx in (-1, 1):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * 6.0, -15.55, hz + 1.9)); d = bpy.context.object
    d.scale = (4.0, 0.12, 3.8); d.data.materials.append(doorm)
    d.keyframe_insert('location', frame=F(61.8)); d.location = (sx * 2.0, -15.55, hz + 1.9); d.keyframe_insert('location', frame=F(63.0))
    doors.append(d)
st, sm = text('SECRET', 0.85, (0, -15.7, hz + 2.2), col=(0.85, 0.08, 0.05), es=0.0, bold=True)
emis_fade(sm, 63.0, 63.2, 0.0, 2.2)
show(st, 63.0)
st.visible_shadow = False
# ---- the crowd street on the crest, stage with a giant carrot
cobble = mat('street', (0.3, 0.29, 0.28), 0.8)
for k in range(14):
    loc, rot = on_planet(R, 0, -1 + k * 2.0, 0.012)
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); s_ = bpy.context.object
    s_.scale = (7.0, 2.08, 1); s_.data.materials.append(cobble)
brick = mat('brick', (0.42, 0.22, 0.14), 0.85)
roof = mat('roof', (0.45, 0.16, 0.08), 0.7)
win = mat('win', (0.9, 0.6, 0.3), 0.5, emis=(1.0, 0.65, 0.3), es=2.0)
HS = [house_src(brick, roof, win, w, d, h) for (w, d, h) in [(1.2, 1.1, 1.8), (1.5, 1.1, 2.2), (1.0, 1.0, 2.5)]]
for yy in [i * 1.6 for i in range(-1, 16)]:
    for sx in (-1, 1):
        for j in range(3):
            loc, rot = on_planet(R, sx * (4.4 + j * 1.6), yy, 0)
            o = inst(random.choice(HS), loc, rot); o.rotation_euler.z += (math.pi / 2) * sx
SY = 16.0
sz = surf_z(R, 0, SY)
stage = mat('stage', (0.35, 0.12, 0.08), 0.7)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, SY, sz + 0.5)); stg = bpy.context.object; stg.scale = (6, 3, 1.0); stg.data.materials.append(stage)
gold = mat('gold', (1.0, 0.7, 0.25), 0.55, 0.7)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.9, depth=0.8, location=(0, SY, sz + 1.4)); pod = bpy.context.object; pod.data.materials.append(gold)
orange = mat('carrot', (0.92, 0.32, 0.03), 0.4)
noise_color(orange, 6, (0.8, 0.25, 0.02), (1.0, 0.42, 0.06), 0.35)
leaf = mat('leaf', (0.2, 0.5, 0.08), 0.6)
CA = carrot_src(orange, leaf, 0.5, 0.07)
CS = 7.5   # 7.5 m hero carrot, tip resting on the podium like a trophy
gc = carrot_hero(orange, leaf, CS, CS * 0.16)
gc.location = (0, SY, sz + 1.8 + CS)
red = mat('ribbon', (0.7, 0.05, 0.08), 0.6)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.55, depth=0.08, location=(0, SY - 0.85, sz + 6.6), rotation=(math.radians(90), 0, 0)); md = bpy.context.object; md.data.materials.append(gold); md.hide_render = True
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, SY - 0.82, sz + 7.5)); rb = bpy.context.object; rb.scale = (0.28, 0.02, 1.2); rb.data.materials.append(red); rb.hide_render = True
# crowd: a few figures, copied thousands of times (like the reference protest)
crowd_src = [figure('cr%d' % i, p, o, skin=(0.75, 0.58, 0.47), cloth=c, hat=h, height=1.7)
             for i, (p, o, c, h) in enumerate([('cheer', 'coat', (0.25, 0.22, 0.3), 'cap'), ('cheer', 'dress', (0.45, 0.2, 0.18), 'bun'),
                                               ('stand', 'coat', (0.3, 0.3, 0.26), None), ('cheer', 'coat', (0.2, 0.25, 0.35), 'cap'),
                                               ('point', 'dress', (0.2, 0.32, 0.25), 'bun'), ('stand', 'coat', (0.35, 0.25, 0.2), 'cap')])]
polem = mat('pole', (0.35, 0.25, 0.15), 0.7); cardm = mat('card', (0.92, 0.88, 0.78), 0.8)
n = 0
for yy in [1.0 + i * 0.45 for i in range(30)]:
    for xx in [-3.2 + j * 0.42 for j in range(16)]:
        if random.random() < 0.15:
            continue
        x = xx + random.uniform(-0.18, 0.18); y = yy + random.uniform(-0.18, 0.18)
        loc, rot = on_planet(R, x, y, 0)
        o = inst(random.choice(crowd_src), loc, rot, random.uniform(0.92, 1.06))
        o.rotation_euler.z += math.pi + random.uniform(-0.4, 0.4)
        n += 1
        if random.random() < 0.09:
            # placard held up: pole + cream card with a carrot on it (like the reference protest cards)
            ph = 2.15 + random.uniform(-0.1, 0.15)
            bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.015, depth=0.9, location=(x + 0.18, y, loc[2] + ph - 0.45)); bpy.context.object.data.materials.append(polem)
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x + 0.18, y - 0.02, loc[2] + ph)); cd_ = bpy.context.object
            cd_.scale = (0.5, 0.02, 0.34); cd_.rotation_euler.z = random.uniform(-0.25, 0.25); cd_.data.materials.append(cardm)
            bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.06, radius2=0.0, depth=0.26, location=(x + 0.18, y - 0.04, loc[2] + ph - 0.02), rotation=(0, math.radians(90), 0)); bpy.context.object.data.materials.append(orange)
print('CROWD', n)
# ---- light: dusk-blue, spotlight hits the carrot on "carrots"
sky_world(4.0, 0, 0.3, tint=(1.0, 0.85, 0.75), air=1.3, dust=2.5, z_shift=0.3)
for i in range(0):
    cloud_card((random.uniform(-60, 60), SY + random.uniform(60, 120), random.uniform(14, 40)), (random.uniform(30, 55), random.uniform(5, 9)), 0, i + 100, (1.0, 0.75, 0.55), 0.7, 0.75)
fk = area((0, SY - 16, sz + 9), (math.radians(55), 0, 0), 2600, 10, (1.0, 0.78, 0.55))
rk1 = area((-6, SY + 6, sz + 6), (math.radians(-60), 0, math.radians(-140)), 1800, 4, (1.0, 0.6, 0.3))
rk2 = area((6, SY + 6, sz + 6), (math.radians(-60), 0, math.radians(140)), 1800, 4, (1.0, 0.6, 0.3))
sun((math.radians(-60), 0, math.radians(-20)), 0.4, (0.65, 0.72, 1.0), 2)
SP = spot((0, SY - 14, sz + 10), (math.radians(40), 0, 0), 0, (1.0, 0.85, 0.55), 26, 0.8)
bpy.context.view_layer.update()
tr = SP.constraints.new('TRACK_TO'); tr.target = gc; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
key_val(SP.data, 'energy', 65.7, 0); key_val(SP.data, 'energy', 65.9, 5000)
wash = area((0, SY - 2.5, sz + 6), (math.radians(-70), 0, 0), 0, 8, (1.0, 0.7, 0.4))
key_val(wash.data, 'energy', 65.7, 0); key_val(wash.data, 'energy', 66.0, 1100)
fl = area((0, SY - 9, sz + 3), (math.radians(80), 0, 0), 1500, 4, (1.0, 0.75, 0.5))
hlight = area((0, -12.5, hz + 3.5), (0, 0, 0), 120, 3, (1.0, 0.85, 0.6))
haze_volume((60, 80, 70), 0.002, (1.0, 0.8, 0.65), (0, 12, 25))
# ---- camera: in front of the hangar; after the doors close it rises up over the roof to the crowd street
cam, tgt = camera(30, fstop=5.6)
cam_key(cam, tgt, 60.7, (2.4, -21.0, hz + 1.6), (0, -12.5, hz + 1.2), 30)
cam_key(cam, tgt, 63.3, (1.0, -21.5, hz + 2.0), (0, -15.5, hz + 2.0), 30)
cam_key(cam, tgt, 64.1, (0.0, -17.0, hz + 7.5), (0, 4.0, 1.0), 30)
cam_key(cam, tgt, 65.4, (0.0, -2.0, 6.5), (0, SY, sz + 4.5), 30)
cam_key(cam, tgt, 66.6, (0.0, -0.5, 5.2), (0, SY, sz + 5.6), 30)
ease_all()
setup_render(F0, F1, spp=28)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'frames')
run(F0, F1, OUT)
