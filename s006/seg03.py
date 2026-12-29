# SEG03  10.75-18.10 s (f323-542)  night over Britain on the curve: "1940", bombers fill the sky, then lights go out in a wave
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, kit, bmesh; importlib.reload(kit)
from kit import *
from mathutils import Vector

F0, F1 = 323, 542
reset()
random.seed(33)
R = 26.0
grass = mat('grass', (0.05, 0.08, 0.06), 0.9)
noise_color(grass, 5, (0.02, 0.035, 0.03), (0.06, 0.09, 0.07), 0.3)
soil = mat('soil', (0.05, 0.04, 0.03), 0.95)
P = planet(R, grass, soil, cut=False, segs=256)
# ---- the town: houses on the curve, windows lit, then a dark wave rolls over
brick = mat('brick', (0.32, 0.16, 0.11), 0.85)
noise_color(brick, 40, (0.2, 0.09, 0.06), (0.38, 0.2, 0.13), 0.25)
roof = mat('roof', (0.03, 0.03, 0.035), 0.7)
win = bpy.data.materials.new('win'); win.use_nodes = True
nt = win.node_tree; wb = bsdf(win)
wb.inputs['Base Color'].default_value = (0.05, 0.04, 0.03, 1)
wb.inputs['Emission Color'].default_value = (1.0, 0.68, 0.32, 1)
oi = nt.nodes.new('ShaderNodeObjectInfo'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(oi.outputs['Location'], sep.inputs[0])
WAVE = nt.nodes.new('ShaderNodeValue'); WAVE.outputs[0].default_value = -40
sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'
nt.links.new(sep.outputs['X'], sub.inputs[0]); nt.links.new(WAVE.outputs[0], sub.inputs[1])
mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.6; mr.inputs['From Max'].default_value = 0.6
mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = 1.0
nt.links.new(sub.outputs[0], mr.inputs['Value'])
rnd = nt.nodes.new('ShaderNodeMath'); rnd.operation = 'MULTIPLY_ADD'
nt.links.new(oi.outputs['Random'], rnd.inputs[0]); rnd.inputs[1].default_value = 2.5; rnd.inputs[2].default_value = 2.0
mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
nt.links.new(mr.outputs['Result'], mul.inputs[0]); nt.links.new(rnd.outputs[0], mul.inputs[1])
nt.links.new(mul.outputs[0], wb.inputs['Emission Strength'])
HS = [house_src(brick, roof, win, w, d, h) for (w, d, h) in [(1.0, 0.9, 1.0), (1.3, 1.0, 1.2), (0.8, 0.8, 1.4), (1.6, 1.0, 0.9)]]
houses = []
for yy in [i * 1.6 for i in range(-1, 13)]:
    for xx in [i * 1.55 for i in range(-11, 12)]:
        if (xx * xx + yy * yy) > 18 ** 2 or random.random() < 0.12:
            continue
        if abs(xx - 0.0) < 0.5 and yy > 0:   # a high street
            continue
        x = xx + random.uniform(-0.15, 0.15); y = yy + random.uniform(-0.15, 0.15)
        loc, rot = on_planet(R, x, y, 0.0)
        o = inst(random.choice(HS), loc, rot, random.uniform(0.85, 1.15))
        o.rotation_euler.z += random.choice((0, math.pi)) + random.uniform(-0.05, 0.05)
        houses.append(o)
# church spire landmark
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.6, radius2=0.0, depth=4.0, location=(2.3, 9.0, surf_z(R, 2.3, 9.0) + 3.2))
bpy.context.object.data.materials.append(roof)
bpy.ops.mesh.primitive_cube_add(size=1, location=(2.3, 9.0, surf_z(R, 2.3, 9.0) + 0.6)); bpy.context.object.scale = (1.0, 1.0, 2.4); bpy.context.object.data.materials.append(brick)
# ---- bombers in formation, flying left to right high over the town
dark = mat('plane', (0.06, 0.065, 0.07), 0.5, 0.3)
BB = bomber_src(dark)
blink = emit_mat('navlight', (1.0, 0.2, 0.1), 0)
bombers = []
for row in range(7):
    for col in range(9):
        if random.random() < 0.15:
            continue
        x0 = -26 + col * 2.6 + (row % 2) * 1.3
        y0 = 16 + row * 3.0
        z0 = 9 + row * 1.2 + random.uniform(-0.3, 0.3)
        o = inst(BB, (x0, y0, z0), (0, 0, math.radians(-90)), 0.9)
        o.keyframe_insert('location', frame=F0)
        o.location = (x0 + 13.0, y0, z0)
        o.keyframe_insert('location', frame=F1)
        linear_keys(o)
        bombers.append(o)
# hide part of the formation at first: the sky fills up "every night"
for o in bombers:
    t = random.uniform(10.8, 14.4)
    show(o, t)
# ---- searchlights
beam = bpy.data.materials.new('beam'); beam.use_nodes = True
bnt = beam.node_tree; bnt.nodes.clear()
bo_ = bnt.nodes.new('ShaderNodeOutputMaterial')
add = bnt.nodes.new('ShaderNodeAddShader')
trn = bnt.nodes.new('ShaderNodeBsdfTransparent'); em = bnt.nodes.new('ShaderNodeEmission')
em.inputs['Color'].default_value = (0.75, 0.82, 1.0, 1)
gtc = bnt.nodes.new('ShaderNodeTexCoord'); gsep = bnt.nodes.new('ShaderNodeSeparateXYZ')
bnt.links.new(gtc.outputs['Generated'], gsep.inputs[0])
gmr = bnt.nodes.new('ShaderNodeMapRange'); gmr.inputs['To Min'].default_value = 0.6; gmr.inputs['To Max'].default_value = 0.0
bnt.links.new(gsep.outputs['Z'], gmr.inputs['Value'])
BEAMS = bnt.nodes.new('ShaderNodeValue'); BEAMS.outputs[0].default_value = 1.0
bm2 = bnt.nodes.new('ShaderNodeMath'); bm2.operation = 'MULTIPLY'
bnt.links.new(gmr.outputs['Result'], bm2.inputs[0]); bnt.links.new(BEAMS.outputs[0], bm2.inputs[1])
lw = bnt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
inv = bnt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
bnt.links.new(lw.outputs['Facing'], inv.inputs[1])
pw_ = bnt.nodes.new('ShaderNodeMath'); pw_.operation = 'POWER'; pw_.inputs[1].default_value = 2.5
bnt.links.new(inv.outputs[0], pw_.inputs[0])
bm3 = bnt.nodes.new('ShaderNodeMath'); bm3.operation = 'MULTIPLY'
bnt.links.new(bm2.outputs[0], bm3.inputs[0]); bnt.links.new(pw_.outputs[0], bm3.inputs[1])
bnt.links.new(bm3.outputs[0], em.inputs['Strength'])
bnt.links.new(trn.outputs[0], add.inputs[0]); bnt.links.new(em.outputs[0], add.inputs[1]); bnt.links.new(add.outputs[0], bo_.inputs['Surface'])
for i, (x, y) in enumerate([(-7, 6), (-3, 12), (4, 4), (8, 10), (-10, 13), (6, 15)]):
    loc, rot = on_planet(R, x, y, 0.1)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.15, radius2=1.6, depth=34, location=(0, 0, 17), end_fill_type='NOTHING')
    c = bpy.context.object; c.data.materials.append(beam)
    bpy.ops.object.transform_apply(location=True)
    c.location = loc
    a0 = random.uniform(-0.5, 0.5)
    c.rotation_euler = (math.radians(random.uniform(-28, -12)), a0, 0)
    c.keyframe_insert('rotation_euler', frame=F0)
    c.rotation_euler = (math.radians(random.uniform(-28, -12)), a0 + random.uniform(-0.35, 0.35), 0)
    c.keyframe_insert('rotation_euler', frame=F1)
    for a_ in ('visible_shadow', 'visible_diffuse', 'visible_glossy', 'visible_transmission'):
        try:
            setattr(c, a_, False)
        except Exception:
            pass
# beams die with the lights
BEAMS.outputs[0].default_value = 1.0; BEAMS.outputs[0].keyframe_insert('default_value', frame=F(16.6))
BEAMS.outputs[0].default_value = 0.0; BEAMS.outputs[0].keyframe_insert('default_value', frame=F(17.4))
# lights-off wave: left to right across the town, 15.7 -> 17.0 s
WAVE.outputs[0].default_value = -40; WAVE.outputs[0].keyframe_insert('default_value', frame=F(15.65))
WAVE.outputs[0].default_value = 25; WAVE.outputs[0].keyframe_insert('default_value', frame=F(17.0))
# ---- "1940" in the sky
t1940, m1940 = text('1940', 3.2, (0, 26, 19.5), col=(1.0, 0.95, 0.88), es=0.0)
emis_fade(m1940, 11.2, 11.9, 0.0, 2.2)
emis_fade(m1940, 14.8, 15.5, 2.2, 0.0)
show(t1940, 11.1, 15.55)
# ---- night sky + moon
gradient_world((0.01, 0.015, 0.04), (0.06, 0.07, 0.12), 1.0, z0=-0.02, z1=0.35)
bpy.ops.mesh.primitive_uv_sphere_add(radius=2.2, location=(-16, 90, 40)); moon = bpy.context.object
moon.data.materials.append(emit_mat('moon', (0.95, 0.95, 1.0), 6))
sun((math.radians(-60), 0, math.radians(-25)), 0.08, (0.6, 0.7, 1.0), 1)
for i in range(6):
    cloud_card((random.uniform(-40, 40), random.uniform(50, 100), random.uniform(10, 30)), (random.uniform(30, 50), random.uniform(6, 10)), 0, i + 10, (0.25, 0.28, 0.38), 0.35, 0.8)
haze_volume((90, 90, 14), 0.003, (0.7, 0.75, 0.9), (0, 30, 3))
# ---- camera: rises from behind a chimney, then a slow push toward the town
cam, tgt = camera(28, fstop=5.6)
cam_key(cam, tgt, 10.75, (0.3, -14.0, -1.2), (0.3, 4.0, 1.0), 28)
cam_key(cam, tgt, 12.2, (0.2, -19.0, 1.6), (0.2, 10.0, 6.5), 28)
cam_key(cam, tgt, 15.5, (0.0, -17.5, 1.9), (0.0, 10.0, 6.2), 28)
cam_key(cam, tgt, 18.1, (0.0, -16.0, 2.2), (0.0, 10.0, 6.0), 28)
ease_all()
setup_render(F0, F1, spp=28)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'frames')
run(F0, F1, OUT)
