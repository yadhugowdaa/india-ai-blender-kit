# S005 Buddha Boy, chunk 1 (0 - 9.57 s), new-image build.
# Run: blender --background --factory-startup --python build_c1v3.py -- MODE
# MODE = stills (render check frames to stills/) | anim (frames + mp4)
import bpy, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # ...\S005 buddha boy
A = lambda f: os.path.join(HERE, f)
VOICE = os.path.join(ROOT, 'audio', 'voice-take1.mp3')
MUSIC = os.path.join(ROOT, 'audio', 'music-mystic-bowl-drum-90bpm-52s.mp3')
OUTDIR = os.path.join(ROOT, 'renders')
FR = os.path.join(HERE, 'frames')
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['stills']
MODE = args[0]

FPS = 30
def T(s): return int(round(s * FPS)) + 1
END = T(9.57)

# ---------------- scene ----------------
sc = bpy.data.scenes.new('C1v3') if 'C1v3' not in bpy.data.scenes else bpy.data.scenes['C1v3']
bpy.context.window_manager  # noqa
for o in list(sc.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, END
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
try:
    sc.eevee.taa_render_samples = 16
except Exception:
    pass
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
w = bpy.data.worlds.new('W'); w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.012, 0.009, 0.007, 1)
sc.world = w
coll = sc.collection

def key(obj, path, frame, value, idx=None, interp='BEZIER'):
    if idx is None:
        setattr(obj, path, value) if not isinstance(value, (tuple, list)) else setattr(obj, path, value)
        obj.keyframe_insert(path, frame=frame)
    else:
        getattr(obj, path)[idx] = value
        obj.keyframe_insert(path, index=idx, frame=frame)

def set_interp(idb, kind='BEZIER', ease=True):
    ad = idb.animation_data
    if not ad or not ad.action:
        return
    try:
        fcs = ad.action.fcurves
    except Exception:
        fcs = [fc for l in ad.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for k in fc.keyframe_points:
            k.interpolation = kind
            if ease and kind == 'BEZIER':
                k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'

# ---------------- materials ----------------
def img(name):
    p = A(name)
    i = bpy.data.images.load(p, check_existing=True)
    return i

def make_mat(name, image=None, mode='over', color=(0, 0, 0), strength=1.0, grain=0.14):
    m = bpy.data.materials.new(name); m.use_nodes = True
    try:
        m.surface_render_method = 'BLENDED'
    except Exception:
        m.blend_method = 'BLEND'
    m.use_backface_culling = False
    nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial')
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = strength
    tr = N.new('ShaderNodeBsdfTransparent')
    op = N.new('ShaderNodeValue'); op.name = 'OPACITY'; op.outputs[0].default_value = 1.0
    if image is not None:
        tx = N.new('ShaderNodeTexImage'); tx.image = img(image); tx.extension = 'CLIP'
        col = tx.outputs['Color']; alpha = tx.outputs['Alpha']
    else:
        rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = (*color, 1)
        col = rgb.outputs[0]; alpha = None
    # zero-mean film grain multiplied into colour
    if grain > 0:
        tc = N.new('ShaderNodeTexCoord')
        nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'
        nz.inputs['Scale'].default_value = 900.0
        nz.inputs['Detail'].default_value = 1.0
        L.new(tc.outputs['Window'], nz.inputs['Vector'])
        fc = nz.inputs['W'].driver_add('default_value'); fc.driver.expression = 'frame*1.37'
        mr = N.new('ShaderNodeMapRange')
        mr.inputs['To Min'].default_value = 1 - grain; mr.inputs['To Max'].default_value = 1 + grain
        mr.inputs['From Min'].default_value = 0.3; mr.inputs['From Max'].default_value = 0.7
        L.new(nz.outputs['Fac'], mr.inputs['Value'])
        mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
        mul.inputs['Factor'].default_value = 1.0
        L.new(col, mul.inputs[6]); L.new(mr.outputs[0], mul.inputs[7])
        col = mul.outputs[2]
    L.new(col, em.inputs['Color'])
    if mode == 'add':
        # additive: emission scaled by opacity, no alpha cut
        mulv = N.new('ShaderNodeMath'); mulv.operation = 'MULTIPLY'
        mulv.inputs[0].default_value = strength
        L.new(op.outputs[0], mulv.inputs[1]); L.new(mulv.outputs[0], em.inputs['Strength'])
        ad = N.new('ShaderNodeAddShader')
        L.new(tr.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1])
        L.new(ad.outputs[0], out.inputs['Surface'])
    else:
        mx = N.new('ShaderNodeMixShader')
        if alpha is not None:
            ma = N.new('ShaderNodeMath'); ma.operation = 'MULTIPLY'
            L.new(alpha, ma.inputs[0]); L.new(op.outputs[0], ma.inputs[1])
            L.new(ma.outputs[0], mx.inputs['Fac'])
        else:
            L.new(op.outputs[0], mx.inputs['Fac'])
        L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
        L.new(mx.outputs[0], out.inputs['Surface'])
    return m

def opacity(m, frame, v, interp='BEZIER'):
    n = m.node_tree.nodes['OPACITY'].outputs[0]
    n.default_value = v
    n.keyframe_insert('default_value', frame=frame)

# ---------------- geometry ----------------
def plane(name, w_, h_, mat, loc=(0, 0, 0), cam_space=False, parent=None, pivot=(0.5, 0.5)):
    me = bpy.data.meshes.new(name)
    px, py = pivot
    x0, x1 = -px * w_, (1 - px) * w_
    y0, y1 = -py * h_, (1 - py) * h_
    if cam_space:   # in local XY (for children of the camera)
        vs = [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]
    else:           # world XZ plane facing -Y
        vs = [(x0, 0, y0), (x1, 0, y0), (x1, 0, y1), (x0, 0, y1)]
    me.from_pydata(vs, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = c
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    if parent:
        ob.parent = parent
    ob.location = loc
    return ob

def iplane(name, image, width, loc, mode='over', strength=1.0, aspect=None, **kw):
    im = img(image)
    asp = aspect or (im.size[1] / im.size[0])
    m = make_mat('M_' + name, image, mode, strength=strength)
    return plane(name, width, width * asp, m, loc, **kw), m

def vis(ob, frames_on):
    """frames_on: list of (start, end) frames visible"""
    ob.hide_render = True; ob.keyframe_insert('hide_render', frame=1)
    for s, e in frames_on:
        ob.hide_render = False; ob.keyframe_insert('hide_render', frame=s)
        ob.hide_render = True; ob.keyframe_insert('hide_render', frame=e + 1)
    ad = ob.animation_data
    try:
        fcs = ad.action.fcurves
    except Exception:
        fcs = [fc for l in ad.action.layers for s_ in l.strips for cb in s_.channelbags for fc in cb.fcurves]
    for fc in fcs:
        if fc.data_path == 'hide_render':
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT'

# ---------------- cameras ----------------
def camera(name):
    cd = bpy.data.cameras.new(name); cd.lens = 35; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36
    cd.clip_start = 0.05; cd.clip_end = 500
    co = bpy.data.objects.new(name, cd); coll.objects.link(co)
    co.rotation_euler = (math.radians(90), 0, 0)
    return co, cd

CAB, cdAB = camera('CamAB')
CC, cdC = camera('CamC')

# ===== STAGE A: crowd at dusk (z = 0) =====
iplane('A_clearing', '04-clearing.png', 18.0, (0, 26, 2.0))
iplane('A_crowd', '05-crowd.png', 12.5, (0, 11, -1.9))
iplane('A_heads', '06-heads.png', 2.5, (0.35, 3.4, -1.75))
lamps, mLamps = iplane('A_lamps', '07-lamps.png', 2.6, (-0.85, 4.6, -1.25), mode='add', strength=1.0)

# camera A -> crane -> B
t = CAB
key(t, 'location', T(0.0), (0, -1.2, -0.25))
key(t, 'rotation_euler', T(0.0), (math.radians(92), math.radians(7), 0))
key(t, 'rotation_euler', T(0.8), (math.radians(90), 0, 0))
key(t, 'location', T(1.6), (0, 1.0, 0.1))
key(t, 'rotation_euler', T(1.6), (math.radians(90), 0, 0))
# crane up through the smoke
key(t, 'rotation_euler', T(1.9), (math.radians(83), 0, 0))
key(t, 'location', T(2.25), (0, 0.0, 30.0))
key(t, 'rotation_euler', T(2.45), (math.radians(90), 0, 0))
key(t, 'location', T(3.9), (0, 1.6, 29.6))
key(t, 'location', T(4.55), (0, 2.0, 29.5))
key(t, 'location', T(5.95), (0, 2.9, 29.3))
set_interp(t)

# smoke cover attached to camera
smk, mSmk = iplane('X_smoke', 'smoke.png', 0.9, (0, 0, -0.6), cam_space=True, parent=CAB, aspect=1.78)
opacity(mSmk, 1, 0.0); opacity(mSmk, T(1.6), 0.0); opacity(mSmk, T(1.95), 1.0)
opacity(mSmk, T(2.15), 1.0); opacity(mSmk, T(2.55), 0.0)
smk.location = (0, -0.25, -0.6); smk.keyframe_insert('location', frame=T(1.6))
smk.location = (0, 0.0, -0.6); smk.keyframe_insert('location', frame=T(2.0))
smk.location = (0, 0.3, -0.6); smk.keyframe_insert('location', frame=T(2.55))

# ===== STAGE B: the tree (z = 30) =====
ZB = 30.0
treeB, _ = iplane('B_tree', '08-tree.png', 10.5, (0, 14.5, ZB + 0.6))
nightB, _ = iplane('B_tree_night', '10-tree-night-g.png', 10.5, (0, 14.5, ZB + 0.6))
boyS, _ = iplane('B_boy', '09-boy-seated.png', 2.9, (0.05, 13.0, ZB - 0.7))
boyK, _ = iplane('B_boyK', '11-boy-kneel-g.png', 2.9, (0.05, 13.0, ZB - 0.75))
glow, mGlow = iplane('B_glow', 'glow.png', 4.2, (0.05, 13.25, ZB + 0.95), mode='add', strength=2.0)
polL, _ = iplane('B_polL', '12-police-torch-g.png', 3.9, (-2.3, 11.6, ZB - 0.35))
polR, _ = iplane('B_polR', '13-police-belt-g.png', 3.9, (2.35, 11.4, ZB - 0.4))
SW = T(4.58)   # the swap, hidden under the flash
vis(treeB, [(1, SW - 1)]); vis(boyS, [(1, SW - 1)]); vis(glow, [(1, SW - 1)])
vis(nightB, [(SW, END)]); vis(boyK, [(SW, END)]); vis(polL, [(SW, END)]); vis(polR, [(SW, END)])
opacity(mGlow, 1, 0.0); opacity(mGlow, T(2.55), 0.0); opacity(mGlow, T(2.85), 1.3)
opacity(mGlow, T(3.4), 0.55); opacity(mGlow, T(3.9), 0.45)
for ob, x0, x1 in [(polL, -5.2, -2.0), (polR, 5.3, 2.05)]:
    ob.location.x = x0; ob.keyframe_insert('location', index=0, frame=SW)
    ob.location.x = x1; ob.keyframe_insert('location', index=0, frame=T(5.05))

# torch beam sweep + white flash (camera children)
beam, mBeam = iplane('X_beam', 'beam.png', 1.1, (0.42, 0.62, -1.0), mode='add', strength=1.8,
                     cam_space=True, parent=CAB, pivot=(0.5, 1.0))
opacity(mBeam, 1, 0.0); opacity(mBeam, T(3.85), 0.0); opacity(mBeam, T(4.2), 1.4); opacity(mBeam, T(4.5), 2.5)
opacity(mBeam, T(4.75), 0.0)
beam.rotation_euler = (0, 0, math.radians(-75)); beam.keyframe_insert('rotation_euler', index=2, frame=T(3.85))
beam.rotation_euler = (0, 0, math.radians(30)); beam.keyframe_insert('rotation_euler', index=2, frame=T(4.55))
flash, mFlash = plane('X_flash', 2, 3, make_mat('M_flash', None, 'over', color=(1, 0.97, 0.92), grain=0),
                      (0, 0, -0.3), cam_space=True, parent=CAB), None
flash = flash[0] if isinstance(flash, tuple) else flash
mF = bpy.data.materials['M_flash']
opacity(mF, 1, 0.0); opacity(mF, T(4.42), 0.0); opacity(mF, T(4.55), 1.0); opacity(mF, T(4.62), 1.0)
opacity(mF, T(4.85), 0.0)

# ===== 2005 paper (rides on camera AB, then on camera C) =====
def paper_rig(cam, name):
    pp, mp = iplane(name, '14-paper.png', 0.72, (0, 0, -1.0), cam_space=True, parent=cam)
    tc = bpy.data.curves.new(name + '_txt', 'FONT')
    fp = r'C:\Windows\Fonts\impact.ttf'
    if os.path.exists(fp):
        tc.font = bpy.data.fonts.load(fp, check_existing=True)
    tc.body = '2005'; tc.align_x = 'CENTER'; tc.align_y = 'CENTER'; tc.size = 0.2
    tx = bpy.data.objects.new(name + '_2005', tc); coll.objects.link(tx)
    tc.materials.append(make_mat('M_' + name + '_ink', None, 'over', color=(0.012, 0.011, 0.01), grain=0.25))
    tx.parent = pp; tx.location = (0, -0.25, 0.002)
    return pp, tx

P1, t1 = paper_rig(CAB, 'P1')
P1.location.y = -1.15; P1.keyframe_insert('location', index=1, frame=T(5.5))
P1.location.y = 0.0; P1.keyframe_insert('location', index=1, frame=T(5.93))
t1.location.y = -0.32; t1.keyframe_insert('location', index=1, frame=T(5.5))
t1.location.y = -0.10; t1.keyframe_insert('location', index=1, frame=T(5.93))
vis(P1, [(T(5.3), T(5.97))]); vis(t1, [(T(5.3), T(5.97))])

# camera switch at T(5.97): CamC (stage C, z = 60) with an identical paper
P2, t2 = paper_rig(CC, 'P2')
# 2005 keeps rising, then drags the paper up and away
t2.location.y = -0.10; t2.keyframe_insert('location', index=1, frame=T(5.97))
t2.location.y = 0.12; t2.keyframe_insert('location', index=1, frame=T(7.15))
P2.location.y = 0.0; P2.keyframe_insert('location', index=1, frame=T(7.15))
P2.location.y = 1.25; P2.keyframe_insert('location', index=1, frame=T(7.7))
vis(P2, [(T(5.97), T(7.75))]); vis(t2, [(T(5.97), T(7.75))])
# strobe on "2005" (cyan, cyan, black)
st, = [plane('X_strobe', 2, 3, make_mat('M_strobe', None, 'over', color=(0.1, 0.85, 0.95), grain=0),
             (0, 0, -0.25), cam_space=True, parent=CC)]
mS = bpy.data.materials['M_strobe']
fs = T(6.04)
vis(st, [(fs, fs + 2)])
opacity(mS, fs, 0.55); opacity(mS, fs + 2, 0.55)

# ===== STAGE C: the jungle (z = 60) =====
ZC = 60.0
iplane('C_jungle', '15-jungle.png', 24.0, (0, 32, ZC + 2.5))
iplane('C_trees', '16-trees.png', 12.5, (0.4, 16.5, ZC + 0.2))
iplane('C_leaves', '17-leaves.png', 3.3, (0, 5.6, ZC + 0.1))
t = CC
key(t, 'location', T(5.97), (0, -0.5, ZC + 0.6))
key(t, 'rotation_euler', T(5.97), (math.radians(90), 0, 0))
key(t, 'location', T(7.3), (0, -0.1, ZC + 0.5))
key(t, 'rotation_euler', T(7.6), (math.radians(90.5), 0, math.radians(-1)))
key(t, 'location', T(9.57), (0, 3.6, ZC + 0.1))
key(t, 'rotation_euler', T(9.57), (math.radians(89), 0, math.radians(1.5)))
set_interp(t)

# depth of field
for cd, foc in [(cdAB, 11.0), (cdC, 16.0)]:
    cd.dof.use_dof = True; cd.dof.focus_distance = foc; cd.dof.aperture_fstop = 1.6
cdAB.dof.keyframe_insert('focus_distance', frame=T(1.6))
cdAB.dof.focus_distance = 12.0; cdAB.dof.keyframe_insert('focus_distance', frame=T(2.3))
cdAB.dof.focus_distance = 10.2; cdAB.dof.keyframe_insert('focus_distance', frame=T(5.35))
cdAB.dof.focus_distance = 1.0; cdAB.dof.keyframe_insert('focus_distance', frame=T(5.8))
cdC.dof.focus_distance = 1.0; cdC.dof.keyframe_insert('focus_distance', frame=T(7.45))
cdC.dof.focus_distance = 16.0; cdC.dof.keyframe_insert('focus_distance', frame=T(7.75))

# camera switching
sc.camera = CAB
for m in list(sc.timeline_markers): sc.timeline_markers.remove(m)
mk = sc.timeline_markers.new('A', frame=1); mk.camera = CAB
mk = sc.timeline_markers.new('C', frame=T(5.97)); mk.camera = CC

for ob in sc.objects:
    if ob.animation_data:
        pass
# constant interpolation for material opacity keys on flash/strobe
for mname in ['M_flash', 'M_strobe']:
    m = bpy.data.materials[mname]
    if m.node_tree.animation_data:
        set_interp(m.node_tree, 'LINEAR', False)

# ---------------- render ----------------
prefs = bpy.context.preferences
try:
    cp = prefs.addons['cycles'].preferences
    cp.compute_device_type = 'OPTIX'; cp.get_devices()
except Exception:
    pass

if bpy.context.window:
    bpy.context.window.scene = sc
os.makedirs(FR, exist_ok=True)
if MODE == 'stills':
    sd = os.path.join(HERE, 'stills'); os.makedirs(sd, exist_ok=True)
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 85
    sc.render.resolution_percentage = 50
    for s in [0.2, 1.2, 2.0, 2.9, 4.2, 4.56, 5.3, 5.75, 6.5, 7.5, 8.4, 9.5]:
        sc.frame_set(T(s))
        sc.render.filepath = os.path.join(sd, 's%04.1f.jpg' % s)
        bpy.ops.render.render(write_still=True, scene=sc.name)
elif MODE in ('anim', 'asm'):
  if MODE == 'anim':
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
    sc.render.filepath = os.path.join(FR, 'f_')
    bpy.ops.render.render(animation=True, scene=sc.name)
  if True:
      # assemble with voice + music
      asm = bpy.data.scenes.new('C1v3_asm')
      asm.render.resolution_x, asm.render.resolution_y = 1080, 1920
      asm.render.fps = FPS; asm.frame_start = 1; asm.frame_end = END
      asm.view_settings.view_transform = 'Standard'
      se = asm.sequence_editor_create()
      strips = se.strips
      files = sorted(f for f in os.listdir(FR) if f.endswith('.png'))
      im = strips.new_image('frames', os.path.join(FR, files[0]), 1, 1)
      for f in files[1:]:
          im.elements.append(f)
      v = strips.new_sound('voice', VOICE, 2, 1)
      v.frame_final_end = END + 1
      mu = strips.new_sound('music', MUSIC, 3, 1)
      mu.volume = 0.28; mu.frame_final_end = END + 1
      try:
          asm.render.image_settings.media_type = 'VIDEO'
      except Exception:
          pass
      asm.render.image_settings.file_format = 'FFMPEG'
      asm.render.ffmpeg.format = 'MPEG4'; asm.render.ffmpeg.codec = 'H264'
      asm.render.ffmpeg.constant_rate_factor = 'PERC_LOSSLESS'
      asm.render.ffmpeg.audio_codec = 'AAC'; asm.render.ffmpeg.audio_bitrate = 256
      os.makedirs(OUTDIR, exist_ok=True)
      asm.render.filepath = os.path.join(OUTDIR, 'S005-chunk1-v3.mp4')
      bpy.ops.render.render(animation=True, scene=asm.name)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'S005_part1_v3.blend'))
