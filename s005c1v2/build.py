# S005 Buddha Boy chunk 1 v2, built to chunk01-beat-sheet (30 fps).
# blender --background --factory-startup --python build.py -- MODE [start end]
# MODE: stills | anim (frames start..end -> mp4 with voice)
import bpy, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
VOICE = os.path.join(ROOT, 'audio', 'voice-take1.mp3')
A = lambda f: os.path.join(HERE, f)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['stills']
MODE = argv[0]
FPS = 30
END = 300

sc = bpy.data.scenes.new('C1v2')
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, END
sc.view_settings.view_transform = 'Standard'
try: sc.eevee.taa_render_samples = 16
except Exception: pass
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.6
w = bpy.data.worlds.new('W'); w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1); sc.world = w
coll = sc.collection
if bpy.context.window: bpy.context.window.scene = sc

def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    try: return list(ad.action.fcurves)
    except Exception:
        return [fc for l in ad.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]

def interp(idb, kind, path=None):
    for fc in fcurves(idb):
        if path and fc.data_path != path: continue
        for k in fc.keyframe_points: k.interpolation = kind

def img(f): return bpy.data.images.load(A(f), check_existing=True)

def mat(name, image=None, mode='over', color=(1, 1, 1), strength=1.0, grain=0.10, window=False, tint=None, sat=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    try: m.surface_render_method = 'BLENDED'
    except Exception: m.blend_method = 'BLEND'
    m.use_backface_culling = False
    N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); tr = N.new('ShaderNodeBsdfTransparent')
    op = N.new('ShaderNodeValue'); op.name = 'OP'; op.outputs[0].default_value = 1
    if image:
        tx = N.new('ShaderNodeTexImage'); tx.image = img(image); tx.extension = 'CLIP'
        if window:
            tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Window'], tx.inputs['Vector'])
        col, alpha = tx.outputs['Color'], tx.outputs['Alpha']
    else:
        rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = (*color, 1); col, alpha = rgb.outputs[0], None
    if sat is not None:
        hs = N.new('ShaderNodeHueSaturation'); hs.name = 'SAT'; hs.inputs['Saturation'].default_value = sat
        L.new(col, hs.inputs['Color']); col = hs.outputs['Color']
    if tint is not None:
        mt = N.new('ShaderNodeMix'); mt.data_type = 'RGBA'; mt.blend_type = 'MULTIPLY'; mt.inputs['Factor'].default_value = 1
        L.new(col, mt.inputs[6]); mt.inputs[7].default_value = (*tint, 1); col = mt.outputs[2]
    if grain:
        tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'
        nz.inputs['Scale'].default_value = 900; nz.inputs['Detail'].default_value = 1
        L.new(tc.outputs['Window'], nz.inputs['Vector'])
        d = nz.inputs['W'].driver_add('default_value'); d.driver.expression = 'frame*1.37'
        mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7
        mr.inputs['To Min'].default_value = 1 - grain; mr.inputs['To Max'].default_value = 1 + grain
        L.new(nz.outputs['Fac'], mr.inputs['Value'])
        mu = N.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs['Factor'].default_value = 1
        L.new(col, mu.inputs[6]); L.new(mr.outputs[0], mu.inputs[7]); col = mu.outputs[2]
    L.new(col, em.inputs['Color'])
    if mode == 'add':
        mv = N.new('ShaderNodeMath'); mv.operation = 'MULTIPLY'; mv.inputs[0].default_value = strength
        L.new(op.outputs[0], mv.inputs[1]); L.new(mv.outputs[0], em.inputs['Strength'])
        ad = N.new('ShaderNodeAddShader'); L.new(tr.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1])
        L.new(ad.outputs[0], out.inputs['Surface'])
    else:
        em.inputs['Strength'].default_value = strength
        mx = N.new('ShaderNodeMixShader')
        if alpha is not None:
            ma = N.new('ShaderNodeMath'); ma.operation = 'MULTIPLY'
            L.new(alpha, ma.inputs[0]); L.new(op.outputs[0], ma.inputs[1]); L.new(ma.outputs[0], mx.inputs['Fac'])
        else:
            L.new(op.outputs[0], mx.inputs['Fac'])
        L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
    return m

def op(m, f, v):
    s = m.node_tree.nodes['OP'].outputs[0]; s.default_value = v; s.keyframe_insert('default_value', frame=f)

def plane(name, w_, h_, m, loc, parent=None, cam=False, pivot=(.5, .5), rot=0):
    me = bpy.data.meshes.new(name); px, py = pivot
    x0, x1, y0, y1 = -px * w_, (1 - px) * w_, -py * h_, (1 - py) * h_
    vs = [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)] if cam else [(x0, 0, y0), (x1, 0, y0), (x1, 0, y1), (x0, 0, y1)]
    me.from_pydata(vs, [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    me.materials.append(m); ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    if parent: ob.parent = parent
    ob.location = loc
    return ob

def ip(name, f, width, loc, **kw):
    i = img(f); asp = i.size[1] / i.size[0]
    mk = {k: kw.pop(k) for k in list(kw) if k in ('mode', 'strength', 'grain', 'window', 'tint', 'sat')}
    m = mat('M_' + name, f, **mk)
    return plane(name, width, width * asp, m, loc, **kw), m

def vis(ob, spans):
    ob.hide_render = True; ob.keyframe_insert('hide_render', frame=0)
    for s, e in spans:
        ob.hide_render = False; ob.keyframe_insert('hide_render', frame=s)
        ob.hide_render = True; ob.keyframe_insert('hide_render', frame=e + 1)
    interp(ob, 'CONSTANT', 'hide_render')

def kloc(ob, f, **xyz):
    for ax, v in xyz.items():
        i = 'xyz'.index(ax); ob.location[i] = v; ob.keyframe_insert('location', index=i, frame=f)

def camera(name):
    cd = bpy.data.cameras.new(name); cd.lens = 35; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36
    cd.clip_start = .02; cd.clip_end = 500; cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.2
    co = bpy.data.objects.new(name, cd); coll.objects.link(co); return co, cd

def K(cam, cd, f, loc, roll=0, tilt=0, foc=None):
    cam.location = loc; cam.keyframe_insert('location', frame=f)
    cam.rotation_euler = (math.radians(90 + tilt), math.radians(roll), 0); cam.keyframe_insert('rotation_euler', frame=f)
    if foc is not None:
        cd.dof.focus_distance = foc; cd.dof.keyframe_insert('focus_distance', frame=f)

# ===================== STAGE A + B (z = 0): crowd, dive, the boy =====================
CA, cdA = camera('CamA')
ip('clearing', '02.png', 30.0, (0, 42, 7.0))
farC, _ = ip('farcrowd', '03.png', 22.0, (0, 24, -3.6))
nearC, _ = ip('nearcrowd', '04.png', 8.4, (0, 9.5, -2.7))
hands, _ = ip('hands', '05.png', 3.4, (0, 3.6, -1.25))
openL, _ = ip('openhands', '01.png', 1.5, (0.05, 0.75, -0.05))
tree, mTree = ip('tree', '06.png', 1.56, (0, 13.0, 0.0), grain=0.06)
# strip on the boy's chest (boy face ~ (0.515, 0.502) of image 06; chest ~0.575)
TX, TZ = (0.515 - .5) * 1.56, (.5 - .575) * 2.772
stripN, mSN = ip('stripN', 'strip_next.png', 0.42, (TX, 12.97, TZ))
glow, mG = ip('glow', 'glow.png', 0.55, (TX, 12.985, (.5 - .50) * 2.772 + 0.02), mode='add', strength=1.6, grain=0)
vis(tree, [(30, 138)]); vis(glow, [(80, 138)]); vis(stripN, [(80, 138)])
op(mTree, 1, 0); op(mTree, 38, 0); op(mTree, 50, 1)
op(mG, 80, 0); op(mG, 83, 1.4); op(mG, 95, 0.55); op(mG, 138, 0.5)
# strip slap: scale 1.3 -> 1.0 -> .97 -> 1.0, rot 30 deg -> 0 (on 2s)
for f, s, r, dx in [(80, 1.35, 28, .35), (82, 1.05, 6, .03), (84, .96, -2, 0), (86, 1.0, 0, 0)]:
    stripN.scale = (s, s, s); stripN.keyframe_insert('scale', frame=f)
    stripN.rotation_euler = (0, math.radians(r), 0); stripN.keyframe_insert('rotation_euler', frame=f)
    kloc(stripN, f, x=TX + dx)
interp(stripN, 'CONSTANT')
# opening layer sinks out of frame while the camera pulls back
kloc(openL, 1, z=-0.05); kloc(openL, 27, z=-1.6)
# police: boots + light sweep (beat 3)
boots, _ = ip('boots', '08.png', 1.1, (-1.4, 11.2, -0.55))
kloc(boots, 103, x=-1.6); kloc(boots, 125, x=-0.55); kloc(boots, 138, x=-0.45)
vis(boots, [(100, 138)])
red, mR = ip('red', 'glow-red.png', 2.4, (-0.9, 12.5, 0.2), mode='add', strength=1.3, grain=0)
blu, mB = ip('blue', 'glow-blue.png', 2.4, (0.9, 12.5, 0.2), mode='add', strength=1.3, grain=0)
for m in (mR, mB): op(m, 1, 0); op(m, 102, 0)
for i, f in enumerate(range(104, 176, 7)):
    op(mR, f, 1.0 if i % 2 == 0 else .25); op(mB, f, .25 if i % 2 == 0 else 1.0)
kloc(red, 102, x=-1.5); kloc(red, 175, x=-0.5)
# J2 swap at f139: arrest image (stand-in until prompt 16 arrives), B&W, strip ARRESTED
ARREST = 'arrest.png' if os.path.exists(A('arrest.png')) else 'real-stand-in-arrest.png'
arr, mArr = ip('arrest', ARREST, 2.6, (TX - 0.10, 12.96, TZ + 0.32), sat=0.0, grain=0.12)
stripA, _ = ip('stripA', 'strip_arrested.png', 0.42, (TX, 12.95, TZ))
vis(arr, [(139, 180)]); vis(stripA, [(139, 180)])
vis(red, [(100, 180)]); vis(blu, [(100, 180)])
# camera A path
K(CA, cdA, 1, (-0.18, 0.25, 0.02), roll=-12, foc=0.5)
K(CA, cdA, 27, (0.0, -1.6, 0.25), roll=0, foc=12.0)
K(CA, cdA, 31, (0.0, -1.5, 0.25), foc=12.0)
K(CA, cdA, 45, (0.0, 3.4, -0.05), foc=8.0)
K(CA, cdA, 57, (TX * .5, 10.6, -0.02), roll=4, foc=2.4)
K(CA, cdA, 69, (TX * .5, 10.7, -0.03), roll=0, foc=2.3)
K(CA, cdA, 101, (TX, 11.45, -0.06), foc=1.55)
K(CA, cdA, 137, (TX, 11.55, -0.06), foc=1.45)
K(CA, cdA, 140, (TX, 11.75, -0.06), foc=1.25)
K(CA, cdA, 176, (TX, 11.85, -0.06), foc=1.15)
# handheld shake 102-176
for f in range(102, 177, 4):
    j = ((f * 7919) % 13 - 6) / 6.0
    CA.rotation_euler[1] = math.radians(0.35 * j); CA.keyframe_insert('rotation_euler', index=1, frame=f)
# red flash 138-141 (camera child)
fl = plane('flash', 3, 5, mat('M_fl', None, 'add', color=(1, .06, .03), grain=0), (0, 0, -.3), parent=CA, cam=True)
mF = bpy.data.materials['M_fl']
for f, v in [(1, 0), (137, 0), (138, .7), (139, 2.4), (140, 1.3), (141, .2), (143, 0)]: op(mF, f, v)
interp(mF.node_tree, 'LINEAR')
# J3: paper card rises (camera child) carrying small 2005
paperA, _ = ip('paperA', '10.png', 0.78, (0, -1.4, -1.0), parent=CA, cam=True)
fontp = r'C:\Windows\Fonts\impact.ttf'
def year_text(name, parent):
    tc = bpy.data.curves.new(name, 'FONT')
    if os.path.exists(fontp): tc.font = bpy.data.fonts.load(fontp, check_existing=True)
    tc.body = '2005'; tc.align_x = 'CENTER'; tc.align_y = 'CENTER'; tc.size = 0.075
    tc.materials.append(mat('M_' + name, None, color=(.015, .014, .012), grain=.2))
    t = bpy.data.objects.new(name, tc); coll.objects.link(t); t.parent = parent; return t
yA = year_text('yA', paperA); yA.location = (0, -0.22, 0.002)
kloc(paperA, 166, y=-1.45); kloc(paperA, 176, y=0.0)
vis(paperA, [(160, 177)]); vis(yA, [(160, 177)])

# ===================== STAGE C (z = 100): paper, 2005, map, circle =====================
ZC = 100.0
CC, cdC = camera('CamC'); cdC.dof.focus_distance = 1.0; cdC.dof.aperture_fstop = 8
for i in range(3):
    ip('paperC%d' % i, '10.png', 0.78, (0, 1.0, ZC - i * 1.16))
yC = year_text('yC', None); yC.location = (0, 0.998, ZC - 0.22); yC.rotation_euler = (math.radians(90), 0, 0)
# 2005 drifts up on the paper all the time (on 2s)
for f in range(177, 240, 2):
    yC.location.z = ZC - 0.22 + (f - 177) * 0.0022; yC.keyframe_insert('location', index=2, frame=f)
interp(yC, 'CONSTANT')
# strobe 182-184
st = plane('strobe', 3, 5, mat('M_st', None, color=(.1, .85, .95), grain=0), (0, 0, -.25), parent=CC, cam=True)
mSt = bpy.data.materials['M_st']; op(mSt, 1, .55); vis(st, [(182, 183)])
bk = plane('strobeB', 3, 5, mat('M_bk', None, color=(0, 0, 0), grain=0), (0, 0, -.25), parent=CC, cam=True)
vis(bk, [(184, 184)])
# map card taped below
MAPZ = ZC - 1.25
mapc, _ = ip('map', 'map.png', 0.66, (0, 0.996, MAPZ), grain=.08)
# circle around Bara (map px 828,704 of 1400x1000)
CX, CZ = (828 / 1400 - .5) * 0.66, MAPZ + (.5 - 704 / 1000) * 0.4714
cu = bpy.data.curves.new('circ', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0028
sp = cu.splines.new('POLY'); n = 64; sp.points.add(n)
for i in range(n + 1):
    a = 2 * math.pi * i / n * 1.08 + 0.4; r = 0.062 * (1 + 0.06 * math.sin(3 * a))
    sp.points[i].co = (math.cos(a) * r * 1.25, 0, math.sin(a) * r, 1)
cu.materials.append(mat('M_ink', None, color=(.78, .06, .05), grain=.15))
circ = bpy.data.objects.new('circ', cu); coll.objects.link(circ); circ.location = (CX, 0.993, CZ)
cu.bevel_factor_end = 0; cu.keyframe_insert('bevel_factor_end', frame=236)
cu.bevel_factor_end = 1; cu.keyframe_insert('bevel_factor_end', frame=248)
# marker hand follows the drawing tip
hand, _ = ip('hand', '11.png', 0.42, (0, 0.985, 0), pivot=(0.26, 0.66))
for f in range(230, 254):
    t = min(max((f - 236) / 12, 0), 1); a = 2 * math.pi * t * 1.08 + 0.4
    hand.location = (CX + math.cos(a) * 0.0775, 0.985, CZ + math.sin(a) * 0.062); hand.keyframe_insert('location', frame=f)
kloc(hand, 230, x=CX + .5, z=CZ - .3); kloc(hand, 258, x=CX + .45, z=CZ - .35)
vis(hand, [(230, 258)])
# SOUTHERN NEPAL typed under the circle (letter by letter, on 2s)
mono = r'C:\Windows\Fonts\courbd.ttf'
word = 'SOUTHERN NEPAL'
for i in range(1, len(word) + 1):
    tc = bpy.data.curves.new('sn%d' % i, 'FONT'); tc.body = word[:i]; tc.size = 0.026; tc.align_x = 'LEFT'
    if os.path.exists(mono): tc.font = bpy.data.fonts.load(mono, check_existing=True)
    tc.materials.append(bpy.data.materials['M_ink'])
    t = bpy.data.objects.new('sn%d' % i, tc); coll.objects.link(t)
    t.location = (CX - 0.115, 0.992, CZ - 0.105); t.rotation_euler = (math.radians(90), 0, 0)
    vis(t, [(240 + 2 * (i - 1), 240 + 2 * i - 1)] if i < len(word) else [(240 + 2 * (i - 1), END)])
# camera C path: start = paper full frame; tilt down to map; push to circle
dC = 0.78 / (2 * math.tan(math.atan(18 / 35) * 1) * (9 / 16)) * 0.5 * 2
K(CC, cdC, 177, (0, 1.0 - 1.36, ZC), foc=1.36)
K(CC, cdC, 210, (0, 1.0 - 1.36, ZC - 0.05), foc=1.36)
K(CC, cdC, 232, (0, 1.0 - 1.30, MAPZ), foc=1.30)
K(CC, cdC, 262, (CX * .8, 1.0 - 0.95, CZ + .02), foc=0.95)
K(CC, cdC, 286, (CX, 1.0 - 0.30, CZ), foc=0.30)
# J5 iris: jungle disc (window-mapped) grows out of the circle
disc_m = mat('M_disc', '12.png', window=True, grain=.08)
bpy.ops.mesh.primitive_circle_add(vertices=96, radius=1, fill_type='NGON')
disc = bpy.context.active_object if bpy.context.active_object else None
if disc is None:
    me = bpy.data.meshes.new('disc'); import bmesh
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, radius=1, segments=96); bm.to_mesh(me)
    disc = bpy.data.objects.new('disc', me); coll.objects.link(disc)
else:
    for c in disc.users_collection: c.objects.unlink(disc)
    coll.objects.link(disc)
disc.data.materials.append(disc_m); disc.rotation_euler = (math.radians(90), 0, 0)
disc.location = (CX, 0.991, CZ)
for f, s in [(266, 0.001), (268, 0.07), (286, 0.9)]:
    disc.scale = (s * 1.2, s, 1); disc.keyframe_insert('scale', frame=f)
vis(disc, [(266, END)])
# leaves fly past the lens (camera children)
lv, mLv = ip('leaves', '14.png', 1.0, (0, 0, -0.6), parent=CC, cam=True)
for f, s in [(270, 0.4), (290, 2.4)]:
    lv.scale = (s, s, s); lv.keyframe_insert('scale', frame=f)
op(mLv, 270, 0); op(mLv, 274, 1)
vis(lv, [(270, END)])

# camera switching
sc.camera = CA
for mk_ in list(sc.timeline_markers): sc.timeline_markers.remove(mk_)
m1 = sc.timeline_markers.new('A', frame=1); m1.camera = CA
m2 = sc.timeline_markers.new('C', frame=177); m2.camera = CC
for ob in (CA, CC): interp(ob, 'BEZIER')
for ob in (CA,):
    for fc in fcurves(ob):
        for k in fc.keyframe_points:
            k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'

out = os.path.join(HERE, 'out'); os.makedirs(out, exist_ok=True)
if MODE == 'stills':
    sc.render.image_settings.file_format = 'JPEG'; sc.render.resolution_percentage = 35
    for f in [int(x) for x in (argv[1].split(',') if len(argv) > 1 else '1,14,27,40,45,50,57,70,84,120,139,150,172,190,222,245,262,276,286,296'.split(','))]:
        sc.frame_set(f); sc.render.filepath = os.path.join(out, 'f%03d.jpg' % f)
        bpy.ops.render.render(write_still=True, scene=sc.name)
else:
    s0, s1 = (int(argv[1]), int(argv[2])) if len(argv) > 2 else (1, END)
    sc.frame_start, sc.frame_end = s0, s1
    sc.render.resolution_percentage = int(argv[3]) if len(argv) > 3 else 100
    try: sc.render.image_settings.media_type = 'VIDEO'
    except Exception: pass
    sc.render.image_settings.file_format = 'FFMPEG'
    sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'; sc.render.ffmpeg.constant_rate_factor = 'HIGH'
    sc.render.ffmpeg.audio_codec = 'AAC'
    se = sc.sequence_editor_create(); se.strips.new_sound('voice', VOICE, 1, 1)
    sc.render.filepath = os.path.join(out, 'S005-c1v2-%03d-%03d.mp4' % (s0, s1))
    bpy.ops.render.render(animation=True, scene=sc.name)
