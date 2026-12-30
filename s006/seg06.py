# SEG06  32.20-38.70 s (f966-1160)  Britain by day turns carrot-orange; the high street: posters, jam, fudge
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, kit, bmesh; importlib.reload(kit)
from kit import *
from mathutils import Vector

F0, F1 = 966, 1160
reset()
random.seed(66)
R = 26.0
IMG = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'images')
grass = mat('grass', (0.18, 0.32, 0.12), 0.9)
noise_color(grass, 5, (0.12, 0.22, 0.08), (0.25, 0.4, 0.15), 0.3)
soil = mat('soil', (0.1, 0.07, 0.05), 0.95)
P = planet(R, grass, soil, cut=False)
cobble = mat('street', (0.42, 0.34, 0.27), 0.8)
noise_color(cobble, 60, (0.3, 0.24, 0.19), (0.52, 0.42, 0.33), 0.4)
# ---- wall material that turns carrot orange in a wave (by object X)
def wave_mat(name, base, target):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = bsdf(m)
    b.inputs['Roughness'].default_value = 0.85
    oi = nt.nodes.new('ShaderNodeObjectInfo'); sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(oi.outputs['Location'], sp.inputs[0])
    v = nt.nodes.new('ShaderNodeValue'); v.outputs[0].default_value = -40
    sb = nt.nodes.new('ShaderNodeMath'); sb.operation = 'SUBTRACT'
    nt.links.new(v.outputs[0], sb.inputs[0]); nt.links.new(sp.outputs['Y'], sb.inputs[1])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.8; mr.inputs['From Max'].default_value = 0.8
    nt.links.new(sb.outputs[0], mr.inputs['Value'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs['A'].default_value = (*base, 1); mx.inputs['B'].default_value = (*target, 1)
    nt.links.new(mr.outputs['Result'], mx.inputs['Factor'])
    nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    return m, v
wall, WV1 = wave_mat('wall', (0.55, 0.5, 0.45), (0.92, 0.42, 0.08))
roofm, WV2 = wave_mat('roofw', (0.2, 0.2, 0.22), (0.75, 0.25, 0.04))
win = mat('win', (0.12, 0.14, 0.16), 0.15, 0.0)
HS = [house_src(wall, roofm, win, w, d, h) for (w, d, h) in [(1.1, 1.0, 1.3), (1.4, 1.0, 1.5), (0.9, 0.9, 1.7)]]
for yy in [i * 1.5 for i in range(-2, 14)]:
    for xx in [i * 1.5 for i in range(-11, 12)]:
        if (xx * xx + yy * yy) > 19 ** 2 or random.random() < 0.1:
            continue
        if abs(xx) < 2.3 and -1 < yy < 20:
            continue     # the high street
        loc, rot = on_planet(R, xx + random.uniform(-.1, .1), yy, 0)
        inst(random.choice(HS), loc, rot, random.uniform(0.9, 1.15))
for v in (WV1, WV2):
    v.outputs[0].default_value = -25; v.outputs[0].keyframe_insert('default_value', frame=F(32.4))
    v.outputs[0].default_value = 25; v.outputs[0].keyframe_insert('default_value', frame=F(34.2))
# ---- the high street, built flat on the crest (the curve is gentle here)
def zq(x, y):
    return surf_z(R, x, y)
for k in range(12):
    yk = -1 + k * 2.0
    loc, rot = on_planet(R, 0, yk, 0.012)
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); st_ = bpy.context.object
    st_.scale = (4.4, 2.08, 1); st_.data.materials.append(cobble)
# left: poster wall (y 2.5 -> 7.5)
pwall = mat('pwall', (0.5, 0.42, 0.36), 0.9)
noise_color(pwall, 30, (0.38, 0.3, 0.25), (0.56, 0.47, 0.4), 0.3)
bpy.ops.mesh.primitive_cube_add(size=1, location=(-2.2, 5.0, zq(0, 5) + 1.4)); pw = bpy.context.object
pw.scale = (0.25, 6.0, 2.8); pw.data.materials.append(pwall)
pth = os.path.join(IMG, '22.jpg')
if os.path.exists(pth):
    post, _ = image_mat('poster', pth, emission=0.15, rough=0.9)
else:
    post = mat('poster', (0.95, 0.6, 0.2), 0.9)
for i in range(6):
    for j in range(2):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(-2.06, 2.6 + i * 0.95 + random.uniform(-.04, .04), zq(0, 5) + 0.75 + j * 1.15), rotation=(math.radians(90), random.uniform(-.04, .04), math.radians(90)))
        p_ = bpy.context.object; p_.scale = (0.78, 1.05, 1); p_.data.materials.append(post)
        show(p_, 34.75 + (i * 2 + j) * 0.04)
# right: grocer's shelves full of carrot jam (y 8 -> 11)
shelf = mat('shelf', (0.3, 0.2, 0.12), 0.7)
glassm = mat('jar', (0.9, 0.9, 0.9), 0.05, 0.0, alpha=0.35)
jam = mat('jam', (0.85, 0.3, 0.03), 0.3, emis=(0.9, 0.35, 0.05), es=0.15)
lid = mat('lid', (0.6, 0.55, 0.45), 0.35, 0.8)
bm = bmesh.new()
pt = Parts(bm); pt.mark(0)
add_cone(bm, 0.055, 0.055, 0.13, T(0, 0, 0.065), seg=16)
pt.mark(1)
add_cone(bm, 0.05, 0.05, 0.1, T(0, 0, 0.055), seg=16)
pt.mark(2)
add_cone(bm, 0.058, 0.058, 0.025, T(0, 0, 0.142), seg=16)
pt.apply()
JAR = mesh_obj('jarsrc', bm, [glassm, jam, lid]); smooth(JAR.data); hide_src(JAR)
for lv in range(6):
    zz = zq(0, 9.5) + 0.25 + lv * 0.38
    bpy.ops.mesh.primitive_cube_add(size=1, location=(2.05, 9.5, zz - 0.02)); sh = bpy.context.object
    sh.scale = (0.4, 3.4, 0.04); sh.data.materials.append(shelf)
    for k in range(26):
        for r_ in range(2):
            inst(JAR, (1.95 + r_ * 0.13, 7.9 + k * 0.125, zz), (0, 0, random.uniform(0, 6)), random.uniform(0.95, 1.05))
bpy.ops.mesh.primitive_cube_add(size=1, location=(2.35, 9.5, zq(0, 9.5) + 1.3)); bk = bpy.context.object
bk.scale = (0.1, 3.6, 2.6); bk.data.materials.append(shelf)
# shop awning over the jam shelf + shoppers reaching for jars
awA = mat('jawA', (0.85, 0.35, 0.08), 0.8); awB = mat('jawB', (0.95, 0.9, 0.8), 0.8)
for k in range(12):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(1.75, 7.8 + k * 0.3 + 0.15, zq(0, 9.5) + 2.75)); aw = bpy.context.object
    aw.scale = (0.9, 0.3, 0.03); aw.rotation_euler = (0, math.radians(-18), 0); aw.data.materials.append(awA if k % 2 == 0 else awB)
sg_, sgm = text('Carrot Jam', 0.32, (2.25, 9.5, zq(0, 9.5) + 2.45), col=(0.25, 0.1, 0.03), es=0.0)
sg_.rotation_euler = (math.radians(90), 0, math.radians(-90))
# end of the street: a stall with a tray of carrot fudge
fud = mat('fudge', (0.72, 0.32, 0.08), 0.3)
noise_color(fud, 40, (0.42, 0.16, 0.035), (0.62, 0.28, 0.07), 0.5)
tray = mat('tray', (0.6, 0.6, 0.62), 0.25, 1.0)
paperw = mat('wrap', (0.92, 0.88, 0.8), 0.8)
ty = 16.5; tz = zq(0, ty) + 0.9
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, ty, tz - 0.45)); tb = bpy.context.object
tb.scale = (1.6, 0.9, 0.9); tb.data.materials.append(shelf)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, ty, tz + 0.02)); tr_ = bpy.context.object
tr_.scale = (0.9, 0.6, 0.04); tr_.data.materials.append(tray)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, ty, tz + 0.045)); wp = bpy.context.object
wp.scale = (0.86, 0.56, 1); wp.data.materials.append(paperw)
for i in range(7):
    for j in range(5):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.36 + i * 0.12, ty - 0.22 + j * 0.11, tz + 0.085)); c = bpy.context.object
        c.scale = (0.1, 0.09, 0.07); c.rotation_euler.z = random.uniform(-.06, .06); c.data.materials.append(fud)
        bv = c.modifiers.new('bv', 'BEVEL'); bv.width = 0.012; bv.segments = 2
# the fudge stall's shop front behind the tray: striped awning + back board + shopkeeper
awn = bpy.data.materials.new('awning'); awn.use_nodes = True
_n = awn.node_tree; _b = _n.nodes['Principled BSDF']
_w = _n.nodes.new('ShaderNodeTexWave'); _w.wave_type = 'BANDS'; _w.inputs['Scale'].default_value = 4.0; _w.bands_direction = 'X'
_r = _n.nodes.new('ShaderNodeValToRGB'); _r.color_ramp.interpolation = 'CONSTANT'
_r.color_ramp.elements[0].color = (0.95, 0.4, 0.06, 1); _r.color_ramp.elements[1].position = 0.5; _r.color_ramp.elements[1].color = (0.95, 0.92, 0.85, 1)
_n.links.new(_w.outputs['Fac'], _r.inputs['Fac']); _n.links.new(_r.outputs['Color'], _b.inputs['Base Color'])
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, ty + 1.3, tz + 1.9), rotation=(math.radians(60), 0, 0)); aw = bpy.context.object
aw.scale = (3.2, 1.2, 1); aw.data.materials.append(awn)
board = mat('board', (0.25, 0.12, 0.06), 0.7)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, ty + 1.9, tz + 0.8)); bd = bpy.context.object; bd.scale = (3.2, 0.1, 3.2); bd.data.materials.append(board)
for i in range(6):
    for j in range(3):
        inst(JAR, (-1.2 + i * 0.48, ty + 1.75, tz + 0.1 + j * 0.45), (0, 0, 0), 1.6)
stall_l = area((0.3, ty - 1.2, tz + 1.6), (math.radians(40), 0, 0), 160, 1.6, (1.0, 0.82, 0.6))
SK = figure('keeper', 'stand', 'dress', skin=(0.75, 0.58, 0.47), cloth=(0.9, 0.88, 0.82), cloth2=(0.4, 0.25, 0.15), hat='bun', height=1.6)
inst(SK, (0.55, ty + 0.9, zq(0.55, ty + 0.9)), (0, 0, math.pi))
# a few shoppers
people = [figure('sh%d' % i, p, o, skin=(0.75, 0.58, 0.47), cloth=c, hat=h, height=1.65)
          for i, (p, o, c, h) in enumerate([('walk', 'coat', (0.25, 0.22, 0.3), 'cap'), ('stand', 'dress', (0.45, 0.2, 0.18), 'bun'), ('walk', 'coat', (0.3, 0.3, 0.26), None), ('reach', 'dress', (0.2, 0.3, 0.4), 'bun')])]
for k in range(10):
    x = random.choice((-0.6, 0.6, 1.2)); y = random.uniform(9, 19)
    if 14.5 < y < 18 and abs(x) < 1.3:
        continue
    if y < 12.0 and x > 0:
        continue
    o = inst(random.choice(people), (x, y, zq(x, y)), (0, 0, random.choice((0, math.pi)) + random.uniform(-.4, .4)))
for (x, y, rz, pi_) in ((1.3, 12.3, -math.pi / 2, 3), (1.25, 13.1, math.pi, 0), (1.35, 6.6, 0, 1)):
    inst(people[pi_], (x, y, zq(x, y)), (0, 0, rz))
# ---- daylight: soft grey-blue wartime sky
gradient_world((0.16, 0.36, 0.82), (1.0, 0.72, 0.45), 1.4, z0=-0.02, z1=0.35)
sun((math.radians(62), 0, math.radians(150)), 4.2, (1.0, 0.82, 0.6), 2)
for i in range(10):
    cloud_card((random.uniform(-45, 45), random.uniform(50, 100), random.uniform(6, 24)), (random.uniform(30, 50), random.uniform(6, 11)), 0, i + 60, (1.0, 0.98, 0.95), 1.1, 0.9)
haze_volume((90, 90, 10), 0.0012, (1.0, 0.85, 0.7), (0, 30, 1))
# ---- camera: high over the turning town, swoop into the street, posters (L), jam (R), fudge (ahead)
cam, tgt = camera(30, fstop=4.0)
cam_key(cam, tgt, 32.2, (0.0, -21.0, 7.5), (0.0, 8.0, 1.0), 30)
cam_key(cam, tgt, 34.2, (0.0, -8.0, 3.5), (0.0, 8.0, 0.8), 30)
cam_key(cam, tgt, 34.9, (0.2, 2.0, zq(0, 2) + 1.5), (-2.0, 4.6, zq(0, 5) + 1.3), 30)
cam_key(cam, tgt, 35.6, (0.4, 3.6, zq(0, 3.6) + 1.45), (-2.0, 5.2, zq(0, 5) + 1.3), 30)
cam_key(cam, tgt, 36.15, (0.4, 7.6, zq(0, 7.6) + 1.3), (2.0, 9.3, zq(0, 9.5) + 1.2), 32)
cam_key(cam, tgt, 36.95, (0.5, 8.4, zq(0, 8.4) + 1.25), (2.0, 9.8, zq(0, 9.5) + 1.1), 32)
cam_key(cam, tgt, 37.45, (0.0, 15.35, tz + 0.95), (0.0, ty + 0.1, tz + 0.05), 34)
cam_key(cam, tgt, 38.7, (0.0, 15.6, tz + 0.75), (0.0, ty + 0.1, tz + 0.05), 36)
ease_all()
setup_render(F0, F1, spp=28)
scene().render.motion_blur_shutter = 0.12
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'frames')
run(F0, F1, OUT)
