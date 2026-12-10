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
sc = bpy.data.scenes.new('JT') if 'JT' not in bpy.data.scenes else bpy.data.scenes['JT']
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

