# Ad Short scene 06 (global 751-867), built on the Egypt thread's street (scene03_05.py, same world as frame 750).
# The gold threads reel into the weaver's door, twist into one rope that climbs and unfurls a woven gold banner;
# the banner lifts into the sky, camera tilts up after it, the coin-sun sets, dusk -> night, stars wheel (centuries).
# Film burn 865-870 is added in post. Render: FA=.. FB=.. RES=100 SPP=16 OUT=frames/ sh b5.sh scene06.py
import sys, os, math, random
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit30 as K
import adkit as A
import scene03_05 as E

sc, cam, cam_d = A.setup('06'); sc.frame_start = 751; sc.frame_end = 867
random.seed(606)
P = E.build(sc)
coin = E.camera_and_lights(sc, cam, cam_d, P)
hz, upv = E.hz, E.upv
door = Vector(P['door_pt'])
UP = upv(door.x, door.y)
B5 = bpy.app.version >= (5, 0, 0)
def gold_thread_mat(nm, glow):
    m_ = bpy.data.materials.new(nm); m_.use_nodes = True; b_ = m_.node_tree.nodes['Principled BSDF']
    b_.inputs['Base Color'].default_value = (1.0, 0.66, 0.26, 1); b_.inputs['Metallic'].default_value = 1.0; b_.inputs['Roughness'].default_value = 0.32
    b_.inputs['Emission Color'].default_value = (1.0, 0.55, 0.15, 1); b_.inputs['Emission Strength'].default_value = glow
    return m_

# ---------- the readers' threads stay; they vanish once the cloth flies ----------
for th in P['threads']:
    th.hide_render = False; th.keyframe_insert('hide_render', frame=815); th.hide_render = True; th.keyframe_insert('hide_render', frame=816)
th_m = bpy.data.materials.get('thread')
# ---------- cloth in the sky above the shop; every thread climbs from the door into its bottom edge ----------
camp = Vector((2.6, -15.0, hz(2.6, -15.0) + 12.5))
BW, BH = 9.0, 5.6
# a giant upright LOOM stands in the street in front of the weaver's door: the readers' threads become its warp,
# a shuttle flies across and the gold cloth grows row by row up the frame (reads as 'weaving' at a glance)
LB = door + Vector((2.2, 3.5, 0)); LB.z = hz(LB.x, LB.y)
CLOTH0 = 0.9
CC = LB + UP * (CLOTH0 + BH / 2)
dirc = (camp - CC).normalized(); dirc = (dirc - UP * dirc.dot(UP) * 0.85).normalized()   # loom stands nearly upright
qc = dirc.to_track_quat('Z', 'Y')
xa = qc @ Vector((1, 0, 0)); ya = qc @ Vector((0, 1, 0))
TOPB = CC + ya * (BH / 2 + 0.9)          # warp beam
wood_m = bpy.data.materials.new('loomwood'); wood_m.use_nodes = True
_b = wood_m.node_tree.nodes['Principled BSDF']; _b.inputs['Base Color'].default_value = (0.11, 0.055, 0.025, 1); _b.inputs['Roughness'].default_value = 0.7
def beam(p0, p1, r, mat, nm='loom'):
    d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=16)
    o = bpy.context.active_object; o.name = nm; o.location = (p0 + p1) / 2; o.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler()
    o.data.materials.append(mat); return o
loom = []
for sx in (-1, 1):
    base = LB + xa * (sx * (BW / 2 + 0.45))
    loom.append(beam(base - dirc * 0.6, base + ya * (BH + 2.4) - dirc * 0.6 + UP * 0.0, 0.2, wood_m))
    loom.append(beam(base + dirc * 0.9, base + ya * (BH + 1.6) - dirc * 0.55, 0.12, wood_m))    # raking brace
for hgt, rr in ((CLOTH0 - 0.15, 0.22), (BH + CLOTH0 + 0.9, 0.2), (BH + 2.2, 0.16)):
    c0 = CC + ya * (hgt - CLOTH0 - BH / 2) - dirc * 0.45
    loom.append(beam(c0 - xa * (BW / 2 + 0.7), c0 + xa * (BW / 2 + 0.7), rr, wood_m))
# the loom rises out of the street after the join (it is not in frame 750)
lroot = bpy.data.objects.new('loomroot', None); sc.collection.objects.link(lroot); lroot.location = LB
for o in loom:
    mw = o.matrix_world.copy(); o.parent = lroot; o.matrix_parent_inverse = lroot.matrix_world.inverted(); o.matrix_world = mw
lroot.scale = (1, 1, 0.001); lroot.keyframe_insert('scale', frame=752); lroot.scale = (1, 1, 1); lroot.keyframe_insert('scale', frame=766)
# the Egypt threads calm from neon to fine gold after the join (no white flare at the door)
for n in th_m.node_tree.nodes:
    if n.type == 'EMISSION': K.keyv(n.inputs['Strength'], [(751, n.inputs['Strength'].default_value), (770, float(os.environ.get('THREND', '0.9')))])
# warp: 72 fine gold strands from the warp beam down to the cloth beam (appear as the readers' threads arrive)
warps = []
warp_m = gold_thread_mat('warp', float(os.environ.get('WARPGLOW', '0.25')))
for i in range(72):
    u = (i + 0.5) / 72 - 0.5
    p0 = TOPB + xa * (u * BW * 0.96) - dirc * 0.42; p1 = CC - ya * (BH / 2) + xa * (u * BW * 0.96) - dirc * 0.42
    o = beam(p0, p1, 0.007, warp_m, 'warp'); o.pass_index = 1; o.visible_shadow = False
    f0 = 760 + int(abs(u) * 14)
    o.scale = (1, 1, 0.001); o.keyframe_insert('scale', frame=f0); o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=f0 + 8)
    o.keyframe_insert('hide_render', frame=811); o.hide_render = True; o.keyframe_insert('hide_render', frame=812)
    warps.append(o)
up_m = gold_thread_mat('upthread', float(os.environ.get('UPGLOW', '0.6')))
NT = max(12, len(P['threads']))
ups = []
for i in range(NT):
    u = (i + 0.5) / NT - 0.5
    end = TOPB + xa * (u * BW * 0.92) - dirc * 0.42
    c = bpy.data.curves.new('up%d' % i, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 0.008; c.bevel_resolution = 2
    sp = c.splines.new('POLY'); n = 30; sp.points.add(n - 1)
    mid = (door + end) / 2 + UP * 3.0 + xa * (u * 1.5)
    for k in range(n):
        t = k / (n - 1); p = (1 - t) ** 2 * door + 2 * (1 - t) * t * mid + t * t * end
        sp.points[k].co = (*p, 1)
    o = bpy.data.objects.new('upthread', c); sc.collection.objects.link(o); c.materials.append(up_m); o.pass_index = 1; o.visible_shadow = False
    c.bevel_factor_mapping_end = 'SPLINE'
    f0 = 752 + int(abs(u) * 18) + random.randint(0, 4)
    c.bevel_factor_end = 0.0; c.keyframe_insert('bevel_factor_end', frame=f0); c.bevel_factor_end = 1.0; c.keyframe_insert('bevel_factor_end', frame=f0 + 18)
    o.hide_render = True; o.keyframe_insert('hide_render', frame=f0 - 1); o.hide_render = False; o.keyframe_insert('hide_render', frame=f0)
    o.keyframe_insert('hide_render', frame=815); o.hide_render = True; o.keyframe_insert('hide_render', frame=816)
    ups.append(o)
# ---------- woven gold banner ----------
bpy.ops.mesh.primitive_plane_add(size=1); bn = bpy.context.active_object
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=30); bpy.ops.object.mode_set(mode='OBJECT')
wv = bn.modifiers.new('wave', 'WAVE'); wv.height = 0.12; wv.width = 1.4; wv.speed = 0.06
m, nt, out = K.node_mat('banner')
tc = nt.nodes.new('ShaderNodeTexCoord')
def lnk(a, b): nt.links.new(a, b)
mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (70, 46, 1); lnk(tc.outputs['UV'], mp.inputs['Vector'])
chk = nt.nodes.new('ShaderNodeTexChecker'); chk.inputs['Scale'].default_value = 1.0; lnk(mp.outputs[0], chk.inputs['Vector'])
chk.inputs['Color1'].default_value = (1, 1, 1, 1); chk.inputs['Color2'].default_value = (0.55, 0.55, 0.55, 1)
sep = nt.nodes.new('ShaderNodeSeparateXYZ'); lnk(tc.outputs['UV'], sep.inputs[0])
def pp(sock):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = 'PINGPONG'; n.inputs[1].default_value = 0.5; lnk(sock, n.inputs[0]); return n.outputs[0]
mn = nt.nodes.new('ShaderNodeMath'); mn.operation = 'MINIMUM'; lnk(pp(sep.outputs['X']), mn.inputs[0]); lnk(pp(sep.outputs['Y']), mn.inputs[1])
# border bands (two dark lines) + woven diamond motifs in the middle field
bd = nt.nodes.new('ShaderNodeMath'); bd.operation = 'PINGPONG'; bd.inputs[1].default_value = 0.03; lnk(mn.outputs[0], bd.inputs[0])
bdm = nt.nodes.new('ShaderNodeMapRange'); bdm.inputs['From Min'].default_value = 0.004; bdm.inputs['From Max'].default_value = 0.01
bdm.inputs['To Min'].default_value = 0.3; lnk(bd.outputs[0], bdm.inputs['Value'])
inner = nt.nodes.new('ShaderNodeMath'); inner.operation = 'GREATER_THAN'; inner.inputs[1].default_value = 0.12; lnk(mn.outputs[0], inner.inputs[0])
bdsel = nt.nodes.new('ShaderNodeMix'); bdsel.data_type = 'FLOAT'; lnk(inner.outputs[0], bdsel.inputs[0])
lnk(bdm.outputs[0], bdsel.inputs[2]); bdsel.inputs[3].default_value = 1.0
mp2 = nt.nodes.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (6, 4, 1); mp2.inputs['Rotation'].default_value = (0, 0, 0.785)
lnk(tc.outputs['UV'], mp2.inputs['Vector'])
vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.distance = 'MANHATTAN'; vo.inputs['Randomness'].default_value = 0.0; lnk(mp2.outputs[0], vo.inputs['Vector'])
vm = nt.nodes.new('ShaderNodeMapRange'); vm.inputs['From Min'].default_value = 0.34; vm.inputs['From Max'].default_value = 0.38
vm.inputs['To Min'].default_value = 1.0; vm.inputs['To Max'].default_value = 0.45; lnk(vo.outputs['Distance'], vm.inputs['Value'])
vm2 = nt.nodes.new('ShaderNodeMix'); vm2.data_type = 'FLOAT'; lnk(inner.outputs[0], vm2.inputs[0]); vm2.inputs[2].default_value = 1.0; lnk(vm.outputs[0], vm2.inputs[3])
m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; lnk(chk.outputs['Fac'], m1.inputs[0]); m1.inputs[1].default_value = 0.35
m1b = nt.nodes.new('ShaderNodeMath'); m1b.operation = 'ADD'; lnk(m1.outputs[0], m1b.inputs[0]); m1b.inputs[1].default_value = 0.65
m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; lnk(m1b.outputs[0], m2.inputs[0]); lnk(bdsel.outputs[0], m2.inputs[1])
m3 = nt.nodes.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'; lnk(m2.outputs[0], m3.inputs[0]); lnk(vm2.outputs[0], m3.inputs[1])
cr = nt.nodes.new('ShaderNodeValToRGB'); lnk(m3.outputs[0], cr.inputs[0])
cr.color_ramp.elements[0].position = 0.42; cr.color_ramp.elements[0].color = (0.30, 0.035, 0.02, 1)
e_ = cr.color_ramp.elements.new(0.55); e_.color = (0.42, 0.06, 0.03, 1)
cr.color_ramp.elements[1].position = 0.95; cr.color_ramp.elements[1].color = (1.0, 0.64, 0.2, 1)
cim = nt.nodes.new('ShaderNodeTexImage'); cim.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex', 'cloth_egypt.png'))
lnk(tc.outputs['UV'], cim.inputs['Vector'])
cgam = nt.nodes.new('ShaderNodeGamma'); cgam.inputs['Gamma'].default_value = 1.0; lnk(cim.outputs['Color'], cgam.inputs['Color'])
b = nt.nodes.new('ShaderNodeBsdfPrincipled'); lnk(cgam.outputs[0], b.inputs['Base Color'])
b.inputs['Metallic'].default_value = 0.0; b.inputs['Roughness'].default_value = 0.75
b.inputs['Sheen Weight'].default_value = 0.6
bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; lnk(cim.outputs['Color'], bp.inputs['Height']); lnk(bp.outputs['Normal'], b.inputs['Normal'])
e = nt.nodes.new('ShaderNodeEmission'); lnk(cgam.outputs[0], e.inputs['Color']); e.inputs['Strength'].default_value = 0.08
ad = nt.nodes.new('ShaderNodeAddShader'); lnk(b.outputs[0], ad.inputs[0]); lnk(e.outputs[0], ad.inputs[1])
rv = nt.nodes.new('ShaderNodeValue'); K.keyv(rv.outputs[0], [(770, -0.02), (808, 1.03)])
dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'SUBTRACT'; lnk(rv.outputs[0], dv.inputs[0]); lnk(sep.outputs['Y'], dv.inputs[1])
vis = nt.nodes.new('ShaderNodeMath'); vis.operation = 'GREATER_THAN'; vis.inputs[1].default_value = 0.0; lnk(dv.outputs[0], vis.inputs[0])
edge = nt.nodes.new('ShaderNodeMapRange'); edge.inputs['From Min'].default_value = 0.0; edge.inputs['From Max'].default_value = 0.012
edge.inputs['To Min'].default_value = 1.2; edge.inputs['To Max'].default_value = 0.0; lnk(dv.outputs[0], edge.inputs['Value'])
ee = nt.nodes.new('ShaderNodeEmission'); ee.inputs['Color'].default_value = (1.0, 0.68, 0.25, 1); lnk(edge.outputs[0], ee.inputs['Strength'])
ad2 = nt.nodes.new('ShaderNodeAddShader'); lnk(ad.outputs[0], ad2.inputs[0]); lnk(ee.outputs[0], ad2.inputs[1])
tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mxs = nt.nodes.new('ShaderNodeMixShader'); lnk(vis.outputs[0], mxs.inputs[0])
lnk(tr.outputs[0], mxs.inputs[1]); lnk(ad2.outputs[0], mxs.inputs[2]); lnk(mxs.outputs[0], out.inputs[0])
bn.data.materials.append(m); bn.pass_index = 1; bn.visible_shadow = False
bn.rotation_euler = qc.to_euler()
bpy.ops.mesh.primitive_cube_add(size=1); sh = bpy.context.active_object; sh.name = 'shuttle'
sh.scale = (1.3, 0.22, 0.2); sh.rotation_euler = qc.to_euler(); sh.data.materials.append(wood_m)
bv = sh.modifiers.new('bev', 'BEVEL'); bv.width = 0.07; bv.segments = 3
NP = 12
for k in range(NP + 1):
    f = 770 + (808 - 770) * k / NP; r_ = min(1.0, (f - 770) / 38.0)
    sh.location = CC - ya * (BH / 2) + ya * (BH * r_) + xa * ((-1) ** k * (BW / 2 + 0.3)) + dirc * 0.25
    sh.keyframe_insert('location', frame=int(round(f)))
bt = beam(Vector((0, 0, 0)) - xa * (BW / 2 + 0.6), xa * (BW / 2 + 0.6), 0.09, wood_m, 'beater')
for f in range(770, 812, 2):
    r_ = min(1.0, (f - 770) / 38.0); bt.location = CC - ya * (BH / 2) + ya * (BH * r_ + 0.05) + dirc * 0.12; bt.keyframe_insert('location', frame=f)
bt.hide_render = True; bt.keyframe_insert('hide_render', frame=769); bt.hide_render = False; bt.keyframe_insert('hide_render', frame=770)
bt.keyframe_insert('hide_render', frame=810); bt.hide_render = True; bt.keyframe_insert('hide_render', frame=811)
sh.hide_render = True; sh.keyframe_insert('hide_render', frame=769); sh.hide_render = False; sh.keyframe_insert('hide_render', frame=770)
sh.keyframe_insert('hide_render', frame=810); sh.hide_render = True; sh.keyframe_insert('hide_render', frame=811)
top = CC
for f, loc in ((812, CC), (840, CC + Vector((0, 14, 24))), (867, CC + Vector((0, 34, 66)))):
    bn.location = loc; bn.keyframe_insert('location', frame=f)
bn.scale = (BW, BH, 1)
bn.hide_render = True; bn.keyframe_insert('hide_render', frame=769); bn.hide_render = False; bn.keyframe_insert('hide_render', frame=770)
# banner light on the street while it's low
bl = bpy.data.lights.new('bannerlight', 'POINT'); bl.energy = 0.0; bl.color = (1.0, 0.6, 0.2); bl.shadow_soft_size = 1.5
blo = bpy.data.objects.new('bannerlight', bl); sc.collection.objects.link(blo); blo.parent = bn
blo.location = (0, 0, 0.3); blo.visible_camera = False
for f, en in ((770, 0.0), (800, 120.0), (830, 40.0), (850, 0.0)):
    bl.energy = en; bl.keyframe_insert('energy', frame=f)

# ---------- time-lapse: sun sets, dusk -> night, stars wheel ----------
c0 = coin.location.copy()
for f, dz in ((790, 0.0), (850, -260.0)):
    coin.location = c0 + Vector((0, 0, dz)); coin.keyframe_insert('location', frame=f)
for ob in sc.objects:
    if ob.type == 'LIGHT' and ob.name.startswith('key'):
        ob.data.energy = ob.data.energy; ob.data.keyframe_insert('energy', frame=790); ob.data.energy = 0.05; ob.data.keyframe_insert('energy', frame=845)
DUST = dict(grad=[(0.70, 0.40, 0.17), (0.30, 0.17, 0.11), (0.05, 0.05, 0.09)], glow=(1.0, 0.5, 0.16), stars=0.0)
NIGHT2 = dict(grad=[(0.05, 0.03, 0.03), (0.015, 0.016, 0.04), (0.002, 0.003, 0.014)], glow=(0.10, 0.04, 0.015), stars=3.0)
w, _ = A.sky(sc, (0, 1, 0.06), [(790, DUST), (850, NIGHT2)], glow_pow=22.0, clouds=0.12, cloud_col=(0.05, 0.06, 0.11), nf=900)
wn = w.node_tree
for n in wn.nodes:   # soft horizon band
    if n.bl_idname == 'ShaderNodeMapRange' and abs(n.inputs['From Max'].default_value - 0.10) < 1e-4: n.inputs['From Max'].default_value = 0.28
vor = [n for n in wn.nodes if n.bl_idname == 'ShaderNodeTexVoronoi'][0]
tcw = [n for n in wn.nodes if n.bl_idname == 'ShaderNodeTexCoord'][0]
vr = wn.nodes.new('ShaderNodeVectorRotate'); vr.rotation_type = 'AXIS_ANGLE'; vr.inputs['Axis'].default_value = (0, 0.5, 0.86)
wn.links.new(tcw.outputs['Generated'], vr.inputs['Vector']); wn.links.new(vr.outputs[0], vor.inputs['Vector'])
K.keyv(vr.inputs['Angle'], [(800, 0.0), (822, 0.12), (850, 1.4), (867, 2.6)])
ls = [n for n in wn.nodes if n.type == 'MATH' and n.operation == 'MULTIPLY_ADD'][-1]
K.keyv(ls.inputs[1], [(751, 0.9), (850, 0.95)]); K.keyv(ls.inputs[2], [(751, 0.1), (850, 0.05)])

# ---------- camera: continue from frame 750, tilt up after the banner ----------
tgt = bpy.data.objects['camtarget']
def G(x, y, h): return Vector((x, y, hz(x, y) + h))
keys = [
    (751, G(2.6, -15.0, 12.5), G(-1.8, 3.0, 0.4)),
    (772, G(2.8, -16.5, 10.5), door + UP * 3.0),
    (790, G(1.4, -12.5, 6.4), CC - UP * 0.6),
    (806, G(1.2, -11.5, 6.0), CC - UP * 0.3),
    (816, G(1.6, -12.5, 6.2), CC + UP * 0.5),
    (840, G(2.8, -17.8, 6.5), CC + Vector((0, 14, 24))),
    (867, G(2.6, -17.5, 6.0), CC + Vector((0, 34, 68))),
]
for fr, c, t in keys:
    cam.location = c; cam.keyframe_insert('location', frame=fr)
    tgt.location = t; tgt.keyframe_insert('location', frame=fr)
for ob in (cam, tgt):
    for fc in E._fcs(ob):
        for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
cam_d.dof.focus_object = None
K.keyv  # focus: door then banner
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 2.8
for f, dd in ((751, 19.0), (780, 20.0), (790, (G(1.4, -12.5, 6.4) - CC).length), (806, (G(1.2, -11.5, 6.0) - CC).length), (840, 45.0), (867, 90.0)):
    cam_d.dof.focus_distance = dd; cam_d.dof.keyframe_insert('focus_distance', frame=f)

# ---------- finish (same haze as scene 05, darkening to night) ----------
nr = os.environ.get('NORENDER'); os.environ['NORENDER'] = '1'
A.finish(sc, haze=0.85, haze_col=A.HAZE_DUSK, mist_start=6, mist_depth=90, glow_thr=0.8, glow_mix=-0.55)
if nr is None: del os.environ['NORENDER']
ct = sc.compositing_node_group if B5 else sc.node_tree
HZK = [(751, (0.52, 0.28, 0.12, 1)), (800, (0.40, 0.22, 0.12, 1)), (850, (0.03, 0.03, 0.06, 1))]
for n in ct.nodes:
    if B5 and n.bl_idname == 'ShaderNodeMix' and abs(n.inputs[7].default_value[0] - A.HAZE_DUSK[0]) < 1e-3:
        K.keyv(n.inputs[7], HZK)
    if (not B5) and n.bl_idname == 'CompositorNodeMixRGB' and abs(n.inputs[2].default_value[0] - A.HAZE_DUSK[0]) < 1e-3:
        K.keyv(n.inputs[2], HZK)
    if n.bl_idname in ('ShaderNodeMath', 'CompositorNodeMath') and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - 0.85) < 1e-4:
        K.keyv(n.inputs[1], [(751, float(os.environ.get('HAZE', '0.72'))), (850, 0.4)])
ms = sc.world.mist_settings
for fr, st_, dp in ((751, 6.0, 70.0), (850, 10.0, 120.0)):
    ms.start = st_; ms.depth = dp; ms.keyframe_insert('start', frame=fr); ms.keyframe_insert('depth', frame=fr)
K.render(sc, os.environ.get('OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'frames', '')))
