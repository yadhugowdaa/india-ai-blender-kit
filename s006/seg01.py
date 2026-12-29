# SEG01  0.00-5.97 s  (f0-179)  sunny curved carrot field -> pull back + sink -> carrot-bombs in the soil -> dive into soil
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, kit; importlib.reload(kit)
from kit import *
from mathutils import Vector

F0, F1 = 0, 179
reset()
R = 26.0
grass = mat('grass', (0.2, 0.45, 0.08), 0.9)
noise_color(grass, 5, (0.10, 0.26, 0.04), (0.40, 0.60, 0.14), 0.3)
soil = mat('soil', (0.1, 0.06, 0.03), 0.95)
noise_color(soil, 2.5, (0.035, 0.022, 0.014), (0.13, 0.075, 0.045), 0.5)
P = planet(R, grass, soil)
# grass only near the crest
vg = P.vertex_groups.new(name='top')
vg.add([v.index for v in P.data.vertices if v.co.z > R - 9 and v.co.y > -0.1], 1.0, 'REPLACE')
if grass_hair(P, grass, 400000, 0.11):
    P.particle_systems[0].vertex_group_density = 'top'

leaf = mat('leaf', (0.16, 0.48, 0.07), 0.6)
orange = mat('carrot', (0.85, 0.25, 0.02), 0.45)
TU = tuft_src(leaf)
CA = carrot_src(orange, leaf, 0.42, 0.055)
paint = mat('bombpaint', (0.78, 0.2, 0.02), 0.38, 0.35)
finm = mat('fin', (0.32, 0.12, 0.03), 0.5, 0.5)
BO = bomb_src(paint, finm)

# niche glow panels behind bombs (lit "rooms" in the soil)
niche = bpy.data.materials.new('niche'); niche.use_nodes = True
nt = niche.node_tree; nb = bsdf(niche)
nb.inputs['Base Color'].default_value = (0.03, 0.02, 0.015, 1)
g = nt.nodes.new('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'
tc = nt.nodes.new('ShaderNodeTexCoord')
sub = nt.nodes.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = (0.5, 0.5, 0.5)
scl = nt.nodes.new('ShaderNodeVectorMath'); scl.operation = 'SCALE'; scl.inputs['Scale'].default_value = 1.45
nt.links.new(tc.outputs['Generated'], sub.inputs[0]); nt.links.new(sub.outputs[0], scl.inputs[0]); nt.links.new(scl.outputs[0], g.inputs['Vector'])
cr = nt.nodes.new('ShaderNodeValToRGB')
cr.color_ramp.elements[0].color = (0, 0, 0, 1)
cr.color_ramp.elements[1].color = (0.95, 0.33, 0.06, 1); cr.color_ramp.elements[1].position = 0.92
nt.links.new(g.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], nb.inputs['Emission Color'])
NS = nb.inputs['Emission Strength']
bpy.ops.mesh.primitive_plane_add(size=1); NP = bpy.context.object; NP.data.materials.append(niche); hide_src(NP)

def bomb_at(x, ztop, s=1.0):
    inst(BO, (x, -0.06, ztop), (0, 0, random.uniform(0, 6.28)), s)
    o = inst(NP, (x, -0.012, ztop - 0.85 * s), (math.radians(90), 0, 0), (1.05 * s, 1.95 * s, 1))

xs = [-8.4 + i * 1.4 for i in range(13)]
for x in xs:
    zt = surf_z(R, x, 0)
    inst(TU, (x, 0.12, zt - 0.02), (0, 0, random.random() * 6.28), 1.7)
    bomb_at(x, zt - 0.1)
for tier, (dz, s) in enumerate([(-2.9, 0.92), (-5.1, 0.86), (-7.2, 0.8), (-9.2, 0.75), (-11.1, 0.7), (-12.9, 0.66)]):
    n = 15 + tier
    for i in range(n):
        x = -10.0 + i * (20.0 / (n - 1)) + random.uniform(-0.12, 0.12)
        zt = surf_z(R, x, 0) + dz + random.uniform(-0.2, 0.2)
        if x * x + (zt + R) ** 2 > (R - 0.6) ** 2:
            continue
        bomb_at(x, zt, s * random.uniform(0.93, 1.05))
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

# mom + kid on the crest
sil = mat('sil', (0.035, 0.03, 0.03), 0.8)
MOM = person_src(sil, 'dress'); KID = person_src(sil, 'adult')
ml, mr = on_planet(R, 0.75, 6.0); kl, kr = on_planet(R, 1.45, 6.0)
mom = inst(MOM, ml, mr, 1.62); kid = inst(KID, kl, kr, 1.02)
mom.rotation_euler.z = math.radians(-70); kid.rotation_euler.z = math.radians(80)
# the carrot mom pulls up (0.4 -> 1.7 s)
pc = inst(CA, (1.05, 6.0, surf_z(R, 1.05, 6.0) - 0.15), (0, 0, 0), 1.3)
pc.keyframe_insert('location', frame=F(0.5))
pc.location = (1.05, 6.0, surf_z(R, 1.05, 6.0) + 1.05)
pc.rotation_euler = (0.0, math.radians(18), 0)
pc.keyframe_insert('location', frame=F(1.75)); pc.keyframe_insert('rotation_euler', frame=F(1.75))
pc.rotation_euler = (0, 0, 0); pc.keyframe_insert('rotation_euler', frame=F(0.5))

# ---- light: morning backlight -> cold 1940 underground on "war lie"
w, sky, bg = sky_world(elev=7, rot=0, strength=0.45, air=2.0, dust=5.0)
S = sun((math.radians(-80), 0, math.radians(8)), 4.5, (1.0, 0.8, 0.58), 2)
key_val(S.data, 'energy', 3.55, 4.5); key_val(S.data, 'energy', 4.55, 0.25)
key_input(bg.inputs['Strength'], 3.55, 0.45); key_input(bg.inputs['Strength'], 4.55, 0.05)
FL = area((0, -9, -6), (math.radians(90), 0, 0), 0, 18, (0.5, 0.62, 1.0))
key_val(FL.data, 'energy', 3.4, 0); key_val(FL.data, 'energy', 4.5, 300)
FF = area((0, -4, 4), (math.radians(30), 0, 0), 120, 8, (1.0, 0.85, 0.7))  # soft front fill for the field
key_val(FF.data, 'energy', 3.55, 120); key_val(FF.data, 'energy', 4.4, 0)
key_input(NS, 3.6, 0.0); key_input(NS, 4.6, 0.7)
KY = area((0, -7, -8.5), (math.radians(75), 0, 0), 0, 10, (1.0, 0.6, 0.35))
key_val(KY.data, 'energy', 3.6, 0); key_val(KY.data, 'energy', 4.6, 420)
haze_volume((80, 80, 14), 0.0035, (1.0, 0.9, 0.8), (0, 40, 3))

# ---- camera
cam, tgt = camera(42, fstop=2.8)
z6 = surf_z(R, 1, 6)
cam_key(cam, tgt, 0.0, (-0.6, -5.5, 2.3), (1.0, 6.0, z6 + 0.7), 42)
cam_key(cam, tgt, 1.6, (-0.3, -3.2, 1.9), (1.05, 6.0, z6 + 0.85), 42)
cam_key(cam, tgt, 3.25, (-0.1, -1.9, 1.75), (1.05, 6.0, z6 + 0.9), 42)
cam_key(cam, tgt, 3.9, (0.0, -5.5, 3.0), (0.5, 3.0, -0.8), 34)
cam_key(cam, tgt, 4.6, (0.0, -15.5, -2.2), (0.0, 0.0, -4.6), 30)
cam_key(cam, tgt, 5.5, (0.15, -11.0, -4.4), (0.1, 0.0, -5.6), 30)
cam_key(cam, tgt, 5.97, (0.7, -0.3, -6.0), (0.7, 2.0, -6.0), 30)
ease_all()
cam.data.dof.aperture_fstop = 2.8
cam.data.dof.keyframe_insert('aperture_fstop', frame=F(3.3))
cam.data.dof.aperture_fstop = 8.0
cam.data.dof.keyframe_insert('aperture_fstop', frame=F(4.4))

setup_render(F0, F1, spp=48)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'renders', 'frames')
run(F0, F1, OUT)
