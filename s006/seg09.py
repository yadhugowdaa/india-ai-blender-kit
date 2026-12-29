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
body = mat('rafbody', (0.1, 0.11, 0.1), 0.4, 0.25)
FS = fighter_src(body)
FT = inst(FS, (0, 0, 0), (0, 0, 0), 4.0)
aer = mat('aerial', (0.6, 0.6, 0.6), 0.3, 0.8)
for sx in (-1, 1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.004, depth=0.12, location=(sx * 0.03, 0.52, 0.0), rotation=(math.radians(90), 0, 0)); a_ = bpy.context.object; a_.data.materials.append(aer); a_.parent = FT
NOSE = Vector((0, 0.6 * 4.0, 0))
# enemy bomber far ahead
dark = mat('enemy', (0.06, 0.06, 0.065), 0.5, 0.2)
BB = bomber_src(dark)
EB = inst(BB, (6.0, 70.0, 6.0), (0, 0, math.radians(-15)), 4.0)
EB.keyframe_insert('location', frame=F0); EB.location = (3.0, 72.0, 5.0); EB.keyframe_insert('location', frame=F1)
glint = emit_mat('glint', (0.3, 1.0, 0.5), 0.0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, 0)); gl = bpy.context.object; gl.scale = (2.6, 1.0, 0.5); gl.parent = EB; gl.data.materials.append(glint)
# ring material: thin glowing torus
ringm = emit_mat('ring', (0.35, 1.0, 0.55), 0.0)
def ring(t0, t1, start, end, r0, r1, fade=True, name='ring'):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.012, major_segments=96, minor_segments=8, location=start, rotation=(math.radians(90), 0, 0))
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
    ring(t0, t0 + 2.4, tuple(NOSE), (5.5, 68.0, 5.6), 0.15, 9.0, name='out%d' % k)
# hit on "bounce off" 56.6 -> glint
emis_fade(glint, 56.3, 56.5, 0.0, 12.0)
emis_fade(glint, 56.9, 57.6, 12.0, 0.0)
# echo comes back on "come back" (57.0 -> 58.6), shrinking toward the nose
for k in range(3):
    t0 = 56.7 + k * 0.35
    ring(t0, t0 + 1.9, (5.5, 68.0, 5.6), tuple(NOSE), 6.0, 0.15, name='back%d' % k)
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
gradient_world((0.0, 0.0, 0.0), (0.006, 0.008, 0.012), 1.0)
rim = area((3, 4, 3), (math.radians(-130), 0, math.radians(30)), 30, 4, (0.35, 0.8, 0.5))
# ---- camera: behind-side of the fighter looking ahead, rings fly away; then cut by shape into the scope (circle match)
cam, tgt = camera(32, fstop=8.0)
cam_key(cam, tgt, 52.5, (2.6, -4.5, 1.4), (0.0, 6.0, 0.6), 32)
cam_key(cam, tgt, 55.5, (2.0, -3.5, 1.5), (1.5, 20.0, 2.0), 30)
cam_key(cam, tgt, 57.0, (1.2, -2.0, 1.6), (4.0, 50.0, 4.5), 30)
cam_key(cam, tgt, 58.3, (0.8, -1.5, 1.4), (0.5, 10.0, 1.0), 30)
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
