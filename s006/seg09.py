# SEG09  52.50-60.70 s (f1575-1820)  how radar works: rings of light leave the nose, hit a bomber far away, the echo comes back; the green scope shows a blip
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, kit, bmesh; importlib.reload(kit)
from kit import *
from mathutils import Vector

F0, F1 = 1575, 1820
reset()
random.seed(99)
# fighter flying along +Y in a black sky; everything is relative to it
body = mat('rafbody', (0.22, 0.24, 0.22), 0.35, 0.3)
FS = fighter_src(body)
FT = inst(FS, (0, 0, 0), (0, 0, 0), 7.0)
aer = mat('aerial', (0.6, 0.6, 0.6), 0.3, 0.8)
for sx in (-1, 1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.004, depth=0.12, location=(sx * 0.03, 0.52, 0.0), rotation=(math.radians(90), 0, 0)); a_ = bpy.context.object; a_.data.materials.append(aer); a_.parent = FT
NOSE = Vector((0, 0.6 * 7.0, 0))
# enemy bomber far ahead
dark = mat('enemy', (0.2, 0.2, 0.22), 0.4, 0.3)
BB = bomber_src(dark)
EB = inst(BB, (5.0, 38.0, 7.5), (math.radians(-70), 0, math.radians(-15)), 4.0)
EB.keyframe_insert('location', frame=F0); EB.location = (3.5, 40.0, 7.0); EB.keyframe_insert('location', frame=F1)
# the wave "lights up" the bomber's outline when it hits (a glowing copy, slightly bigger)
hitm = emit_mat('hit', (0.35, 1.0, 0.55), 0.0)
BBH = bomber_src(hitm)
EBH = inst(BBH, (0, 0, 0), (0, 0, 0), 1.04); EBH.parent = EB
emis_fade(hitm, 56.3, 56.5, 0.0, 4.0)
emis_fade(hitm, 57.2, 58.2, 4.0, 0.0)
# faint stars so the dark bomber reads as a silhouette (no moon, no light)
starm = emit_mat('star', (0.8, 0.85, 1.0), 6.0)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.12); STAR = bpy.context.object; STAR.data.materials.append(starm); hide_src(STAR)
for i in range(420):
    th = random.uniform(0, 2 * math.pi); ph = random.uniform(-0.2, 1.2)
    d = random.uniform(160, 220)
    inst(STAR, (d * math.cos(ph) * math.cos(th), d * math.cos(ph) * math.sin(th) + 30, d * math.sin(ph)), (0, 0, 0), random.uniform(0.5, 1.6))
glint = emit_mat('glint', (0.3, 1.0, 0.5), 0.0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, 0)); gl = bpy.context.object; gl.scale = (0.001, 0.001, 0.001); gl.parent = EB; gl.data.materials.append(glint)
# ring material: thin glowing torus
ringm = emit_mat('ring', (0.35, 1.0, 0.55), 0.0)
def ring(t0, t1, start, end, r0, r1, fade=True, name='ring'):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.022, major_segments=96, minor_segments=8, location=start, rotation=(math.radians(90), 0, 0))
    o = bpy.context.object; o.name = name
    m = emit_mat(name + 'm', (0.35, 1.0, 0.55), 0.0); o.data.materials.append(m)
    o.scale = (r0, r0, r0); o.keyframe_insert('scale', frame=F(t0)); o.keyframe_insert('location', frame=F(t0))
    o.scale = (r1, r1, r1); o.location = end; o.keyframe_insert('scale', frame=F(t1)); o.keyframe_insert('location', frame=F(t1))
    linear_keys(o)
    emis_fade(m, t0, t0 + 0.15, 0.0, 14.0)
    emis_fade(m, t1 - 0.3, t1, 14.0, 0.0)
    show(o, t0, t1 + 0.05)
    return o
# outgoing waves on "sends out radio waves" (53.9 ->)
for k in range(5):
    t0 = 53.9 + k * 0.45
    ring(t0, t0 + 2.4, tuple(NOSE), (4.6, 36.5, 7.0), 0.15, 7.0, name='out%d' % k)
# hit on "bounce off" 56.6 -> glint
emis_fade(glint, 56.3, 56.5, 0.0, 12.0)
emis_fade(glint, 56.9, 57.6, 12.0, 0.0)
# echo comes back on "come back" (57.0 -> 58.6), shrinking toward the nose
for k in range(3):
    t0 = 56.7 + k * 0.35
    ring(t0, t0 + 1.9, (4.6, 36.5, 7.0), tuple(NOSE), 5.0, 0.15, name='back%d' % k)
# ---- tip the whole chase upright: the fighter climbs at the bomber, so the 9:16 frame holds both (fighter low, bomber high)
ROOT = bpy.data.objects.new('root', None); coll().objects.link(ROOT)
for ob in list(bpy.data.objects):
    if ob is ROOT or ob.parent is not None or ob.type in ('CAMERA', 'LIGHT') or ob.name.startswith('ico') or ob.hide_render and ob.name.startswith('Ico'):
        continue
    ob.parent = ROOT
ROOT.rotation_euler.x = math.radians(70)
# ---- the green scope (inside the cockpit), seen at the end: a round screen with a sweep and a blip
scope = bpy.data.objects.new('scope', None); coll().objects.link(scope); scope.location = (0, -40, 0)
bezel = mat('bezel', (0.05, 0.05, 0.05), 0.4, 0.8)
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.62, depth=0.08, location=(0, 0, -0.02), rotation=(math.radians(90), 0, 0)); bz = bpy.context.object; bz.data.materials.append(bezel); bz.parent = scope
scr = emit_mat('screen', (0.04, 0.25, 0.08), 1.5)
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.52, depth=0.01, location=(0, -0.03, 0), rotation=(math.radians(90), 0, 0)); sc_ = bpy.context.object; sc_.data.materials.append(scr); sc_.parent = scope
grid = emit_mat('grid', (0.3, 1.0, 0.45), 3.0)
for rr in (0.17, 0.34, 0.5):
    bpy.ops.mesh.primitive_torus_add(major_radius=rr, minor_radius=0.004, major_segments=64, minor_segments=6, location=(0, -0.04, 0), rotation=(math.radians(90), 0, 0)); g = bpy.context.object; g.data.materials.append(grid); g.parent = scope
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.0, -0.045, 0.25)); sw = bpy.context.object; sw.scale = (0.008, 0.002, 0.5); sw.data.materials.append(grid)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR') if False else None
piv = bpy.data.objects.new('piv', None); coll().objects.link(piv); piv.parent = scope; sw.parent = piv; sw.location = (0, -0.045, 0.25)
piv.rotation_euler = (0, 0, 0); piv.keyframe_insert('rotation_euler', frame=F(58.4))
piv.rotation_euler = (0, math.radians(-720), 0); piv.keyframe_insert('rotation_euler', frame=F(60.7)); linear_keys(piv)
blip = emit_mat('blip', (0.6, 1.0, 0.6), 0.0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, location=(0.16, -0.05, 0.3)); bl = bpy.context.object; bl.data.materials.append(blip); bl.parent = scope
emis_fade(blip, 58.9, 59.1, 0.0, 20.0)
emis_fade(blip, 59.6, 60.1, 20.0, 4.0)
# ---- black sky, no moon ("he never needed any light")
gradient_world((0.004, 0.008, 0.03), (0.06, 0.1, 0.22), 1.0, z0=-0.6, z1=0.6)
rim = area((6, 2, 6), (math.radians(-60), 0, math.radians(110)), 120, 6, (0.4, 0.7, 0.9))
rim2 = area((14, 10, 50), (math.radians(-50), 0, math.radians(120)), 2500, 15, (0.4, 0.6, 0.9))
fl_ = point((-4, -1, 1.5), 400, (0.5, 0.7, 1.0), 0.5)
rim3 = area((12, 6, 4), (math.radians(-80), 0, math.radians(110)), 800, 8, (0.4, 0.6, 0.9))
# ---- camera: behind-side of the fighter looking ahead, rings fly away; then cut by shape into the scope (circle match)
cam, tgt = camera(32, fstop=8.0)
cam_key(cam, tgt, 52.5, (-4.0, -3.5, 1.2), (0.0, 0.8, 2.6), 32)
cam_key(cam, tgt, 54.3, (-40.0, 2.0, 19.0), (2.0, 3.5, 19.5), 30)
cam_key(cam, tgt, 57.4, (-42.0, 2.5, 20.0), (2.0, 3.5, 20.0), 30)
cam_key(cam, tgt, 58.3, (-24.0, 1.0, 10.0), (1.0, 2.5, 8.0), 30)
# jump to the scope at 58.35 (the returning ring matches the scope's round bezel)
cam.location = (0, -42.2, 0); cam.keyframe_insert('location', frame=F(58.35))
tgt.location = (0, -40, 0); tgt.keyframe_insert('location', frame=F(58.35))
cam.location = (0, -41.6, 0); cam.keyframe_insert('location', frame=F(60.7))
for fc in fcurves_of(cam.animation_data.action):
    for kp in fc.keyframe_points:
        if abs(kp.co[0] - F(58.35)) < 0.5:
            kp.interpolation = 'BEZIER'
ease_all()
# make the jump instant: constant key just before
for ob in (cam, tgt):
    for fc in fcurves_of(ob.animation_data.action):
        for kp in fc.keyframe_points:
            if abs(kp.co[0] - F(58.3)) < 0.5:
                kp.interpolation = 'CONSTANT'
setup_render(F0, F1, spp=28)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'frames')
run(F0, F1, OUT)
