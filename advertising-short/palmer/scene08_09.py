# Ad Short, scenes 8+9 (global frames 1105-1503, 36.8-50.1 s). One continuous shot.
# 8: the newspaper page pops up into a paper street (pop-up book). "1841" street clock. Volney Palmer (top hat,
#    frock coat, silhouette) walks the street, shopkeepers hand him white ad cards, the stack grows, he feeds it into
#    the glowing newspaper press door; a gold coin drops out, rolls to him, its 25% slice glows.
# 9: dusk. Every window on the street goes dark except his office: "V. B. PALMER". Readable hold, camera starts rising.
# Voice (measured pauses): 36.85-41.15 "So around 1841 ... tells shop owners", 41.37-43.79 "give me your ad ...",
# 44.04-46.81 "and the newspaper pays him a 25 percent cut", 47.18-49.77 "That was America's first ad agency."
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import kit30 as K
import adkit as A
import human_kit as H

FA_, FB_ = 1105, 1503
sc, cam, cam_d = A.setup('08'); sc.frame_start = FA_; sc.frame_end = FB_
F = lambda t: 1 + round(t * K.FPS)
random.seed(89)
P = A.Planet(150.0)
# street origin on the page (shift to wherever the scene-07 camera looks)
OX = float(os.environ.get('OX', '0')); OY = float(os.environ.get('OY', '0'))

def W(x, y, z=0.0):
    """street coords -> world point on the curved page, lifted z along the local up"""
    return P.on(x + OX, y + OY, z)
def basis(x, y, yaw):
    up = P.up(x + OX, y + OY)
    xa = Vector((math.cos(yaw), math.sin(yaw), 0)); xa = (xa - up * xa.dot(up)).normalized()
    ya = up.cross(xa).normalized()
    return Matrix((xa, ya, up)).transposed()
def mat_at(x, y, yaw, z=0.0):
    m = basis(x, y, yaw).to_4x4(); m.translation = W(x, y, z); return m

# ---------------- materials ----------------
def newsprint(name, paper=(0.70, 0.66, 0.56), ink=(0.035, 0.033, 0.035), LS=6.0, WS=3.0, colw=1.1, gut=0.12,
              ax='z', coords='Object', rough=0.85, sheen=0.25, tone=1.0):
    """procedural newspaper print: text lines (constant `ax`), broken into words, in columns.
    ax='z' -> facades (lines horizontal); ax='y' -> page lying flat (lines across the columns)."""
    m, nt, out = K.node_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = 0.12; b.inputs['Sheen Weight'].default_value = sheen
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs[coords], sp.inputs[0])
    L = sp.outputs['Z' if ax == 'z' else 'Y']; C = sp.outputs['X']
    def mth(op, a, bb=None, v=None):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op
        if isinstance(a, (int, float)): n.inputs[0].default_value = a
        else: nt.links.new(a, n.inputs[0])
        if bb is not None:
            if isinstance(bb, (int, float)): n.inputs[1].default_value = bb
            else: nt.links.new(bb, n.inputs[1])
        return n.outputs[0]
    ln = mth('MULTIPLY', L, LS)
    band = mth('LESS_THAN', mth('FRACT', ln), 0.52)
    row = mth('FLOOR', ln)
    cb = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(mth('MULTIPLY', C, WS), cb.inputs[0]); nt.links.new(mth('MULTIPLY', row, 1.73), cb.inputs[1])
    if ax == 'y': nt.links.new(sp.outputs['Z'], cb.inputs[2])
    wn = nt.nodes.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 1.0; wn.inputs['Detail'].default_value = 0
    nt.links.new(cb.outputs[0], wn.inputs['Vector'])
    word = mth('GREATER_THAN', wn.outputs['Fac'], 0.43)
    cu = mth('FRACT', mth('DIVIDE', C, colw))
    incol = mth('LESS_THAN', cu, 1.0 - gut)
    rule = mth('MULTIPLY', mth('GREATER_THAN', cu, 1.0 - gut * 0.56), mth('LESS_THAN', cu, 1.0 - gut * 0.44))
    # a few headline blocks (thicker, bolder lines) per column
    hb = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(mth('FLOOR', mth('DIVIDE', C, colw)), hb.inputs[0]); nt.links.new(mth('FLOOR', mth('MULTIPLY', L, LS / 9.0)), hb.inputs[1])
    hn = nt.nodes.new('ShaderNodeTexWhiteNoise'); hn.noise_dimensions = '3D'; nt.links.new(hb.outputs[0], hn.inputs['Vector'])
    head = mth('GREATER_THAN', hn.outputs['Value'], 0.84)
    hband = mth('LESS_THAN', mth('FRACT', mth('MULTIPLY', L, LS / 3.0)), 0.62)
    txt = mth('MAXIMUM', mth('MULTIPLY', mth('MULTIPLY', band, word), mth('SUBTRACT', 1.0, head)),
              mth('MULTIPLY', mth('MULTIPLY', hband, head), mth('GREATER_THAN', wn.outputs['Fac'], 0.36)))
    ink_m = mth('MAXIMUM', mth('MULTIPLY', txt, incol), rule)
    # paper fibre + soft blotches
    fib = nt.nodes.new('ShaderNodeTexNoise'); fib.inputs['Scale'].default_value = 0.6; fib.inputs['Detail'].default_value = 6
    nt.links.new(tc.outputs[coords], fib.inputs['Vector'])
    pm = nt.nodes.new('ShaderNodeMixRGB'); pm.blend_type = 'MULTIPLY'; pm.inputs[0].default_value = 0.35
    pm.inputs[1].default_value = (*[c * tone for c in paper], 1); nt.links.new(fib.outputs['Color'], pm.inputs[2])
    im = nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(mth('MULTIPLY', ink_m, 0.88), im.inputs[0])
    nt.links.new(pm.outputs[0], im.inputs[1]); im.inputs[2].default_value = (*ink, 1)
    nt.links.new(im.outputs[0], b.inputs['Base Color'])
    nt.links.new(b.outputs[0], out.inputs[0])
    return m

def plain(name, col, rough=0.8, spec=0.15, emit=None, estr=0.0):
    m, nt, out = K.node_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
    nt.links.new(b.outputs[0], out.inputs[0]); return m, b

def glow_mat(name, col, strength):
    """window glow: warm lamp-lit room (soft vertical gradient), thin dark cross mullion"""
    m, nt, out = K.node_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    gen = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], gen.inputs[0])
    cr = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(gen.outputs['Z'], cr.inputs[0])
    cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (col[0] * 0.75, col[1] * 0.5, col[2] * 0.35, 1)
    cr.color_ramp.elements[1].position = 1.0; cr.color_ramp.elements[1].color = (col[0], min(1, col[1] * 1.25), min(1, col[2] * 1.5), 1)
    def mull(comp):
        a = nt.nodes.new('ShaderNodeMath'); a.operation = 'SUBTRACT'; nt.links.new(gen.outputs[comp], a.inputs[0]); a.inputs[1].default_value = 0.5
        b = nt.nodes.new('ShaderNodeMath'); b.operation = 'ABSOLUTE'; nt.links.new(a.outputs[0], b.inputs[0])
        c = nt.nodes.new('ShaderNodeMath'); c.operation = 'GREATER_THAN'; nt.links.new(b.outputs[0], c.inputs[0]); c.inputs[1].default_value = 0.035
        return c.outputs[0]
    def grid(comp, n):
        a = nt.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; nt.links.new(gen.outputs[comp], a.inputs[0]); a.inputs[1].default_value = n
        f = nt.nodes.new('ShaderNodeMath'); f.operation = 'PINGPONG'; f.inputs[1].default_value = 0.5; nt.links.new(a.outputs[0], f.inputs[0])
        c = nt.nodes.new('ShaderNodeMath'); c.operation = 'GREATER_THAN'; nt.links.new(f.outputs[0], c.inputs[0]); c.inputs[1].default_value = 0.03
        return c.outputs[0]
    mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; nt.links.new(grid('X', 3), mm.inputs[0]); nt.links.new(grid('Z', 3), mm.inputs[1])
    sm = nt.nodes.new('ShaderNodeMath'); sm.operation = 'MULTIPLY'; nt.links.new(mm.outputs[0], sm.inputs[0]); sm.inputs[1].default_value = strength
    e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(cr.outputs[0], e.inputs['Color']); nt.links.new(sm.outputs[0], e.inputs['Strength'])
    g = nt.nodes.new('ShaderNodeBsdfPrincipled'); g.inputs['Base Color'].default_value = (0.012, 0.014, 0.02, 1); g.inputs['Roughness'].default_value = 0.08; g.inputs['Specular IOR Level'].default_value = 0.6
    ad = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(e.outputs[0], ad.inputs[0]); nt.links.new(g.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], out.inputs[0])
    return m, sm.inputs[1]


def brick(name, c1, c2, mortar=(0.30, 0.27, 0.23), stucco=False, grime=0.55):
    """1840s brick (or worn painted stucco): brick pattern on the facade plane, soot grime from the ground up,
    mottled dirt, slight bump. Object coords so every shop gets its own courses."""
    m, nt, out = K.node_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.88; b.inputs['Specular IOR Level'].default_value = 0.1
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; nt.links.new(sp.outputs['X'], ad.inputs[0]); nt.links.new(sp.outputs['Y'], ad.inputs[1])
    cb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(ad.outputs[0], cb.inputs[0]); nt.links.new(sp.outputs['Z'], cb.inputs[1])
    dirt = nt.nodes.new('ShaderNodeTexNoise'); dirt.inputs['Scale'].default_value = 1.6; dirt.inputs['Detail'].default_value = 8; dirt.inputs['Roughness'].default_value = 0.65
    nt.links.new(tc.outputs['Object'], dirt.inputs['Vector'])
    if stucco:
        cr = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(dirt.outputs['Fac'], cr.inputs[0])
        cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[0].color = (*c2, 1)
        cr.color_ramp.elements[1].position = 0.65; cr.color_ramp.elements[1].color = (*c1, 1)
        base = cr.outputs[0]; bumpsrc = dirt.outputs['Fac']
    else:
        br = nt.nodes.new('ShaderNodeTexBrick'); nt.links.new(cb.outputs[0], br.inputs['Vector'])
        br.inputs['Scale'].default_value = 1.0; br.inputs['Brick Width'].default_value = 0.23; br.inputs['Row Height'].default_value = 0.075
        br.inputs['Mortar Size'].default_value = 0.008; br.inputs['Mortar Smooth'].default_value = 0.3
        br.inputs['Color1'].default_value = (*c1, 1); br.inputs['Color2'].default_value = (*c2, 1); br.inputs['Mortar'].default_value = (*mortar, 1)
        br.offset_frequency = 2; br.squash_frequency = 2
        base = br.outputs['Color']; bumpsrc = br.outputs['Fac']
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 0.6
    nt.links.new(base, mx.inputs[1]); nt.links.new(dirt.outputs['Color'], mx.inputs[2])
    # soot from the ground up
    gz = nt.nodes.new('ShaderNodeMapRange'); gz.inputs['From Min'].default_value = 0.0; gz.inputs['From Max'].default_value = 1.6
    gz.inputs['To Min'].default_value = grime; gz.inputs['To Max'].default_value = 0.0; nt.links.new(sp.outputs['Z'], gz.inputs['Value'])
    gm = nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(gz.outputs[0], gm.inputs[0]); nt.links.new(mx.outputs[0], gm.inputs[1])
    gm.inputs[2].default_value = (0.03, 0.025, 0.02, 1)
    nt.links.new(gm.outputs[0], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; bp.inputs['Distance'].default_value = 0.02
    nt.links.new(bumpsrc, bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0]); return m

def worn_paint(name, col, rough=0.7):
    """painted wood: flat colour with chipped lighter patches + grain streaks"""
    m, nt, out = K.node_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = 0.2
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2, 2, 30); nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    gr = nt.nodes.new('ShaderNodeTexNoise'); gr.inputs['Scale'].default_value = 3; gr.inputs['Detail'].default_value = 6; nt.links.new(mp.outputs[0], gr.inputs['Vector'])
    ch = nt.nodes.new('ShaderNodeTexNoise'); ch.inputs['Scale'].default_value = 6; ch.inputs['Detail'].default_value = 10; nt.links.new(tc.outputs['Object'], ch.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(ch.outputs['Fac'], cr.inputs[0]); cr.color_ramp.interpolation = 'CONSTANT'
    cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (*col, 1)
    cr.color_ramp.elements[1].position = 0.68; cr.color_ramp.elements[1].color = (0.16, 0.13, 0.10, 1)
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 0.45
    nt.links.new(cr.outputs[0], mx.inputs[1]); nt.links.new(gr.outputs['Color'], mx.inputs[2])
    nt.links.new(mx.outputs[0], b.inputs['Base Color']); nt.links.new(b.outputs[0], out.inputs[0]); return m

def canvas(name, c1, c2, n=9.0):
    m, nt, out = K.node_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.9; b.inputs['Sheen Weight'].default_value = 0.5
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = n; nt.links.new(sp.outputs['X'], mu.inputs[0])
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'PINGPONG'; fr.inputs[1].default_value = 0.5; nt.links.new(mu.outputs[0], fr.inputs[0])
    gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.25; nt.links.new(fr.outputs[0], gt.inputs[0])
    mx = nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(gt.outputs[0], mx.inputs[0]); mx.inputs[1].default_value = (*c1, 1); mx.inputs[2].default_value = (*c2, 1)
    dn = nt.nodes.new('ShaderNodeTexNoise'); dn.inputs['Scale'].default_value = 4; dn.inputs['Detail'].default_value = 6; nt.links.new(tc.outputs['Object'], dn.inputs['Vector'])
    m2 = nt.nodes.new('ShaderNodeMixRGB'); m2.blend_type = 'MULTIPLY'; m2.inputs[0].default_value = 0.5
    nt.links.new(mx.outputs[0], m2.inputs[1]); nt.links.new(dn.outputs['Color'], m2.inputs[2])
    nt.links.new(m2.outputs[0], b.inputs['Base Color']); nt.links.new(b.outputs[0], out.inputs[0]); return m

FACADES = [brick('brick_red', (0.20, 0.075, 0.045), (0.15, 0.06, 0.04)), brick('brick_brown', (0.15, 0.085, 0.055), (0.11, 0.065, 0.045)),
           brick('stucco_cream', (0.42, 0.37, 0.29), (0.30, 0.26, 0.20), stucco=True), brick('stucco_grey', (0.26, 0.26, 0.25), (0.18, 0.18, 0.18), stucco=True),
           brick('brick_dark', (0.11, 0.06, 0.045), (0.08, 0.045, 0.035))]
M_PAPER = FACADES[2]; M_PAPER2 = FACADES[0]
M_TRIM = worn_paint('trim_cream', (0.50, 0.46, 0.38))
PAINTS = [worn_paint('p_green', (0.025, 0.07, 0.045)), worn_paint('p_maroon', (0.13, 0.02, 0.02)), worn_paint('p_black', (0.02, 0.02, 0.022)),
          worn_paint('p_navy', (0.02, 0.035, 0.07))]
AWNS = [canvas('awn_g', (0.03, 0.08, 0.05), (0.38, 0.35, 0.28)), canvas('awn_r', (0.16, 0.025, 0.02), (0.38, 0.35, 0.28)),
        canvas('awn_b', (0.05, 0.05, 0.07), (0.32, 0.30, 0.25))]
M_INK, _ = plain('ink', (0.018, 0.017, 0.02), rough=0.6, spec=0.25)
M_SHOPWIN, S_SHOP = glow_mat('shopwin', (1.0, 0.56, 0.22), 2.2)
M_UPWIN, S_UP = glow_mat('upwin', (1.0, 0.50, 0.20), 1.2)
M_DARKWIN, _dw = glow_mat('darkwin', (1.0, 0.5, 0.2), 0.0)
M_OFFWIN, S_OFF = glow_mat('officewin', (1.0, 0.62, 0.28), 0.0)
M_PRESS, S_PRESS = glow_mat('press', (1.0, 0.70, 0.36), 4.0)
M_CARD, B_CARD = plain('card', (0.9, 0.88, 0.82), rough=0.6, emit=(1.0, 0.95, 0.85), estr=0.55)
M_SIGNTXT, _ = plain('signtxt', (0.9, 0.8, 0.55), emit=(1.0, 0.86, 0.55), estr=3.0)
M_SIL = A.silhouette_mat()

# ---------------- stand-in page (scene 07 thread's page_set replaces it) ----------------
def build_page_standin():
    m = newsprint('page', paper=(0.50, 0.47, 0.40), ink=(0.12, 0.11, 0.10), LS=12.0, WS=6.0, colw=2.6, gut=0.10, ax='y', coords='Object', sheen=0.3, rough=0.55)
    P.obj.data.materials.append(m)
USE_PAGE = False
try:
    if os.environ.get('NOPAGESET') is None and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'page_set.py')):
        import page_set as PS
        page_o, page_front = PS.build_page(P)
        readers, rmd = PS.build_readers(P, n=int(os.environ.get('NREAD', '5000')), ymin=-20, ymax=75, clear=((-9.5 + OX, 10 + OX), (0.5 + OY, 34 + OY)))
        PS.key_front(page_front, rmd, [(1105, -100)])
        P.obj.data.materials.append(plain('under', (0.02, 0.02, 0.02))[0])
        USE_PAGE = True
except Exception as ex:
    print('page_set failed, stand-in page:', ex)
if not USE_PAGE:
    build_page_standin()

# ---------------- pop-up hinge ----------------
POP = []   # (hinge_empty, start_frame)
def hinge(x, y, yaw, f0, dur=22):
    e = bpy.data.objects.new('hinge', None); sc.collection.objects.link(e)
    e.matrix_world = mat_at(x, y, yaw)
    POP.append((e, f0, dur)); return e
def child(ob, parent, local=Matrix.Identity(4)):
    ob.parent = parent; ob.matrix_parent_inverse = Matrix.Identity(4); ob.matrix_basis = local; return ob

def boxes_mesh(name, items):
    """items: [(xmin,ymin,zmin,xmax,ymax,zmax, mat)] in local coords -> one mesh object with material slots"""
    bm = bmesh.new(); mats = []
    for x0, y0, z0, x1, y1, z1, mt in items:
        if mt not in mats: mats.append(mt)
        mi = mats.index(mt)
        r = bmesh.ops.create_cube(bm, size=1.0)
        for v in r['verts']:
            v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
        for f in {f for v in r['verts'] for f in v.link_faces}: f.material_index = mi
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for mt in mats: me.materials.append(mt)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o

def shop(x, y, side, w, h, d=4.0, f0=1110, awning=True, upper=True, paper=None, gable=False, extra=()):
    """side +1: right side (front faces -x), -1: left side (front faces +x), 0: end row (front faces -y).
    Local: x along facade, front face at y=0, body toward +y, z up."""
    yaw = {1: -math.pi / 2, -1: math.pi / 2, 0: 0.0}[side]
    e = hinge(x, y, yaw, f0)
    pp = paper or random.choice(FACADES)
    paint = random.choice(PAINTS)
    it = [(-w / 2, 0, 0, w / 2, d, h, pp),
          (-w / 2 - 0.08, -0.14, h - 0.28, w / 2 + 0.08, d, h - 0.12, M_TRIM),       # cornice
          (-w / 2 - 0.02, -0.06, h - 0.12, w / 2 + 0.02, d, h + 0.25, pp),           # parapet
          (-w / 2, -0.05, 2.32, w / 2, 0.0, 2.44, M_TRIM)]                          # string course
    if upper and h > 4.2:
        n = 2 if w < 3.2 else 3
        for i in range(n):
            cx = -w / 2 + w * (i + 0.5) / n
            lit = M_UPWIN if random.random() < 0.5 else M_DARKWIN
            it += [(cx - 0.30, -0.05, 2.90, cx + 0.30, 0.03, 4.05, M_TRIM), (cx - 0.24, -0.07, 2.97, cx + 0.24, 0.0, 3.98, lit),
                   (cx - 0.34, -0.07, 2.84, cx + 0.34, 0.06, 2.90, M_TRIM),                                  # sill
                   (cx - 0.62, -0.06, 2.92, cx - 0.33, 0.0, 4.03, paint), (cx + 0.33, -0.06, 2.92, cx + 0.62, 0.0, 4.03, paint)]  # shutters
    it += list(extra)
    o = boxes_mesh('shop', it); child(o, e)
    if gable:
        bm = bmesh.new()
        vs = [bm.verts.new(v) for v in ((-w / 2, 0, h + 0.25), (w / 2, 0, h + 0.25), (0, 0, h + 0.25 + w * 0.32),
                                       (-w / 2, d, h + 0.25), (w / 2, d, h + 0.25), (0, d, h + 0.25 + w * 0.32))]
        for f in ((0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)): bm.faces.new([vs[i] for i in f])
        me = bpy.data.meshes.new('gable'); bm.to_mesh(me); bm.free(); me.materials.append(pp)
        g = bpy.data.objects.new('gable', me); sc.collection.objects.link(g); child(g, e)
    if awning:
        bm = bmesh.new(); aw = w * 0.86
        vs = [bm.verts.new(v) for v in ((-aw / 2, 0, 2.28), (aw / 2, 0, 2.28), (aw / 2, -0.95, 1.92), (-aw / 2, -0.95, 1.92),
                                       (-aw / 2, -0.95, 1.78), (aw / 2, -0.95, 1.78))]
        bm.faces.new([vs[i] for i in (0, 1, 2, 3)]); bm.faces.new([vs[i] for i in (3, 2, 5, 4)])
        me = bpy.data.meshes.new('awn'); bm.to_mesh(me); bm.free(); me.materials.append(random.choice(AWNS))
        a = bpy.data.objects.new('awn', me); sc.collection.objects.link(a); child(a, e)
        a.modifiers.new('s', 'SOLIDIFY').thickness = 0.03
    return e, o

def shopfront(w, door_x=0.0, win=True):
    paint = random.choice(PAINTS)
    it = [(door_x - 0.52, -0.06, 0, door_x + 0.52, 0.03, 2.25, M_TRIM), (door_x - 0.44, -0.08, 0, door_x + 0.44, 0.0, 2.15, paint),
          (-w / 2 + 0.02, -0.1, 0, -w / 2 + 0.2, 0.0, 2.3, M_TRIM), (w / 2 - 0.2, -0.1, 0, w / 2 - 0.02, 0.0, 2.3, M_TRIM)]   # pilasters
    if win:
        for sgn in (-1, 1):
            a = door_x + sgn * 0.66; b = sgn * (w / 2 - 0.28)
            lo, hi = min(a, b), max(a, b)
            if hi - lo > 0.35:
                it += [(lo - 0.06, -0.07, 0.0, hi + 0.06, 0.03, 0.62, paint),                 # stall riser
                       (lo - 0.06, -0.06, 0.62, hi + 0.06, 0.03, 2.1, M_TRIM), (lo, -0.08, 0.68, hi, 0.0, 2.02, M_SHOPWIN)]
    it += [(-w / 2 + 0.12, -0.12, 2.48, w / 2 - 0.12, 0.0, 2.9, paint)]       # fascia board
    SIGNS.append(w - 0.5)
    return it
SIGNS = []

# ---------------- the street ----------------
XR, XL = 2.6, -2.6
KEEP = {}   # shop centre y for shopkeepers
def pop_delay(y): return 1107 + int(max(0.0, y - 1.0) * 1.6)   # fold up front-to-back, a wave across the page
rows_r = [(2.4, 5.0), (5.2, 7.9), (8.1, 10.9), (11.0, 13.6), (13.8, 16.6)]
rows_l = [(2.2, 4.9), (5.1, 8.0), (8.2, 11.0), (11.2, 14.0), (14.2, 16.6)]
for side, xf, rows in ((1, XR, rows_r), (-1, XL, rows_l)):
    for i, (a, b) in enumerate(rows):
        w = b - a; c = (a + b) / 2; h = random.choice([3.8, 4.4, 4.9, 5.3]) + random.uniform(-0.15, 0.15)
        shop(xf, c, side, w, h, d=4.5, f0=pop_delay(c), gable=random.random() < 0.35, extra=shopfront(w, 0.0))
        KEEP[(side, i)] = c
    # second row of roofs behind (fills the vertical frame, reads as a town)
    for i, (a, b) in enumerate(rows):
        c = (a + b) / 2; w = b - a
        shop(xf + side * 4.8, c, side, w + 0.2, random.uniform(5.5, 7.5), d=4.0, f0=pop_delay(c) + 4, awning=False,
             gable=random.random() < 0.5, extra=[])

# end row (fronts face -y, toward the camera), front at y = 20.2
YE = 20.2
# Palmer's office: x -4.1..-0.5, door centred at -2.3
OFF_X, OFF_W, OFF_H = -2.3, 3.6, 5.9
M_OFFDOOR = PAINTS[0]; M_SIGNB = worn_paint('signboard', (0.10, 0.018, 0.015), rough=0.5)
off_items = [(-0.6, -0.06, 0, 0.6, 0.03, 2.42, M_TRIM), (-0.5, -0.08, 0, 0.5, 0.0, 2.32, M_OFFDOOR),
             (-1.66, -0.06, 0.0, -0.68, 0.03, 0.6, M_OFFDOOR), (0.68, -0.06, 0.0, 1.66, 0.03, 0.6, M_OFFDOOR),
             (-1.66, -0.06, 0.6, -0.68, 0.03, 2.12, M_TRIM), (-1.58, -0.08, 0.66, -0.76, 0.0, 2.05, M_OFFWIN),
             (0.68, -0.06, 0.6, 1.66, 0.03, 2.12, M_TRIM), (0.76, -0.08, 0.66, 1.58, 0.0, 2.05, M_OFFWIN),
             (-1.15, -0.06, 3.55, -0.08, 0.03, 4.98, M_TRIM), (-1.08, -0.08, 3.62, -0.15, 0.0, 4.9, M_OFFWIN),
             (0.08, -0.06, 3.55, 1.15, 0.03, 4.98, M_TRIM), (0.15, -0.08, 3.62, 1.08, 0.0, 4.9, M_OFFWIN),
             (-1.15, -0.09, 3.48, 1.15, 0.06, 3.55, M_TRIM),
             (-1.5, -0.07, 3.6, -1.18, 0.0, 4.95, M_OFFDOOR), (1.18, -0.07, 3.6, 1.5, 0.0, 4.95, M_OFFDOOR),
             (-1.8, -0.16, 2.44, 1.8, 0.0, 3.24, M_TRIM), (-1.72, -0.18, 2.5, 1.72, -0.14, 3.18, M_SIGNB)]   # sign board
e_off, o_off = shop(OFF_X, YE, 0, OFF_W, OFF_H, d=5.0, f0=pop_delay(YE) - 6, awning=False, upper=False,
                    paper=FACADES[0], extra=off_items)
cu = bpy.data.curves.new('sign', 'FONT'); cu.body = 'V. B. PALMER'; cu.font = bpy.data.fonts.load(A.SERIF)
cu.size = 0.44; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.012
sign = bpy.data.objects.new('signtxt', cu); sc.collection.objects.link(sign); sign.data.materials.append(M_SIGNTXT)
child(sign, e_off, Matrix.Translation((0, -0.19, 2.84)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
sign.pass_index = 1
# the newspaper: big press house x -0.3..6.7 (centre 3.2), glowing press door at world x 2.8
NP_X, NP_W, NP_H = 3.2, 7.0, 7.4
DOOR_LX = 1.2
np_items = [(DOOR_LX - 1.2, -0.06, 0, DOOR_LX + 1.2, 0.03, 3.55, M_TRIM), (DOOR_LX - 1.0, -0.09, 0.0, DOOR_LX + 1.0, 0.0, 3.35, M_PRESS),
            (-3.55, -0.12, 3.75, 3.55, 0.0, 3.98, M_TRIM)]
for i in range(5):
    cx = -2.8 + i * 1.4
    np_items += [(cx - 0.42, -0.05, 4.35, cx + 0.42, 0.02, 6.55, M_TRIM), (cx - 0.35, -0.07, 4.42, cx + 0.35, 0.0, 6.48, M_UPWIN)]
e_np, o_np = shop(NP_X, YE, 0, NP_W, NP_H, d=7.0, f0=pop_delay(YE) - 3, awning=False, upper=False, paper=FACADES[4], extra=np_items)
# press rollers on the roof (the newspaper's emblem, silhouetted against the sun) + chimneys
for k, (rx, rz, rr) in enumerate(((-1.2, NP_H + 0.95, 0.62), (0.4, NP_H + 0.85, 0.5))):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=rr, depth=4.6)
    ro = bpy.context.active_object; bpy.ops.object.shade_smooth(); ro.data.materials.append(M_INK)
    child(ro, e_np, Matrix.Translation((rx, 3.0, rz)) @ Matrix.Rotation(math.radians(90), 4, 'Y'))
for cx in (-2.9, 2.6):
    st = boxes_mesh('chimney', [(cx - 0.3, 4.6, NP_H, cx + 0.3, 5.2, NP_H + 2.4, M_INK)]); child(st, e_np)
# neighbours in the end row + a second end row behind
shop(-6.0, YE, 0, 3.6, 4.9, d=4.0, f0=pop_delay(YE) - 6, gable=True, extra=shopfront(3.6))
shop(8.8, YE, 0, 3.8, 5.4, d=4.0, f0=pop_delay(YE), extra=shopfront(3.8))
for x in (-7.5, -3.5, 0.5, 4.5, 8.5):
    shop(x, YE + 8.5, 0, 3.9, random.uniform(7.0, 9.5), d=4.0, f0=pop_delay(YE) + 6, awning=False, gable=random.random() < 0.5, extra=[])

# street clock with the year plaque (right pavement, in front of the 3rd shop)
CLK = (1.95, 9.0)
e_clk = hinge(CLK[0], CLK[1], 0.0, 1112, dur=20)
post = boxes_mesh('post', [(-0.06, -0.06, 0, 0.06, 0.06, 3.35, M_INK), (-0.82, -0.05, 2.18, 0.82, 0.05, 2.86, M_INK)]); child(post, e_clk)
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.5, depth=0.12); cf = bpy.context.active_object
cface, cfb = plain('clockface', (0.55, 0.5, 0.4), emit=(1.0, 0.85, 0.6), estr=0.12)
cf.data.materials.append(cface); child(cf, e_clk, Matrix.Translation((0, 0, 3.55)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
bpy.ops.mesh.primitive_torus_add(major_radius=0.5, minor_radius=0.05); ct = bpy.context.active_object; ct.data.materials.append(M_INK)
child(ct, e_clk, Matrix.Translation((0, 0, 3.55)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
for ang, ln in ((math.radians(60), 0.27), (math.radians(-80), 0.38)):   # hands at ~5 to 2
    hnd = boxes_mesh('hand', [(-0.02, -0.08, 0.0, 0.02, -0.065, ln, M_INK)])
    child(hnd, e_clk, Matrix.Translation((0, 0, 3.55)) @ Matrix.Rotation(ang, 4, 'Y'))
cu = bpy.data.curves.new('yr', 'FONT'); cu.body = '1841'; cu.font = bpy.data.fonts.load(A.SERIF)
cu.size = 0.56; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.012
yr = bpy.data.objects.new('year', cu); sc.collection.objects.link(yr); yr.data.materials.append(M_SIGNTXT); yr.pass_index = 1
child(yr, e_clk, Matrix.Translation((0, -0.07, 2.52)) @ Matrix.Rotation(math.radians(90), 4, 'X'))

# ---------------- people ----------------
def offer_limb(orig):
    def f(sd, pose, phase):
        if pose == 'offer':
            return 0.0, 0.03, (-1.35 if sd > 0 else 0.1), (0.15 if sd > 0 else 0.15)
        if pose == 'carry':   # Palmer walking: right arm swings, left arm tucked (holds the stack)
            hs, kb, asw, eb = orig(sd, 'walk', phase)
            return (hs, kb, asw * 0.6, eb) if sd > 0 else (hs, kb, -0.35, 1.3)
        return orig(sd, pose, phase)
    return f
H._limb = offer_limb(H._limb)
def silh(o):
    o.data.materials.clear(); o.data.materials.append(M_SIL)
    for p in o.data.polygons: p.material_index = 0
    return o
def hat(parent, k=1.0, top=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.2 * k, depth=0.025 * k, location=(0, 0, 0))
    b_ = bpy.context.active_object; bpy.ops.object.shade_smooth(); silh(b_); child(b_, parent, Matrix.Translation((0, 0, 1.70 * k)))
    if top:
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.115 * k, depth=0.24 * k)
        c_ = bpy.context.active_object; bpy.ops.object.shade_smooth(); silh(c_); child(c_, parent, Matrix.Translation((0, 0, 1.82 * k)))

# Palmer path (street coords), frames
PATH = [(1105, 0.40, 10.4), (1142, 0.40, 10.4), (1178, 0.55, 12.0), (1222, 0.05, 15.3), (1254, 0.95, 15.5), (1300, 3.3, 19.3),
        (1334, 3.3, 19.3), (1362, -0.85, 19.0), (1424, -0.85, 19.0), (1460, -2.3, 19.55)]
def pal_at(f):
    for (fa, xa, ya), (fb, xb, yb) in zip(PATH, PATH[1:]):
        if fa <= f <= fb:
            t = (f - fa) / max(fb - fa, 1); return xa + (xb - xa) * t, ya + (yb - ya) * t
    return PATH[-1][1], PATH[-1][2]
# smooth the path with a moving average so turns are eased
def pal_s(f):
    pts = [pal_at(f + d) for d in range(-8, 9)]
    return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
pal = bpy.data.objects.new('palmer', None); sc.collection.objects.link(pal)
pop_p = bpy.data.objects.new('palmer_pop', None); sc.collection.objects.link(pop_p); child(pop_p, pal)
dist = 0.0; prev = pal_s(FA_ - 1); yaw_prev = math.pi
FACE_AT = {1334: None}
for f in range(FA_ - 1, FB_ + 2):
    x, y = pal_s(f); dx, dy = x - prev[0], y - prev[1]; sp = math.hypot(dx, dy)
    if sp > 0.004: yaw_t = math.atan2(dy, dx) + math.pi / 2    # person's forward is -y local -> rotate so -y follows motion
    else: yaw_t = yaw_prev
    if 1342 <= f <= 1424: yaw_t = -math.pi / 2 + math.pi   # stands facing the coin (+x)
    while yaw_t - yaw_prev > math.pi: yaw_t -= 2 * math.pi
    while yaw_t - yaw_prev < -math.pi: yaw_t += 2 * math.pi
    yaw = yaw_prev + (yaw_t - yaw_prev) * 0.25
    dist += sp; prev = (x, y); yaw_prev = yaw
    pal.matrix_world = mat_at(x, y, yaw)
    pal.keyframe_insert('location', frame=f); pal.keyframe_insert('rotation_euler', frame=f)
    pal['d%d' % f] = dist
# pop-up of Palmer with the page
for fr, ang in ((FA_ - 1, -90.0), (1114, -90.0), (1128, 5.0), (1134, 0.0)):
    pop_p.rotation_euler = (math.radians(ang), 0, 0); pop_p.keyframe_insert('rotation_euler', frame=fr)
# walk cycle: 12 phase meshes swapped by visibility (cycle = 1.15 m)
NPH = 12; phases = []
for i in range(NPH):
    o = H.make_person('palmer%02d' % i, h=1.8, build=1.05, pose='carry', phase=i / NPH, coat=1.0, seed=41)
    silh(o); child(o, pop_p); phases.append(o)
stand = H.make_person('palmer_st', h=1.8, build=1.05, pose='stand', coat=1.0, seed=41); silh(stand); child(stand, pop_p)
hat(pop_p, 1.8 / 1.75 * 1.0)
vis_prev = None
for f in range(FA_ - 1, FB_ + 2):
    d0 = pal['d%d' % (f - 1)] if ('d%d' % (f - 1)) in pal else 0.0
    moving = (pal['d%d' % f] - d0) > 0.006
    gone = f >= 1466   # went in through his door
    idx = -1 if (not moving or gone) else int((pal['d%d' % f] / 1.15) * NPH) % NPH
    for i, o in enumerate(phases + [stand]):
        on = (not gone) and ((i == idx) or (i == NPH and idx == -1))
        o.hide_render = not on; o.keyframe_insert('hide_render', frame=f)
for c in pop_p.children:
    if c.name.startswith('Cylinder'):
        c.hide_render = False; c.keyframe_insert('hide_render', frame=1465); c.hide_render = True; c.keyframe_insert('hide_render', frame=1466)

# ad-card stack under his left arm: 3 bundles
stack = []
for k in range(3):
    s = boxes_mesh('stack%d' % k, [(-0.15, -0.11, 0.0, 0.15, 0.11, 0.075, M_CARD)])
    child(s, pop_p, Matrix.Translation((0.27, -0.12, 1.02 + 0.08 * k)) @ Matrix.Rotation(random.uniform(-0.08, 0.08), 4, 'Z'))
    s.hide_render = True; s.keyframe_insert('hide_render', frame=FA_ - 1); stack.append(s)

# shopkeepers who hand over ads: right shop 4 (y 12.3), left shop 5 (y 15.6), right shop 6 (y 18.1)
HANDS = [((1, 3), 1186), ((-1, 4), 1222), ((1, 4), 1254)]
keepers = []
for j, ((side, i), fh) in enumerate(HANDS):
    y = KEEP[(side, i)]; x = side * 2.05
    yaw = math.pi / 2 if side > 0 else -math.pi / 2     # face the street (forward = -y local)
    base = bpy.data.objects.new('keeper', None); sc.collection.objects.link(base); base.matrix_world = mat_at(x, y, yaw)
    pe = hinge(x, y, yaw, pop_delay(y) + 3, dur=18)
    child(base, pe, Matrix.Identity(4)); base.matrix_parent_inverse = Matrix.Identity(4)
    kw = dict(h=random.uniform(1.62, 1.75), build=random.uniform(1.0, 1.15), coat=0.5, skirt=(j == 1), seed=70 + j)
    st_ = H.make_person('k_st%d' % j, pose='stand', **kw); silh(st_); child(st_, pe)
    of_ = H.make_person('k_of%d' % j, pose='offer', **kw); silh(of_); child(of_, pe)
    hat(pe, kw['h'] / 1.75, top=False)
    for o, on_rng in ((st_, lambda f: not (fh - 14 <= f <= fh + 10)), (of_, lambda f: fh - 14 <= f <= fh + 10)):
        for f in range(FA_ - 1, FB_ + 2, 1):
            o.hide_render = not on_rng(f); o.keyframe_insert('hide_render', frame=f)
    # the card: from his hand to Palmer's stack
    card = boxes_mesh('card%d' % j, [(-0.15, -0.11, -0.03, 0.15, 0.11, 0.03, M_CARD)])
    hand_w = lambda: (pe.matrix_world @ Vector((0.18 * kw['h'] / 1.75, -0.55 * kw['h'] / 1.75, 1.33 * kw['h'] / 1.75)))
    bpy.context.view_layer.update()
    card.hide_render = True; card.keyframe_insert('hide_render', frame=FA_ - 1)
    for f in range(fh - 10, fh + 11):
        sc.frame_set(f)
        a_ = pe.matrix_world @ Vector((0.18, -0.55, 1.33))
        b_ = pop_p.matrix_world @ Vector((0.27, -0.12, 1.1 + 0.08 * j))
        t = K.smooth((f - (fh - 4)) / 12.0)
        p = a_.lerp(b_, t) + Vector((0, 0, 0.35 * math.sin(math.pi * t)))
        card.location = p; card.rotation_euler = (0.3 * math.sin(6 * t), 0.2, pe.matrix_world.to_euler().z + 2.5 * t)
        card.keyframe_insert('location', frame=f); card.keyframe_insert('rotation_euler', frame=f)
        card.hide_render = not (fh - 10 <= f < fh + 8); card.keyframe_insert('hide_render', frame=f)
    card.hide_render = True; card.keyframe_insert('hide_render', frame=fh + 11)
    stack[j].hide_render = True; stack[j].keyframe_insert('hide_render', frame=fh + 7)
    stack[j].hide_render = False; stack[j].keyframe_insert('hide_render', frame=fh + 8)
# delivery: the whole stack flies into the press door (1310-1326), the door flares
door_w = W(NP_X + DOOR_LX * 1.0, YE - 0.3, 1.5)
bund = boxes_mesh('bundle', [(-0.16, -0.12, -0.12, 0.16, 0.12, 0.12, M_CARD)]); bund.hide_render = True
bund.keyframe_insert('hide_render', frame=FA_ - 1)
for f in range(1306, 1330):
    sc.frame_set(f)
    a_ = pop_p.matrix_world @ Vector((0.27, -0.12, 1.12)); t = K.smooth((f - 1308) / 16.0)
    bund.location = a_.lerp(door_w, t) + Vector((0, 0, 0.5 * math.sin(math.pi * t))); bund.scale = [1.0 - 0.6 * t] * 3
    bund.keyframe_insert('location', frame=f); bund.keyframe_insert('scale', frame=f)
    bund.hide_render = not (1308 <= f < 1324); bund.keyframe_insert('hide_render', frame=f)
for s in stack:
    s.hide_render = True; s.keyframe_insert('hide_render', frame=1308)
K.keyv(S_PRESS, [(1105, 4.0), (1316, 4.0), (1324, 9.0), (1340, 4.5), (1430, 3.5), (1462, 0.5)])

# a few pedestrians further down the street / reading on the pavement
for j, (x, y, yw) in enumerate(((-1.6, 6.8, 0.5), (1.4, 14.5, -2.0), (1.9, 18.8, 2.6), (-0.9, 3.2, 1.2))):
    pe = hinge(x, y, yw, pop_delay(y) + 2, dur=18)
    o = H.make_person('ped%d' % j, h=random.uniform(1.6, 1.8), pose='stand', coat=random.choice([0.5, 1.0]), skirt=(j % 2 == 1), seed=90 + j)
    silh(o); child(o, pe); hat(pe, 1.0, top=(j == 0))

# ---------------- the coin: drops out of the press, rolls to Palmer, 25% slice glows ----------------
CR_ = 1.0
bpy.context.view_layer.update()
roll = bpy.data.objects.new('coin_roll', None); sc.collection.objects.link(roll)
coin, cem, ctx, cage = A.coin_sun(Vector((0, 0, 0)), CR_, strength=1.1, text=(), worn=0.45)
coin.parent = roll; coin.matrix_parent_inverse = Matrix.Identity(4); coin.location = (0, 0, 0)
coin.rotation_euler = (math.radians(90), 0, 0)
for ch in list(coin.children):
    if ch.type == 'MESH' and ch.name.startswith('Plane'):   # camera-facing halo would spin with the rolling coin: drop it
        bpy.data.objects.remove(ch, do_unlink=True)
# the 25% wedge (upper-right quarter when it stops): pie slice mesh on the coin face, own bright emission
X0, X1 = 4.4, 0.55
D = X0 - X1
TH0 = math.radians(45) - D / CR_       # so it ends centred at 45 deg (upper right) after rolling left
bm = bmesh.new(); ctr = bm.verts.new((0, 0, CR_ * 0.075)); ring = []
for i in range(25):
    a = TH0 - math.radians(45) + math.radians(90) * i / 24
    ring.append(bm.verts.new((0.93 * CR_ * math.cos(a), 0.93 * CR_ * math.sin(a), CR_ * 0.075)))
for i in range(24): bm.faces.new((ctr, ring[i], ring[i + 1]))
bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=CR_ * 0.04)
me = bpy.data.meshes.new('wedge'); bm.to_mesh(me); bm.free()
wm, wnt, wout = K.node_mat('wedge')
we = wnt.nodes.new('ShaderNodeEmission'); we.inputs['Color'].default_value = (1.0, 0.72, 0.30, 1); we.inputs['Strength'].default_value = 1.1
wnt.links.new(we.outputs[0], wout.inputs[0]); me.materials.append(wm)
wedge = bpy.data.objects.new('wedge', me); sc.collection.objects.link(wedge); wedge.parent = coin; wedge.pass_index = 1; wedge.visible_shadow = False
# slice cut lines (dark) + "25%" stamped on the slice
for a in (TH0 - math.radians(45), TH0 + math.radians(45)):
    ln_ = boxes_mesh('cut', [(0, -0.018, CR_ * 0.07, 0.95 * CR_, 0.018, CR_ * 0.13, M_INK)])
    ln_.parent = coin; ln_.rotation_euler = (0, 0, a); ln_.pass_index = 1
cu = bpy.data.curves.new('pct', 'FONT'); cu.body = '25%'; cu.font = bpy.data.fonts.load(A.SERIF); cu.size = CR_ * 0.44
cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = CR_ * 0.02
pct = bpy.data.objects.new('pct', cu); sc.collection.objects.link(pct); pct.parent = coin; pct.pass_index = 1
pm_, pnt, pout = K.node_mat('pcttxt'); pe_ = pnt.nodes.new('ShaderNodeEmission'); pe_.inputs['Color'].default_value = (0.32, 0.07, 0.0, 1)
pe_.inputs['Strength'].default_value = 1.0; pnt.links.new(pe_.outputs[0], pout.inputs[0]); cu.materials.append(pm_)
pct.location = (0.50 * CR_ * math.cos(TH0), 0.50 * CR_ * math.sin(TH0), CR_ * 0.125); pct.rotation_euler = (0, 0, TH0 - math.radians(45))
# slice glows + lifts out a little, rest of the coin dims, as he is paid
K.keyv(we.inputs['Strength'], [(1360, 1.1), (1372, 2.3), (1430, 2.3), (1470, 1.4)])
K.keyv(cem.inputs['Strength'], [(1360, 1.1), (1372, 0.55)])
for fr, zz in ((1360, 0.0), (1374, CR_ * 0.12)):
    wedge.location = (0, 0, zz); wedge.keyframe_insert('location', frame=fr)
    pct.location.z = CR_ * 0.125 + zz; pct.keyframe_insert('location', frame=fr)
# motion: hidden in the door, drops from the press (1330-1342), bounces, rolls left to stop at X1 (1372)
YC = YE - 1.0
for f in range(FA_ - 1, FB_ + 2):
    if f < 1330: x, z, ang = X0, 6.5, 0.0
    elif f < 1342:
        t = (f - 1330) / 12.0; x, z, ang = X0, 6.5 + (CR_ - 6.5) * t * t, 0.0
    else:
        t = min(1.0, (f - 1342) / 30.0); e_ = 1 - (1 - t) ** 3
        x = X0 - D * e_; ang = -(D * e_) / CR_
        b_t = (f - 1342) / 12.0
        z = CR_ + (0.35 * math.sin(math.pi * b_t) if b_t < 1 else 0.0)
    m_ = mat_at(x, YC, 0.0, z) @ Matrix.Rotation(ang, 4, 'Y')
    roll.matrix_world = m_; roll.keyframe_insert('location', frame=f); roll.keyframe_insert('rotation_euler', frame=f)
    roll.hide_render = f < 1330; roll.keyframe_insert('hide_render', frame=f)
for o in [coin] + list(coin.children_recursive):
    o.hide_render = True; o.keyframe_insert('hide_render', frame=1329); o.hide_render = False; o.keyframe_insert('hide_render', frame=1330)


# ---------------- gas lamps along both pavements (warm pools, bokeh) ----------------
M_LAMP, _lb = plain('lampglass', (1.0, 0.8, 0.5), emit=(1.0, 0.62, 0.28), estr=3.5)
M_IRON = worn_paint('iron', (0.02, 0.022, 0.025), rough=0.5)
LAMPS = [(1.95, 3.6), (-1.95, 6.3), (1.95, 13.5), (-1.95, 11.2), (2.4, 17.4), (-1.95, 1.2)]
for x, y in LAMPS:
    e = hinge(x, y, 0.0, pop_delay(y) + 2, dur=18)
    it = [(-0.05, -0.05, 0, 0.05, 0.05, 2.9, M_IRON), (-0.11, -0.11, 0, 0.11, 0.11, 0.35, M_IRON),
          (-0.15, -0.15, 2.9, 0.15, 0.15, 2.96, M_IRON), (-0.12, -0.12, 2.96, 0.12, 0.12, 3.32, M_LAMP),
          (-0.17, -0.17, 3.32, 0.17, 0.17, 3.4, M_IRON), (-0.05, -0.05, 3.4, 0.05, 0.05, 3.55, M_IRON)]
    lo = boxes_mesh('lamp', it); child(lo, e); lo.pass_index = 0
    pl = bpy.data.lights.new('gas', 'POINT'); pl.energy = 60; pl.color = (1.0, 0.6, 0.28); pl.shadow_soft_size = 0.12
    plo = bpy.data.objects.new('gas', pl); sc.collection.objects.link(plo); child(plo, e, Matrix.Translation((0, 0, 3.14)))
# dust / paper motes drifting in the lamp light (become soft bokeh with the shallow focus)
M_MOTE, _mb = plain('mote', (1, 0.8, 0.5), emit=(1.0, 0.62, 0.3), estr=1.8)
bm = bmesh.new()
for i in range(110):
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=random.uniform(0.006, 0.014),
                               matrix=Matrix.Translation(W(random.uniform(-2.2, 2.2), random.uniform(2.0, 20.0), random.uniform(0.3, 4.2))))
me = bpy.data.meshes.new('motes'); bm.to_mesh(me); bm.free(); me.materials.append(M_MOTE)
motes = bpy.data.objects.new('motes', me); sc.collection.objects.link(motes); motes.visible_shadow = False
motes.location = (0, 0, 0); motes.keyframe_insert('location', frame=FA_); motes.location = (0.6, 1.2, 0.5); motes.keyframe_insert('location', frame=FB_)
cage.default_value = 0.45   # the old, worn gold coin (same coin as the opening, aged)
# ---------------- light + sky: late day -> dusk; shop windows die, only Palmer's office stays lit ----------------
DUSK = dict(grad=[(0.40, 0.13, 0.045), (0.065, 0.04, 0.075), (0.004, 0.006, 0.026)], glow=(0.8, 0.28, 0.06), stars=0.9)
START = A.DAWN
sun_dir = Vector((0.0, 1.0, 0.06)).normalized()
k, fl = A.sun_lights(Vector((0, 420, 30)), key_e=4.5)
k.energy = 4.5; k.keyframe_insert('energy', frame=1105); k.energy = 1.6; k.keyframe_insert('energy', frame=1450)
k.color = (1.0, 0.74, 0.45); k.keyframe_insert('color', frame=1105); k.color = (1.0, 0.45, 0.2); k.keyframe_insert('color', frame=1450)
A.sky(sc, sun_dir, [(1105, START), (1450, DUSK)], nf=FB_ + 10, clouds=0.12)
_mr = [n for n in sc.world.node_tree.nodes if n.type == 'MAP_RANGE']   # soft horizon band (same as scene 07)
_mr[0].inputs['From Max'].default_value = 0.28; _mr[1].inputs['From Min'].default_value = 0.15; _mr[1].inputs['From Max'].default_value = 0.6
# the coin-sun, sitting on the newspaper roof, sinking behind it
big, bem, btx, bag = A.coin_sun(Vector((0, 420, 26)), 34, text=(), worn=0.45); bag.default_value = 0.6
bl0 = big.location.copy()
big.keyframe_insert('location', frame=1105); big.location = bl0 - Vector((0, 0, 30)); big.keyframe_insert('location', frame=1480)
K.keyv(S_SHOP, [(1105, 2.2), (1380, 2.0), (1440, 0.0)])
K.keyv(S_UP, [(1105, 1.2), (1390, 1.0), (1445, 0.0)])
K.keyv(S_OFF, [(1105, 0.0), (1440, 0.0), (1462, 1.2), (1472, 2.1)])
K.keyv(cfb.inputs['Emission Strength'], [(1105, 0.12), (1430, 0.12), (1450, 0.03)])

# apply the pop-up: each hinge lies flat (rotated back -90 about its facade axis) and folds up with a small overshoot
for e, f0, dur in POP:
    base = e.matrix_world.copy()
    for fr, ang, sy, dz in ((FA_ - 1, -90.0, 0.004, -0.25), (f0, -90.0, 0.004, -0.25), (f0 + int(dur * 0.35), -55.0, 1.0, 0.0), (f0 + int(dur * 0.75), 6.0, 1.0, 0.0), (f0 + dur, 0.0, 1.0, 0.0)):
        e.matrix_world = base @ Matrix.Translation((0, 0, dz)) @ Matrix.Rotation(math.radians(ang), 4, 'X') @ Matrix.Diagonal((1, sy, 1, 1))
        e.keyframe_insert('location', frame=fr); e.keyframe_insert('rotation_euler', frame=fr); e.keyframe_insert('scale', frame=fr)

# ---------------- camera ----------------
cam_d.lens = 22.0; cam_d.keyframe_insert('lens', frame=1105); cam_d.lens = float(os.environ.get('LENS', '24')); cam_d.keyframe_insert('lens', frame=1150)
CAMK = [  # frame, x, y, z, tx, ty, tz (street coords)
    (1105, 0.0, -6.0, 3.0, 0.0, 13.7, 0.16),    # = scene 07's cam_1104: P.on(0,-6,3), pitch 80 deg
    (1122, 0.3, -1.0, 2.6, 0.6, 12.0, 1.3),
    (1152, 1.0, 5.2, 2.1, 1.75, 9.0, 2.55),     # "1841" plaque readable
    (1196, 0.8, 6.6, 1.8, 1.0, 13.0, 2.1),
    (1300, 0.4, 13.0, 1.7, 1.2, 20.0, 2.3),
    (1360, -0.75, 13.6, 1.7, -0.6, 20.2, 2.6),   # coin + office + sign in one frame
    (1425, -0.8, 13.9, 1.7, -0.7, 20.2, 2.6),
    (1472, -1.0, 15.3, 1.75, -2.3, 20.2, 2.85),   # office door centred, sign readable
    (1496, -1.02, 15.4, 1.75, -2.3, 20.2, 2.85),
    (1504, -1.02, 15.4, 1.95, -2.3, 20.2, 3.05),  # starts rising into scene 10
]
def ck(f):
    return K.interp_keys([(c[0],) + c[1:] for c in CAMK], f)
for f in range(FA_ - 1, FB_ + 2):
    x, y, z, tx, ty, tz = ck(f)
    cam.location = W(x, y, z)
    K.look_at(cam, W(tx, ty, tz))
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 1.2; cam_d.dof.keyframe_insert('aperture_fstop', frame=1105); cam_d.dof.aperture_fstop = float(os.environ.get('FSTOP', '1.6')); cam_d.dof.keyframe_insert('aperture_fstop', frame=1150)
cam_d.dof.focus_object = None
for f, dd in ((1105, 9.0), (1150, 4.0), (1200, 6.5), (1300, 6.5), (1360, 5.4), (1430, 5.4), (1472, 5.0)):
    cam_d.dof.focus_distance = dd; cam_d.dof.keyframe_insert('focus_distance', frame=f)
sc.frame_set(1105)
A.finish(sc, haze=float(os.environ.get('HAZE', '0.8')), haze_col=(0.10, 0.06, 0.075), mist_start=4, mist_depth=40,
         glow_thr=float(os.environ.get('GTHR', '0.8')), glow_mix=-0.55)
