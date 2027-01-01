# Ad Short, shots 1+2 (global frames 1-186, 0-6.2 s)
# 1: dusk-blue city of rooftops + hoardings on a curved planet; a worn gold coin-sun "$1.3 TRILLION" is rising
#    behind the skyline, its light spilling over roofs and haze; one tiny person on a near rooftop looks up.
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
P = A.Planet(float(os.environ.get('PR', '120')))
hz = P.hz
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------- timing of shot 2 ----------------
T_OFF0, T_OFF1 = 3.7, 5.3      # wave of switch-off (far -> near)
T_SINK0, T_SINK1 = 4.3, 6.2    # city sinks into sand
T_DAWN0, T_DAWN1 = 3.9, 5.9    # relight

# ---------------- ground (streets -> sand) ----------------
gm, gcm = K.streak_grass('ground', (0.010, 0.011, 0.016), (0.030, 0.030, 0.040), sx=30, sy=0.6, sheen=0.0, SPEC=0.4, rough=0.35,
    keys_dark=[(F(T_DAWN0), (0.010, 0.011, 0.016, 1)), (F(T_DAWN1), (0.16, 0.085, 0.035, 1))],
    keys_light=[(F(T_DAWN0), (0.030, 0.030, 0.040, 1)), (F(T_DAWN1), (0.55, 0.34, 0.15, 1))])
P.obj.data.materials.append(gm)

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

# ---------------- city layout ----------------
CAMY = -34.0
walls, roofs, props, posters, frames_, lamps = MB(), MB(), MB(), MB(), MB(), MB()
wire_pts = []
roof_tops = []
y = CAMY + 7.0
row = 0
while y < 62:
    depth = random.uniform(3.5, 6.0)
    x = -60.0 + random.uniform(0, 3)
    street_y = (row % 3 == 2)
    while x < 60:
        w = random.uniform(3.0, 6.5)
        if abs(x) > 8 + (y - CAMY) * 0.75: x += w + 1.2; continue
        cx, cy = x + w / 2, y + depth / 2
        far = (y - CAMY) / 95.0
        h = random.uniform(4, 9) + random.uniform(0, 9) * far + (random.uniform(4, 9) if random.random() < 0.12 else 0)
        if cy < CAMY + 16: h = min(h, random.uniform(3.5, 6))
        base, ax, ay, up = frame_at(cx, cy)
        walls.box(base - up * 2.0, ax, ay, up, w / 2 - 0.2, depth / 2 - 0.2, h + 2.0, top=False)
        top = base + up * h
        roofs.box(top - up * 0.02, ax, ay, up, w / 2 - 0.2, depth / 2 - 0.2, 0.02)
        # parapet
        for s in (-1, 1):
            props.box(top + ay * (s * (depth / 2 - 0.3)), ax, ay, up, w / 2 - 0.2, 0.08, 0.6)
            props.box(top + ax * (s * (w / 2 - 0.3)), ax, ay, up, 0.08, depth / 2 - 0.2, 0.6)
        roof_tops.append((cx, cy, h, w, depth))
        r = random.random()
        if r < 0.45:  # water tank on legs
            tx = cx + random.uniform(-w / 4, w / 4); ty = cy + random.uniform(-depth / 4, depth / 4)
            tb = frame_at(tx, ty)[0] + up * h
            for lx, ly in ((-0.35, -0.35), (0.35, -0.35), (-0.35, 0.35), (0.35, 0.35)):
                props.box(tb + ax * lx + ay * ly, ax, ay, up, 0.04, 0.04, 0.9)
            props.cyl(tb + up * 0.9, up, random.uniform(0.45, 0.7), random.uniform(0.8, 1.3))
        if random.random() < 0.35:  # stair hut
            props.box(top + ax * random.uniform(-w / 4, w / 4) + ay * (depth / 4), ax, ay, up, 0.7, 0.6, 1.6)
        if random.random() < 0.3:  # pole for wires
            pp = top + ax * (w / 2 - 0.4) - ay * (depth / 2 - 0.4)
            props.box(pp, ax, ay, up, 0.03, 0.03, 2.2); wire_pts.append(pp + up * 2.1)
        if random.random() < 0.28 and cy > CAMY + 12:  # rooftop hoarding on a steel frame, facing the camera
            hw = min(w * 0.45, random.uniform(1.6, 3.0)); hh = hw * random.uniform(0.45, 0.62); lift = random.uniform(1.0, 2.0)
            hc = top - ay * (depth / 4)
            for s in (-0.8, 0.8):
                frames_.box(hc + ax * (s * hw), ax, ay, up, 0.05, 0.05, lift + hh)
                frames_.box(hc + ax * (s * hw) + ay * 0.6, ax, ay, up, 0.04, 0.04, lift + hh * 0.6)  # back strut
            frames_.box(hc + up * lift - ay * 0.02, ax, ay, up, hw + 0.08, 0.05, 0.08)
            frames_.box(hc + up * (lift + hh) - ay * 0.02, ax, ay, up, hw + 0.08, 0.05, 0.08)
            k = random.randrange(48); ti, tj = k % 8, k // 8
            uv = tuple(((ti + 0.02 + u * 0.96) / 8, (tj + 0.02 + v * 0.96) / 6) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)))
            p0 = hc + up * (lift + 0.08) - ay * 0.09
            posters.quad(p0 - ax * hw, p0 + ax * hw, p0 + ax * hw + up * hh, p0 - ax * hw + up * hh, uv)
            lamps.box(p0 - ay * 0.25 - up * 0.05, ax, ay, up, hw * 0.9, 0.04, 0.04)  # lamp bar under it
        if street_y and random.random() < 0.5:  # street light in the gap
            sp = frame_at(cx, cy - depth / 2 - 0.6)[0]
            lamps.box(sp + up * 3.2, ax, ay, up, 0.08, 0.08, 0.08)
            props.box(sp, ax, ay, up, 0.03, 0.03, 3.2)
        x += w + random.uniform(0.6, 1.8)
    y += depth + (2.6 if street_y else random.uniform(0.6, 1.4))
    row += 1

# ---------------- materials ----------------
def wave_off(nt, strength_sock_from):
    """multiply an emission strength by 'still on' = distance from far point > T (T keyed)"""
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sep.inputs[0])
    cmb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(sep.outputs['X'], cmb.inputs[0]); nt.links.new(sep.outputs['Y'], cmb.inputs[1])
    off = nt.nodes.new('ShaderNodeVectorMath'); off.operation = 'DISTANCE'; off.inputs[1].default_value = (0, 75, 0)
    nt.links.new(cmb.outputs[0], off.inputs[0])
    T = nt.nodes.new('ShaderNodeValue')
    for fr, v in ((F(T_OFF0), -5.0), (F(T_OFF1), 130.0)):
        T.outputs[0].default_value = v; T.outputs[0].keyframe_insert('default_value', frame=fr)
    sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'
    nt.links.new(T.outputs[0], sub.inputs[0]); nt.links.new(off.outputs['Value'], sub.inputs[1])
    on = nt.nodes.new('ShaderNodeMapRange'); on.inputs['From Min'].default_value = 0.0; on.inputs['From Max'].default_value = 3.0
    on.inputs['To Min'].default_value = 1.0; on.inputs['To Max'].default_value = 0.0
    nt.links.new(sub.outputs[0], on.inputs['Value'])
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
    nt.links.new(strength_sock_from, mu.inputs[0]); nt.links.new(on.outputs[0], mu.inputs[1])
    return mu.outputs[0]

WARM = (1.0, 0.62, 0.30)
def rim_emission(nt, bsdf_out, col=WARM, k=0.35):
    k = k * float(os.environ.get('RIMK', '1.6'))
    """warm edge light from the coin-sun behind the city (fresnel + up-facing tops)"""
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.25
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 3.0
    nt.links.new(lw.outputs['Fresnel'], pw.inputs[0])
    st = nt.nodes.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.inputs[1].default_value = k
    nt.links.new(pw.outputs[0], st.inputs[0])
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*col, 1)
    nt.links.new(wave_off(nt, st.outputs[0]), e.inputs['Strength'])
    ad = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(bsdf_out, ad.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[1])
    return ad.outputs[0]

# walls: muted concrete + rows of windows (brick texture on world coords), ~35% warm-lit, a few cool TV-blue
m, nt, out = K.node_mat('walls')
b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.75
geo = nt.nodes.new('ShaderNodeNewGeometry')
sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sep.inputs[0])
uu = nt.nodes.new('ShaderNodeMath'); uu.operation = 'ADD'; nt.links.new(sep.outputs['X'], uu.inputs[0]); nt.links.new(sep.outputs['Y'], uu.inputs[1])
cm = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(uu.outputs[0], cm.inputs[0]); nt.links.new(sep.outputs['Z'], cm.inputs[1])
br = nt.nodes.new('ShaderNodeTexBrick'); br.offset = 0.0; br.squash = 1.0
br.inputs['Scale'].default_value = 1.0; br.inputs['Mortar Size'].default_value = 0.35; br.inputs['Brick Width'].default_value = 1.1
br.inputs['Row Height'].default_value = 1.15; br.inputs['Bias'].default_value = 0.0
br.inputs['Color1'].default_value = (0, 0, 0, 1); br.inputs['Color2'].default_value = (1, 1, 1, 1); br.inputs['Mortar'].default_value = (0, 0, 0, 1)
nt.links.new(cm.outputs[0], br.inputs['Vector'])
lit = nt.nodes.new('ShaderNodeMath'); lit.operation = 'GREATER_THAN'; lit.inputs[1].default_value = 0.58
nt.links.new(br.outputs['Color'], lit.inputs[0])
win = nt.nodes.new('ShaderNodeMath'); win.operation = 'SUBTRACT'; win.inputs[0].default_value = 1.0
nt.links.new(br.outputs['Fac'], win.inputs[1])     # 1 inside window, 0 on mortar(wall)
wall_col = nt.nodes.new('ShaderNodeMix'); wall_col.data_type = 'RGBA'
nt.links.new(win.outputs[0], wall_col.inputs['Factor'])
wall_col.inputs[6].default_value = (0.10, 0.10, 0.12, 1); wall_col.inputs[7].default_value = (0.02, 0.025, 0.035, 1)
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.6
nt.links.new(geo.outputs['Position'], nz.inputs['Vector'])
dirt = nt.nodes.new('ShaderNodeMix'); dirt.data_type = 'RGBA'; dirt.blend_type = 'MULTIPLY'; dirt.inputs['Factor'].default_value = 0.6
nt.links.new(wall_col.outputs[2], dirt.inputs[6]); nt.links.new(nz.outputs['Color'], dirt.inputs[7])
nt.links.new(dirt.outputs[2], b.inputs['Base Color'])
wl = nt.nodes.new('ShaderNodeMath'); wl.operation = 'MULTIPLY'; nt.links.new(win.outputs[0], wl.inputs[0]); nt.links.new(lit.outputs[0], wl.inputs[1])
hue = nt.nodes.new('ShaderNodeMix'); hue.data_type = 'RGBA'
cool = nt.nodes.new('ShaderNodeMath'); cool.operation = 'GREATER_THAN'; cool.inputs[1].default_value = 0.93
nt.links.new(br.outputs['Color'], cool.inputs[0]); nt.links.new(cool.outputs[0], hue.inputs['Factor'])
hue.inputs[6].default_value = (1.0, 0.62, 0.30, 1); hue.inputs[7].default_value = (0.45, 0.6, 1.0, 1)
wst = nt.nodes.new('ShaderNodeMath'); wst.operation = 'MULTIPLY'; wst.inputs[1].default_value = float(os.environ.get('WIN', '1.1'))
nt.links.new(wl.outputs[0], wst.inputs[0])
we = nt.nodes.new('ShaderNodeEmission'); nt.links.new(hue.outputs[2], we.inputs['Color']); nt.links.new(wave_off(nt, wst.outputs[0]), we.inputs['Strength'])
ad = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(b.outputs[0], ad.inputs[0]); nt.links.new(we.outputs[0], ad.inputs[1])
nt.links.new(rim_emission(nt, ad.outputs[0], k=0.25), out.inputs[0])
walls.obj('walls', m); m_walls = m

def plain(name, col, rough=0.6, rim=0.35):
    m, nt, out = K.node_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    nt.links.new(rim_emission(nt, b.outputs[0], k=rim), out.inputs[0])
    return m
roofs.obj('roofs', plain('roof', (0.07, 0.065, 0.07), 0.8, 0.5))
props.obj('props', plain('props', (0.05, 0.05, 0.055), 0.5, 0.6))
frames_.obj('frames', plain('steel', (0.04, 0.04, 0.045), 0.4, 0.6))

# posters: printed/lit ads, muted (desaturated, warm-tinted), lower glow
m, nt, out = K.node_mat('poster')
uvn = nt.nodes.new('ShaderNodeUVMap'); img = nt.nodes.new('ShaderNodeTexImage'); img.interpolation = 'Cubic'
img.image = bpy.data.images.load(os.path.join(HERE, 'ad_atlas.png')); nt.links.new(uvn.outputs[0], img.inputs['Vector'])
hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.5; hs.inputs['Value'].default_value = 0.85
nt.links.new(img.outputs['Color'], hs.inputs['Color'])
tint = nt.nodes.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'; tint.inputs['Factor'].default_value = 1.0
nt.links.new(hs.outputs[0], tint.inputs[6]); tint.inputs[7].default_value = (1.0, 0.86, 0.72, 1)
pst = nt.nodes.new('ShaderNodeValue'); pst.outputs[0].default_value = float(os.environ.get('POST', '0.9'))
pe = nt.nodes.new('ShaderNodeEmission'); nt.links.new(tint.outputs[2], pe.inputs['Color']); nt.links.new(wave_off(nt, pst.outputs[0]), pe.inputs['Strength'])
pb = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(tint.outputs[2], pb.inputs['Base Color']); pb.inputs['Roughness'].default_value = 0.5
pad = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(pb.outputs[0], pad.inputs[0]); nt.links.new(pe.outputs[0], pad.inputs[1])
nt.links.new(pad.outputs[0], out.inputs[0])
posters.obj('posters', m)

m, nt, out = K.node_mat('lamps')
lv = nt.nodes.new('ShaderNodeValue'); lv.outputs[0].default_value = 6.0
le = nt.nodes.new('ShaderNodeEmission'); le.inputs['Color'].default_value = (1.0, 0.72, 0.42, 1)
nt.links.new(wave_off(nt, lv.outputs[0]), le.inputs['Strength']); nt.links.new(le.outputs[0], out.inputs[0])
lamps.obj('lamps', m)

# wires: sagging catenaries between neighbouring poles
cu = bpy.data.curves.new('wires', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.012
random.shuffle(wire_pts)
for i in range(0, len(wire_pts) - 1):
    a_, b_ = wire_pts[i], min(wire_pts[i + 1:i + 8], key=lambda q: (q - wire_pts[i]).length, default=None) if i + 1 < len(wire_pts) else None
    if b_ is None or (b_ - a_).length > 14: continue
    sp = cu.splines.new('POLY'); sp.points.add(8)
    for k in range(9):
        t = k / 8; p = a_.lerp(b_, t) - Vector((0, 0, 0.9 * 4 * t * (1 - t) * (b_ - a_).length / 10))
        sp.points[k].co = (*p, 1)
wo = bpy.data.objects.new('wires', cu); sc.collection.objects.link(wo); wo.data.materials.append(plain('wire', (0.01, 0.01, 0.012), 0.6, 0.4))

city = [o for o in sc.objects if o.name in ('walls', 'roofs', 'props', 'frames', 'posters', 'lamps', 'wires')]

# ---------------- foreground rooftop + the tiny person looking up ----------------
fg = MB()
fx, fyy = 4.0, CAMY + 15.0
base, ax, ay, up = frame_at(fx, fyy)
FH = 6.0
fg.box(base - up * 2, ax, ay, up, 4.5, 3.5, FH + 2, top=True)
for s in (-1, 1):
    fg.box(base + up * FH + ay * (s * 3.3), ax, ay, up, 4.5, 0.12, 0.7)
    fg.box(base + up * FH + ax * (s * 4.3), ax, ay, up, 0.12, 3.5, 0.7)
tb = base + up * FH + ax * 2.6 + ay * 1.6
for lx, ly in ((-0.4, -0.4), (0.4, -0.4), (-0.4, 0.4), (0.4, 0.4)):
    fg.box(tb + ax * lx + ay * ly, ax, ay, up, 0.05, 0.05, 1.0)
fg.cyl(tb + up * 1.0, up, 0.8, 1.4, 16)
fgo = fg.obj('fgroof', plain('fgroof', (0.06, 0.055, 0.06), 0.8, 0.7))
city.append(fgo)
sil = A.silhouette_mat()
man = human_kit.make_person('man', h=1.75, build=1.0, pose='stand', phase=0.0, coat=0.6, seed=3)
man.data.materials.clear(); man.data.materials.append(sil)
for p_ in man.data.polygons: p_.material_index = 0
tw = MB(); tbx, tby, TH = -9.0, 6.0, 17.0
tb0, tax, tay, tup = frame_at(tbx, tby)
tw.box(tb0 - tup * 2, tax, tay, tup, 2.2, 2.2, TH + 2, top=True)
for s_ in (-1, 1):
    tw.box(tb0 + tup * TH + tay * (s_ * 2.1), tax, tay, tup, 2.2, 0.08, 0.5)
    tw.box(tb0 + tup * TH + tax * (s_ * 2.1), tax, tay, tup, 0.08, 2.2, 0.5)
two = tw.obj('tower', m_walls); city.append(two)
man.scale = (1.5, 1.5, 1.5)
mp_ = tb0 + tup * TH + tay * (-1.2)
man.location = mp_; man.rotation_euler = (math.radians(-8), 0, math.radians(180))  # back to camera, head tilted up
city.append(man)

# ---------------- the coin-sun (worn gold, rising behind the skyline) ----------------
CR = float(os.environ.get('CR', '150')); CY = 560.0
coin, cem, txts, age = A.coin_sun(Vector((0, CY, 0)), CR, worn=0.45)
CZ0, CZ1, CZ2 = float(os.environ.get('CZ0', '-60')), float(os.environ.get('CZ1', '150')), float(os.environ.get('CZ2', '5'))
for t, z in ((0.0, CZ0), (3.2, CZ1), (3.9, CZ1 + 2), (6.2, CZ2)):
    coin.location = (0, CY, z); coin.keyframe_insert('location', frame=F(t))
age.default_value = 0.0; age.keyframe_insert('default_value', frame=F(4.0)); age.default_value = 1.0; age.keyframe_insert('default_value', frame=F(5.6))
for o in txts:
    o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=F(4.3)); o.scale = (0.001, 0.001, 0.001); o.keyframe_insert('scale', frame=F(5.1))

# the city sinks into the sand behind the switch-off wave (shot 2)
for o in city:
    o.location = o.location.copy(); o.keyframe_insert('location', frame=F(T_SINK0))
    o.location = o.location - Vector((0, 0, 24.0)); o.keyframe_insert('location', frame=F(T_SINK1))
    o.location = o.location + Vector((0, 0, 24.0))

# ---------------- lights + sky ----------------
sun_dir = Vector((0, CY, CZ1))
k, f = A.sun_lights(sun_dir, key_e=5.0, key_col=(1.0, 0.66, 0.36), fill_e=0.35, fill_col=(0.45, 0.55, 1.0))
k.keyframe_insert('energy', frame=F(T_DAWN0)); k.energy = 5.5; k.keyframe_insert('energy', frame=F(T_DAWN1))
A.sky(sc, (0, 1, 0.06), [(F(T_DAWN0), A.DUSK_BLUE), (F(T_DAWN1), A.DAWN)], glow_pow=22.0, clouds=0.9, cloud_col=(0.05, 0.06, 0.11), nf=NF)

# ---------------- camera: slow push over the rooftops ----------------
cam_d.lens = float(os.environ.get('LENS', '24'))
CH = float(os.environ.get('CAMH', '17'))
PIT = float(os.environ.get('PIT', '85.5'))
for t, yy, pitch in ((0.0, CAMY, PIT), (6.2, CAMY + 6.0, PIT + 1.2)):
    cam.location = (0, yy, hz(0, yy) + CH); cam.rotation_euler = (math.radians(pitch), 0, 0)
    cam.keyframe_insert('location', frame=F(t)); cam.keyframe_insert('rotation_euler', frame=F(t))

A.finish(sc, haze=float(os.environ.get('HAZE', '0.85')), haze_col=A.HAZE_DUSK, mist_start=6, mist_depth=90, glow_thr=0.8, glow_mix=-0.55)
