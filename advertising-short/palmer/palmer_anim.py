# Scenes 08-09 (+ 10a) animation on the palmer25 set. exec'd from palmer25.py when ANIM=1 (same namespace).
# Global frames 1105-1600. Voice: 36.85-41.15 "So around 1841 ... tells shop owners" | 41.37-43.79 "give me your ad ..."
# | 44.04-46.81 "and the newspaper pays him a 25 percent cut" | 47.18-49.77 "That was America's first ad agency."
# 1504-1600 (scene 10 part 1): street folds back into the page, camera rises to straight top-down while ads fill the page.
FA_, FB_ = 1105, 1600
sc.frame_start = FA_; sc.frame_end = FB_
def pop_delay(y): return 1107 + int(max(0.0, y - 1.0) * 1.6)
def sm(t): return K.smooth(max(0.0, min(1.0, t)))
def lerp(a, b, t): return a + (b - a) * t
YAW = dict(px=math.radians(90), mx=math.radians(-90), py=math.radians(180), my=0.0)

# ---------------- hide the still-only people/props that the animation replaces ----------------
for o in (palmer, pub, g1, card, k1):
    o.hide_render = True; o.hide_viewport = True
ANIM_OBJS = set()

def mk(name, kind, pose, **kw):
    o = HR.make_real(name, kind, pose, **kw); ANIM_OBJS.add(o.name); return o

# ---------------- keepers who hand over ads ----------------
KEEPERS = [(-1.9, 11.0, YAW['px'], 1186), (2.0, 12.3, YAW['mx'], 1218), (-1.95, 13.3, YAW['px'], 1248)]
kobjs = []
for j, (x, y, yw, fh) in enumerate(KEEPERS):
    kw = dict(h=random.uniform(1.66, 1.74), seed=21 + j, rim=0.3)
    st_ = mk('kst%d' % j, 'shop', 'stand', **kw); of_ = mk('kof%d' % j, 'shop', 'offer', **kw)
    for o in (st_, of_): o.matrix_world = mat_at(x, y, yw)
    kobjs.append((st_, of_, fh))

# ---------------- Palmer + printer meshes (walk phases swapped by visibility) ----------------
NPH = 12; CYC = 1.4
pal_walk = [mk('pw%02d' % i, 'gent', 'walk', phase=i / NPH, h=1.82, seed=3, build=0.93, rim=0.3, beard=True) for i in range(NPH)]
pal_stand = mk('pstand', 'gent', 'stand', h=1.82, seed=3, build=0.93, rim=0.3, beard=True)
pal_reach = mk('preach', 'gent', 'reach', h=1.82, seed=3, build=0.93, rim=0.3, beard=True)
PCOL = dict(vest=(0.05, 0.045, 0.04), apron=(0.42, 0.40, 0.35))
pr_walk = [mk('rw%02d' % i, 'shop', 'walk', phase=i / NPH, h=1.74, seed=8, rim=0.3, cols=PCOL) for i in range(NPH)]
pr_reach = mk('rreach', 'shop', 'reach', h=1.74, seed=8, rim=0.3, cols=PCOL)

# Palmer path: (frame, x, y, face) ; face used while standing
PPATH = [(1105, -0.3, 7.2, 'py'), (1152, -0.3, 7.2, 'py'), (1180, -1.05, 10.95, 'mx'), (1198, -1.05, 10.95, 'mx'),
         (1212, 1.15, 12.35, 'px'), (1228, 1.15, 12.35, 'px'), (1242, -1.0, 13.3, 'mx'), (1258, -1.0, 13.3, 'mx'),
         (1282, 1.6, 16.5, 'px'), (1316, 1.6, 16.5, 'px'), (1342, PX, PY, 'px'), (1420, PX, PY, 'px'),
         (1448, XL + 0.75, OFF_Y - 0.05, 'mx'), (1470, XL + 0.2, OFF_Y - 0.05, 'mx')]
RPATH = [(1300, 2.3, 16.75, 'mx'), (1306, 2.3, 16.75, 'mx'), (1338, PX + 1.72, PY + 0.15, 'mx'), (1600, PX + 1.72, PY + 0.15, 'mx')]
REACH_P = (1344, 1430); REACH_R = (1338, 1600)
def path_at(P_, f):
    if f <= P_[0][0]: return P_[0][1], P_[0][2], P_[0][3], False
    for a, b in zip(P_, P_[1:]):
        if a[0] <= f <= b[0]:
            t = (f - a[0]) / max(1, b[0] - a[0]); moving = (a[1], a[2]) != (b[1], b[2])
            if moving: t = 0.5 - 0.5 * math.cos(math.pi * t) if False else t
            return lerp(a[1], b[1], t), lerp(a[2], b[2], t), (b[3] if moving else a[3]), moving
    return P_[-1][1], P_[-1][2], P_[-1][3], False
def drive(P_, walk, stand, reach, reach_rng, f_show, f_hide, fold=None, name='p'):
    """key one empty-less figure set: every mesh gets the same world matrix each frame; visibility picks the mesh"""
    dist = 0.0; prev = None; yaw = None; out = {}
    for f in range(FA_ - 1, FB_ + 2):
        x, y, face, moving = path_at(P_, f)
        if prev is not None: d = math.hypot(x - prev[0], y - prev[1])
        else: d = 0.0
        if moving and d > 1e-4: yt = math.atan2(y - prev[1], x - prev[0]) + math.pi / 2
        else: yt = YAW[face]
        if yaw is None: yaw = yt
        while yt - yaw > math.pi: yt -= 2 * math.pi
        while yt - yaw < -math.pi: yt += 2 * math.pi
        yaw = yaw + (yt - yaw) * 0.22
        dist += d; prev = (x, y)
        m = mat_at(x, y, yaw)
        if fold:
            a_ = fold(f)
            if a_: m = m @ Matrix.Rotation(math.radians(a_), 4, 'X')
        out[f] = (m, x, y, yaw)
        vis_on = f_show <= f < f_hide
        rr = reach and reach_rng[0] <= f < reach_rng[1] and d < 0.004
        idx = int((dist / CYC) * NPH) % NPH
        for i, o in enumerate(walk):
            o.hide_render = not (vis_on and moving and d > 0.004 and i == idx and not rr)
        stand.hide_render = not (vis_on and not (moving and d > 0.004) and not rr)
        if reach: reach.hide_render = not (vis_on and rr)
        for o in walk + [stand] + ([reach] if reach else []):
            o.matrix_world = m; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); o.keyframe_insert('hide_render', frame=f)
    return out
def pal_fold(f):   # pops up with the page
    if f < 1114: return -90.0
    if f < 1134: return lerp(-90.0, 0.0, sm((f - 1114) / 20.0)) + 6 * math.sin(math.pi * sm((f - 1114) / 20.0))
    return 0.0
PAL = drive(PPATH, pal_walk, pal_stand, pal_reach, REACH_P, FA_ - 1, 1470, fold=pal_fold)
PRN = drive(RPATH, pr_walk, pr_reach, None, REACH_R, 1300, FB_ + 2)

# keepers: stand / offer swap
for st_, of_, fh in kobjs:
    for f in range(FA_ - 1, FB_ + 2):
        on = fh - 14 <= f <= fh + 8
        st_.hide_render = on; of_.hide_render = not on
        st_.keyframe_insert('hide_render', frame=f); of_.keyframe_insert('hide_render', frame=f)

# ---------------- ad cards -> stack under Palmer's left arm -> into the press door ----------------
STK = lambda k: Matrix.Translation((0.26, -0.03, 1.02 + 0.055 * k))
stack = []
for k in range(3):
    s_ = boxes_mesh('stack%d' % k, [(-0.13, -0.1, 0.0, 0.13, 0.1, 0.05, M_CARD)]); stack.append(s_)
DOOR = W(XR - 0.15, NP_Y, 1.4)
for j, (st_, of_, fh) in enumerate(kobjs):
    x, y, yw, _ = KEEPERS[j]
    c_ = boxes_mesh('card%d' % j, [(-0.11, -0.075, -0.004, 0.11, 0.075, 0.004, M_CARD)])
    hand = mat_at(x, y, yw) @ Vector((0.1, -0.55, 1.2))
    for f in range(FA_ - 1, FB_ + 2):
        t = sm((f - (fh - 2)) / 12.0)
        b_ = PAL[f][0] @ (STK(j) @ Vector((0, 0, 0.03)))
        p_ = hand.lerp(b_, t) + Vector((0, 0, 0.3 * math.sin(math.pi * t)))
        c_.location = p_; c_.rotation_euler = (0.2 * math.sin(6 * t), 0.1, yw + 2.2 * t)
        c_.hide_render = not (fh - 14 <= f < fh + 10)
        c_.keyframe_insert('location', frame=f); c_.keyframe_insert('rotation_euler', frame=f); c_.keyframe_insert('hide_render', frame=f)
bund = boxes_mesh('bundle', [(-0.14, -0.11, -0.08, 0.14, 0.11, 0.08, M_CARD)])
for f in range(FA_ - 1, FB_ + 2):
    for k, s_ in enumerate(stack):
        s_.matrix_world = PAL[f][0] @ STK(k)
        s_.hide_render = not (kobjs[k][2] + 10 <= f < 1292)
        s_.keyframe_insert('location', frame=f); s_.keyframe_insert('rotation_euler', frame=f); s_.keyframe_insert('hide_render', frame=f)
    t = sm((f - 1292) / 14.0)
    a_ = PAL[f][0] @ Vector((0.26, -0.03, 1.1))
    bund.location = a_.lerp(DOOR, t) + Vector((0, 0, 0.45 * math.sin(math.pi * t))); bund.scale = [1 - 0.5 * t] * 3
    bund.hide_render = not (1292 <= f < 1306)
    bund.keyframe_insert('location', frame=f); bund.keyframe_insert('scale', frame=f); bund.keyframe_insert('hide_render', frame=f)
K.keyv(S_PRESS, [(1105, 0.7), (1300, 0.7), (1306, 2.4), (1322, 0.7)])

# ---------------- the coin: printer carries it out, the quarter breaks off and goes to Palmer ----------------
PR_END = PRN[1600][0]
BIG_REL = PR_END.inverted() @ big.matrix_world          # coin relative to the printer (from the approved still)
Q_FINAL = q.matrix_world.copy()
Q_REL_BIG = big.matrix_world.inverted() @ big.matrix_world   # quarter sits in the notch: same frame as the big piece
Q_REL_BIG = Matrix.Identity(4)
q_pal = None
for f in range(FA_ - 1, FB_ + 2):
    Mb = PRN[f][0] @ BIG_REL
    big.matrix_world = Mb
    big.hide_render = f < 1300
    if f < 1346: Mq = Mb @ Q_REL_BIG
    elif f < 1372:
        t = sm((f - 1346) / 26.0)
        a_, b_ = (Mb @ Q_REL_BIG), Q_FINAL
        loc = a_.to_translation().lerp(b_.to_translation(), t) + Vector((0, 0, 0.12 * math.sin(math.pi * t)))
        rot = a_.to_quaternion().slerp(b_.to_quaternion(), t)
        Mq = Matrix.Translation(loc) @ rot.to_matrix().to_4x4()
    elif f < 1420: Mq = Q_FINAL
    else:
        if q_pal is None: q_pal = PAL[1420][0].inverted() @ Q_FINAL
        Mq = PAL[min(f, 1470)][0] @ q_pal
    q.matrix_world = Mq; q.hide_render = f < 1300 or f >= 1470
    for o in (big, q):
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); o.keyframe_insert('hide_render', frame=f)
for o in list(big.children_recursive) + list(q.children_recursive):
    o.hide_render = True; o.keyframe_insert('hide_render', frame=FA_ - 1); o.keyframe_insert('hide_render', frame=1299)
    o.hide_render = False; o.keyframe_insert('hide_render', frame=1300)
for o in q.children_recursive:
    o.hide_render = True; o.keyframe_insert('hide_render', frame=1470)
# the quarter's glow wakes up as it breaks off
K.keyv(QB.inputs['Emission Strength'], [(1300, 0.05), (1346, 0.05), (1372, 0.35)])
ql.energy = 0.0; ql.keyframe_insert('energy', frame=1346); ql.energy = 8.0; ql.keyframe_insert('energy', frame=1372)
ql.keyframe_insert('energy', frame=1420); ql.energy = 0.0; ql.keyframe_insert('energy', frame=1440)
# Palmer's office windows light up as he reaches the door (scene 09: the first ad agency opens)
sl.energy = 20; sl.keyframe_insert('energy', frame=1400); sl.energy = 90; sl.keyframe_insert('energy', frame=1440)

# ---------------- pop-up: every street object folds up from the flat page, front to back ----------------
skip = ANIM_OBJS | {o.name for o in [big, q, bund, coin_s] + stack} | {o.name for o in bpy.data.objects if o.name.startswith('card')}
new_pop = []
for e, f0, dur in POP:
    new_pop.append((e, pop_delay(e.matrix_world.translation.y), 20))
for o in list(sc.objects):
    if o.parent is not None or o.name in skip or o.type not in ('MESH', 'FONT', 'LIGHT'): continue
    if o.type == 'LIGHT' and o.data.type == 'SUN': continue
    t_ = o.matrix_world.translation
    if not (-12 < t_.x < 12 and -1.0 < t_.y < 30 and -1.0 < t_.z < 6): continue
    if o.name.startswith(('page', 'ground', 'readers', 'cloud', 'Planet', 'planet')): continue
    e = bpy.data.objects.new('hinge', None); sc.collection.objects.link(e); e.matrix_world = mat_at(t_.x, t_.y, 0.0)
    mw = o.matrix_world.copy(); o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted(); o.matrix_world = mw
    new_pop.append((e, pop_delay(t_.y) + 2, 18))
for e, f0, dur in new_pop:
    base = e.matrix_world.copy(); y_ = base.translation.y
    f1 = 1506 + int(max(0.0, 30.0 - y_) * 1.2)   # folds back flat far-to-near at the start of scene 10
    for fr, ang, sy, dz in ((FA_ - 1, -90.0, 0.004, -0.25), (f0, -90.0, 0.004, -0.25), (f0 + int(dur * 0.35), -55.0, 1.0, 0.0), (f0 + int(dur * 0.75), 6.0, 1.0, 0.0),
                            (f0 + dur, 0.0, 1.0, 0.0), (f1, 0.0, 1.0, 0.0), (f1 + 10, -60.0, 1.0, 0.0), (f1 + 18, -90.0, 0.004, -0.25)):
        e.matrix_world = base @ Matrix.Translation((0, 0, dz)) @ Matrix.Rotation(math.radians(ang), 4, 'X') @ Matrix.Diagonal((1, sy, 1, 1))
        e.keyframe_insert('location', frame=fr); e.keyframe_insert('rotation_euler', frame=fr); e.keyframe_insert('scale', frame=fr)
# people + coin leave with the street
for o in pal_walk + [pal_stand, pal_reach] + pr_walk + [pr_reach, big]:
    o.hide_render = True; o.keyframe_insert('hide_render', frame=1520)
for o in big.children_recursive:
    o.hide_render = True; o.keyframe_insert('hide_render', frame=1520)

# ---------------- scene 10a: ads multiply across the page (one mesh, faces revealed by a keyed threshold) ----------------
import page_set as PS_
# a wider copy of the page underneath, so the top-down view never shows the page edge (hidden until the rise)
_W0, _L0 = PS_.W, PS_.LIFT; PS_.W = 120.0; PS_.LIFT = _L0 - 0.012
page_ext, _pf = PS_.build_page(P); PS_.W, PS_.LIFT = _W0, _L0
page_ext.hide_render = True; page_ext.keyframe_insert('hide_render', frame=FA_ - 1); page_ext.keyframe_insert('hide_render', frame=1499)
page_ext.hide_render = False; page_ext.keyframe_insert('hide_render', frame=1500)
rnd = random.Random(7); bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); app = bm.faces.layers.float.new('appear')
CW_ = 3.8
cols = [(-45.6 + i * CW_, -45.6 + i * CW_ + CW_ - 0.2) for i in range(24)]
cell_w = [0]; cell_s = [0]
def put(xa, xb, ya, yb, kind, tval):
    vs = [bm.verts.new(P.on(px_, py_, PS_.LIFT + 0.012)) for px_, py_ in ((xa, ya), (xb, ya), (xb, yb), (xa, yb))]
    fc = bm.faces.new(vs)
    if kind == 'w':
        k = rnd.randrange(32); u0, v0, du, dv = (k % 4) / 4, (k // 4) / 8, 0.25, 0.125; fc.material_index = 0
    else:
        k = rnd.randrange(64); u0, v0, du, dv = (k % 8) / 8, (k // 8) / 8, 0.125, 0.125; fc.material_index = 1
    for l, (a_, b_) in zip(fc.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uvl].uv = (u0 + a_ * du, v0 + b_ * dv)
    fc[app] = tval
for (x0, x1) in cols:
    y = -30.0
    while y < 100.0:
        xm = (x0 + x1) / 2; d_ = math.hypot(xm, (y - 24.0) * 0.7)
        base = 0.15 * rnd.random() + 0.75 * min(1.0, d_ / 45.0)     # near the centre first, spreading outward
        r_ = rnd.random()
        if r_ < 0.45:   # wide ad, full column
            h_ = 1.8; put(x0 + 0.1, x1 - 0.1, y + 0.1, y + h_ - 0.1, 'w', min(0.999, base * 0.8))
        elif r_ < 0.75:  # square full column (big display ad, later)
            h_ = CW_ - 0.2; put(x0 + 0.1, x1 - 0.1, y + 0.1, y + h_ - 0.1, 's', min(0.999, 0.2 + base * 0.8))
        else:            # two small squares
            h_ = (x1 - x0) / 2
            put(x0 + 0.1, xm - 0.06, y + 0.1, y + h_ - 0.1, 's', min(0.999, base * 0.7))
            put(xm + 0.06, x1 - 0.1, y + 0.1, y + h_ - 0.1, 's', min(0.999, base * 0.7 + 0.05))
        y += h_
me = bpy.data.meshes.new('ads'); bm.to_mesh(me); bm.free()
thr = None
for nm in ('ads_wide', 'ads_sq'):
    am, ant, aout = K.node_mat('adblocks_' + nm)
    ati = ant.nodes.new('ShaderNodeTexImage'); ati.image = bpy.data.images.load(os.path.join(TEXD, nm + '.jpg')); ati.interpolation = 'Cubic'
    # ink on newsprint: slight warm tint + paper fibre variation
    mul = ant.nodes.new('ShaderNodeMixRGB'); mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1; mul.inputs[2].default_value = (0.78, 0.72, 0.6, 1)
    ant.links.new(ati.outputs[0], mul.inputs[1])
    ab = ant.nodes.new('ShaderNodeBsdfPrincipled'); ab.inputs['Roughness'].default_value = 0.75; ab.inputs['Specular IOR Level'].default_value = 0.1
    ant.links.new(mul.outputs[0], ab.inputs['Base Color'])
    at_ = ant.nodes.new('ShaderNodeAttribute'); at_.attribute_type = 'GEOMETRY'; at_.attribute_name = 'appear'
    tv = ant.nodes.new('ShaderNodeValue'); tv.outputs[0].default_value = 0.0
    K.keyv(tv.outputs[0], [(1512, 0.0), (1545, 0.25), (1575, 0.65), (1596, 1.0)])
    lt = ant.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; ant.links.new(at_.outputs['Fac'], lt.inputs[0]); ant.links.new(tv.outputs[0], lt.inputs[1])
    tr = ant.nodes.new('ShaderNodeBsdfTransparent'); mx = ant.nodes.new('ShaderNodeMixShader')
    ant.links.new(lt.outputs[0], mx.inputs[0]); ant.links.new(tr.outputs[0], mx.inputs[1]); ant.links.new(ab.outputs[0], mx.inputs[2]); ant.links.new(mx.outputs[0], aout.inputs[0])
    me.materials.append(am)
ads = bpy.data.objects.new('ads', me); sc.collection.objects.link(ads); ads.visible_shadow = False
ads.hide_render = True; ads.keyframe_insert('hide_render', frame=1511); ads.hide_render = False; ads.keyframe_insert('hide_render', frame=1512)

# the GN reader grid reads as rows of dots from above: swap it for a naturally scattered crowd once the street is flat
import human_kit2 as H2_
for o in sc.objects:
    if o.name.startswith('readers'):
        o.hide_render = False; o.keyframe_insert('hide_render', frame=1517); o.hide_render = True; o.keyframe_insert('hide_render', frame=1518)
VAR = []
for i, (kind, pose, prop) in enumerate((('gent', 'read', 'paper'), ('lady', 'read', 'paper'), ('gent', 'walk', None), ('shop', 'stand', None), ('lady', 'walk', None),
                                        ('gent', 'stand', 'paper'), ('worker', 'walk', None), ('gent', 'read', 'paper'))):
    VAR.append(H2_.make_figure('crowdv%d' % i, kind, h=random.uniform(1.62, 1.82), pose=pose, phase=random.random(), seed=60 + i, rim=0.3, prop=prop))
for v in VAR: v.hide_render = True; v.location = (0, 0, -50)
crowd = bpy.data.objects.new('crowd_scatter', None); sc.collection.objects.link(crowd)
rnd2 = random.Random(11); pts = []
while len(pts) < 520:
    cx, cy = rnd2.uniform(-40, 40), rnd2.uniform(-20, 75)
    for k in range(rnd2.choice([1, 1, 2, 2, 3, 4])):   # singles, pairs, little groups
        x, y = cx + rnd2.uniform(-0.9, 0.9) * (k > 0), cy + rnd2.uniform(-0.9, 0.9) * (k > 0)
        if all((x - a) ** 2 + (y - b) ** 2 > 0.55 for a, b in pts[-40:]): pts.append((x, y))
for j, (x, y) in enumerate(pts):
    o = rnd2.choice(VAR).copy(); sc.collection.objects.link(o); o.parent = crowd
    o.matrix_world = mat_at(x, y, math.radians(180 + rnd2.uniform(-60, 60)) if rnd2.random() < 0.7 else rnd2.uniform(0, 6.28), PS_.LIFT + 0.015)
    o.hide_render = True; o.keyframe_insert('hide_render', frame=FA_ - 1); o.keyframe_insert('hide_render', frame=1517)
    o.hide_render = False; o.keyframe_insert('hide_render', frame=1518)

# ---------------- light: late day -> dusk through scene 09 ----------------
for f, e_ in ((1105, 4.5), (1400, 4.2), (1500, 2.6), (1600, 1.8)):
    key.energy = e_; key.keyframe_insert('energy', frame=f)
for f, z_ in ((1105, -95.0), (1400, -100.0), (1600, -135.0)):
    coin_s.location.z = z_; coin_s.keyframe_insert('location', frame=f)

# ---------------- camera ----------------
CAMK = [  # frame, x, y, z, tx, ty, tz, lens  (street coords)
    (1105, 0.0, -6.0, 3.0, 0.0, 13.7, 0.16, 22.0),   # = scene 07's cam_1104
    (1140, 0.0, 0.2, 2.4, -0.3, 18.0, 1.7, 24.0),
    (1180, -0.2, 5.6, 1.8, -1.3, 14.0, 1.45, 24.0),   # card 1
    (1214, 0.3, 7.4, 1.7, 1.1, 16.0, 1.5, 24.0),      # card 2
    (1246, 0.0, 8.8, 1.7, -0.6, 18.0, 1.6, 24.0),     # card 3
    (1290, 0.35, 10.4, 1.65, 1.3, 22.0, 2.0, 25.0),   # stack into the press door
    (1340, 0.2, 11.3, 1.58, -0.7, 30.0, 3.2, 26.0),
    (1372, 0.2, 11.6, 1.55, -0.9, 31.6, 3.45, 26.0),  # the approved still framing
    (1408, 0.2, 11.7, 1.55, -0.9, 31.6, 3.45, 26.0),
    (1446, -0.85, 12.6, 2.55, -1.3, 15.2, 3.05, 26.0),
    (1466, -1.05, 12.95, 2.78, -1.3, 15.2, 3.08, 26.0),  # "V. B. PALMER" hold (1466-1498)
    (1498, -1.08, 13.0, 2.8, -1.3, 15.2, 3.08, 26.0),
    (1530, -0.6, 14.0, 10.0, -0.6, 18.0, 0.5, 25.0),
    (1570, 0.0, 22.0, 24.0, 0.0, 24.0, 0.0, 24.0),
    (1600, 0.0, 24.0, 30.0, 0.0, 24.001, 0.0, 24.0),  # straight down over the page
]
for f in range(FA_ - 1, FB_ + 2):
    x, y, z, tx, ty, tz, ln = K.interp_keys([(c[0],) + c[1:] for c in CAMK], f)
    cam.location = W(x, y, z); K.look_at(cam, W(tx, ty, tz)); cam_d.lens = ln
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cam_d.keyframe_insert('lens', frame=f)
    fd = (W(*PAL[min(f, 1469)][1:3]) - cam.location).length if f < 1440 else (W(-1.3, 15.2, 3.08) - cam.location).length
    if f > 1498: fd = lerp(fd, (W(tx, ty, 0.0) - cam.location).length, sm((f - 1498) / 30.0))
    cam_d.dof.focus_distance = max(2.0, min(60.0, fd))
    cam_d.dof.keyframe_insert('focus_distance', frame=f)
# top-down roll fix (v2): past ~1535 image-up follows the street (+y) instead of world Z, so the camera never
# rolls 180 deg when it passes straight down and lands like scene 10b's 1601 camera (street running up the frame)
def _camfix():
    from mathutils import Matrix
    prev = None
    for f in range(max(FA_, 1500), FB_ + 2):
        sc.frame_set(f); R = cam.matrix_world.to_3x3(); d = -R.col[2].normalized()
        s = sm((f - 1535) / 15.0)
        hint = (Vector((0, 0, 1)) * (1 - s) + Vector((0, 1, 0)) * s).normalized()
        u = (hint - d * hint.dot(d)).normalized(); z = -d; x = u.cross(z).normalized()
        M = Matrix((x, u, z)).transposed(); e = M.to_euler('XYZ', prev) if prev else M.to_euler('XYZ')
        cam.rotation_euler = e; cam.keyframe_insert('rotation_euler', frame=f); prev = e
_camfix()
for f, fs in ((1105, 2.8), (1498, 2.8), (1540, 8.0)):
    cam_d.dof.aperture_fstop = fs; cam_d.dof.keyframe_insert('aperture_fstop', frame=f)
sc.render.use_motion_blur = True

# top-down: haze would wash the page out from 38 m -> push the mist away as the camera rises
ms = sc.world.mist_settings
for f, st, dp in ((1500, 6.0, 60.0), (1560, 25.0, 120.0), (1600, 45.0, 200.0)):
    ms.start = st; ms.depth = dp; ms.keyframe_insert('start', frame=f); ms.keyframe_insert('depth', frame=f)
