# S006 carrots Short - shared Blender kit (Blender 4.2-5.x)
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix, Euler

FPS = 30
W, H = 1080, 1920
FONT_SERIF = r'C:\Windows\Fonts\georgia.ttf'
FONT_BOLD = r'C:\Windows\Fonts\georgiab.ttf'
if not os.path.exists(FONT_SERIF):
    FONT_SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
    FONT_BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'

def F(t):
    return int(round(t * FPS))

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(7)

def scene():
    return bpy.context.scene

def coll():
    return bpy.context.collection

# ---------------------------------------------------------------- render
def setup_render(f0, f1, spp=48, pct=100, blur=True):
    sc = scene()
    sc.frame_start, sc.frame_end = f0, f1
    sc.render.fps = FPS
    sc.render.engine = 'CYCLES'
    spp = int(os.environ.get('S006_SPP', spp))
    sc.cycles.samples = spp
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPTIX' if os.name == 'nt' else 'OPENIMAGEDENOISE'
        sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    except Exception:
        pass
    try:
        sc.cycles.use_adaptive_sampling = True
        sc.cycles.adaptive_threshold = 0.04
    except Exception:
        pass
    # speed: stylised scenes don't need deep light paths
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.volume_bounces = 0
    sc.cycles.transparent_max_bounces = 10
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    try:
        sc.cycles.volume_step_rate = 2.0
        sc.cycles.volume_max_steps = 256
    except Exception:
        pass
    sc.render.use_persistent_data = True   # keep BVH/hair between frames of one run
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        for dt in ('OPTIX', 'CUDA'):
            try:
                prefs.compute_device_type = dt
                prefs.get_devices()
                ok = False
                for d in prefs.devices:
                    d.use = (d.type == dt)
                    ok = ok or d.use
                if ok:
                    sc.cycles.device = 'GPU'
                    break
            except Exception:
                continue
    except Exception:
        pass
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.resolution_percentage = int(os.environ.get('S006_PCT', pct))
    sc.render.use_motion_blur = blur
    sc.render.motion_blur_shutter = 0.35
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 94
    sc.render.film_transparent = False
    try:
        sc.cycles.film_filter_width = 1.2
    except Exception:
        pass

def grain_and_vignette():
    pass  # done in assembly (none: luffy dislikes black vignette)

# ---------------------------------------------------------------- materials
def mat(name, col, rough=0.7, metal=0.0, emis=None, es=0.0, alpha=1.0, spec=0.4):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    try:
        b.inputs['Specular IOR Level'].default_value = spec
    except Exception:
        pass
    if emis is not None:
        b.inputs['Emission Color'].default_value = (*emis, 1)
        b.inputs['Emission Strength'].default_value = es
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try:
            m.blend_method = 'BLEND'
        except Exception:
            pass
    return m

def bsdf(m):
    return m.node_tree.nodes.get('Principled BSDF')

def noise_color(m, scale, c0, c1, bump=0.3, detail=8, coord='Object'):
    nt = m.node_tree
    b = bsdf(m)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail
    nt.links.new(tc.outputs[coord], n.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (*c0, 1)
    cr.color_ramp.elements[1].color = (*c1, 1)
    nt.links.new(n.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    if bump:
        bm = nt.nodes.new('ShaderNodeBump')
        bm.inputs['Strength'].default_value = bump
        nt.links.new(n.outputs['Fac'], bm.inputs['Height'])
        nt.links.new(bm.outputs['Normal'], b.inputs['Normal'])
    return m

def emit_mat(name, col, strength=5.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (*col, 1)
    e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], o.inputs[0])
    return m

def image_mat(name, path, emission=0.0, rough=0.8):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = bsdf(m)
    tx = nt.nodes.new('ShaderNodeTexImage')
    tx.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    if emission:
        nt.links.new(tx.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = emission
    return m, tx

def key_input(sock, t, v):
    sock.default_value = v
    sock.keyframe_insert('default_value', frame=F(t))

def key_val(obj, path, t, v, index=-1):
    setattr_path(obj, path, v)
    obj.keyframe_insert(path, frame=F(t), index=index)

def setattr_path(obj, path, v):
    setattr(obj, path, v)

# ---------------------------------------------------------------- meshes
def mesh_obj(name, bm, mats=()):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    coll().objects.link(o)
    return o

def inst(src, loc, rot=(0, 0, 0), scale=1.0, name=None):
    o = bpy.data.objects.new(name or src.name + '_i', src.data)
    coll().objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    o.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    return o

def hide_src(o):
    o.hide_render = True
    o.hide_viewport = True
    o.location = (0, 0, -10000)

def smooth(me):
    for p in me.polygons:
        p.use_smooth = True

def add_cone(bm, r1, r2, d, M, seg=12):
    g = bmesh.ops.create_cone(bm, segments=seg, radius1=r1, radius2=r2, depth=d, cap_ends=True)
    bmesh.ops.transform(bm, matrix=M, verts=g['verts'])
    return g

def add_sphere(bm, r, M, u=16, v=10):
    g = bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r)
    bmesh.ops.transform(bm, matrix=M, verts=g['verts'])
    return g

def add_box(bm, sx, sy, sz, M):
    g = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.transform(bm, matrix=M @ Matrix.Diagonal((sx, sy, sz, 1)), verts=g['verts'])
    return g

def T(x, y, z):
    return Matrix.Translation((x, y, z))

def RX(a):
    return Matrix.Rotation(a, 4, 'X')

def RY(a):
    return Matrix.Rotation(a, 4, 'Y')

def RZ(a):
    return Matrix.Rotation(a, 4, 'Z')

class Parts:
    """tag faces by the op that created their verts (bmesh may reorder faces)."""
    def __init__(self, bm):
        self.bm = bm; self.cur = 0; self.seen = set(); self.vmat = {}
    def mark(self, idx):
        self._flush(); self.cur = idx
    def _flush(self):
        for v in self.bm.verts:
            if v not in self.seen:
                self.seen.add(v); self.vmat[v] = self.cur
    def apply(self):
        self._flush()
        for f in self.bm.faces:
            f.material_index = self.vmat.get(f.verts[0], 0)

def set_mat_index(bm, verts, idx):
    vs = set(verts)
    for f in bm.faces:
        if all(v in vs for v in f.verts):
            f.material_index = idx

# --- carrot leaf tuft (above ground)
def tuft_src(leaf):
    """feathery carrot top: thin stems with many small leaflets"""
    bm = bmesh.new()
    for k in range(9):
        a = k * 2 * math.pi / 9 + random.uniform(-.25, .25)
        tilt = random.uniform(0.2, 0.65)
        L = random.uniform(0.3, 0.46)
        M = RZ(a) @ RY(tilt)
        add_cone(bm, 0.008, 0.003, L, M @ T(0, 0, L / 2), seg=4)
        for j in range(5):
            u = 0.35 + j * 0.14
            for sd in (-1, 1):
                add_cone(bm, 0.018, 0.0, 0.09 * (1.1 - u * 0.5), M @ T(0, 0, L * u) @ RX(sd * 0.9) @ T(0, 0, 0.04) @ Matrix.Diagonal((1, 0.3, 1, 1)), seg=4)
    o = mesh_obj('tuft', bm, [leaf])
    hide_src(o)
    return o

# --- whole carrot (for pulled carrot, pile, plate)
def carrot_src(orange, leaf, L=0.5, r=0.06):
    bm = bmesh.new()
    g = add_cone(bm, r, 0.004, L, T(0, 0, -L / 2) @ RX(math.pi), seg=14)
    for f in bm.faces:
        f.material_index = 0
    bm2 = bmesh.new()
    o = mesh_obj('carrot', bm, [orange, leaf])
    smooth(o.data)
    # leaves on top
    bm = bmesh.new()
    bm.from_mesh(o.data)
    pt = Parts(bm); pt.mark(0); pt._flush(); pt.mark(1)
    for k in range(5):
        a = k * 2 * math.pi / 5
        add_cone(bm, 0.012, 0, L * 0.6, T(0.01 * math.cos(a), 0.01 * math.sin(a), L * 0.28) @ RZ(a) @ RY(0.35), seg=4)
    for f in bm.faces:
        f.material_index = pt.vmat.get(f.verts[0], 1)
    bm.to_mesh(o.data)
    bm.free()
    hide_src(o)
    return o


# --- soft glow ball (sun halo, eye glow): emissive VOLUME whose brightness falls off from the centre
def glow_mat(name, col, strength=8.0, power=3.0):
    # no MixRGB here: Blender 5.3 Cycles crashes optimising a volume graph that contains a Mix node
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    g = nt.nodes.new('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'
    nt.links.new(tc.outputs['Object'], g.inputs['Vector'])
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = power
    nt.links.new(g.outputs['Fac'], pw.inputs[0])
    st = nt.nodes.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.name = 'GLOWSTR'; st.inputs[1].default_value = strength
    nt.links.new(pw.outputs[0], st.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1)
    nt.links.new(st.outputs[0], em.inputs['Strength'])
    nt.links.new(em.outputs[0], out.inputs['Volume'])
    return m

def glow_ball(loc, radius, col, strength=8.0, power=3.0, name='glow'):
    """strength is per metre of depth, so it is scaled by 1/radius to look the same at any size"""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=loc, segments=32, ring_count=16)
    o = bpy.context.object; o.name = name
    o.scale = (radius, radius, radius)
    o.data.materials.append(glow_mat(name + '_m', col, strength / radius, power))
    o.visible_shadow = False
    try:
        o.visible_diffuse = False; o.visible_glossy = False
    except Exception:
        pass
    return o

# --- hero carrot: lathe profile with soft shoulder, growth rings and hair roots, leafy top
def carrot_hero(orange, leaf, L=1.0, r=0.16, seed=3):
    rnd = random.Random(seed)
    bm = bmesh.new()
    pt = Parts(bm); pt.mark(0)
    NS, NR = 40, 60
    rings = []
    for i in range(NR + 1):
        t = i / NR                     # 0 = shoulder (top), 1 = tip
        if t < 0.08:
            rr = r * math.sin(min(1, t / 0.08) * math.pi / 2) ** 0.6
        else:
            rr = r * (1 - (t - 0.08) / 0.92) ** 1.25
        rr *= 1 + 0.035 * math.sin(t * 70 + rnd.random()) * (t > 0.1)
        z = -t * L
        ring = []
        for j in range(NS):
            a = j / NS * 2 * math.pi
            wob = 1 + 0.02 * math.sin(a * 3 + t * 9)
            ring.append(bm.verts.new((max(rr, 0.0008) * wob * math.cos(a), max(rr, 0.0008) * wob * math.sin(a), z)))
        rings.append(ring)
    top = bm.verts.new((0, 0, 0.004))
    for j in range(NS):
        bm.faces.new((top, rings[0][(j + 1) % NS], rings[0][j]))
    for i in range(NR):
        for j in range(NS):
            a, b = rings[i][j], rings[i][(j + 1) % NS]
            c, d = rings[i + 1][(j + 1) % NS], rings[i + 1][j]
            bm.faces.new((a, b, c, d))
    pt.mark(1)
    for k in range(14):
        a = k / 14 * 2 * math.pi + rnd.uniform(-.2, .2)
        tilt = rnd.uniform(0.15, 0.55)
        ln = L * rnd.uniform(0.45, 0.7)
        M = T(0, 0, 0) @ RZ(a) @ RY(tilt)
        add_cone(bm, r * 0.06, r * 0.02, ln, M @ T(0, 0, ln / 2), seg=5)
        for q in range(5):
            u = 0.35 + q * 0.13
            for sd in (-1, 1):
                add_cone(bm, r * 0.11, 0, ln * 0.22, M @ T(0, 0, ln * u) @ RX(sd * 0.9) @ T(0, 0, ln * 0.11), seg=4)
    pt.apply()
    o = mesh_obj('carrot_hero', bm, [orange, leaf])
    smooth(o.data)
    return o

# --- 1940 bomb, nose down, origin at the TOP (tail)
def bomb_src(paint, finm, L=1.7, r=0.32):
    bm = bmesh.new()
    pt = Parts(bm); pt.mark(0)
    add_sphere(bm, 1.0, T(0, 0, -L * 0.56) @ Matrix.Diagonal((r, r, L * 0.42, 1)), 24, 14)
    add_cone(bm, r * 0.88, r * 0.32, L * 0.34, T(0, 0, -L * 0.15), seg=24)
    pt.mark(1)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        add_box(bm, r * 1.0, 0.025, L * 0.2, T(math.cos(a) * r * 0.5, math.sin(a) * r * 0.5, -L * 0.09) @ RZ(a))
    add_cone(bm, r * 1.03, r * 1.03, 0.06, T(0, 0, -L * 0.66), seg=24)
    add_cone(bm, r * 0.62, r * 0.62, 0.05, T(0, 0, -L * 0.02), seg=20)
    pt.apply()
    o = mesh_obj('bomb', bm, [paint, finm])
    smooth(o.data)
    hide_src(o)
    return o

# --- tiny person, origin at feet, height 1
def person_src(m, kind='adult'):
    bm = bmesh.new()
    if kind == 'pilot':
        add_cone(bm, 0.07, 0.06, 0.46, T(0.045, 0, 0.23), seg=8)
        add_cone(bm, 0.07, 0.06, 0.46, T(-0.045, 0, 0.23), seg=8)
        add_cone(bm, 0.13, 0.16, 0.36, T(0, 0, 0.62), seg=10)
    elif kind == 'dress':
        add_cone(bm, 0.19, 0.10, 0.56, T(0, 0, 0.28), seg=12)
        add_cone(bm, 0.10, 0.14, 0.24, T(0, 0, 0.66), seg=10)
    else:
        add_cone(bm, 0.07, 0.06, 0.46, T(0.045, 0, 0.23), seg=8)
        add_cone(bm, 0.07, 0.06, 0.46, T(-0.045, 0, 0.23), seg=8)
        add_cone(bm, 0.12, 0.15, 0.36, T(0, 0, 0.62), seg=10)
    add_cone(bm, 0.035, 0.03, 0.34, T(0.16, 0, 0.62) @ RY(0.15), seg=6)
    add_cone(bm, 0.035, 0.03, 0.34, T(-0.16, 0, 0.62) @ RY(-0.15), seg=6)
    add_sphere(bm, 0.09, T(0, 0, 0.9), 12, 8)
    o = mesh_obj('person_' + kind, bm, [m])
    smooth(o.data)
    hide_src(o)
    return o

# --- simple house with emissive windows (material index 1 = windows)
def house_src(wall, roof, win, w=1.0, d=1.0, h=1.0):
    bm = bmesh.new()
    pt = Parts(bm)
    pt.mark(0)
    add_box(bm, w, d, h, T(0, 0, h / 2))
    pt.mark(1)
    g = bmesh.ops.create_cone(bm, segments=4, radius1=w * 0.78, radius2=0.0, depth=h * 0.6, cap_ends=True)
    bmesh.ops.transform(bm, matrix=T(0, 0, h + h * 0.3) @ RZ(math.pi / 4) @ Matrix.Diagonal((1, d / w, 1, 1)), verts=g['verts'])
    pt.mark(2)
    for i in range(2):
        for j in range(2):
            add_box(bm, w * 0.16, 0.02, h * 0.18, T(-w * 0.22 + i * w * 0.44, -d / 2 - 0.005, h * (0.3 + j * 0.38)))
    pt.apply()
    o = mesh_obj('house', bm, [wall, roof, win])
    hide_src(o)
    return o

# --- planes (nose along +Y), length ~1
def bomber_src(m):
    bm = bmesh.new()
    add_sphere(bm, 1.0, Matrix.Diagonal((0.07, 0.5, 0.07, 1)), 16, 10)
    add_box(bm, 1.4, 0.16, 0.02, T(0, 0.06, 0))
    add_box(bm, 0.42, 0.08, 0.015, T(0, -0.45, 0.01))
    add_box(bm, 0.015, 0.09, 0.14, T(0, -0.46, 0.07))
    for s in (-1, 1):
        add_cone(bm, 0.045, 0.035, 0.28, T(0.27 * s, 0.13, -0.01) @ RX(math.pi / 2), seg=10)
    o = mesh_obj('bomber', bm, [m])
    smooth(o.data)
    hide_src(o)
    return o

def fighter_src(m, mark_m=None):
    # Beaufighter-like: short stubby nose, big engines forward of the nose
    bm = bmesh.new()
    add_sphere(bm, 1.0, Matrix.Diagonal((0.075, 0.48, 0.08, 1)), 20, 12)
    add_box(bm, 1.25, 0.17, 0.022, T(0, 0.05, -0.02))
    add_box(bm, 0.45, 0.09, 0.015, T(0, -0.44, 0.03) @ RX(0.0))
    add_box(bm, 0.015, 0.1, 0.16, T(0, -0.45, 0.09))
    for s in (-1, 1):
        add_cone(bm, 0.07, 0.055, 0.34, T(0.24 * s, 0.17, -0.01) @ RX(math.pi / 2), seg=14)
        add_cone(bm, 0.01, 0.01, 0.26, T(0.24 * s, 0.35, -0.01) @ RZ(math.pi / 2), seg=4)  # prop blade
    o = mesh_obj('fighter', bm, [m])
    smooth(o.data)
    hide_src(o)
    return o

# ---------------------------------------------------------------- planet
def planet(R, grass_m, soil_m, cut=True, segs=256, name='planet'):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=segs // 2, radius=R)
    if cut:
        res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, -1, 0), clear_outer=True)
        edges = [e for e in res['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
        bmesh.ops.contextual_create(bm, geom=edges)
    o = mesh_obj(name, bm, [grass_m, soil_m])
    o.location = (0, 0, -R)
    for p in o.data.polygons:
        p.use_smooth = True
        if cut and p.normal.y < -0.99 and abs(p.center.y) < 0.02:
            p.material_index = 1
            p.use_smooth = False
    return o

def grass_hair(obj, grass_m, count=250000, length=0.12):
    try:
        mod = obj.modifiers.new('grass', 'PARTICLE_SYSTEM')
        st = mod.particle_system.settings
        st.type = 'HAIR'
        st.count = count
        st.hair_length = length
        st.use_advanced_hair = True
        st.root_radius = 0.5
        st.tip_radius = 0.0
        st.material = 1
        try:
            st.child_type = 'NONE'
        except Exception:
            pass
        return True
    except Exception as e:
        print('grass hair failed', e)
        return False

def surf_z(R, x, y=0.0):
    return math.sqrt(max(R * R - x * x - y * y, 0)) - R

def on_planet(R, x, y, up=0.0):
    """location + rotation so an object stands upright on the sphere at (x,y)."""
    z = surf_z(R, x, y)
    n = Vector((x, y, z + R)).normalized()
    rot = Vector((0, 0, 1)).rotation_difference(n).to_euler()
    return (x + n.x * up, y + n.y * up, z + n.z * up), rot

# ---------------------------------------------------------------- world / light
def sky_world(name='sky', elev=6, rot=0, strength=0.4, air=2.5, dust=4.0):
    w = bpy.data.worlds.new(name)
    scene().world = w
    w.use_nodes = True
    nt = w.node_tree
    sky = nt.nodes.new('ShaderNodeTexSky')
    for t in ('NISHITA', 'MULTIPLE_SCATTERING', 'SINGLE_SCATTERING'):
        try:
            sky.sky_type = t
            break
        except Exception:
            continue
    sky.sun_elevation = math.radians(elev)
    sky.sun_rotation = math.radians(rot)
    try:
        sky.air_density = air
        sky.dust_density = dust
    except Exception:
        pass
    bg = nt.nodes['Background']
    nt.links.new(sky.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    return w, sky, bg

def gradient_world(top, horizon, strength=1.0, name='grad', z0=-0.05, z1=0.28):
    """vertical gradient sky (by view direction z)."""
    w = bpy.data.worlds.new(name)
    scene().world = w
    w.use_nodes = True
    nt = w.node_tree
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = z0
    mr.inputs['From Max'].default_value = z1
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (*horizon, 1)
    cr.color_ramp.elements[1].color = (*top, 1)
    nt.links.new(mr.outputs['Result'], cr.inputs['Fac'])
    bg = nt.nodes['Background']
    nt.links.new(cr.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    return w, cr, bg

def sun(rot, energy, col, angle=3):
    bpy.ops.object.light_add(type='SUN', rotation=rot)
    s = bpy.context.object
    s.data.energy = energy
    s.data.color = col
    s.data.angle = math.radians(angle)
    return s

def area(loc, rot, energy, size, col, cam_visible=False):
    bpy.ops.object.light_add(type='AREA', location=loc, rotation=rot)
    a = bpy.context.object
    a.data.energy = energy
    a.data.size = size
    a.data.color = col
    try:
        a.visible_camera = cam_visible
    except Exception:
        pass
    return a

def point(loc, energy, col, r=0.1):
    bpy.ops.object.light_add(type='POINT', location=loc)
    p = bpy.context.object
    p.data.energy = energy
    p.data.color = col
    p.data.shadow_soft_size = r
    return p

def spot(loc, rot, energy, col, angle=20, blend=0.5):
    bpy.ops.object.light_add(type='SPOT', location=loc, rotation=rot)
    s = bpy.context.object
    s.data.energy = energy
    s.data.color = col
    s.data.spot_size = math.radians(angle)
    s.data.spot_blend = blend
    return s

def haze_volume(size, density, col=(1, 1, 1), loc=(0, 0, 0), anis=0.3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    c = bpy.context.object
    c.scale = size
    m = bpy.data.materials.new('haze')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    v = nt.nodes.new('ShaderNodeVolumePrincipled')
    v.inputs['Density'].default_value = density
    v.inputs['Color'].default_value = (*col, 1)
    v.inputs['Anisotropy'].default_value = anis
    nt.links.new(v.outputs[0], o.inputs['Volume'])
    c.data.materials.append(m)
    try:
        c.visible_shadow = False
    except Exception:
        pass
    return c, v

# ---------------------------------------------------------------- text
def text(body, size, loc, rot=(math.radians(90), 0, 0), col=(1, 1, 1), es=3.0, bold=False, align='CENTER', extrude=0.0, name='txt'):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    try:
        cu.font = bpy.data.fonts.load(FONT_BOLD if bold else FONT_SERIF, check_existing=True)
    except Exception:
        pass
    cu.size = size
    cu.align_x = align
    cu.align_y = 'CENTER'
    cu.extrude = extrude
    o = bpy.data.objects.new(name, cu)
    coll().objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    m = emit_mat(name + '_m', col, es)
    o.data.materials.append(m)
    return o, m

def fade_obj(o, t0, t1, v0, v1, attr='scale'):
    pass

def show(o, t_on, t_off=None):
    """hard visibility keys"""
    o.hide_render = True
    o.keyframe_insert('hide_render', frame=F(t_on) - 1)
    o.hide_render = False
    o.keyframe_insert('hide_render', frame=F(t_on))
    if t_off is not None:
        o.hide_render = True
        o.keyframe_insert('hide_render', frame=F(t_off))

def emis_fade(m, t0, t1, v0, v1):
    nt = m.node_tree
    if 'GLOWSTR' in nt.nodes:
        sock = nt.nodes['GLOWSTR'].inputs[1]
        sock.default_value = v0; sock.keyframe_insert('default_value', frame=F(t0))
        sock.default_value = v1; sock.keyframe_insert('default_value', frame=F(t1))
        return
    e = None
    for n in nt.nodes:
        if n.type == 'EMISSION':
            e = n
    if e is None:
        e = bsdf(m)
        sock = e.inputs['Emission Strength']
    else:
        sock = e.inputs['Strength']
    sock.default_value = v0
    sock.keyframe_insert('default_value', frame=F(t0))
    sock.default_value = v1
    sock.keyframe_insert('default_value', frame=F(t1))

# ---------------------------------------------------------------- camera
def camera(lens=30, fstop=None, focus=None):
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    scene().camera = cam
    cam.data.lens = lens
    cam.data.sensor_fit = 'VERTICAL'
    cam.data.sensor_height = 36
    cam.data.clip_start = 0.02
    cam.data.clip_end = 3000
    tgt = bpy.data.objects.new('cam_target', None)
    coll().objects.link(tgt)
    tr = cam.constraints.new('TRACK_TO')
    tr.target = tgt
    tr.track_axis = 'TRACK_NEGATIVE_Z'
    tr.up_axis = 'UP_Y'
    if fstop:
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = fstop
        cam.data.dof.focus_object = tgt
    return cam, tgt

def cam_key(cam, tgt, t, loc, look, lens=None, roll=None):
    cam.location = loc
    cam.keyframe_insert('location', frame=F(t))
    tgt.location = look
    tgt.keyframe_insert('location', frame=F(t))
    if lens is not None:
        cam.data.lens = lens
        cam.data.keyframe_insert('lens', frame=F(t))

def ease_all(interp='BEZIER'):
    for o in list(bpy.data.objects) + list(bpy.data.cameras):
        ad = o.animation_data
        if ad and ad.action:
            for fc in fcurves_of(ad.action):
                for k in fc.keyframe_points:
                    if k.interpolation != 'CONSTANT':
                        k.interpolation = interp
                        k.easing = 'AUTO'
                        k.handle_left_type = 'AUTO_CLAMPED'
                        k.handle_right_type = 'AUTO_CLAMPED'

def fcurves_of(action):
    try:
        return list(action.fcurves)
    except Exception:
        out = []
        try:
            for layer in action.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        out += list(cb.fcurves)
        except Exception:
            pass
        return out

def linear_keys(obj):
    ad = obj.animation_data
    if ad and ad.action:
        for fc in fcurves_of(ad.action):
            for k in fc.keyframe_points:
                k.interpolation = 'LINEAR'

# ---------------------------------------------------------------- run
def gpu_temp():
    import subprocess
    try:
        r = subprocess.run(['nvidia-smi', '--query-gpu=temperature.gpu', '--format=csv,noheader'], capture_output=True, text=True, timeout=20)
        return int(r.stdout.strip().split()[0])
    except Exception:
        return 0

def cool_down(limit=82, target=68):
    import time
    t = gpu_temp()
    if t >= limit:
        print('COOLING', t, flush=True)
        for _ in range(40):
            time.sleep(15)
            if gpu_temp() <= target:
                break

def run(f0, f1, outdir):
    """Render frames f0..f1 (global numbers) to outdir/fNNNN.jpg, skipping ones that exist.
    argv after '--': mode [still frame pct spp out] | render"""
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    sc = scene()
    mode = argv[0] if argv else 'render'
    if mode == 'still':
        fr = int(argv[1])
        pct = int(argv[2]) if len(argv) > 2 else 50
        spp = int(argv[3]) if len(argv) > 3 else 16
        out = argv[4]
        sc.render.resolution_percentage = pct
        sc.cycles.samples = spp
        sc.frame_set(fr)
        sc.render.filepath = out
        bpy.ops.render.render(write_still=True)
        return
    if mode == 'save':
        bpy.ops.wm.save_as_mainfile(filepath=argv[1])
        return
    outdir = os.environ.get('OUTDIR', outdir)
    if os.environ.get('FRANGE'):
        f0, f1 = map(int, os.environ['FRANGE'].split('-'))
    os.makedirs(outdir, exist_ok=True)
    import time
    for fr in range(f0, f1 + 1):
        t0 = time.time()
        p = os.path.join(outdir, 'f%04d.jpg' % fr)
        if os.path.exists(p) and os.path.getsize(p) > 1000:
            continue
        if (fr - f0) % 25 == 24:
            cool_down()
        sc.frame_set(fr)
        sc.render.filepath = p + '.tmp.jpg'
        bpy.ops.render.render(write_still=True)
        os.replace(p + '.tmp.jpg', p)
        print('FRAME_DONE', fr, '%.1fs' % (time.time() - t0), flush=True)

# ================================================================ v2 craft pieces
def capsule(bm, r1, r2, p0, p1, seg=10):
    """tapered limb from p0 to p1 (Vectors) with round ends."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    M = Matrix.Translation((p0 + p1) / 2) @ q.to_matrix().to_4x4()
    add_cone(bm, r1, r2, L, M, seg=seg)
    add_sphere(bm, r1, Matrix.Translation(p0), seg, max(4, seg // 2))
    add_sphere(bm, r2, Matrix.Translation(p1), seg, max(4, seg // 2))

def figure(name, pose='stand', outfit='coat', skin=(0.62, 0.42, 0.3), cloth=(0.18, 0.2, 0.24),
           cloth2=None, hat=None, hair=(0.05, 0.04, 0.03), height=1.7):
    """stylised 3D person, origin at the feet, facing -Y. poses: stand, walk, carry, cheer, sit, point, reach"""
    ms = [mat(name + '_skin', skin, 0.6), mat(name + '_cloth', cloth, 0.85),
          mat(name + '_cloth2', cloth2 or tuple(c * 0.7 for c in cloth), 0.85), mat(name + '_hair', hair, 0.7)]
    bm = bmesh.new()
    pt = Parts(bm)
    def mark(idx):
        pt.mark(idx)
    s = height / 1.7
    hip = Vector((0, 0, 0.92))
    # legs
    mark(2)
    lw = {'walk': 0.28, 'stand': 0.04, 'carry': 0.12, 'cheer': 0.05, 'point': 0.05, 'reach': 0.05}.get(pose, 0.04)
    if pose == 'sit':
        for sx in (-1, 1):
            capsule(bm, 0.075, 0.06, (sx * 0.09, 0, 0.5), (sx * 0.1, -0.42, 0.5))
            capsule(bm, 0.06, 0.05, (sx * 0.1, -0.42, 0.5), (sx * 0.1, -0.44, 0.06))
        hip = Vector((0, 0, 0.5))
    else:
        for sx, ph in ((-1, 1), (1, -1)):
            knee = Vector((sx * 0.1, -ph * lw * 0.5, 0.5))
            capsule(bm, 0.078, 0.062, (sx * 0.09, 0, 0.92), knee)
            capsule(bm, 0.06, 0.05, knee, (sx * 0.1, -ph * lw, 0.07))
            add_box(bm, 0.11, 0.24, 0.08, T(sx * 0.1, -ph * lw - 0.05, 0.04))  # shoe
    # torso / coat
    mark(1)
    top = hip + Vector((0, 0, 0.56))
    if outfit == 'dress':
        add_cone(bm, 0.3, 0.17, 0.75, T(0, 0, hip.z - 0.22), seg=16)
    elif outfit == 'coat':
        add_cone(bm, 0.21, 0.2, 0.5, T(0, 0, hip.z - 0.12), seg=14)
    capsule(bm, 0.16, 0.19, hip + Vector((0, 0, 0.12)), top - Vector((0, 0, 0.06)), seg=14)
    # arms
    sh = top - Vector((0, 0, 0.06))
    arms = {
        'stand': [((-0.24, 0.02, -0.28), (-0.27, -0.02, -0.56)), ((0.24, 0.02, -0.28), (0.27, -0.02, -0.56))],
        'walk': [((-0.24, 0.12, -0.27), (-0.26, 0.18, -0.52)), ((0.24, -0.12, -0.27), (0.26, -0.2, -0.5))],
        'carry': [((-0.22, -0.18, -0.2), (-0.16, -0.38, -0.2)), ((0.22, -0.18, -0.2), (0.16, -0.38, -0.2))],
        'cheer': [((-0.28, -0.05, 0.22), (-0.32, -0.05, 0.5)), ((0.28, -0.05, 0.22), (0.32, -0.05, 0.5))],
        'point': [((-0.24, 0.02, -0.28), (-0.27, -0.02, -0.56)), ((0.25, -0.22, 0.0), (0.3, -0.5, 0.05))],
        'reach': [((-0.24, 0.02, -0.28), (-0.27, -0.02, -0.56)), ((0.22, -0.2, -0.22), (0.26, -0.42, -0.36))],
        'sit': [((-0.22, -0.18, -0.25), (-0.12, -0.36, -0.24)), ((0.22, -0.18, -0.25), (0.12, -0.36, -0.24))],
    }[pose]
    for (e, h) in arms:
        sx = 1 if e[0] > 0 else -1
        shoulder = sh + Vector((sx * 0.17, 0, 0))
        elbow = sh + Vector(e)
        hand = sh + Vector(h)
        capsule(bm, 0.06, 0.05, shoulder, elbow, 8)
        capsule(bm, 0.05, 0.042, elbow, hand, 8)
    mark(0)
    for (e, h) in arms:
        add_sphere(bm, 0.048, Matrix.Translation(sh + Vector(h)), 8, 6)
    # neck + head
    capsule(bm, 0.05, 0.05, top - Vector((0, 0, 0.02)), top + Vector((0, 0, 0.06)), 8)
    head = top + Vector((0, 0, 0.17))
    add_sphere(bm, 0.115, Matrix.Translation(head) @ Matrix.Diagonal((0.92, 1.0, 1.08, 1)), 16, 10)
    add_sphere(bm, 0.022, Matrix.Translation(head + Vector((0, -0.11, -0.01))), 6, 4)  # nose
    # hair / hat
    mark(3)
    if hat == 'cap':
        add_sphere(bm, 0.125, Matrix.Translation(head + Vector((0, 0.01, 0.04))) @ Matrix.Diagonal((1, 1, 0.6, 1)), 14, 8)
        add_box(bm, 0.2, 0.12, 0.015, T(0, -0.12, head.z + 0.03))
    elif hat == 'helmet':
        add_sphere(bm, 0.14, Matrix.Translation(head + Vector((0, 0, 0.03))) @ Matrix.Diagonal((1, 1, 0.62, 1)), 14, 8)
        add_cone(bm, 0.2, 0.2, 0.012, T(0, 0, head.z + 0.0), seg=16)
    elif hat == 'bun':
        add_sphere(bm, 0.122, Matrix.Translation(head + Vector((0, 0.02, 0.03))) @ Matrix.Diagonal((1, 1, 0.9, 1)), 14, 8)
        add_sphere(bm, 0.07, Matrix.Translation(head + Vector((0, 0.11, 0.0))), 10, 6)
    else:
        add_sphere(bm, 0.12, Matrix.Translation(head + Vector((0, 0.015, 0.035))) @ Matrix.Diagonal((1, 1, 0.75, 1)), 14, 8)
    pt.apply()
    if s != 1:
        bmesh.ops.scale(bm, vec=(s, s, s), verts=bm.verts)
    o = mesh_obj(name, bm, ms)
    smooth(o.data)
    hide_src(o)
    return o

def cloud_card(loc, size, rot_z=0.0, seed=0, col=(1, 1, 1), bright=1.0, alpha=0.9, name='cloud'):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=(math.radians(90), 0, rot_z))
    o = bpy.context.object
    o.scale = (size[0], size[1], 1)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Location'].default_value = (seed * 3.7, seed * 1.3, 0)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 3.0
    n.inputs['Detail'].default_value = 10
    n.inputs['Roughness'].default_value = 0.6
    nt.links.new(mp.outputs['Vector'], n.inputs['Vector'])
    # soft elliptical mask
    g = nt.nodes.new('ShaderNodeTexGradient')
    g.gradient_type = 'SPHERICAL'
    sub = nt.nodes.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    scl = nt.nodes.new('ShaderNodeVectorMath'); scl.operation = 'SCALE'; scl.inputs['Scale'].default_value = 2.0
    nt.links.new(tc.outputs['Generated'], sub.inputs[0]); nt.links.new(sub.outputs[0], scl.inputs[0]); nt.links.new(scl.outputs[0], g.inputs['Vector'])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(n.outputs['Fac'], mul.inputs[0]); nt.links.new(g.outputs['Fac'], mul.inputs[1])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.3
    cr.color_ramp.elements[1].position = 0.55
    nt.links.new(mul.outputs[0], cr.inputs['Fac'])
    am = nt.nodes.new('ShaderNodeMath'); am.operation = 'MULTIPLY'; am.inputs[1].default_value = alpha
    nt.links.new(cr.outputs['Color'], am.inputs[0])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*col, 1)
    em.inputs['Strength'].default_value = bright
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(am.outputs[0], mx.inputs['Fac'])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    o.data.materials.append(m)
    try:
        o.visible_shadow = False
    except Exception:
        pass
    return o, em

def sky_world(elev_deg, rot_deg, strength=0.3, tint=(1, 1, 1), air=1.0, dust=1.0, ozone=1.0, name='sky', sun_disc=False, below=None, below_mul=0.55, z_shift=0.0):
    """physical sky (Nishita / Single Scattering) with a colour tint; returns (world, bg)."""
    w = bpy.data.worlds.new(name); scene().world = w; w.use_nodes = True
    nt = w.node_tree
    sk = nt.nodes.new('ShaderNodeTexSky')
    for t_ in ('NISHITA', 'SINGLE_SCATTERING', 'MULTIPLE_SCATTERING'):
        try:
            sk.sky_type = t_; break
        except Exception:
            pass
    for k_, v_ in (('sun_elevation', math.radians(elev_deg)), ('sun_rotation', math.radians(rot_deg)), ('air_density', air),
                   ('dust_density', dust), ('ozone_density', ozone), ('sun_disc', sun_disc), ('altitude', 0.0)):
        try:
            setattr(sk, k_, v_)
        except Exception:
            pass
    if z_shift:
        # lower the sky's horizon so its glow meets the small planet's curved edge
        tc0 = nt.nodes.new('ShaderNodeTexCoord'); ad = nt.nodes.new('ShaderNodeVectorMath'); ad.operation = 'ADD'
        ad.inputs[1].default_value = (0, 0, z_shift)
        nt.links.new(tc0.outputs['Generated'], ad.inputs[0])
        nr = nt.nodes.new('ShaderNodeVectorMath'); nr.operation = 'NORMALIZE'; nt.links.new(ad.outputs[0], nr.inputs[0])
        nt.links.new(nr.outputs[0], sk.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'
    mx.inputs[1].default_value = tint
    nt.links.new(sk.outputs['Color'], mx.inputs[0])
    bg = nt.nodes['Background']
    src = mx.outputs[0]
    if below is not None:
        # the sky model is black under the horizon: fill it (seen past the planet curve) with a horizon colour
        # sample the sky just above the horizon by flattening the view vector
        tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(tc.outputs['Generated'], sp.inputs[0])
        cb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(sp.outputs['X'], cb.inputs['X']); nt.links.new(sp.outputs['Y'], cb.inputs['Y'])
        cb.inputs['Z'].default_value = below
        sk2 = nt.nodes.new('ShaderNodeTexSky')
        for a_ in ('sky_type', 'sun_elevation', 'sun_rotation', 'air_density', 'dust_density', 'ozone_density', 'sun_disc', 'altitude'):
            try:
                setattr(sk2, a_, getattr(sk, a_))
            except Exception:
                pass
        nt.links.new(cb.outputs[0], sk2.inputs['Vector'])
        mx2 = nt.nodes.new('ShaderNodeVectorMath'); mx2.operation = 'MULTIPLY'; mx2.inputs[1].default_value = tuple(c * below_mul for c in tint)
        nt.links.new(sk2.outputs['Color'], mx2.inputs[0])
        lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.0
        nt.links.new(sp.outputs['Z'], lt.inputs[0])
        mix = nt.nodes.new('ShaderNodeMixRGB')
        nt.links.new(lt.outputs[0], mix.inputs['Fac']); nt.links.new(mx.outputs[0], mix.inputs['Color1']); nt.links.new(mx2.outputs[0], mix.inputs['Color2'])
        src = mix.outputs['Color']
    nt.links.new(src, bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    return w, bg
