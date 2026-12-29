# SEG04  18.10-24.25 s (f543-727)  one British night fighter; kill marks count to 20; on "19" the moon goes out
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, kit, bmesh; importlib.reload(kit)
from kit import *
from mathutils import Vector

F0, F1 = 543, 727
reset()
random.seed(44)
R = 26.0
grass = mat('grass', (0.03, 0.05, 0.04), 0.9)
soil = mat('soil', (0.05, 0.04, 0.03), 0.95)
P = planet(R, grass, soil, cut=False)
# dark town silhouette below (same world as seg03, lights now off)
brick = mat('brick', (0.06, 0.04, 0.035), 0.9)
roof = mat('roof', (0.02, 0.02, 0.025), 0.8)
winoff = mat('winoff', (0.02, 0.02, 0.02), 0.5)
HS = [house_src(brick, roof, winoff, w, d, h) for (w, d, h) in [(1.0, 0.9, 1.0), (1.3, 1.0, 1.2), (0.8, 0.8, 1.4)]]
for yy in [i * 1.6 for i in range(-1, 13)]:
    for xx in [i * 1.55 for i in range(-11, 12)]:
        if (xx * xx + yy * yy) > 18 ** 2 or random.random() < 0.15:
            continue
        loc, rot = on_planet(R, xx + random.uniform(-.15, .15), yy, 0)
        o = inst(random.choice(HS), loc, rot, random.uniform(0.85, 1.15))
# ---- the night fighter (Beaufighter-like), flying +X at 12 m height
body = mat('rafbody', (0.16, 0.18, 0.16), 0.38, 0.3)
glass = mat('canopy', (0.1, 0.12, 0.14), 0.05, 0.0)
FS = fighter_src(body)
fx0, fy, fz = -6.0, 4.0, 11.0
FT = inst(FS, (fx0, fy, fz), (math.radians(4), 0, math.radians(-90)), 3.2)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(0, 0.2, 0.07)); cnp = bpy.context.object
cnp.scale = (0.7, 1.6, 0.7); cnp.data.materials.append(glass); cnp.parent = FT
# kill marks: 20 small white bomber stencils painted along the nose side (facing the camera, -Y side of the plane = local +X)
paint = emit_mat('stencil', (1.0, 0.97, 0.9), 0.0)
MK = bomber_src(paint)
marks = []
for i in range(20):
    r_, c_ = divmod(i, 10)
    m = inst(MK, (0.079, 0.33 - c_ * 0.03, 0.035 - r_ * 0.028), (0, math.radians(90), math.radians(90)), 0.024)
    m.parent = FT
    marks.append(m)
# marks appear 19.3 -> 21.0 s (counting up on "20 planes")
for i, m in enumerate(marks):
    show(m, 19.3 + i * 0.085)
# glow of each stencil: 1 dim at the end ("19 in darkness", one stays plain)
key_input(paint.node_tree.nodes['Emission'].inputs['Strength'], 19.3, 1.2)
key_input(paint.node_tree.nodes['Emission'].inputs['Strength'], 21.7, 1.2); key_input(paint.node_tree.nodes['Emission'].inputs['Strength'], 22.1, 6.0)
# prop discs (spinning blur)
propm = mat('prop', (0.2, 0.2, 0.2), 0.4, alpha=0.25)
for sx in (-1, 1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.12, depth=0.004, location=(sx * 0.24, 0.36, -0.01), rotation=(math.radians(90), 0, 0))
    pd = bpy.context.object; pd.data.materials.append(propm); pd.parent = FT
FT.keyframe_insert('location', frame=F0)
FT.location = (fx0 + 11.0, fy, fz + 0.4)
FT.keyframe_insert('location', frame=F1)
linear_keys(FT)
# ---- bombers falling in the distance, one after another (fire trails)
dark = mat('enemy', (0.05, 0.05, 0.055), 0.6)
BB = bomber_src(dark)
fire = emit_mat('fire', (1.0, 0.45, 0.1), 8)
beamfire = bpy.data.materials.new('trail'); beamfire.use_nodes = True
_n = beamfire.node_tree; _n.nodes.clear(); _o = _n.nodes.new('ShaderNodeOutputMaterial'); _a = _n.nodes.new('ShaderNodeAddShader')
_t = _n.nodes.new('ShaderNodeBsdfTransparent'); _e = _n.nodes.new('ShaderNodeEmission'); _e.inputs['Color'].default_value = (1.0, 0.4, 0.08, 1)
_tc = _n.nodes.new('ShaderNodeTexCoord'); _sp = _n.nodes.new('ShaderNodeSeparateXYZ'); _n.links.new(_tc.outputs['Generated'], _sp.inputs[0])
_mr = _n.nodes.new('ShaderNodeMapRange'); _mr.inputs['To Min'].default_value = 3.0; _mr.inputs['To Max'].default_value = 0.0; _n.links.new(_sp.outputs['Z'], _mr.inputs['Value'])
_n.links.new(_mr.outputs['Result'], _e.inputs['Strength']); _n.links.new(_t.outputs[0], _a.inputs[0]); _n.links.new(_e.outputs[0], _a.inputs[1]); _n.links.new(_a.outputs[0], _o.inputs['Surface'])
smoke = mat('smoke', (0.05, 0.05, 0.05), 1.0, alpha=0.6)
for k in range(9):
    t0 = 18.6 + k * 0.55
    x = random.uniform(-10, 14); y = random.uniform(30, 55); z = random.uniform(14, 22)
    b = inst(BB, (x, y, z), (0, 0, math.radians(-90)), 2.2)
    b.keyframe_insert('location', frame=F(t0)); b.keyframe_insert('rotation_euler', frame=F(t0))
    b.location = (x + 3.0, y, z - 13.0); b.rotation_euler = (math.radians(random.uniform(30, 70)), math.radians(random.uniform(-40, 40)), math.radians(-90))
    b.keyframe_insert('location', frame=F(t0 + 2.6)); b.keyframe_insert('rotation_euler', frame=F(t0 + 2.6))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, location=(0.25, 0.05, 0)); fb = bpy.context.object; fb.data.materials.append(fire); fb.parent = b
    show(fb, t0)
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.03, radius2=0.3, depth=3.0, location=(0, 0, 1.5)); tr = bpy.context.object
    tr.data.materials.append(beamfire); tr.parent = b; tr.rotation_euler = (0, 0, 0)
    show(tr, t0 + 0.1)
    fl_ = point((0, 0, 0), 0, (1.0, 0.5, 0.15), 0.3); fl_.parent = b
    key_val(fl_.data, 'energy', t0, 0); key_val(fl_.data, 'energy', t0 + 0.1, 900)
# ---- big serif count in the sky: 1..20, then "19"
NUMS = []   # parented to the camera after it exists (one big number, always framed)
for n in range(1, 21):
    o, m = text(str(n), 2.6, (0, 0, 0), rot=(0, 0, 0), col=(1.0, 0.96, 0.9), es=2.0, name='n%d' % n)
    t_on = 19.3 + (n - 1) * 0.085
    show(o, t_on, 19.3 + n * 0.085 if n < 20 else 21.75)
    NUMS.append(o)
o19, m19 = text('19', 2.6, (0, 0, 0), rot=(0, 0, 0), col=(1.0, 0.96, 0.9), es=2.0, name='n19b')
show(o19, 21.75)
NUMS.append(o19)
# ---- night sky, moon gets covered on "19 of them"
gradient_world((0.008, 0.012, 0.03), (0.05, 0.06, 0.1), 1.0, z0=-0.02, z1=0.35)
bpy.ops.mesh.primitive_uv_sphere_add(radius=2.2, location=(-12, 90, 34)); moon = bpy.context.object
mm = emit_mat('moon', (0.95, 0.95, 1.0), 6); moon.data.materials.append(mm)
emis_fade(mm, 21.6, 22.4, 6.0, 0.0)
show(moon, 0, 22.45)
MS = sun((math.radians(-55), 0, math.radians(-20)), 0.12, (0.6, 0.7, 1.0), 1)
key_val(MS.data, 'energy', 21.6, 0.12); key_val(MS.data, 'energy', 22.4, 0.015)
rim = area((fx0 + 5, fy + 7, fz + 4), (math.radians(-125), 0, 0), 400, 8, (0.55, 0.65, 1.0))
key_val(rim.data, 'energy', 21.6, 400); key_val(rim.data, 'energy', 22.4, 180)
fr_ = area((fx0 + 5, fy - 8, fz - 2), (math.radians(70), 0, 0), 160, 6, (0.5, 0.55, 0.8))
for i in range(7):
    cloud_card((random.uniform(-40, 40), random.uniform(45, 95), random.uniform(10, 32)), (random.uniform(30, 50), random.uniform(6, 10)), 0, i + 30, (0.22, 0.25, 0.34), 0.3, 0.8)
# ---- camera: rides beside the fighter, slightly below, the town far beneath
cam, tgt = camera(35, fstop=4.0)
for o in NUMS:
    o.parent = cam; o.location = (0, 9.5, -40)
cam_key(cam, tgt, 18.1, (-4.5, -9.5, 8.5), (-5.0, 4.0, 12.5), 35)
cam_key(cam, tgt, 19.2, (-3.4, -1.4, 11.1), (-2.2, 4.0, 11.4), 40)
cam_key(cam, tgt, 21.6, (-0.9, -1.1, 11.4), (0.4, 4.0, 12.6), 40)
cam_key(cam, tgt, 24.25, (3.6, -9.0, 10.6), (3.0, 4.0, 14.0), 35)
ease_all()
setup_render(F0, F1, spp=28)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'frames')
run(F0, F1, OUT)
