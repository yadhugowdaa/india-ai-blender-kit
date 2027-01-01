# Ad Short, shots 1+2 (global frames 1-186, 0-6.2 s)  v5 = TIMES SQUARE canyon (luffy 1 Jan 13:41 UTC)
# 1: street level in a canyon of towers stacked with huge lit ad screens (invented brands), wet street, taxis, crowd;
#    the worn gold coin-sun "$1.3 TRILLION" rises at the far end between the towers; one person in silhouette looks up.
# 2: windows + hoardings switch off in a wave from the far side, the city sinks into sand, sky relights to amber dawn,
#    the coin wears to an ancient face and settles as the dawn sun (hand-off to scene 03 at frame 186/187).
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Matrix
import kit30 as K
import adkit as A
import human_kit

NF = 186
sc, cam, cam_d = A.setup('01'); sc.frame_end = NF
F = lambda t: 1 + t * K.FPS
random.seed(11)
P = A.Planet(float(os.environ.get('PR', '3000')))
hz = P.hz
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------- timing of shot 2 ----------------
T_OFF0, T_OFF1 = 3.7, 5.3      # wave of switch-off (far -> near)
T_SINK0, T_SINK1 = 4.3, 6.2    # city sinks into sand
T_DAWN0, T_DAWN1 = 3.9, 5.9    # relight

# ---------------- ground (streets -> sand) ----------------
gm, gcm = K.streak_grass('ground', (0.010, 0.011, 0.016), (0.030, 0.030, 0.040), sx=30, sy=0.6, sheen=0.0, SPEC=0.6, rough=0.2,
)
P.obj.data.materials.append(gm)
# wet puddles vs dry asphalt: reflections in patches, dry parts catch the long backlit shadows
_nt = gm.node_tree; _b = [n for n in _nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
_tc = _nt.nodes.new('ShaderNodeTexCoord'); _pn = _nt.nodes.new('ShaderNodeTexNoise'); _pn.inputs['Scale'].default_value = 0.22
_pn.inputs['Detail'].default_value = 6; _pn.inputs['Roughness'].default_value = 0.62; _nt.links.new(_tc.outputs['Object'], _pn.inputs['Vector'])
_pr = _nt.nodes.new('ShaderNodeMapRange'); _pr.inputs['From Min'].default_value = 0.50; _pr.inputs['From Max'].default_value = 0.56
_pr.inputs['To Min'].default_value = float(os.environ.get('DRY', '0.4')); _pr.inputs['To Max'].default_value = 0.04
_nt.links.new(_pn.outputs['Fac'], _pr.inputs['Value']); _nt.links.new(_pr.outputs[0], _b.inputs['Roughness'])
SR = 120.0
bpy.ops.mesh.primitive_uv_sphere_add(radius=SR, location=(0, 0, -SR - 160), segments=256, ring_count=128)
sand = bpy.context.active_object; bpy.ops.object.shade_smooth()
sm, _ = K.streak_grass('sand', (0.16, 0.085, 0.035), (0.55, 0.34, 0.15), sx=30, sy=0.6, sheen=0.0)
sand.data.materials.append(sm)
sand.keyframe_insert('location', frame=F(T_SINK0)); sand.location = (0, 0, -SR); sand.keyframe_insert('location', frame=F(T_SINK1))

# ---------------- geometry helpers (one mesh per material = fast) ----------------
class MB:
    def __init__(self): self.v, self.f, self.uv = [], [], []
    def quad(self, a, b, c, d, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
        n = len(self.v); self.v += [a, b, c, d]; self.f.append((n, n + 1, n + 2, n + 3)); self.uv.append(uv)
    def box(self, c, ax, ay, az, hw, hd, h, top=True):
        p = lambda sx, sy, sz: c + ax * (sx * hw) + ay * (sy * hd) + az * (sz * h)
        self.quad(p(-1, -1, 0), p(1, -1, 0), p(1, -1, 1), p(-1, -1, 1))
        self.quad(p(1, -1, 0), p(1, 1, 0), p(1, 1, 1), p(1, -1, 1))
        self.quad(p(1, 1, 0), p(-1, 1, 0), p(-1, 1, 1), p(1, 1, 1))
        self.quad(p(-1, 1, 0), p(-1, -1, 0), p(-1, -1, 1), p(-1, 1, 1))
        if top: self.quad(p(-1, -1, 1), p(1, -1, 1), p(1, 1, 1), p(-1, 1, 1))
    def cyl(self, c, az, r, h, n=12):
        ax = Vector((1, 0, 0)); ay = az.cross(ax).normalized(); ax = ay.cross(az).normalized()
        ring = [c + (ax * math.cos(2 * math.pi * k / n) + ay * math.sin(2 * math.pi * k / n)) * r for k in range(n)]
        for k in range(n):
            a_, b_ = ring[k], ring[(k + 1) % n]
            self.quad(a_, b_, b_ + az * h, a_ + az * h)
        base = len(self.v); self.v += [p + az * h for p in ring]; self.f.append(tuple(range(base, base + n))); self.uv.append(None)
    def obj(self, name, mat):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in self.v], [], self.f); me.update()
        if any(u is not None for u in self.uv):
            L = me.uv_layers.new(name='UVMap')
            for p, u in zip(me.polygons, self.uv):
                if u is None or len(p.loop_indices) != 4: continue
                for li, uu in zip(p.loop_indices, u): L.data[li].uv = uu
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.data.materials.append(mat)
        return o

def frame_at(x, y):
    up = P.up(x, y); ax = Vector((1, 0, 0)); ay = up.cross(ax).normalized(); ax = ay.cross(up).normalized()
    return Vector((x, y, hz(x, y))), ax, ay, up

# ---------------- Times-Square canyon ----------------
CAMY = -12.0
SW = float(os.environ.get('SW', '13.0'))   # half street width to the facade
walls, props, frames_, lamps, taxis, crowd, props2, shops = MB(), MB(), MB(), MB(), MB(), MB(), MB(), MB()
scr_w, scr_t = MB(), MB()   # wide + tall ad screens
def tile(k, nx, ny):
    ti, tj = k % nx, (k // nx) % ny
    return tuple(((ti + 0.01 + u * 0.98) / nx, (tj + 0.01 + v * 0.98) / ny) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)))
def screen(c, ax_, up_, w, h, tall=None):
    tall = (h > w) if tall is None else tall
    mb = scr_t if tall else scr_w
    uv = tile(random.randrange(16), 8 if tall else 4, 2 if tall else 4)
    mb.quad(c - ax_ * (w / 2), c + ax_ * (w / 2), c + ax_ * (w / 2) + up_ * h, c - ax_ * (w / 2) + up_ * h, uv)
    # frame behind + edge
    n = up_.cross(ax_).normalized()
    frames_.box(c + n * 0.4 - up_ * 0.1, ax_, n, up_, w / 2 + 0.25, 0.3, h + 0.2)
for side in (-1, 1):
    y = CAMY + 4.0 + random.uniform(0, 6)
    while y < 150:
        wy = random.uniform(14, 30)
        dist = y - CAMY
        h = random.uniform(70, 105) if dist < 55 else random.uniform(22, 40) + 40 * max(0.0, 1 - (dist - 55) / 60)
        set_back = random.uniform(0, 3.0)
        fx = side * (SW + 2.0 + set_back + max(0.0, dist - 45) * 0.45)
        cy = y + wy / 2
        base, ax, ay, up = frame_at(fx + side * 12, cy)
        # tower: facade plane at x = fx, 24 m deep
        walls.box(base - up * 3, ay, ax, up, wy / 2 - 0.3, 12, h + 3, top=True)
        # facade screens stacked, facing the street (-side * x)
        inward = Vector((-side, 0, 0))
        fax = Vector((0, 1, 0)) if side < 0 else Vector((0, -1, 0))   # screen width axis so the front faces inward
        z = random.uniform(3.5, 6.0)
        while z < min(h - 4, 62 + random.uniform(0, 20)):
            sh = random.uniform(5, 14); sw_ = min(wy - 2, random.uniform(8, 22))
            tall = random.random() < 0.35
            if tall: sw_, sh = min(wy - 2, random.uniform(5, 9)), random.uniform(10, 18)
            c = frame_at(fx, cy + random.uniform(-1, 1))[0] + up * z + inward * 0.45
            screen(c, fax, up, sw_, sh, tall)
            z += sh + random.uniform(0.3, 1.2)
        # floor ledges every ~9 m, rooftop gear
        for lz in range(9, int(h), 9):
            props2.box(frame_at(fx - side * 0.5, cy)[0] + up * lz, ay, ax, up, wy / 2 - 0.2, 0.7, 0.35)
        rt = frame_at(fx + side * 8, cy)[0] + up * h
        props2.cyl(rt, up, 1.6, 4.5, 12); props2.box(rt + ay * 5, ay, ax, up, 0.15, 0.15, random.uniform(8, 20))
        props2.box(rt - ay * 4 + ax * 3, ay, ax, up, 2.5, 2.0, 3.0)
        # ticker band: long thin screen along the facade
        if random.random() < 0.6:
            tz = random.uniform(14, 30)
            c = frame_at(fx, cy)[0] + up * tz + inward * 0.55
            screen(c, fax, up, wy - 0.8, 1.6, False)
        # blade screen near the corner, angled toward the camera (Times Square corner boards)
        if random.random() < 0.55:
            ang = -math.radians(55) * side
            bax = Matrix.Rotation(-ang, 3, 'Z') @ fax
            bz = random.uniform(10, 30)
            c = frame_at(fx - side * 2.0, y + 1.5)[0] + up * bz
            screen(c, bax, up, random.uniform(5, 8), random.uniform(10, 16), True)
        # ground floor shop glow + marquee lamps
        sb = frame_at(fx - side * 0.15, cy)[0] + up * 0.3
        k_ = random.randrange(16); uv = tile(k_, 4, 4)
        shops.quad(sb - fax * (wy / 2 - 1.0), sb + fax * (wy / 2 - 1.0), sb + fax * (wy / 2 - 1.0) + up * 2.8, sb - fax * (wy / 2 - 1.0) + up * 2.8, uv)
        props2.box(sb + up * 3.0 + inward * 0.9, ay, ax, up, wy / 2 - 0.8, 0.9, 0.18)   # awning/marquee
        y += wy + random.uniform(0.0, 1.0)
# far skyline beyond the square (lower, hazy) + a cross-street wall of screens facing the camera
for i in range(90):
    fx = random.uniform(-260, 260); fy = random.uniform(200, 560)
    if abs(fx) < 40 + (fy - 200) * 0.45: continue   # open horizon under the coin-sun
    base, ax, ay, up = frame_at(fx, fy)
    hh = random.uniform(30, 70) if abs(fx) > 60 else random.uniform(45, 62)
    walls.box(base - up * 3, ax, ay, up, random.uniform(6, 14), random.uniform(6, 14), hh + 3)
for side in (-1, 1):
    c = frame_at(side * (SW + 10), 170)[0] + Vector((0, 0, 6))
    screen(c, Vector((1, 0, 0)), Vector((0, 0, 1)), 14, 8, False)
# street: lane marks, taxis, crowd, street lamps
for yy in range(int(CAMY) + 24, 320, 9):
    b0 = frame_at(0, yy)[0]
    props.box(b0 + Vector((0, 0, 0.01)), Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)), 0.08, 1.5, 0.005)
for yy_ in (CAMY + 15.0, CAMY + 52.0):
    for xx_ in [(-SW + 1.6) + j * 1.15 for j in range(int((2 * SW - 3.2) / 1.15) + 1)]:
        b0 = frame_at(xx_, yy_)[0]
        props.box(b0 + Vector((0, 0, 0.01)), Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)), 0.32, 1.7, 0.006)
for xx_, yy_ in ((-3.5, CAMY + 9), (4.2, CAMY + 24), (-1.2, CAMY + 36)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.42, depth=0.03, location=frame_at(xx_, yy_)[0] + Vector((0, 0, 0.005)))
    mh = bpy.context.active_object
    mhm = bpy.data.materials.new('manhole'); mhm.use_nodes = True
    _bb = mhm.node_tree.nodes['Principled BSDF']; _bb.inputs['Base Color'].default_value = (0.02, 0.018, 0.016, 1); _bb.inputs['Metallic'].default_value = 0.9; _bb.inputs['Roughness'].default_value = 0.35
    mh.data.materials.append(mhm)
for i in range(int(os.environ.get('NTAXI', '26'))):
    tx = random.choice((-5.2, -1.9, 1.9, 5.2)) + random.uniform(-0.3, 0.3); ty = random.uniform(CAMY + 14, 240)
    b0, ax, ay, up = frame_at(tx, ty)
    taxis.box(b0 + up * 0.25, ax, ay, up, 0.95, 2.3, 0.75)
    taxis.box(b0 + up * 1.0 + ay * 0.2, ax, ay, up, 0.8, 1.2, 0.55)
    lamps.box(b0 + up * 0.55 - ay * 2.32, ax, ay, up, 0.75, 0.03, 0.12)   # lights
CROWD_PTS = []
for i in range(int(os.environ.get('NCROWD', '420'))):
    side = random.choice((-1, 1)); cx_ = side * random.uniform(SW - 1.2, SW + 1.6); cy_ = random.uniform(CAMY + 8, 260)
    if random.random() < 0.12: cx_ = random.uniform(-SW + 1, SW - 1); cy_ = random.uniform(CAMY + 10, 60)   # crossing
    b0, ax, ay, up = frame_at(cx_, cy_)
    CROWD_PTS.append((b0, random.uniform(0, 6.283), random.randrange(6)))
# far crowd filling the street to the horizon (his crowds run all the way to the sun)
for i in range(int(os.environ.get('NCROWD2', '700'))):
    cy_ = 60 + (random.random() ** 0.7) * 560; w_ = SW + 2 + max(0, cy_ - 150) * 0.35
    b0, ax, ay, up = frame_at(random.uniform(-w_, w_), cy_)
    if abs(b0.x) < 1.6 and cy_ < 200: continue   # keep a lane open down the middle
    CROWD_PTS.append((b0, random.choice((0.0, 3.1416)) + random.uniform(-0.4, 0.4), random.randrange(6)))
for yy in range(int(CAMY) + 20, 160, 38):
    for side in (-1, 1):
        b0, ax, ay, up = frame_at(side * (SW - 1.0), yy)
        props2.box(b0, ax, ay, up, 0.09, 0.09, 5.5)
        props2.box(b0 + up * 5.3 - Vector((side * 2.5, 0, 0)), ax, ay, up, 2.5, 0.07, 0.07)
        props2.box(b0 + up * 4.6 - Vector((side * 4.2, 0, 0)), ax, ay, up, 0.18, 0.18, 0.7)
        lamps.box(b0 + up * 4.85 - Vector((side * 4.2, 0.2, 0)), ax, ay, up, 0.08, 0.02, 0.08)
for side in (-1, 1):
    y_ = CAMY + 6
    while y_ < 140:
        ln = random.uniform(4, 9)
        b0, ax, ay, up = frame_at(side * (SW + 1.6), y_ + ln / 2)
        props2.box(b0 + up * 3.4, ax, ay, up, 1.2, ln / 2, 0.12)
        y_ += ln + random.uniform(1, 6)
for yy in range(int(CAMY) + 10, 300, 22):
    for side in (-1, 1):
        b0, ax, ay, up = frame_at(side * (SW - 0.6), yy)
        props.box(b0, ax, ay, up, 0.06, 0.06, 6.5)
        lamps.box(b0 + up * 6.5 - Vector((side * 0.8, 0, 0)), ax, ay, up, 0.5, 0.15, 0.08)

# ---------------- materials ----------------
def wave_off(nt, strength_sock_from):
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sep.inputs[0])
    cmb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(sep.outputs['X'], cmb.inputs[0]); nt.links.new(sep.outputs['Y'], cmb.inputs[1])
    off = nt.nodes.new('ShaderNodeVectorMath'); off.operation = 'DISTANCE'; off.inputs[1].default_value = (0, 360, 0)
    nt.links.new(cmb.outputs[0], off.inputs[0])
    T = nt.nodes.new('ShaderNodeValue')
    for fr, v in ((F(T_OFF0), -5.0), (F(T_OFF1), 420.0)):
        T.outputs[0].default_value = v; T.outputs[0].keyframe_insert('default_value', frame=fr)
    sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'
    nt.links.new(T.outputs[0], sub.inputs[0]); nt.links.new(off.outputs['Value'], sub.inputs[1])
    on = nt.nodes.new('ShaderNodeMapRange'); on.inputs['From Min'].default_value = 0.0; on.inputs['From Max'].default_value = 8.0
    on.inputs['To Min'].default_value = 1.0; on.inputs['To Max'].default_value = 0.0
    nt.links.new(sub.outputs[0], on.inputs['Value'])
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
    nt.links.new(strength_sock_from, mu.inputs[0]); nt.links.new(on.outputs[0], mu.inputs[1])
    return mu.outputs[0]

WARM = (1.0, 0.62, 0.30)
def rim_emission(nt, bsdf_out, col=WARM, k=0.35):
    k = k * float(os.environ.get('RIMK', '1.0'))
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.25
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 3.0
    nt.links.new(lw.outputs['Fresnel'], pw.inputs[0])
    st = nt.nodes.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.inputs[1].default_value = k
    nt.links.new(pw.outputs[0], st.inputs[0])
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*col, 1)
    nt.links.new(wave_off(nt, st.outputs[0]), e.inputs['Strength'])
    ad = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(bsdf_out, ad.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[1])
    return ad.outputs[0]

# tower walls: dark glass/stone with window rows
m, nt, out = K.node_mat('walls')
b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.22; b.inputs['Specular IOR Level'].default_value = 0.6; b.inputs['Metallic'].default_value = 0.5
geo = nt.nodes.new('ShaderNodeNewGeometry')
sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sep.inputs[0])
uu = nt.nodes.new('ShaderNodeMath'); uu.operation = 'ADD'; nt.links.new(sep.outputs['X'], uu.inputs[0]); nt.links.new(sep.outputs['Y'], uu.inputs[1])
cm = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(uu.outputs[0], cm.inputs[0]); nt.links.new(sep.outputs['Z'], cm.inputs[1])
br = nt.nodes.new('ShaderNodeTexBrick'); br.offset = 0.0; br.squash = 1.0
br.inputs['Scale'].default_value = 0.7; br.inputs['Mortar Size'].default_value = 0.12; br.inputs['Brick Width'].default_value = 0.55
br.inputs['Row Height'].default_value = 1.0; br.inputs['Bias'].default_value = 0.0
br.inputs['Color1'].default_value = (0, 0, 0, 1); br.inputs['Color2'].default_value = (1, 1, 1, 1); br.inputs['Mortar'].default_value = (0, 0, 0, 1)
nt.links.new(cm.outputs[0], br.inputs['Vector'])
lit = nt.nodes.new('ShaderNodeMath'); lit.operation = 'GREATER_THAN'; lit.inputs[1].default_value = 0.80
nt.links.new(br.outputs['Color'], lit.inputs[0])
win = nt.nodes.new('ShaderNodeMath'); win.operation = 'SUBTRACT'; win.inputs[0].default_value = 1.0
nt.links.new(br.outputs['Fac'], win.inputs[1])
wall_col = nt.nodes.new('ShaderNodeMix'); wall_col.data_type = 'RGBA'
nt.links.new(win.outputs[0], wall_col.inputs['Factor'])
wall_col.inputs[6].default_value = (0.010, 0.010, 0.013, 1); wall_col.inputs[7].default_value = (0.004, 0.006, 0.011, 1)
nt.links.new(wall_col.outputs[2], b.inputs['Base Color'])
wl = nt.nodes.new('ShaderNodeMath'); wl.operation = 'MULTIPLY'; nt.links.new(win.outputs[0], wl.inputs[0]); nt.links.new(lit.outputs[0], wl.inputs[1])
wz = nt.nodes.new('ShaderNodeMath'); wz.operation = 'MULTIPLY'; wz.inputs[1].default_value = 0.7; nt.links.new(sep.outputs['Z'], wz.inputs[0])
wf = nt.nodes.new('ShaderNodeMath'); wf.operation = 'FRACT'; nt.links.new(wz.outputs[0], wf.inputs[0])
wg = nt.nodes.new('ShaderNodeMath'); wg.operation = 'POWER'; wg.inputs[1].default_value = 2.0; nt.links.new(wf.outputs[0], wg.inputs[0])
wg2 = nt.nodes.new('ShaderNodeMath'); wg2.operation = 'MULTIPLY_ADD'; wg2.inputs[1].default_value = 0.9; wg2.inputs[2].default_value = 0.25
nt.links.new(wg.outputs[0], wg2.inputs[0])
wl2 = nt.nodes.new('ShaderNodeMath'); wl2.operation = 'MULTIPLY'; nt.links.new(wl.outputs[0], wl2.inputs[0]); nt.links.new(wg2.outputs[0], wl2.inputs[1])
wst = nt.nodes.new('ShaderNodeMath'); wst.operation = 'MULTIPLY'; wst.inputs[1].default_value = float(os.environ.get('WIN', '0.9'))
nt.links.new(wl2.outputs[0], wst.inputs[0])
we = nt.nodes.new('ShaderNodeEmission'); we.inputs['Color'].default_value = (1.0, 0.70, 0.40, 1); nt.links.new(wave_off(nt, wst.outputs[0]), we.inputs['Strength'])
ad = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(b.outputs[0], ad.inputs[0]); nt.links.new(we.outputs[0], ad.inputs[1])
nt.links.new(rim_emission(nt, ad.outputs[0], k=0.08), out.inputs[0])
walls.obj('walls', m); m_walls = m

def plain(name, col, rough=0.6, rim=0.35):
    m, nt, out = K.node_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    nt.links.new(rim_emission(nt, b.outputs[0], k=rim), out.inputs[0])
    return m
props.obj('props', plain('props', (0.25, 0.23, 0.2), 0.6, 0.05))
props2.obj('props2', plain('ledges', (0.02, 0.02, 0.025), 0.5, 0.2))
frames_.obj('frames', plain('steel', (0.03, 0.03, 0.035), 0.4, 0.4))
taxis.obj('taxis', plain('taxi', (0.50, 0.30, 0.03), 0.2, 0.15))
_sil = A.silhouette_mat()
_var = []
for v in range(6):
    pm_ = human_kit.make_person('crowd%d' % v, h=random.uniform(1.62, 1.85), build=random.uniform(0.9, 1.15), pose=('walk' if v % 2 else 'stand'),
                                phase=random.random(), coat=random.choice((0.0, 0.5, 0.8)), skirt=(v == 4), seed=10 + v)
    pm_.data.materials.clear(); pm_.data.materials.append(_sil)
    for p_ in pm_.data.polygons: p_.material_index = 0
    pm_.location = (0, 0, -500); _var.append(pm_)
_crowd_objs = []
for b0, rot, v in CROWD_PTS:
    o = _var[v].copy(); sc.collection.objects.link(o); o.location = b0; o.rotation_euler = (0, 0, rot); _crowd_objs.append(o)

def screen_mat(name, atlas):
    m, nt, out = K.node_mat(name)
    uvn = nt.nodes.new('ShaderNodeUVMap'); img = nt.nodes.new('ShaderNodeTexImage'); img.interpolation = 'Cubic'
    img.image = bpy.data.images.load(os.path.join(HERE, atlas)); nt.links.new(uvn.outputs[0], img.inputs['Vector'])
    # narrower range: slight desat + warm grade so the gold coin stays the hero
    hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = float(os.environ.get('SSAT', '0.78'))
    nt.links.new(img.outputs['Color'], hs.inputs['Color'])
    tint = nt.nodes.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'; tint.inputs['Factor'].default_value = 1.0
    nt.links.new(hs.outputs[0], tint.inputs[6]); tint.inputs[7].default_value = (1.0, 0.9, 0.8, 1)
    # LED pixel grid (subtle) so they read as screens, not paper
    tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 900; wv.wave_profile = 'SAW'
    nt.links.new(tc.outputs['UV'], wv.inputs['Vector'])
    px = nt.nodes.new('ShaderNodeMapRange'); px.inputs['To Min'].default_value = 0.82; px.inputs['To Max'].default_value = 1.0
    nt.links.new(wv.outputs['Fac'], px.inputs['Value'])
    pm = nt.nodes.new('ShaderNodeMath'); pm.operation = 'MULTIPLY'; pm.inputs[1].default_value = float(os.environ.get('SCR', '2.2'))
    nt.links.new(px.outputs[0], pm.inputs[0])
    e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(tint.outputs[2], e.inputs['Color']); nt.links.new(wave_off(nt, pm.outputs[0]), e.inputs['Strength'])
    nt.links.new(e.outputs[0], out.inputs[0])
    return m
scr_w.obj('screens_w', screen_mat('scrw', 'ads_wide.png'))
_sm = screen_mat('shops', 'ads_wide.png')
shops.obj('shops', _sm)
scr_t.obj('screens_t', screen_mat('scrt', 'ads_tall.png'))
m, nt, out = K.node_mat('lamps')
lv = nt.nodes.new('ShaderNodeValue'); lv.outputs[0].default_value = 2.2
le = nt.nodes.new('ShaderNodeEmission'); le.inputs['Color'].default_value = (1.0, 0.74, 0.45, 1)
nt.links.new(wave_off(nt, lv.outputs[0]), le.inputs['Strength']); nt.links.new(le.outputs[0], out.inputs[0])
lamps.obj('lamps', m)
city = [o for o in sc.objects if o.name in ('walls', 'props', 'props2', 'shops', 'frames', 'taxis', 'screens_w', 'screens_t', 'lamps')] + _crowd_objs

# steam from street vents + haze cards between near and far towers (camera-only soft cards)
for i, (sx_, sy_, sw_, sh_) in enumerate(((-4.0, 22, 5, 9), (5.5, 38, 6, 11), (-2.0, 62, 9, 14), (3.0, 95, 14, 18))):
    bpy.ops.mesh.primitive_plane_add(size=1); st_ = bpy.context.active_object
    st_.location = frame_at(sx_, sy_)[0] + Vector((0, 0, sh_ / 2)); st_.scale = (sw_, sh_, 1); st_.rotation_euler = (math.radians(90), 0, 0)
    m_, nt_, out_ = K.node_mat('steam%d' % i)
    tc_ = nt_.nodes.new('ShaderNodeTexCoord'); nz_ = nt_.nodes.new('ShaderNodeTexNoise'); nz_.noise_dimensions = '4D'
    nz_.inputs['Scale'].default_value = 2.2; nz_.inputs['Detail'].default_value = 5; K.keyv(nz_.inputs['W'], [(1, i * 3.0), (NF, i * 3.0 + 1.2)])
    mpp = nt_.nodes.new('ShaderNodeMapping'); mpp.inputs['Scale'].default_value = (1.0, 0.6, 1.0)
    K.keyv(mpp.inputs['Location'], [(1, (0, 0, 0)), (NF, (0, -0.5, 0))])
    nt_.links.new(tc_.outputs['Object'], mpp.inputs['Vector']); nt_.links.new(mpp.outputs[0], nz_.inputs['Vector'])
    gr_ = nt_.nodes.new('ShaderNodeTexGradient'); gr_.gradient_type = 'SPHERICAL'
    gm_ = nt_.nodes.new('ShaderNodeMapping'); gm_.inputs['Scale'].default_value = (2.0, 2.0, 2.0)
    nt_.links.new(tc_.outputs['Object'], gm_.inputs['Vector']); nt_.links.new(gm_.outputs[0], gr_.inputs['Vector'])
    am = nt_.nodes.new('ShaderNodeMapRange'); am.inputs['From Min'].default_value = 0.45; am.inputs['From Max'].default_value = 0.8
    am.inputs['To Max'].default_value = 0.35 if i < 2 else 0.22; nt_.links.new(nz_.outputs['Fac'], am.inputs['Value'])
    am2 = nt_.nodes.new('ShaderNodeMath'); am2.operation = 'MULTIPLY'; nt_.links.new(am.outputs[0], am2.inputs[0]); nt_.links.new(gr_.outputs['Fac'], am2.inputs[1])
    e_ = nt_.nodes.new('ShaderNodeEmission'); e_.inputs['Color'].default_value = (0.9, 0.62, 0.42, 1); e_.inputs['Strength'].default_value = 0.6
    tr_ = nt_.nodes.new('ShaderNodeBsdfTransparent'); mx_ = nt_.nodes.new('ShaderNodeMixShader')
    nt_.links.new(am2.outputs[0], mx_.inputs[0]); nt_.links.new(tr_.outputs[0], mx_.inputs[1]); nt_.links.new(e_.outputs[0], mx_.inputs[2])
    nt_.links.new(mx_.outputs[0], out_.inputs[0]); st_.data.materials.append(m_)
    st_.visible_shadow = False; st_.visible_diffuse = False; st_.visible_glossy = False
    city.append(st_)

# the one person in the street, back to camera, looking up at the coin
sil = A.silhouette_mat()
import human_kit2
man = human_kit2.make_figure('man', kind='gent', h=1.78, pose='stand', seed=3, hat=False, cols=dict(coat=(0.012, 0.011, 0.012), trous=(0.01, 0.01, 0.012)))
man.data.materials.clear(); man.data.materials.append(sil)
for p_ in man.data.polygons: p_.material_index = 0
man.location = frame_at(0.6, CAMY + 7.0)[0]
man.rotation_euler = (math.radians(-6), 0, math.radians(180))
city.append(man)

# ---------------- the coin-sun (worn gold, rising behind the skyline) ----------------
CR = float(os.environ.get('CR', '300')); CY = 700.0
coin, cem, txts, age = A.coin_sun(Vector((0, CY, 0)), CR, worn=0.45)
CZ0, CZ1, CZ2 = float(os.environ.get('CZ0', '-200')), float(os.environ.get('CZ1', '70')), float(os.environ.get('CZ2', '5'))
for t, z in ((0.0, CZ0), (3.2, CZ1), (3.9, CZ1 + 2)):
    coin.location = (0, CY, z); coin.keyframe_insert('location', frame=F(t))
coin.keyframe_insert('scale', frame=F(3.9))
coin.location = (0, 560.0, 5.0); coin.keyframe_insert('location', frame=F(6.2))
coin.scale = (150.0 / CR,) * 3; coin.keyframe_insert('scale', frame=F(6.2))
# text sits high while the coin is half under the horizon, slides to the standard layout by the Egypt join
for o_, ylift, sc_ in zip(txts, (0.24, 0.42), (0.85, 0.9)):
    y0 = o_.location.y; o_.location.y = y0 + CR * ylift; o_.scale = (sc_,) * 3
    o_.keyframe_insert('location', frame=F(3.9)); o_.keyframe_insert('scale', frame=F(3.9))
    o_.location.y = y0; o_.scale = (1, 1, 1); o_.keyframe_insert('location', frame=F(6.0)); o_.keyframe_insert('scale', frame=F(6.0))
age.default_value = 0.0; age.keyframe_insert('default_value', frame=F(4.0)); age.default_value = 1.0; age.keyframe_insert('default_value', frame=F(5.6))
for o in txts:
    o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=F(4.3)); o.scale = (0.001, 0.001, 0.001); o.keyframe_insert('scale', frame=F(5.1))

# the city sinks into the sand behind the switch-off wave (shot 2)
for o in city + [P.obj]:
    o.location = o.location.copy(); o.keyframe_insert('location', frame=F(T_SINK0))
    o.location = o.location - Vector((0, 0, 420.0)); o.keyframe_insert('location', frame=F(T_SINK1))
    o.location = o.location + Vector((0, 0, 420.0))

# ---------------- lights + sky ----------------
sun_dir = Vector((0, CY, CZ1))
k, f = A.sun_lights(sun_dir, key_e=float(os.environ.get('KEYE', '3.0')), key_col=(1.0, 0.66, 0.36), fill_e=0.35, fill_col=(0.45, 0.55, 1.0))
k.keyframe_insert('energy', frame=F(T_DAWN0)); k.energy = 5.0; k.keyframe_insert('energy', frame=F(T_DAWN1))
A.sky(sc, (0, 1, 0.06), [(F(T_DAWN0), A.DUSK_BLUE), (F(T_DAWN1), A.DAWN)], glow_pow=22.0, clouds=0.0, nf=NF)
A.cloud_deck(420, 5000, Vector((0, CY, CZ1)), density=0.5, scale=6, stretch=3.5, nf=NF, center=(0, 600))
A.cloud_deck(260, 3200, Vector((0, CY, CZ1)), density=0.42, scale=10, stretch=4, lit_pow=9, nf=NF, center=(0, 700))

# ---------------- camera: slow push over the rooftops ----------------
cam_d.lens = float(os.environ.get('LENS', '24'))
CH = float(os.environ.get('CAMH', '2.2'))
PIT = float(os.environ.get('PIT', '97.0'))
for t, yy, pitch in ((0.0, CAMY - 1.0, PIT), (3.9, CAMY + 1.2, PIT + 0.3)):
    cam.location = (0, yy, hz(0, yy) + CH); cam.rotation_euler = (math.radians(pitch), 0, 0)
    cam.keyframe_insert('location', frame=F(t)); cam.keyframe_insert('rotation_euler', frame=F(t))
ey = -28.0; ez = math.sqrt(SR * SR - ey * ey) - SR + 17.0
cam.location = (0, ey, ez); cam.rotation_euler = (math.radians(86.7), 0, 0)
cam.keyframe_insert('location', frame=F(6.2)); cam.keyframe_insert('rotation_euler', frame=F(6.2))

A.finish(sc, haze=float(os.environ.get('HAZE', '0.5')), haze_col=(0.13, 0.085, 0.08), mist_start=45, mist_depth=650, glow_thr=0.8, glow_mix=-0.55)
