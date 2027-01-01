# Ad Short, shot 1+2 (0-6.2 s): night planet of tiny glowing ad screens, gold coin rises like the sun
# stamped "$1.3 TRILLION"; (shot 2) screens switch off in a wave, world relights to amber dawn.
import sys, os, math, random
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit30 as K
import adkit as A

NF = 186
sc, cam, cam_d = A.setup('01'); sc.frame_end = NF   # scenes 01+02 are one continuous shot
F = lambda t: 1 + t * K.FPS
random.seed(7)

R = 80.0
def hz(x, y): return math.sqrt(max(R * R - x * x - y * y, 0)) - R
def nrm(x, y): return Vector((x, y, hz(x, y) + R)).normalized()

# ---------- ground ----------
pl = K.planet(R)
# ground: dark city night -> warm sand at dawn (relit in the same shot)
gm, gcm = K.streak_grass('ground', (0.02, 0.02, 0.025), (0.05, 0.05, 0.06), sx=30, sy=0.6, sheen=0.0, SPEC=0.5, rough=0.28,
    keys_dark=[(F(3.8), (0.02, 0.02, 0.025, 1)), (F(5.8), (0.10, 0.05, 0.02, 1))],
    keys_light=[(F(3.8), (0.05, 0.05, 0.06, 1)), (F(5.8), (0.45, 0.27, 0.11, 1))])
pl.data.materials.append(gm)

# ---------- ad screens + blocks (one mesh each) ----------
verts, faces, f_rnd, f_wav, f_uv = [], [], [], [], []
bverts, bfaces = [], []
def add_box(vs, fs, c, ax, ay, az, hw, hd, hh):
    """box centred at c with axes ax (width), ay (depth), az (up)"""
    b = len(vs)
    for sz in (0, 1):
        for sy in (-1, 1):
            for sx in (-1, 1):
                vs.append(c + ax * (sx * hw) + ay * (sy * hd) + az * (sz * hh))
    # order: 0 (-x,-y,0) 1 (+x,-y,0) 2 (-x,+y,0) 3 (+x,+y,0) 4..7 top
    fs += [(b+0, b+1, b+5, b+4), (b+1, b+3, b+7, b+5), (b+3, b+2, b+6, b+7), (b+2, b+0, b+4, b+6), (b+4, b+5, b+7, b+6)]

CAMY = -34.0
N = int(os.environ.get('NSCR', '4500'))
placed = 0
while placed < N:
    x = random.uniform(-40, 40); y = random.uniform(-30, 22)
    # keep inside the view cone roughly (vertical frame is narrow)
    if abs(x) > 6 + (y - CAMY) * 0.62: continue
    if (y - CAMY) < 3: continue
    up = nrm(x, y)
    base = Vector((x, y, hz(x, y)))
    fwd = (Vector((0, CAMY, 0)) - Vector((x, y, 0))); fwd.z = 0; fwd.normalize(); ax = fwd.cross(up).normalized() * -1
    yaw = random.uniform(-0.12, 0.12)
    ax = (Matrix.Rotation(yaw, 3, up) @ ax).normalized()
    ay = up.cross(ax).normalized()
    kind = random.random()
    if (y - CAMY) < 12: kind = 1.0  # no tall blocks right under the camera
    if kind < 0.30:
        # small block building with a screen on its face
        w = random.uniform(0.9, 2.2); d = random.uniform(0.8, 2.0); h = random.uniform(1.2, 7.0)
        add_box(bverts, bfaces, base, ax, ay, up, w / 2, d / 2, h)
        sw = w * random.uniform(0.6, 0.95); sh = min(h * random.uniform(0.25, 0.6), sw * 1.2)
        sz0 = h - sh - random.uniform(0.1, 0.4)
        c = base + up * sz0 - ay * (d / 2 + 0.02)
    else:
        # billboard on a pole
        sw = random.uniform(0.5, 1.6); sh = sw * random.uniform(0.5, 1.1)
        ph = random.uniform(0.3, 1.8)
        add_box(bverts, bfaces, base, ax, ay, up, 0.04, 0.04, ph)
        add_box(bverts, bfaces, base + up * ph - ay * 0.05, ax, ay, up, sw / 2 + 0.04, 0.04, sh + 0.08)
        c = base + up * (ph + 0.04) - ay * 0.1
    b = len(verts)
    verts += [c - ax * sw / 2, c + ax * sw / 2, c + ax * sw / 2 + up * sh, c - ax * sw / 2 + up * sh]
    faces.append((b, b + 1, b + 2, b + 3))
    f_rnd.append(random.random())
    f_wav.append(math.hypot(x, y - 20) + random.uniform(-3, 3))
    placed += 1

def mkobj(name, vs, fs):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o

scr = mkobj('screens', verts, faces)
ar = scr.data.attributes.new('rnd', 'FLOAT', 'FACE'); ar.data.foreach_set('value', f_rnd)
aw = scr.data.attributes.new('wav', 'FLOAT', 'FACE'); aw.data.foreach_set('value', f_wav)
uvl = scr.data.uv_layers.new(name='UVMap')
for p, rv in zip(scr.data.polygons, f_rnd):
    k = int(rv * 48) % 48; ti, tj = k % 8, k // 8
    for li, uv in zip(p.loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))):
        uvl.data[li].uv = ((ti + 0.02 + uv[0] * 0.96) / 8, (tj + 0.02 + uv[1] * 0.96) / 6)
blk = mkobj('blocks', bverts, bfaces)

# screen material: palette by rnd, simple "ad layout" from UV, switch-off wave
m, nt, out = K.node_mat('screen')
at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'rnd'; at.attribute_type = 'GEOMETRY'
aw_ = nt.nodes.new('ShaderNodeAttribute'); aw_.attribute_name = 'wav'
pal = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(at.outputs['Fac'], pal.inputs[0])
pal.color_ramp.interpolation = 'CONSTANT'
cols = [(0.0, (0.15, 0.55, 1.0)), (0.22, (1.0, 0.25, 0.55)), (0.40, (1.0, 0.75, 0.35)), (0.62, (0.3, 1.0, 0.85)),
        (0.78, (1.0, 0.95, 0.85)), (0.9, (1.0, 0.45, 0.15))]
pal.color_ramp.elements[0].position = cols[0][0]; pal.color_ramp.elements[0].color = (*cols[0][1], 1)
pal.color_ramp.elements[1].position = cols[1][0]; pal.color_ramp.elements[1].color = (*cols[1][1], 1)
for p_, c_ in cols[2:]:
    e_ = pal.color_ramp.elements.new(p_); e_.color = (*c_, 1)
uvn = nt.nodes.new('ShaderNodeUVMap')
img = nt.nodes.new('ShaderNodeTexImage'); img.interpolation = 'Cubic'
img.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ad_atlas.png'))
nt.links.new(uvn.outputs[0], img.inputs['Vector'])
pm = nt.nodes.new('ShaderNodeMixRGB'); pm.blend_type = 'MULTIPLY'; pm.inputs[0].default_value = 0.25
nt.links.new(img.outputs['Color'], pm.inputs[1]); nt.links.new(pal.outputs['Color'], pm.inputs[2])
# wave switch-off: on = wav > T  (T keyed from -10 -> 120 in shot 2)
T = nt.nodes.new('ShaderNodeValue'); T.outputs[0].default_value = -10
for fr, v in ((F(3.6), -10.0), (F(5.4), 110.0)):
    T.outputs[0].default_value = v; T.outputs[0].keyframe_insert('default_value', frame=fr)
sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'
nt.links.new(aw_.outputs['Fac'], sub.inputs[0]); nt.links.new(T.outputs[0], sub.inputs[1])
onf = nt.nodes.new('ShaderNodeMapRange'); onf.inputs['From Min'].default_value = 0.0; onf.inputs['From Max'].default_value = 1.5
nt.links.new(sub.outputs[0], onf.inputs['Value'])
st = nt.nodes.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.inputs[1].default_value = float(os.environ.get('SCRS', '2.2'))
nt.links.new(onf.outputs[0], st.inputs[0])
em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(pm.outputs[0], em.inputs['Color']); nt.links.new(st.outputs[0], em.inputs['Strength'])
nt.links.new(em.outputs[0], out.inputs[0])
scr.data.materials.append(m)

bm_, bnt, bout = K.node_mat('blockmat')
bb = bnt.nodes.new('ShaderNodeBsdfPrincipled'); bb.inputs['Base Color'].default_value = (0.11, 0.10, 0.10, 1)
bb.inputs['Roughness'].default_value = 0.32; bb.inputs['Specular IOR Level'].default_value = 0.6
# fake warm rim from the coin-sun behind: fresnel edges + tops catch gold light
blw = bnt.nodes.new('ShaderNodeLayerWeight'); blw.inputs['Blend'].default_value = 0.25
bgeo = bnt.nodes.new('ShaderNodeNewGeometry')
bdot = bnt.nodes.new('ShaderNodeVectorMath'); bdot.operation = 'DOT_PRODUCT'; bdot.inputs[1].default_value = (0, 0.55, 0.83)
bnt.links.new(bgeo.outputs['Normal'], bdot.inputs[0])
bcl = bnt.nodes.new('ShaderNodeMapRange'); bcl.inputs['From Min'].default_value = 0.8; bcl.inputs['From Max'].default_value = 1.0; bcl.inputs['To Max'].default_value = 0.5
bnt.links.new(bdot.outputs['Value'], bcl.inputs['Value'])
bmx = bnt.nodes.new('ShaderNodeMath'); bmx.operation = 'MAXIMUM'
bpw = bnt.nodes.new('ShaderNodeMath'); bpw.operation = 'POWER'; bpw.inputs[1].default_value = 3.0
bnt.links.new(blw.outputs['Fresnel'], bpw.inputs[0])
bnt.links.new(bpw.outputs[0], bmx.inputs[0]); bnt.links.new(bcl.outputs[0], bmx.inputs[1])
bst = bnt.nodes.new('ShaderNodeMath'); bst.operation = 'MULTIPLY'; bst.inputs[1].default_value = float(os.environ.get('RIM', '0.3'))
bnt.links.new(bmx.outputs[0], bst.inputs[0])
bemi = bnt.nodes.new('ShaderNodeEmission'); bemi.inputs['Color'].default_value = (1.0, 0.55, 0.22, 1)
bnt.links.new(bst.outputs[0], bemi.inputs['Strength'])
badd = bnt.nodes.new('ShaderNodeAddShader'); bnt.links.new(bb.outputs[0], badd.inputs[0]); bnt.links.new(bemi.outputs[0], badd.inputs[1])
bnt.links.new(badd.outputs[0], bout.inputs[0]); blk.data.materials.append(bm_)


CR = float(os.environ.get('CR', '150')); CY = 460.0
coin, cem, txts, age = A.coin_sun(Vector((0, CY, 0)), CR)
# rise 0-3.0 s, then (shot 2) settle lower as the dawn sun; face wears to ancient, modern stamp fades
for t, z in ((0.0, -CR * 1.3), (3.0, CR * 1.55), (3.9, CR * 1.55), (6.2, CR * 0.75)):
    coin.location = (0, CY, z - 2.0); coin.keyframe_insert('location', frame=F(t))
age.default_value = 0.0; age.keyframe_insert('default_value', frame=F(4.0)); age.default_value = 1.0; age.keyframe_insert('default_value', frame=F(5.6))
for o in txts:
    o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=F(4.2)); o.scale = (0.001, 0.001, 0.001); o.keyframe_insert('scale', frame=F(5.0))
# the city sinks into sand behind the switch-off wave
for ob in (scr, blk):
    ob.location = (0, 0, 0); ob.keyframe_insert('location', frame=F(4.4)); ob.location = (0, 0, -3.0); ob.keyframe_insert('location', frame=F(6.2))
sun_dir = Vector((0, CY, CR * 0.6))
k, f = A.sun_lights(sun_dir, key_e=4.5)
k.energy = 4.5; k.keyframe_insert('energy', frame=F(3.8)); k.energy = 5.0; k.keyframe_insert('energy', frame=F(5.8))
A.sky(sc, (0, 1, 0.08), [(F(3.8), A.NIGHT), (F(5.8), A.DAWN)], clouds=0.85, cloud_col=(0.16, 0.07, 0.06), nf=NF)

# ---------- camera ----------
cam_d.lens = float(os.environ.get('LENS', '20'))
CH = float(os.environ.get('CAMH', '13.0'))
for t, y, pitch in ((0.0, CAMY, 83.0), (6.2, CAMY + 7.0, 84.5)):
    cam.location = (0, y, hz(0, y) + CH); cam.rotation_euler = (math.radians(pitch), 0, 0)
    cam.keyframe_insert('location', frame=F(t)); cam.keyframe_insert('rotation_euler', frame=F(t))

A.finish(sc, haze=float(os.environ.get('HAZE', '0.45')), glow_thr=0.8, glow_mix=-0.55)
