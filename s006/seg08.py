# SEG08  45.75-52.50 s (f1373-1574)  British crest at night: the plate of carrots slides away, the plane behind it; the nose turns see-through: RADAR
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, kit, bmesh; importlib.reload(kit)
from kit import *
from mathutils import Vector

F0, F1 = 1373, 1574
reset()
random.seed(88)
R = 26.0
grass = mat('grass', (0.06, 0.1, 0.08), 0.9)
noise_color(grass, 6, (0.025, 0.045, 0.035), (0.07, 0.11, 0.08), 0.3)
soil = mat('soil', (0.05, 0.04, 0.03), 0.95)
P = planet(R, grass, soil, cut=False)
if not os.environ.get('NOGRASS') and grass_hair(P, grass, 150000, 0.1):
    pass
# ---- plate of carrots on a small table on the crest
plate_m = mat('plate', (0.9, 0.9, 0.86), 0.2)
rim = mat('rim', (0.25, 0.35, 0.6), 0.3)
orange = mat('carrot', (0.9, 0.3, 0.03), 0.4)
leaf = mat('leaf', (0.2, 0.45, 0.08), 0.6)
CA = carrot_src(orange, leaf, 0.3, 0.04)
wood = mat('table', (0.3, 0.2, 0.12), 0.7)
tz = surf_z(R, 0, 2.0)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.55, depth=0.05, location=(0, 2.0, tz + 0.75)); tb = bpy.context.object; tb.data.materials.append(wood)
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.05, depth=0.75, location=(0, 2.0, tz + 0.37)); tl = bpy.context.object; tl.data.materials.append(wood)
for o_ in (tb, tl):
    o_.hide_render = False; o_.keyframe_insert('hide_render', frame=F(49.0)); o_.hide_render = True; o_.keyframe_insert('hide_render', frame=F(49.0) + 1)
plate = bpy.data.objects.new('plate', None); coll().objects.link(plate); plate.location = (0, 2.0, tz + 0.79)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.22, depth=0.02, location=(0, 0, 0)); p_ = bpy.context.object; p_.data.materials.append(plate_m); p_.parent = plate
bpy.ops.mesh.primitive_torus_add(major_radius=0.215, minor_radius=0.008, location=(0, 0, 0.01)); r_ = bpy.context.object; r_.data.materials.append(rim); r_.parent = plate
for k in range(6):
    o = inst(CA, (random.uniform(-.1, .1), random.uniform(-.1, .1), 0.05), (math.radians(90), 0, random.uniform(0, 6.28))); o.parent = plate
# plate slides off to the left on "never on his plate"
plate.keyframe_insert('location', frame=F(47.7))
plate.location = (-0.75, 2.0, tz + 0.79); plate.keyframe_insert('location', frame=F(48.6))
for ch in plate.children:
    ch.hide_render = False; ch.keyframe_insert('hide_render', frame=F(49.0)); ch.hide_render = True; ch.keyframe_insert('hide_render', frame=F(49.0) + 1)
# the table drops away too (camera passes it)
# ---- the night fighter parked behind, nose toward camera-left
body = mat('rafbody', (0.1, 0.11, 0.1), 0.4, 0.25)
FS = fighter_src(body)
pz = surf_z(R, 0.5, 7.0)
FT = inst(FS, (0.5, 7.0, pz + 0.8), (0, 0, math.radians(-150)), 6.0)
# see-through nose: glowing wire shell + radar set inside
xray = bpy.data.materials.new('xray'); xray.use_nodes = True
xn = xray.node_tree; xn.nodes.clear()
xo = xn.nodes.new('ShaderNodeOutputMaterial'); xa = xn.nodes.new('ShaderNodeAddShader')
xt = xn.nodes.new('ShaderNodeBsdfTransparent'); xe = xn.nodes.new('ShaderNodeEmission'); xe.inputs['Color'].default_value = (0.35, 0.75, 1.0, 1)
xw = xn.nodes.new('ShaderNodeLayerWeight'); xw.inputs['Blend'].default_value = 0.35
XS = xn.nodes.new('ShaderNodeMath'); XS.operation = 'MULTIPLY'; XS.inputs[1].default_value = 0.0
xn.links.new(xw.outputs['Facing'], XS.inputs[0]); xn.links.new(XS.outputs[0], xe.inputs['Strength'])
xn.links.new(xt.outputs[0], xa.inputs[0]); xn.links.new(xe.outputs[0], xa.inputs[1]); xn.links.new(xa.outputs[0], xo.inputs['Surface'])
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=(0, 0.34, 0)); nose = bpy.context.object
nose.scale = (0.078, 0.16, 0.083); nose.parent = FT; nose.data.materials.append(body)
# nose material switches: body -> xray at 50.0 s
nose2 = nose.copy(); nose2.data = nose.data.copy(); coll().objects.link(nose2); nose2.data.materials[0] = xray; nose2.parent = FT
show(nose2, 50.0); nose.hide_render = False; nose.keyframe_insert('hide_render', frame=F(50.0) - 1); nose.hide_render = True; nose.keyframe_insert('hide_render', frame=F(50.0))
key_input(XS.inputs[1], 50.0, 0.0); key_input(XS.inputs[1], 50.5, 2.2)
# x-ray wire grid over the see-through nose
wirem = emit_mat('xwire', (0.4, 0.85, 1.0), 0.0)
nose3 = nose.copy(); nose3.data = nose.data.copy(); coll().objects.link(nose3); nose3.data.materials[0] = wirem; nose3.parent = FT
wf = nose3.modifiers.new('wire', 'WIREFRAME'); wf.thickness = 0.0035; wf.use_relative_offset = False
nose3.scale = (0.08, 0.162, 0.085)
show(nose3, 50.0)
emis_fade(wirem, 50.0, 50.4, 0.0, 5.0)
# radar inside: dish + box, glowing green
radm = emit_mat('radar', (0.3, 1.0, 0.45), 0.0)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.05, location=(0, 0.42, 0)); dish = bpy.context.object
dish.scale = (1, 0.35, 1); dish.data.materials.append(radm); dish.parent = FT
dish.rotation_euler = (0, 0, 0); dish.keyframe_insert('rotation_euler', frame=F(50.2))
dish.rotation_euler = (0, 0, math.radians(50)); dish.keyframe_insert('rotation_euler', frame=F(50.9))
dish.rotation_euler = (0, 0, math.radians(-50)); dish.keyframe_insert('rotation_euler', frame=F(51.6))
dish.rotation_euler = (0, 0, math.radians(30)); dish.keyframe_insert('rotation_euler', frame=F(52.3))
# cables from the set back to the cockpit
for k in range(3):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.003, depth=0.14, location=(-0.012 + k * 0.012, 0.25, -0.02), rotation=(math.radians(90), 0, 0)); cb_ = bpy.context.object; cb_.data.materials.append(radm); cb_.parent = FT
bpy.ops.mesh.primitive_cube_add(size=0.05, location=(0, 0.33, -0.01)); bx = bpy.context.object; bx.data.materials.append(radm); bx.parent = FT
emis_fade(radm, 50.2, 50.7, 0.0, 6.0)
# arrow aerials on the nose (the real Mk IV had them)
aer = mat('aerial', (0.6, 0.6, 0.6), 0.3, 0.8)
for sx in (-1, 1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.004, depth=0.12, location=(sx * 0.03, 0.52, 0.0), rotation=(math.radians(90), 0, 0)); a_ = bpy.context.object; a_.data.materials.append(aer); a_.parent = FT
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.02, radius2=0, depth=0.04, location=(sx * 0.03, 0.59, 0.0), rotation=(math.radians(-90), 0, 0)); a2 = bpy.context.object; a2.data.materials.append(aer); a2.parent = FT
tr_, mr_ = text('Radar', 0.55, (0, 9.0, pz + 3.4), col=(0.6, 0.9, 1.0), es=0.0)
emis_fade(mr_, 50.6, 51.1, 0.0, 4.0)
show(tr_, 50.55)
# ---- night light
gradient_world((0.012, 0.025, 0.07), (0.16, 0.22, 0.4), 1.0, z0=-0.02, z1=0.4)
sun((math.radians(-55), 0, math.radians(-20)), 0.25, (0.6, 0.7, 1.0), 1)
k1 = area((-2.5, -0.5, tz + 2.2), (math.radians(50), 0, math.radians(-40)), 70, 2, (1.0, 0.8, 0.55))   # warm lamp on the plate
k2 = area((3, 3, pz + 3), (math.radians(40), 0, math.radians(30)), 120, 4, (0.55, 0.65, 1.0))
for i in range(6):
    cloud_card((random.uniform(-40, 40), random.uniform(45, 95), random.uniform(10, 32)), (random.uniform(30, 50), random.uniform(6, 10)), 0, i + 80, (0.22, 0.25, 0.34), 0.3, 0.8)
haze_volume((60, 60, 10), 0.003, (0.7, 0.75, 0.9), (0, 20, 1))
bpy.context.view_layer.update()
NW = FT.matrix_world @ Vector((0, 0.4, 0))
side = FT.matrix_world.to_3x3() @ Vector((1, 0, 0)); side.normalize()
fwd = FT.matrix_world.to_3x3() @ Vector((0, 1, 0)); fwd.normalize()
C1 = NW + side * 9.5 + fwd * 2.5 + Vector((0, 0, 2.4))
C2 = NW + side * 8.0 + fwd * 1.8 + Vector((0, 0, 2.0))
# moon low behind the plane (opposite the camera) for a backlit silhouette + rim
back = (NW - (C1 - NW).normalized() * 60) - side * 4 + Vector((0, 0, 14))
glow_ball(tuple(back), 1.8, (0.9, 0.93, 1.0), 22, 5.0, 'mooncore')
glow_ball(tuple(back), 30, (0.4, 0.55, 1.0), 1.0, 1.8, 'moonhalo')
rimL = area(tuple(NW - (C1 - NW).normalized() * 6 + Vector((0, 0, 3))), (0, 0, 0), 900, 5, (0.6, 0.75, 1.0))
rimL.rotation_euler = (C1 - rimL.location).to_track_quat('-Z', 'Y').to_euler()
# runway lamps leading away behind the plane
lampm = emit_mat('rwlamp', (1.0, 0.75, 0.4), 9.0)
for k in range(14):
    for sx in (-1, 1):
        dh = (C1 - NW); dh.z = 0; dh.normalize()
        perp = Vector((-dh.y, dh.x, 0))
        q = NW + perp * (sx * 1.4) + dh * (0.8 + k * 0.45) - dh * 4.0
        q.z = surf_z(R, q.x, q.y) + 0.06
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=4, radius=0.035, location=tuple(q)); lp = bpy.context.object; lp.data.materials.append(lampm)
# ground crew by the nose with a warm hand lamp (foreground life)
crew = [figure('crew%d' % i, p_, 'coat', skin=(0.7, 0.53, 0.42), cloth=c_, hat='cap', height=1.75) for i, (p_, c_) in enumerate([('stand', (0.16, 0.18, 0.24)), ('point', (0.2, 0.2, 0.17))])]
for k_, off in enumerate((Vector((1.6, 0, 0)), Vector((2.3, 0, 0)))):
    q_ = NW + side * (3.0 + k_ * 0.5) - fwd * (2.6 + k_ * 0.9); q_.z = surf_z(R, q_.x, q_.y)
    c_o = inst(crew[k_], tuple(q_), (0, 0, math.atan2(-side.y, -side.x) + math.radians(90 + k_ * 25)))
hl = bpy.data.lights.new('handlamp', 'POINT'); hl.energy = 60; hl.color = (1.0, 0.7, 0.4); hl.shadow_soft_size = 0.2
hlo = bpy.data.objects.new('handlamp', hl); coll().objects.link(hlo)
hlo.location = tuple(NW + side * 3.4 - fwd * 2.2 + Vector((0, 0, 0.5)))
# ---- camera: on the plate, then pushes past it to the plane's nose
cam, tgt = camera(35, fstop=2.8)
cam_key(cam, tgt, 45.75, (0.15, 0.6, tz + 1.15), (0.0, 2.0, tz + 0.8), 40)
cam_key(cam, tgt, 47.6, (0.1, 0.9, tz + 1.1), (0.0, 2.0, tz + 0.8), 40)
cam_key(cam, tgt, 48.9, (0.3, 2.4, tz + 1.2), (0.5, 7.0, pz + 1.2), 35)
cam_key(cam, tgt, 49.9, tuple(C1), tuple(NW - fwd * 1.1), 35)
cam_key(cam, tgt, 52.5, tuple(C2), tuple(NW + Vector((0, 0, 0.25)) - fwd * 1.1), 35)
tr_.parent = cam; tr_.location = (0, 11.0, -40); tr_.rotation_euler = (0, 0, 0); tr_.scale = (4.6, 4.6, 4.6)
ease_all()
setup_render(F0, F1, spp=28)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'frames')
run(F0, F1, OUT)
