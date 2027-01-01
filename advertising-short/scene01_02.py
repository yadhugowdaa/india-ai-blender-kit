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
S10 = bool(os.environ.get('S10'))   # scene 10 ending: same world, frames 1601-1701 = this timeline's 0-3.33 s
FOFF = 1600 if S10 else 0
F = lambda t: 1 + FOFF + t * K.FPS
random.seed(11)
P = A.Planet(float(os.environ.get('PR', '3000')))
hz = P.hz
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('OUT', os.path.join(HERE, 'frames', 's10' if os.environ.get('S10') else 'v8', ''))   # v8 = grounded props + shared banded sun; s10 = ending

# ---------------- timing of shot 2 ----------------
T_OFF0, T_OFF1 = 3.7, 5.3      # wave of switch-off (far -> near)
T_SINK0, T_SINK1 = 4.3, 6.2    # city sinks into sand
T_DAWN0, T_DAWN1 = 3.9, 5.9    # relight

# ---------------- ground (streets -> sand) ----------------
gm, gcm = K.streak_grass('ground', (0.010, 0.011, 0.016), (0.030, 0.030, 0.040), sx=30, sy=0.6, sheen=0.0, SPEC=0.6, rough=0.2,
)
P.obj.data.materials.append(gm)
P.true_surface()
# wet puddles vs dry asphalt: reflections in patches, dry parts catch the long backlit shadows
_nt = gm.node_tree; _b = [n for n in _nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
_tc = _nt.nodes.new('ShaderNodeTexCoord'); _pn = _nt.nodes.new('ShaderNodeTexNoise'); _pn.inputs['Scale'].default_value = 0.22
_pn.inputs['Detail'].default_value = 6; _pn.inputs['Roughness'].default_value = 0.62; _nt.links.new(_tc.outputs['Object'], _pn.inputs['Vector'])
_pr = _nt.nodes.new('ShaderNodeMapRange'); _pr.inputs['From Min'].default_value = 0.46; _pr.inputs['From Max'].default_value = 0.51
_pr.inputs['To Min'].default_value = float(os.environ.get('DRY', '0.4')); _pr.inputs['To Max'].default_value = 0.04
_nt.links.new(_pn.outputs['Fac'], _pr.inputs['Value'])
_dz = _nt.nodes.new('ShaderNodeVectorMath'); _dz.operation = 'DISTANCE'; _dz.inputs[1].default_value = (0.6, -5.0, 0)
_sx = _nt.nodes.new('ShaderNodeSeparateXYZ'); _nt.links.new(_tc.outputs['Object'], _sx.inputs[0])
_cz = _nt.nodes.new('ShaderNodeCombineXYZ'); _nt.links.new(_sx.outputs['X'], _cz.inputs[0]); _nt.links.new(_sx.outputs['Y'], _cz.inputs[1])
_nt.links.new(_cz.outputs[0], _dz.inputs[0])
_dm = _nt.nodes.new('ShaderNodeMapRange'); _dm.inputs['From Min'].default_value = 1.2; _dm.inputs['From Max'].default_value = 3.0
_dm.inputs['To Min'].default_value = float(os.environ.get('DRY', '0.4')); _dm.inputs['To Max'].default_value = 0.0; _nt.links.new(_dz.outputs['Value'], _dm.inputs['Value'])
_mx = _nt.nodes.new('ShaderNodeMath'); _mx.operation = 'MAXIMUM'; _nt.links.new(_pr.outputs[0], _mx.inputs[0]); _nt.links.new(_dm.outputs[0], _mx.inputs[1])
_nt.links.new(_mx.outputs[0], _b.inputs['Roughness'])
# grain + cracks (voronoi cell edges) as bump, cracks also darken the base colour
_gn = _nt.nodes.new('ShaderNodeTexNoise'); _gn.inputs['Scale'].default_value = 240.0; _gn.inputs['Detail'].default_value = 3; _nt.links.new(_tc.outputs['Object'], _gn.inputs['Vector'])
_vo = _nt.nodes.new('ShaderNodeTexVoronoi'); _vo.feature = 'DISTANCE_TO_EDGE'; _vo.inputs['Scale'].default_value = 0.9
_wp = _nt.nodes.new('ShaderNodeTexNoise'); _wp.inputs['Scale'].default_value = 0.8; _nt.links.new(_tc.outputs['Object'], _wp.inputs['Vector'])
_wv = _nt.nodes.new('ShaderNodeMix'); _wv.data_type = 'VECTOR'; _wv.inputs['Factor'].default_value = 0.35
_nt.links.new(_tc.outputs['Object'], _wv.inputs[4]); _nt.links.new(_wp.outputs['Color'], _wv.inputs[5]); _nt.links.new(_wv.outputs[1], _vo.inputs['Vector'])
_ck = _nt.nodes.new('ShaderNodeMapRange'); _ck.inputs['From Min'].default_value = 0.0; _ck.inputs['From Max'].default_value = 0.008
_ck.inputs['To Min'].default_value = 0.0; _ck.inputs['To Max'].default_value = 1.0; _nt.links.new(_vo.outputs['Distance'], _ck.inputs['Value'])
_ckm = _nt.nodes.new('ShaderNodeMath'); _ckm.operation = 'MULTIPLY_ADD'; _nt.links.new(_gn.outputs['Fac'], _ckm.inputs[0]); _ckm.inputs[1].default_value = 0.25; _nt.links.new(_ck.outputs[0], _ckm.inputs[2])
_bp = _nt.nodes.new('ShaderNodeBump'); _bp.inputs['Strength'].default_value = 0.07; _bp.inputs['Distance'].default_value = 0.02
_nt.links.new(_gn.outputs['Fac'], _bp.inputs['Height']); _nt.links.new(_bp.outputs['Normal'], _b.inputs['Normal'])
_bl = _b.inputs['Base Color'].links
if _bl:
    _src = _bl[0].from_socket; _dk = _nt.nodes.new('ShaderNodeMix'); _dk.data_type = 'RGBA'; _dk.blend_type = 'MULTIPLY'
    _inv0 = _nt.nodes.new('ShaderNodeMath'); _inv0.operation = 'SUBTRACT'; _inv0.inputs[0].default_value = 1.0; _nt.links.new(_ck.outputs[0], _inv0.inputs[1])
    _cmk = _nt.nodes.new('ShaderNodeTexNoise'); _cmk.inputs['Scale'].default_value = 0.5; _nt.links.new(_tc.outputs['Object'], _cmk.inputs['Vector'])
    _cmr = _nt.nodes.new('ShaderNodeMapRange'); _cmr.inputs['From Min'].default_value = 0.52; _cmr.inputs['From Max'].default_value = 0.6; _nt.links.new(_cmk.outputs['Fac'], _cmr.inputs['Value'])
    _inv = _nt.nodes.new('ShaderNodeMath'); _inv.operation = 'MULTIPLY'; _nt.links.new(_inv0.outputs[0], _inv.inputs[0]); _nt.links.new(_cmr.outputs[0], _inv.inputs[1])
    _nt.links.new(_inv.outputs[0], _dk.inputs['Factor']); _nt.links.new(_src, _dk.inputs[6]); _dk.inputs[7].default_value = (0.3, 0.3, 0.3, 1)
    _nt.links.new(_dk.outputs[2], _b.inputs['Base Color'])
SR = 120.0
bpy.ops.mesh.primitive_uv_sphere_add(radius=SR, location=(0, 0, -SR - 160), segments=256, ring_count=128)
sand = bpy.context.active_object; bpy.ops.object.shade_smooth()
sm, _ = K.streak_grass('sand', (0.16, 0.085, 0.035), (0.55, 0.34, 0.15), sx=30, sy=0.6, sheen=0.0)
sand.data.materials.append(sm)
sand.keyframe_insert('location', frame=F(5.15)); sand.location = (0, 0, -SR); sand.keyframe_insert('location', frame=F(T_SINK1))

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
ROOFS = []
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
        ROOFS.append((frame_at(fx + side * 12, cy)[0] + up * h, ay, ax, up, wy / 2 - 0.3, 12.0, side))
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
paint = MB()
for yy_ in (CAMY + 15.0, CAMY + 52.0):
    for xx_ in [(-SW + 1.6) + j * 1.15 for j in range(int((2 * SW - 3.2) / 1.15) + 1)]:
        b0 = frame_at(xx_, yy_)[0] + Vector((0, 0, 0.004))
        paint.quad(b0 + Vector((-0.32, -1.7, 0)), b0 + Vector((0.32, -1.7, 0)), b0 + Vector((0.32, 1.7, 0)), b0 + Vector((-0.32, 1.7, 0)))
for xx_, yy_ in ((-3.5, CAMY + 9), (4.2, CAMY + 24), (-1.2, CAMY + 36)):
    bpy.ops.mesh.primitive_circle_add(vertices=40, radius=0.42, fill_type='NGON', location=frame_at(xx_, yy_)[0] + Vector((0, 0, 0.003)))
    mh = bpy.context.active_object
    mhm = bpy.data.materials.new('manhole'); mhm.use_nodes = True
    _bb = mhm.node_tree.nodes['Principled BSDF']; _bb.inputs['Base Color'].default_value = (0.02, 0.018, 0.016, 1); _bb.inputs['Metallic'].default_value = 0.9; _bb.inputs['Roughness'].default_value = 0.35
    mh.data.materials.append(mhm)
glass, tail, head, tyres = MB(), MB(), MB(), MB()
def car_body(b0, ax, ay, up):
    # sedan cab: sill, body with sloped hood/boot, glass cabin, 4 wheels, tail + head lights, roof sign
    P_ = lambda x, y, z: b0 + ax * x + ay * y + up * z
    W, L = 0.92, 2.35
    prof = [(-L, 0.38), (-L, 0.78), (-2.05, 0.86), (-1.25, 0.88), (1.05, 0.88), (1.9, 0.82), (L, 0.72), (L, 0.38)]
    for (y1, z1), (y2, z2) in zip(prof, prof[1:]):
        taxis.quad(P_(-W, y1, z1), P_(W, y1, z1), P_(W, y2, z2), P_(-W, y2, z2))
    for sgn in (-1, 1):
        pts = [P_(sgn * W, y, z) for y, z in prof] + [P_(sgn * W, L, 0.25), P_(sgn * W, -L, 0.25)]
        for i_ in range(len(prof) - 1):
            a_, b_ = prof[i_], prof[i_ + 1]
            taxis.quad(P_(sgn * W, a_[0], 0.25), P_(sgn * W, b_[0], 0.25), P_(sgn * W, b_[0], b_[1]), P_(sgn * W, a_[0], a_[1]))
    taxis.quad(P_(-W, -L, 0.25), P_(W, -L, 0.25), P_(W, -L, 0.38), P_(-W, -L, 0.38)); taxis.quad(P_(-W, L, 0.25), P_(W, L, 0.25), P_(W, L, 0.38), P_(-W, L, 0.38))
    # cabin: glass sides and screens, dark roof
    cw, cb, cf, rb, rf, zt = 0.80, -1.25, 1.05, -0.85, 0.55, 1.42
    for sgn in (-1, 1):
        glass.quad(P_(sgn * W * 0.97, cb, 0.88), P_(sgn * W * 0.97, cf, 0.88), P_(sgn * cw, rf, zt), P_(sgn * cw, rb, zt))
    glass.quad(P_(-W * 0.97, cf, 0.88), P_(W * 0.97, cf, 0.88), P_(cw, rf, zt), P_(-cw, rf, zt))
    glass.quad(P_(-W * 0.97, cb, 0.88), P_(W * 0.97, cb, 0.88), P_(cw, rb, zt), P_(-cw, rb, zt))
    taxis.quad(P_(-cw, rb, zt), P_(cw, rb, zt), P_(cw, rf, zt), P_(-cw, rf, zt))
    taxis.box(P_(0, -0.15, zt), ax, ay, up, 0.3, 0.1, 0.16)   # roof sign
    for sy_ in (-1.5, 1.45):
        for sx_ in (-1, 1):
            tyres.cyl(P_(sx_ * (W + 0.02), sy_, 0.34) - ax * sx_ * 0.11, ax * sx_, 0.34, 0.22, 14)
    for sx_ in (-1, 1):
        tail.box(P_(sx_ * 0.68, -L - 0.01, 0.58), ax, ay, up, 0.2, 0.02, 0.09)
        head.box(P_(sx_ * 0.66, L + 0.01, 0.55), ax, ay, up, 0.18, 0.02, 0.08)
for i in range(int(os.environ.get('NTAXI', '26'))):
    tx = (-5.2, 5.2, -1.9, 1.9)[i % 4] + random.uniform(-0.3, 0.3)
    ty = (CAMY + 19, CAMY + 26, CAMY + 34, CAMY + 45, 40, 52, 66, 80)[i] if i < 8 else random.uniform(60, 240)
    b0, ax, ay, up = frame_at(tx, ty)
    if random.random() < 0.5: ay = -ay; ax = -ax   # half drive away, half toward
    car_body(b0, ax, ay, up)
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
    for fr, v in (((F(0.0), 420.0), (F(1.7), -5.0)) if S10 else ((F(T_OFF0), -5.0), (F(T_OFF1), 420.0))):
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
b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Specular IOR Level'].default_value = 0.5; b.inputs['Metallic'].default_value = 0.0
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
# stone frame rough, window glass glossy (dark glass reflects the ads, stone doesn't)
wr = nt.nodes.new('ShaderNodeMapRange'); wr.inputs['To Min'].default_value = float(os.environ.get('STONER', '0.75')); wr.inputs['To Max'].default_value = 0.06
nt.links.new(win.outputs[0], wr.inputs['Value']); nt.links.new(wr.outputs[0], b.inputs['Roughness'])
lv = nt.nodes.new('ShaderNodeMapRange'); lv.inputs['From Min'].default_value = 0.80; lv.inputs['From Max'].default_value = 1.0; lv.inputs['To Min'].default_value = 0.25; lv.inputs['To Max'].default_value = 1.6
sepc = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(br.outputs['Color'], sepc.inputs[0]); nt.links.new(sepc.outputs[0], lv.inputs['Value'])
lvm = nt.nodes.new('ShaderNodeMath'); lvm.operation = 'MULTIPLY'; nt.links.new(lit.outputs[0], lvm.inputs[0]); nt.links.new(lv.outputs[0], lvm.inputs[1])
wl = nt.nodes.new('ShaderNodeMath'); wl.operation = 'MULTIPLY'; nt.links.new(win.outputs[0], wl.inputs[0]); nt.links.new(lvm.outputs[0], wl.inputs[1])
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
nt.links.new(rim_emission(nt, ad.outputs[0], k=float(os.environ.get('WALLRIM', '0.0'))), out.inputs[0])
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
def emit_mat(name, col, st):
    m_, nt_, o_ = K.node_mat(name); e_ = nt_.nodes.new('ShaderNodeEmission'); e_.inputs['Color'].default_value = (*col, 1); e_.inputs['Strength'].default_value = st
    nt_.links.new(e_.outputs[0], o_.inputs[0]); return m_
glass.obj('carglass', plain('carglass', (0.004, 0.005, 0.007), 0.06, 0.1))
tyres.obj('tyres', plain('tyres', (0.008, 0.008, 0.008), 0.7, 0.0))
tail.obj('tail', emit_mat('tail', (1.0, 0.04, 0.02), 6.0)); head.obj('head', emit_mat('head', (1.0, 0.85, 0.6), 5.0))
# worn crosswalk paint: white with noise wear showing asphalt through
pm_, pnt_, pout_ = K.node_mat('paint'); pb_ = pnt_.nodes.new('ShaderNodeBsdfPrincipled'); pb_.inputs['Roughness'].default_value = 0.55
ptc_ = pnt_.nodes.new('ShaderNodeTexCoord'); pn_ = pnt_.nodes.new('ShaderNodeTexNoise'); pn_.inputs['Scale'].default_value = 3.5; pn_.inputs['Detail'].default_value = 8
pnt_.links.new(ptc_.outputs['Object'], pn_.inputs['Vector'])
pr_ = pnt_.nodes.new('ShaderNodeValToRGB'); pnt_.links.new(pn_.outputs['Fac'], pr_.inputs[0])
pr_.color_ramp.elements[0].position = 0.42; pr_.color_ramp.elements[0].color = (0.015, 0.015, 0.018, 1)
pr_.color_ramp.elements[1].position = 0.52; pr_.color_ramp.elements[1].color = (0.42, 0.40, 0.36, 1)
pnt_.links.new(pr_.outputs[0], pb_.inputs['Base Color']); pnt_.links.new(pb_.outputs[0], pout_.inputs[0])
paint.obj('paint', pm_)
# litter: flyers, tickets, a cup lid, flattened on the road near the camera
litter = MB(); _lr = random.Random(77)
for i in range(70):
    lx, ly = _lr.uniform(-SW + 1, SW - 1), CAMY + 2.5 + _lr.random() ** 1.8 * 28
    if (lx - 0.6) ** 2 + (ly - CAMY - 7) ** 2 < 2.0: lx += 2.5
    b0 = frame_at(lx, ly)[0] + Vector((0, 0, 0.003 + i * 0.00005)); a_ = _lr.uniform(0, 3.14)
    w_, h_ = (_lr.uniform(0.1, 0.25), _lr.uniform(0.07, 0.33)) if i > 5 else (0.3, 0.42)
    u_ = Vector((math.cos(a_), math.sin(a_), 0)); v_ = Vector((-u_.y, u_.x, 0))
    t_ = tile(_lr.randrange(16), 4, 4)
    litter.quad(b0 - u_ * w_ - v_ * h_, b0 + u_ * w_ - v_ * h_, b0 + u_ * w_ + v_ * h_, b0 - u_ * w_ + v_ * h_, t_)
_lm, _lnt, _lo = K.node_mat('litter'); _lb = _lnt.nodes.new('ShaderNodeBsdfPrincipled'); _lb.inputs['Roughness'].default_value = 0.7
_luv = _lnt.nodes.new('ShaderNodeUVMap'); _li = _lnt.nodes.new('ShaderNodeTexImage'); _li.image = bpy.data.images.load(os.path.join(HERE, 'ads_wide.png'))
_lnt.links.new(_luv.outputs[0], _li.inputs['Vector']); _lh = _lnt.nodes.new('ShaderNodeHueSaturation'); _lh.inputs['Saturation'].default_value = 0.5; _lh.inputs['Value'].default_value = 0.8
_lnt.links.new(_li.outputs['Color'], _lh.inputs['Color']); _lnt.links.new(_lh.outputs[0], _lb.inputs['Base Color']); _lnt.links.new(_lb.outputs[0], _lo.inputs[0])
litter.obj('litter', _lm)
# steam grate near the camera: dark bars on the road, steam card rises from it
grate = MB(); gx_, gy_ = -2.6, CAMY + 11.0
for k_ in range(9):
    b0 = frame_at(gx_ - 0.6 + k_ * 0.15, gy_)[0] + Vector((0, 0, 0.004))
    grate.quad(b0 + Vector((-0.04, -0.5, 0)), b0 + Vector((0.04, -0.5, 0)), b0 + Vector((0.04, 0.5, 0)), b0 + Vector((-0.04, 0.5, 0)))
grate.obj('grate', plain('grate', (0.05, 0.05, 0.05), 0.35, 0.0))
import human_kit2
_sil = A.silhouette_mat()
_var = []
for v in range(6):
    pm_ = human_kit2.make_figure('crowd%d' % v, kind=('gent', 'worker', 'gent', 'shop', 'gent', 'worker')[v], h=random.uniform(1.66, 1.86),
                                 build=random.uniform(0.92, 1.12), pose=('walk' if v % 2 else 'stand'), phase=random.random(), seed=10 + v, hat=False)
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
    db = nt.nodes.new('ShaderNodeBsdfPrincipled'); db.inputs['Roughness'].default_value = 0.45
    dk = nt.nodes.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; dk.inputs['Factor'].default_value = 1.0
    nt.links.new(tint.outputs[2], dk.inputs[6]); dk.inputs[7].default_value = (0.42, 0.36, 0.30, 1); nt.links.new(dk.outputs[2], db.inputs['Base Color'])
    dmx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(e.outputs[0], dmx.inputs[1])
    dad = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(e.outputs[0], dad.inputs[0]); nt.links.new(db.outputs[0], dad.inputs[1]); nt.links.new(dad.outputs[0], dmx.inputs[2])
    df = dmx.inputs[0]; df.default_value = 0.0; df.keyframe_insert('default_value', frame=F(4.3)); df.default_value = 1.0; df.keyframe_insert('default_value', frame=F(4.8))
    nt.links.new(dmx.outputs[0], out.inputs[0])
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
city = [o for o in sc.objects if o.name in ('walls', 'props', 'props2', 'shops', 'frames', 'taxis', 'screens_w', 'screens_t', 'lamps', 'carglass', 'tyres', 'tail', 'head', 'paint', 'litter', 'grate') or o.name.startswith('Circle')] + _crowd_objs

# steam from street vents + haze cards between near and far towers (camera-only soft cards)
for i, (sx_, sy_, sw_, sh_) in enumerate(((-2.6, CAMY + 11.6, 2.6, 5.5), (5.5, 38, 6, 11), (-2.0, 62, 9, 14), (3.0, 95, 14, 18), (-SW - 7, 60, 16, 90), (SW + 7, 60, 16, 90), (-SW - 16, 105, 22, 80), (SW + 16, 105, 22, 80))):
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
    am.inputs['To Max'].default_value = (0.35 if i < 2 else 0.22) if i < 4 else float(os.environ.get('HZC', '0.18')); nt_.links.new(nz_.outputs['Fac'], am.inputs['Value'])
    am2 = nt_.nodes.new('ShaderNodeMath'); am2.operation = 'MULTIPLY'; nt_.links.new(am.outputs[0], am2.inputs[0]); nt_.links.new(gr_.outputs['Fac'], am2.inputs[1])
    e_ = nt_.nodes.new('ShaderNodeEmission'); e_.inputs['Color'].default_value = (0.9, 0.62, 0.42, 1); e_.inputs['Strength'].default_value = 0.6
    tr_ = nt_.nodes.new('ShaderNodeBsdfTransparent'); mx_ = nt_.nodes.new('ShaderNodeMixShader')
    nt_.links.new(am2.outputs[0], mx_.inputs[0]); nt_.links.new(tr_.outputs[0], mx_.inputs[1]); nt_.links.new(e_.outputs[0], mx_.inputs[2])
    nt_.links.new(mx_.outputs[0], out_.inputs[0]); st_.data.materials.append(m_)
    st_.visible_shadow = False; st_.visible_diffuse = False; st_.visible_glossy = False
    city.append(st_)

# the one person in the street, back to camera, looking up at the coin
sil = A.silhouette_mat()
import human_real as HR
man = HR.make_modern('man', pose='lookup', seed=3, h=1.78)
man.location = frame_at(0.6, CAMY + 7.0)[0]
man.rotation_euler = (0, 0, math.radians(180))
city.append(man)

# ---------------- the coin-sun (worn gold, rising behind the skyline) ----------------
CR = float(os.environ.get('CR', '300')); CY = 700.0
coin, cem, txts, age = A.coin_sun(Vector((0, CY, 0)), CR, worn=0.08, strength=1.0)
CZ0, CZ1, CZ2 = float(os.environ.get('CZ0', '-200')), float(os.environ.get('CZ1', '70')), float(os.environ.get('CZ2', '5'))
for t, z in ((0.0, CZ0), (3.2, CZ1), (3.9, CZ1 + 2)):
    coin.location = (0, CY, z); coin.keyframe_insert('location', frame=F(t))
coin.keyframe_insert('scale', frame=F(3.9))
coin.location = (0, 560.0, 5.0); coin.keyframe_insert('location', frame=F(6.2))
coin.scale = (150.0 / CR,) * 3; coin.keyframe_insert('scale', frame=F(6.2))
# text sits high while the coin is half under the horizon, slides to the standard layout by the Egypt join
for o_, ylift, sc_ in zip(txts, (0.24, 0.42), (0.85, 0.9)):
    y0 = o_.location.y; o_.location.y = y0 + CR * ylift; o_.scale = (sc_,) * 3
    o_.keyframe_insert('location', frame=F(3.9)); o_.keyframe_insert('scale', frame=F(3.9)); o_.keyframe_insert('scale', frame=F(4.0))
    o_.location.y = y0; o_.keyframe_insert('location', frame=F(6.0))   # scale: the block below fades the text out 4.3-5.1 s
age.default_value = 0.0; age.keyframe_insert('default_value', frame=F(4.0)); age.default_value = 1.0; age.keyframe_insert('default_value', frame=F(5.6))
for o in txts:
    o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=F(4.3)); o.scale = (0.001, 0.001, 0.001); o.keyframe_insert('scale', frame=F(5.1))

# the city sinks into the sand behind the switch-off wave (shot 2)
# --- v9: the sinking city reads as real towers under dawn light, the street turns to rippled sand ---
# (a) stone brightens in the dawn key so dark windows read as a grid (frame 90 keeps the dark night look)
_sv = wall_col.inputs[6]; _sv.keyframe_insert('default_value', frame=F(T_DAWN0)); _sv.default_value = (0.11, 0.085, 0.066, 1); _sv.keyframe_insert('default_value', frame=F(5.2))
# (b) sand washes up the facades from a keyed world-height sand line
_snt = m_walls.node_tree; _sb = [n for n in _snt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
_sg = _snt.nodes.new('ShaderNodeNewGeometry'); _ss = _snt.nodes.new('ShaderNodeSeparateXYZ'); _snt.links.new(_sg.outputs['Position'], _ss.inputs[0])
_SL = _snt.nodes.new('ShaderNodeValue'); _SL.outputs[0].default_value = -280.0 - 2000.0; _SL.outputs[0].keyframe_insert('default_value', frame=F(T_SINK0) - 1)
_SL.outputs[0].default_value = -280.0; _SL.outputs[0].keyframe_insert('default_value', frame=F(T_SINK0)); _SL.outputs[0].keyframe_insert('default_value', frame=F(5.15))
_SL.outputs[0].default_value = -120.0; _SL.outputs[0].keyframe_insert('default_value', frame=F(T_SINK1))
_sc3 = _snt.nodes.new('ShaderNodeCombineXYZ'); _snt.links.new(_SL.outputs[0], _sc3.inputs[2])
_sds = _snt.nodes.new('ShaderNodeVectorMath'); _sds.operation = 'DISTANCE'; _snt.links.new(_sg.outputs['Position'], _sds.inputs[0]); _snt.links.new(_sc3.outputs[0], _sds.inputs[1])
_sd = _snt.nodes.new('ShaderNodeMath'); _sd.operation = 'SUBTRACT'; _snt.links.new(_sds.outputs['Value'], _sd.inputs[0]); _sd.inputs[1].default_value = SR
_sn = _snt.nodes.new('ShaderNodeTexNoise'); _sn.inputs['Scale'].default_value = 0.08; _snt.links.new(_sg.outputs['Position'], _sn.inputs['Vector'])
_sj = _snt.nodes.new('ShaderNodeMath'); _sj.operation = 'MULTIPLY_ADD'; _snt.links.new(_sn.outputs['Fac'], _sj.inputs[0]); _sj.inputs[1].default_value = 30.0; _sj.inputs[2].default_value = -15.0
_sk = _snt.nodes.new('ShaderNodeMath'); _sk.operation = 'SUBTRACT'; _snt.links.new(_sd.outputs[0], _sk.inputs[0]); _snt.links.new(_sj.outputs[0], _sk.inputs[1])
_sm = _snt.nodes.new('ShaderNodeMapRange'); _sm.interpolation_type = 'SMOOTHSTEP'; _sm.inputs['From Min'].default_value = 9.0; _sm.inputs['From Max'].default_value = 1.0
_snt.links.new(_sk.outputs[0], _sm.inputs['Value'])
_sx = _snt.nodes.new('ShaderNodeMix'); _sx.data_type = 'RGBA'; _snt.links.new(_sm.outputs[0], _sx.inputs['Factor'])
_b2 = _snt.nodes.new('ShaderNodeTexBrick'); _b2.offset = 0.0; _b2.squash = 1.0; _b2.inputs['Scale'].default_value = 0.16
_b2.inputs['Mortar Size'].default_value = 0.09; _b2.inputs['Brick Width'].default_value = 0.5; _b2.inputs['Row Height'].default_value = 0.62; _b2.inputs['Bias'].default_value = 0.0
_b2.inputs['Color1'].default_value = (0.18, 0.18, 0.2, 1); _b2.inputs['Color2'].default_value = (0.32, 0.3, 0.3, 1); _b2.inputs['Mortar'].default_value = (1, 1, 1, 1)
_snt.links.new(cm.outputs[0], _b2.inputs['Vector'])
_bk = _snt.nodes.new('ShaderNodeMix'); _bk.data_type = 'RGBA'; _bk.inputs[6].default_value = (1, 1, 1, 1); _snt.links.new(_b2.outputs['Color'], _bk.inputs[7])
_bkf = _bk.inputs['Factor']; _bkf.default_value = 0.0; _bkf.keyframe_insert('default_value', frame=F(T_DAWN0)); _bkf.default_value = 1.0; _bkf.keyframe_insert('default_value', frame=F(4.6))
_bm = _snt.nodes.new('ShaderNodeMix'); _bm.data_type = 'RGBA'; _bm.blend_type = 'MULTIPLY'; _bm.inputs['Factor'].default_value = 1.0
_snt.links.new(wall_col.outputs[2], _bm.inputs[6]); _snt.links.new(_bk.outputs[2], _bm.inputs[7])
_snt.links.new(_bm.outputs[2], _sx.inputs[6]); _sx.inputs[7].default_value = (0.42, 0.26, 0.11, 1); _snt.links.new(_sx.outputs[2], _sb.inputs['Base Color'])
_sr = _snt.nodes.new('ShaderNodeMath'); _sr.operation = 'MAXIMUM'; _snt.links.new(wr.outputs[0], _sr.inputs[0]); _snt.links.new(_sm.outputs[0], _sr.inputs[1]); _snt.links.new(_sr.outputs[0], _sb.inputs['Roughness'])
# (c) the street becomes rippled sand while it sinks (matches the sand planet that takes over at 186)
_gt = gm.node_tree; _go = [n for n in _gt.nodes if n.type == 'OUTPUT_MATERIAL'][0]; _gsrc = _go.inputs['Surface'].links[0].from_socket
_gtc = _gt.nodes.new('ShaderNodeTexCoord'); _gw = _gt.nodes.new('ShaderNodeTexWave'); _gw.inputs['Scale'].default_value = 0.06
_gw.inputs['Distortion'].default_value = 6.0; _gw.inputs['Detail'].default_value = 3.0; _gt.links.new(_gtc.outputs['Object'], _gw.inputs['Vector'])
_gmp = _gt.nodes.new('ShaderNodeMapping'); _gmp.inputs['Rotation'].default_value = (0, 0, 0.9); _gt.links.new(_gtc.outputs['Object'], _gmp.inputs['Vector'])
_gw2 = _gt.nodes.new('ShaderNodeTexWave'); _gw2.inputs['Scale'].default_value = 0.025; _gw2.inputs['Distortion'].default_value = 9.0; _gw2.inputs['Detail'].default_value = 2.0; _gt.links.new(_gmp.outputs[0], _gw2.inputs['Vector'])
_gn2 = _gt.nodes.new('ShaderNodeTexNoise'); _gn2.inputs['Scale'].default_value = 0.012; _gn2.inputs['Detail'].default_value = 2; _gt.links.new(_gtc.outputs['Object'], _gn2.inputs['Vector'])
_gnr = _gt.nodes.new('ShaderNodeMapRange'); _gnr.inputs['From Min'].default_value = 0.4; _gnr.inputs['From Max'].default_value = 0.6; _gt.links.new(_gn2.outputs['Fac'], _gnr.inputs['Value'])
_gwm = _gt.nodes.new('ShaderNodeMix'); _gwm.data_type = 'FLOAT'; _gt.links.new(_gnr.outputs[0], _gwm.inputs['Factor']); _gt.links.new(_gw.outputs['Fac'], _gwm.inputs[2]); _gt.links.new(_gw2.outputs['Fac'], _gwm.inputs[3])
_gdn = _gt.nodes.new('ShaderNodeTexNoise'); _gdn.inputs['Scale'].default_value = 0.02; _gdn.inputs['Detail'].default_value = 3; _gt.links.new(_gtc.outputs['Object'], _gdn.inputs['Vector'])
_gwf = _gt.nodes.new('ShaderNodeMath'); _gwf.operation = 'MULTIPLY_ADD'; _gt.links.new(_gwm.outputs[0], _gwf.inputs[0]); _gwf.inputs[1].default_value = 0.35; _gt.links.new(_gdn.outputs['Fac'], _gwf.inputs[2])
_gr = _gt.nodes.new('ShaderNodeValToRGB'); _gt.links.new(_gwf.outputs[0], _gr.inputs[0]); _gr.color_ramp.elements[0].position = 0.35; _gr.color_ramp.elements[1].position = 0.95
_gr.color_ramp.elements[0].color = (0.16, 0.085, 0.035, 1); _gr.color_ramp.elements[1].color = (0.55, 0.34, 0.15, 1)
_gsb = _gt.nodes.new('ShaderNodeBsdfPrincipled'); _gsb.inputs['Roughness'].default_value = 0.9; _gsb.inputs['Specular IOR Level'].default_value = 0.1
_gt.links.new(_gr.outputs[0], _gsb.inputs['Base Color'])
_gbp = _gt.nodes.new('ShaderNodeBump'); _gbp.inputs['Strength'].default_value = 0.5; _gt.links.new(_gwf.outputs[0], _gbp.inputs['Height']); _gt.links.new(_gbp.outputs['Normal'], _gsb.inputs['Normal'])
_gmx = _gt.nodes.new('ShaderNodeMixShader'); _gt.links.new(_gsrc, _gmx.inputs[1]); _gt.links.new(_gsb.outputs[0], _gmx.inputs[2]); _gt.links.new(_gmx.outputs[0], _go.inputs['Surface'])
_gf = _gmx.inputs[0]; _gf.default_value = 0.0; _gf.keyframe_insert('default_value', frame=F(T_SINK0)); _gf.default_value = 1.0; _gf.keyframe_insert('default_value', frame=F(4.95))
# (b) ledges / roof tanks / awnings catch the dawn light from 130 on
_lb2 = [n for n in bpy.data.materials['ledges'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0].inputs['Base Color']
_lb2.keyframe_insert('default_value', frame=F(4.3)); _lb2.default_value = (0.10, 0.085, 0.07, 1); _lb2.keyframe_insert('default_value', frame=F(4.9))
# (c) far New York skyline: stepped setbacks, water tanks, spires, antennas, cranes; rises out of the dust from 130, low in the sand
nyc = MB(); nyg = MB(); _nr = random.Random(41)
for i in range(150):
    fx = _nr.uniform(-520, 520); fy = _nr.uniform(170, 720)
    if abs(fx) < 30 + (fy - 170) * 0.42: continue
    base, ax, ay, up = frame_at(fx, fy); hw, hd = _nr.uniform(8, 18), _nr.uniform(8, 18)
    hh = _nr.uniform(40, 120) * (1.0 if abs(fx) > 120 else 0.7); z0 = -12.0
    tiers = _nr.choice((1, 2, 3, 3, 4))
    for t_ in range(tiers):
        th = hh * (0.55 if t_ == 0 else 0.45 / max(1, tiers - 1)) if tiers > 1 else hh
        nyc.box(base + up * z0, ax, ay, up, hw, hd, th + 0.5); z0 += th; hw *= 0.72; hd *= 0.72
    top = base + up * z0; r_ = _nr.random()
    if r_ < 0.35: nyg.cyl(top, up, _nr.uniform(1.6, 2.6), _nr.uniform(3, 5), 10); nyg.cyl(top + up * 4.6, up, 0.4, 2.2, 6)   # water tank + cone
    elif r_ < 0.55: nyg.box(top, ax, ay, up, hw * 0.35, hd * 0.35, _nr.uniform(8, 16)); nyg.box(top + up * 14, ax, ay, up, 0.35, 0.35, _nr.uniform(12, 30))   # spire
    elif r_ < 0.75: nyg.box(top, ax, ay, up, 0.25, 0.25, _nr.uniform(10, 25))   # antenna
    elif r_ < 0.85:   # tower crane
        nyg.box(top, ax, ay, up, 0.8, 0.8, 28); nyg.box(top + up * 28 + ax * 10, ax, ay, up, 16, 0.5, 0.6); nyg.box(top + up * 28 - ax * 8, ax, ay, up, 2.2, 1.2, 1.5)
nyc.obj('nyc', m_walls); nyg.obj('nycgear', bpy.data.materials['ledges'])
for o_ in (bpy.data.objects['nyc'], bpy.data.objects['nycgear']):
    o_.hide_render = True; o_.keyframe_insert('hide_render', frame=F(4.3) - 1); o_.hide_render = False; o_.keyframe_insert('hide_render', frame=F(4.3))
    city.append(o_)
# blowing dust over the far city: big soft sand-coloured cards, fading in from 130
for i, (dx, dy, dw, dh) in enumerate(((-150, 240, 260, 60), (150, 260, 260, 60), (0, 420, 600, 90), (-260, 360, 200, 70), (260, 380, 200, 70))):
    bpy.ops.mesh.primitive_plane_add(size=1); dc = bpy.context.active_object; dc.name = 'dust%d' % i
    dc.location = frame_at(dx, dy)[0] + Vector((0, 0, dh * 0.3)); dc.scale = (dw, dh, 1); dc.rotation_euler = (math.radians(70), 0, 0)
    dm, dnt, dout = K.node_mat('dust%d' % i); dtc = dnt.nodes.new('ShaderNodeTexCoord'); dn = dnt.nodes.new('ShaderNodeTexNoise'); dn.noise_dimensions = '4D'
    dn.inputs['Scale'].default_value = 2.5; dn.inputs['Detail'].default_value = 6; K.keyv(dn.inputs['W'], [(F(4.3), i * 2.0), (F(6.2), i * 2.0 + 0.8)])
    dmp = dnt.nodes.new('ShaderNodeMapping'); dmp.inputs['Scale'].default_value = (1.0, 0.35, 1.0); K.keyv(dmp.inputs['Location'], [(F(4.3), (0, 0, 0)), (F(6.2), (0.25, 0, 0))])
    dnt.links.new(dtc.outputs['Object'], dmp.inputs['Vector']); dnt.links.new(dmp.outputs[0], dn.inputs['Vector'])
    dg = dnt.nodes.new('ShaderNodeTexGradient'); dg.gradient_type = 'SPHERICAL'; dgm = dnt.nodes.new('ShaderNodeMapping'); dgm.inputs['Scale'].default_value = (2.0, 2.0, 2.0)
    dnt.links.new(dtc.outputs['Object'], dgm.inputs['Vector']); dnt.links.new(dgm.outputs[0], dg.inputs['Vector'])
    da = dnt.nodes.new('ShaderNodeMapRange'); da.inputs['From Min'].default_value = 0.4; da.inputs['From Max'].default_value = 0.75; dnt.links.new(dn.outputs['Fac'], da.inputs['Value'])
    dv = dnt.nodes.new('ShaderNodeValue'); dv.outputs[0].default_value = 0.0; dv.outputs[0].keyframe_insert('default_value', frame=F(4.3))
    dv.outputs[0].default_value = float(os.environ.get('DUST', '0.6')); dv.outputs[0].keyframe_insert('default_value', frame=F(4.9))
    dv.outputs[0].default_value = 0.0; dv.outputs[0].keyframe_insert('default_value', frame=F(6.1))
    d1 = dnt.nodes.new('ShaderNodeMath'); d1.operation = 'MULTIPLY'; dnt.links.new(da.outputs[0], d1.inputs[0]); dnt.links.new(dg.outputs['Fac'], d1.inputs[1])
    d2 = dnt.nodes.new('ShaderNodeMath'); d2.operation = 'MULTIPLY'; dnt.links.new(d1.outputs[0], d2.inputs[0]); dnt.links.new(dv.outputs[0], d2.inputs[1])
    de = dnt.nodes.new('ShaderNodeEmission'); de.inputs['Color'].default_value = (0.75, 0.48, 0.26, 1); de.inputs['Strength'].default_value = 0.8
    dtr = dnt.nodes.new('ShaderNodeBsdfTransparent'); dmx_ = dnt.nodes.new('ShaderNodeMixShader')
    dnt.links.new(d2.outputs[0], dmx_.inputs[0]); dnt.links.new(dtr.outputs[0], dmx_.inputs[1]); dnt.links.new(de.outputs[0], dmx_.inputs[2]); dnt.links.new(dmx_.outputs[0], dout.inputs[0])
    dc.data.materials.append(dm); dc.visible_shadow = False; dc.visible_diffuse = False; dc.visible_glossy = False; dc.pass_index = 1
# (f) roof gear on the canyon towers (parapets, vents, tanks, a dead rooftop billboard), shown from 130 on only
rg = MB(); rads = MB(); _rr = random.Random(9)
for c0, ay_, ax_, up_, hw_, hd_, side_ in ROOFS:
    for sgn in (-1, 1):
        rg.box(c0 + ay_ * (sgn * hw_), ay_, ax_, up_, 0.25, hd_, 1.1); rg.box(c0 + ax_ * (sgn * hd_), ay_, ax_, up_, hw_, 0.25, 1.1)
    for k_ in range(_rr.randint(3, 6)):
        p_ = c0 + ay_ * _rr.uniform(-hw_ * 0.7, hw_ * 0.7) + ax_ * _rr.uniform(-hd_ * 0.7, hd_ * 0.7)
        rg.box(p_, ay_, ax_, up_, _rr.uniform(0.6, 1.6), _rr.uniform(0.6, 1.6), _rr.uniform(0.8, 2.2))
    if _rr.random() < 0.7:
        p_ = c0 + ay_ * _rr.uniform(-hw_ * 0.5, hw_ * 0.5) + ax_ * _rr.uniform(-hd_ * 0.5, hd_ * 0.5)
        rg.cyl(p_ + up_ * 3.5, up_, _rr.uniform(1.8, 2.6), 4.0, 12); rg.cyl(p_ + up_ * 7.5, up_, 0.5, 1.8, 6)
        for a_ in range(4):
            d_ = Vector((math.cos(a_ * 1.57), math.sin(a_ * 1.57), 0)) * 1.6; rg.box(p_ + d_, ay_, ax_, up_, 0.08, 0.08, 3.6)
    if _rr.random() < 0.6:   # billboard on a frame, facing the street
        w_, h_ = _rr.uniform(7, 11), _rr.uniform(3.5, 5.0); p_ = c0 - ax_ * 0 + Vector((-side_ * (hd_ - 2.0), 0, 0)) + up_ * 1.5
        fa_ = Vector((0, 1, 0)) if side_ < 0 else Vector((0, -1, 0)); uv = tile(_rr.randrange(16), 4, 4)
        rads.quad(p_ - fa_ * (w_ / 2), p_ + fa_ * (w_ / 2), p_ + fa_ * (w_ / 2) + up_ * h_, p_ - fa_ * (w_ / 2) + up_ * h_, uv)
        for sgn in (-1, 1): rg.box(p_ + fa_ * (sgn * w_ * 0.4) - up_ * 1.5, ay_, ax_, up_, 0.12, 0.12, 1.6)
rg.obj('roofgear', bpy.data.materials['ledges']); rads.obj('roofads', bpy.data.materials['scrw'])
for o_ in (bpy.data.objects['roofgear'], bpy.data.objects['roofads']):
    o_.hide_render = True; o_.keyframe_insert('hide_render', frame=F(4.3) - 1); o_.hide_render = False; o_.keyframe_insert('hide_render', frame=F(4.3)); city.append(o_)
# (g) far windows fade with distance from 130 on (tiny lit windows shimmer in motion)
_wnt = m_walls.node_tree; _we = [n for n in _wnt.nodes if n.type == 'EMISSION' and n.inputs['Strength'].links][0]
_wsrc = _we.inputs['Strength'].links[0].from_socket
_lp = _wnt.nodes.new('ShaderNodeLightPath'); _fr = _wnt.nodes.new('ShaderNodeMapRange'); _fr.inputs['From Min'].default_value = 110.0; _fr.inputs['From Max'].default_value = 300.0
_fr.inputs['To Min'].default_value = 1.0; _fr.inputs['To Max'].default_value = 0.0; _wnt.links.new(_lp.outputs['Ray Length'], _fr.inputs['Value'])
_fk = _wnt.nodes.new('ShaderNodeMix'); _fk.data_type = 'FLOAT'; _fk.inputs[2].default_value = 1.0; _wnt.links.new(_fr.outputs[0], _fk.inputs[3])
_fkf = _fk.inputs['Factor']; _fkf.default_value = 0.0; _fkf.keyframe_insert('default_value', frame=F(4.3) - 1); _fkf.default_value = 1.0; _fkf.keyframe_insert('default_value', frame=F(4.3) + 3)
_fm = _wnt.nodes.new('ShaderNodeMath'); _fm.operation = 'MULTIPLY'; _wnt.links.new(_wsrc, _fm.inputs[0]); _wnt.links.new(_fk.outputs[0], _fm.inputs[1]); _wnt.links.new(_fm.outputs[0], _we.inputs['Strength'])
# (d) street clutter is buried: hide the small bright bits once the camera is high
for o in sc.objects:
    if o.name in ('litter', 'paint', 'grate', 'props', 'taxis', 'carglass', 'tyres', 'tail', 'head', 'lamps') or o.name.startswith('Circle') or o in _crowd_objs:
        o.hide_render = False; o.keyframe_insert('hide_render', frame=F(4.55)); o.hide_render = True; o.keyframe_insert('hide_render', frame=F(4.6))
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
CH = float(os.environ.get('CAMH', '1.5'))
PIT = float(os.environ.get('PIT', '102.5'))
for t, yy, pitch in ((0.0, CAMY - 1.0, PIT), (3.9, CAMY + 1.2, PIT + 0.3)):
    cam.location = (0, yy, hz(0, yy) + CH); cam.rotation_euler = (math.radians(pitch), 0, 0)
    cam.keyframe_insert('location', frame=F(t)); cam.keyframe_insert('rotation_euler', frame=F(t))
ey = -28.0; ez = math.sqrt(SR * SR - ey * ey) - SR + 17.0
cam.location = (0, ey, ez); cam.rotation_euler = (math.radians(86.7), 0, 0)
cam.keyframe_insert('location', frame=F(6.2)); cam.keyframe_insert('rotation_euler', frame=F(6.2))

if S10:
    # ending: from a top-down view of the dark city grid (cross-dissolve from the ad-filled page), screens switch ON
    # in a wave while the camera swings down into the street; lands on the opening composition as the coin rises
    def _orig(t):
        u = t / 3.9; yy = (CAMY - 1.0) + 2.2 * u; return Vector((0, yy, hz(0, yy) + CH)), PIT + 0.3 * u
    cam.animation_data_clear(); sc.frame_start, sc.frame_end = 1601, 1701
    keys = [(1601, Vector((0, 60, 330)), 0.0), (1626, Vector((0, 20, 150)), 22.0), (1652, Vector((0, -26, 30)), 72.0)]
    for t in (2.4, 3.33): l_, p_ = _orig(t); keys.append((int(round(F(t))), l_, p_))
    for fr, l_, p_ in keys:
        cam.location = l_; cam.rotation_euler = (math.radians(p_), 0, 0); cam.keyframe_insert('location', frame=fr); cam.keyframe_insert('rotation_euler', frame=fr)

A.finish(sc, haze=float(os.environ.get('HAZE', '0.5')), haze_col=(0.13, 0.085, 0.08), mist_start=45, mist_depth=650, glow_thr=0.8, glow_mix=-0.55)
