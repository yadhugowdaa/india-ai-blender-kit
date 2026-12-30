# SEG05  24.25-32.20 s (f728-965)  newspapers fly up off the town; one fills the frame: CARROTS; it blows away -> pilot on the crest, cat eyes open in the sky
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, kit, bmesh; importlib.reload(kit)
from kit import *
from mathutils import Vector

F0, F1 = 728, 965
reset()
random.seed(55)
R = 26.0
IMG = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'images')
grass = mat('grass', (0.03, 0.05, 0.04), 0.9)
soil = mat('soil', (0.05, 0.04, 0.03), 0.95)
P = planet(R, grass, soil, cut=False)
brick = mat('brick', (0.06, 0.04, 0.035), 0.9)
roof = mat('roof', (0.02, 0.02, 0.025), 0.8)
winoff = mat('winoff', (0.02, 0.02, 0.02), 0.5)
HS = [house_src(brick, roof, winoff, w, d, h) for (w, d, h) in [(1.0, 0.9, 1.0), (1.3, 1.0, 1.2), (0.8, 0.8, 1.4)]]
roofs = []
for yy in [i * 1.6 for i in range(3, 14)]:
    for xx in [i * 1.55 for i in range(-11, 12)]:
        if (xx * xx + yy * yy) > 19 ** 2 or random.random() < 0.15:
            continue
        loc, rot = on_planet(R, xx + random.uniform(-.15, .15), yy, 0)
        inst(random.choice(HS), loc, rot, random.uniform(0.85, 1.15))
        roofs.append(loc)
# ---- newspaper material (luffy's blank page image 17 if present)
pth = os.path.join(IMG, '17.jpg')
if os.path.exists(pth):
    paper, ptx = image_mat('paper', pth, emission=0.25, rough=0.9)
else:
    paper = mat('paper', (0.85, 0.82, 0.74), 0.9, emis=(0.85, 0.82, 0.74), es=0.3)
    noise_color(paper, 80, (0.7, 0.68, 0.6), (0.9, 0.88, 0.8), 0.05)
bpy.ops.mesh.primitive_plane_add(size=1); NP = bpy.context.object
NP.scale = (0.42, 0.6, 1); bpy.ops.object.transform_apply(scale=True)
sd = NP.modifiers.new('bend', 'SIMPLE_DEFORM'); sd.deform_method = 'BEND'; sd.angle = math.radians(40); sd.deform_axis = 'Y'
NP.data.materials.append(paper); hide_src(NP)
# flock: each paper rises from a roof, flapping, swirling up toward the upper sky and the camera
flock = []
for i in range(140):
    sx, sy, sz = random.choice(roofs)
    t0 = random.uniform(24.3, 26.6)
    o = inst(NP, (sx, sy, sz + 1.0), (random.uniform(0, 6), random.uniform(0, 6), random.uniform(0, 6)), random.uniform(0.8, 1.2))
    o.keyframe_insert('location', frame=F(t0)); o.keyframe_insert('rotation_euler', frame=F(t0))
    show(o, t0)
    for step in range(1, 5):
        tt = t0 + step * 0.8
        o.location = (sx * (1 - step * 0.15) + random.uniform(-2, 2), sy - step * 3.0 + random.uniform(-1, 1), sz + 1 + step * 3.2 + random.uniform(-1, 1))
        o.rotation_euler = (random.uniform(0, 6), random.uniform(0, 6), random.uniform(0, 6))
        o.keyframe_insert('location', frame=F(tt)); o.keyframe_insert('rotation_euler', frame=F(tt))
    flock.append(o)
# ---- hero newspaper: flies into the lens, headline CARROTS, then flips away (28.9-29.5)
hero = bpy.data.objects.new('hero', None); coll().objects.link(hero)
bpy.ops.mesh.primitive_plane_add(size=1); HP = bpy.context.object
HP.scale = (1.0, 1.42, 1); HP.data.materials.append(paper); HP.parent = hero
HP.rotation_euler = (0, 0, 0)
ink = emit_mat('ink', (0.03, 0.03, 0.03), 0.0)
def ptext(body, size, y, bold=True):
    cu = bpy.data.curves.new('pt', 'FONT'); cu.body = body
    try:
        cu.font = bpy.data.fonts.load(FONT_BOLD if bold else FONT_SERIF, check_existing=True)
    except Exception:
        pass
    cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    o = bpy.data.objects.new('pt', cu); coll().objects.link(o)
    o.data.materials.append(ink); o.location = (0, y, 0.002); o.parent = hero
    return o
ptext('THE DAILY GAZETTE', 0.1, 0.6)
ptext('CARROTS!', 0.21, 0.32)
ptext('Night fighter ace sees in the dark', 0.055, 0.12, bold=False)
# keep the paper's local +Z toward the camera
cam_end = Vector((0.0, -6.0, 9.0))
hero.location = (3.0, 6.0, 7.0); hero.rotation_euler = (math.radians(70), math.radians(30), math.radians(20))
hero.keyframe_insert('location', frame=F(26.0)); hero.keyframe_insert('rotation_euler', frame=F(26.0))
hero.location = (0.0, -4.35, 9.0); hero.rotation_euler = (math.radians(90), 0, 0)
hero.keyframe_insert('location', frame=F(27.9)); hero.keyframe_insert('rotation_euler', frame=F(27.9))
hero.location = (0.02, -4.4, 9.0)
hero.keyframe_insert('location', frame=F(28.9)); hero.keyframe_insert('rotation_euler', frame=F(28.9))
hero.location = (-3.5, -4.0, 11.5); hero.rotation_euler = (math.radians(150), math.radians(-60), math.radians(40))
hero.keyframe_insert('location', frame=F(29.5)); hero.keyframe_insert('rotation_euler', frame=F(29.5))
# ---- the pilot on the crest + cat eyes in the sky
PIL = figure('pilot', 'stand', 'coat', skin=(0.7, 0.53, 0.42), cloth=(0.28, 0.2, 0.13), cloth2=(0.2, 0.2, 0.24), hat='helmet', height=1.8)
pl, pr = on_planet(R, 0.0, 1.0)
pil = inst(PIL, pl, pr); pil.rotation_euler.z = math.radians(180)
# eyes that live IN the sky: glowing iris gradient, soft halo, thin clouds drifting across them
eye = bpy.data.materials.new('cateye'); eye.use_nodes = True
_nt = eye.node_tree; _nt.nodes.clear()
_o = _nt.nodes.new('ShaderNodeOutputMaterial'); _e = _nt.nodes.new('ShaderNodeEmission')
_tc = _nt.nodes.new('ShaderNodeTexCoord'); _g = _nt.nodes.new('ShaderNodeTexGradient'); _g.gradient_type = 'SPHERICAL'
_r = _nt.nodes.new('ShaderNodeValToRGB')
_r.color_ramp.elements[0].color = (0.35, 0.55, 0.04, 1); _r.color_ramp.elements[1].color = (1.0, 0.62, 0.08, 1)
_r.color_ramp.elements.new(0.55).color = (0.85, 0.85, 0.1, 1)
_nt.links.new(_tc.outputs['Object'], _g.inputs['Vector']); _nt.links.new(_g.outputs['Fac'], _r.inputs['Fac'])
_nt.links.new(_r.outputs['Color'], _e.inputs['Color']); _nt.links.new(_e.outputs[0], _o.inputs['Surface'])
_e.inputs['Strength'].default_value = 0.0
pup = mat('pupil', (0.0, 0.0, 0.0), 0.5)
eyes = []
halos = []
for sx in (-1, 1):
    ex, ey, ez = sx * 8.5, 52, 25
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=(ex, ey, ez)); e = bpy.context.object
    e.data.materials.append(eye); e.scale = (6.4, 0.4, 0.05); e.rotation_euler.y = sx * math.radians(-8)
    e.keyframe_insert('scale', frame=F(30.4)); e.scale = (6.4, 0.4, 3.4); e.keyframe_insert('scale', frame=F(31.1))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=(ex, ey - 0.5, ez)); p_ = bpy.context.object
    p_.data.materials.append(pup); p_.scale = (0.5, 0.3, 0.05); p_.rotation_euler.y = sx * math.radians(-8)
    p_.keyframe_insert('scale', frame=F(30.4)); p_.scale = (0.75, 0.3, 3.2); p_.keyframe_insert('scale', frame=F(31.1))
    h = glow_ball((ex, ey + 3, ez), 13, (0.9, 0.75, 0.2), 0.0, 4.0, 'eyehalo%d' % sx)
    halos.append(h)
    eyes.append(e)
emis_fade(eye, 30.3, 30.9, 0.0, 3.2)
for h in halos:
    emis_fade(h.data.materials[0], 30.4, 31.2, 0.0, 2.5 / 13)
# thin night clouds drifting IN FRONT of the eyes, lit by them
for i in range(6):
    cc = cloud_card((random.uniform(-20, 20), 47 - i * 0.6, random.uniform(21, 29)), (random.uniform(18, 30), random.uniform(3, 5.5)), 0, i + 80, (0.75, 0.72, 0.6), 1.1, 0.75)
    try:
        cc.keyframe_insert('location', frame=F(29.4))
        cc.location.x += random.choice((-1, 1)) * random.uniform(2.5, 4.0)
        cc.keyframe_insert('location', frame=F(32.2))
    except Exception:
        pass
tce, mce = text("Cat's Eyes", 3.0, (0, 40, 12.5), col=(1.0, 0.95, 0.85), es=0.0)
emis_fade(mce, 30.9, 31.4, 0.0, 2.2)
show(tce, 30.85)
# ---- night
gradient_world((0.006, 0.012, 0.045), (0.1, 0.17, 0.32), 1.0, z0=-0.02, z1=0.3)
starm = emit_mat('star', (0.9, 0.92, 1.0), 14.0)
for i in range(380):
    th = random.uniform(-1.2, 1.2); ph = random.uniform(0.25, 1.2)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=random.uniform(0.06, 0.16), location=(140 * math.sin(th) * math.cos(ph), 140 * math.cos(th) * math.cos(ph), 140 * math.sin(ph))); bpy.context.object.data.materials.append(starm)
# ---- searchlights
beam = bpy.data.materials.new('beam'); beam.use_nodes = True
bnt = beam.node_tree; bnt.nodes.clear()
bo_ = bnt.nodes.new('ShaderNodeOutputMaterial')
add = bnt.nodes.new('ShaderNodeAddShader')
trn = bnt.nodes.new('ShaderNodeBsdfTransparent'); em = bnt.nodes.new('ShaderNodeEmission')
em.inputs['Color'].default_value = (0.75, 0.82, 1.0, 1); em_beam = em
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
for i, (x, y) in enumerate([(-9, 10), (-4, 14), (5, 11), (10, 13)]):
    loc, rot = on_planet(R, x, y, 0.1)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.15, radius2=1.6, depth=34, location=(0, 0, 17), end_fill_type='NOTHING')
    c = bpy.context.object; c.data.materials.append(beam)
    bpy.ops.object.transform_apply(location=True)
    c.location = loc
    a0 = random.uniform(-0.5, 0.5)
    c.rotation_euler = (math.radians(random.uniform(-28, -12)), a0, 0)
    c.keyframe_insert('rotation_euler', frame=728)
    c.rotation_euler = (math.radians(random.uniform(-28, -12)), a0 + random.uniform(-0.35, 0.35), 0)
    c.keyframe_insert('rotation_euler', frame=965)
    for a_ in ('visible_shadow', 'visible_diffuse', 'visible_glossy', 'visible_transmission'):
        try:
            setattr(c, a_, False)
        except Exception:
            pass

MS = sun((math.radians(-55), 0, math.radians(-20)), 0.12, (0.6, 0.7, 1.0), 1)
key_area = area((0, -8, 11), (math.radians(60), 0, 0), 0, 3, (1.0, 0.95, 0.85))
key_val(key_area.data, 'energy', 27.2, 0); key_val(key_area.data, 'energy', 27.8, 260); key_val(key_area.data, 'energy', 29.2, 260); key_val(key_area.data, 'energy', 29.6, 0)
glow = point((0, 30, 18), 0, (1.0, 0.8, 0.3), 3)
key_val(glow.data, 'energy', 30.4, 0); key_val(glow.data, 'energy', 31.2, 20000)
for i in range(7):
    cloud_card((random.uniform(-40, 40), random.uniform(45, 95), random.uniform(10, 32)), (random.uniform(30, 50), random.uniform(6, 10)), 0, i + 50, (0.22, 0.25, 0.34), 0.3, 0.8)
# ---- camera: watching the flock rise, the hero paper hits the lens, then we see the crest
cam, tgt = camera(30, fstop=5.6)
cam_key(cam, tgt, 24.25, (3.0, -14.0, 9.5), (2.5, 8.0, 13.0), 30)
cam_key(cam, tgt, 26.8, (1.0, -8.5, 9.2), (0.5, 6.0, 10.0), 30)
cam_key(cam, tgt, 27.9, cam_end, (0.0, 4.0, 9.0), 30)
cam_key(cam, tgt, 28.9, cam_end, (0.0, 4.0, 9.0), 30)
cam_key(cam, tgt, 29.5, (0.0, -6.5, 3.0), (0.0, 20.0, 9.0), 26)
cam_key(cam, tgt, 32.2, (0.0, -6.2, 2.4), (0.0, 20.0, 10.5), 26)
ease_all()
setup_render(F0, F1, spp=28)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'frames')
run(F0, F1, OUT)
