# Studio product shots for the Times Square ads (rendered in Blender, then composed with type in mkads3.py)
# PRODUCT=bottle|can|phone|perfume|burger|shoe  OUT=path.png
import bpy, math, os
from mathutils import Vector
P = os.environ.get('PRODUCT', 'bottle'); OUT = os.environ.get('OUT', '/home/user/ad/prod/%s.png' % P)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
sc.render.resolution_x = 640; sc.render.resolution_y = 800; sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'Medium High Contrast'
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.15

def mat(name, col, metal=0.0, rough=0.3, trans=0.0, ior=1.45, emit=None, es=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    b.inputs['Transmission Weight'].default_value = trans; b.inputs['IOR'].default_value = ior; b.inputs['Coat Weight'].default_value = coat
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    return m
def lathe(name, prof, m, segs=64):
    """prof = [(r, z)] bottom->top"""
    vs, fs = [], []
    for j, (r, z) in enumerate(prof):
        for i in range(segs):
            a = 2 * math.pi * i / segs; vs.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(len(prof) - 1):
        for i in range(segs):
            a = j * segs + i; b = j * segs + (i + 1) % segs
            fs.append((a, b, b + segs, a + segs))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.data.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    mod = o.modifiers.new('s', 'SUBSURF'); mod.levels = 1; mod.render_levels = 2
    return o
def add(op, m, **kw):
    getattr(bpy.ops.mesh, op)(**kw); o = bpy.context.active_object; o.data.materials.append(m)
    bpy.ops.object.shade_smooth(); return o

if P == 'bottle':
    glass = mat('glass', (0.25, 0.08, 0.04), rough=0.05, trans=1.0, ior=1.5)
    lathe('b', [(0.0, 0), (0.33, 0.0), (0.36, 0.05), (0.36, 0.9), (0.3, 1.15), (0.14, 1.45), (0.12, 1.75), (0.13, 1.8), (0.0, 1.8)], glass)
    lathe('lab', [(0.365, 0.4), (0.365, 0.75)], mat('label', (0.75, 0.05, 0.04), rough=0.4))
    add('primitive_cylinder_add', mat('cap', (0.8, 0.6, 0.2), metal=1, rough=0.25), radius=0.135, depth=0.08, location=(0, 0, 1.82))
    tgt = 0.9
elif P == 'can':
    lathe('c', [(0.0, 0), (0.28, 0.0), (0.33, 0.06), (0.33, 1.15), (0.27, 1.25), (0.27, 1.27), (0.0, 1.27)], mat('can', (0.05, 0.55, 0.55), metal=0.9, rough=0.2, coat=0.6))
    lathe('band', [(0.333, 0.45), (0.333, 0.72)], mat('band', (0.85, 0.62, 0.15), metal=1, rough=0.2))
    tgt = 0.65
elif P == 'phone':
    o = add('primitive_cube_add', mat('body', (0.02, 0.02, 0.025), metal=0.8, rough=0.2), size=1); o.scale = (0.42, 0.04, 0.88)
    bv = o.modifiers.new('b', 'BEVEL'); bv.width = 0.06; bv.segments = 6
    s = add('primitive_plane_add', mat('scr', (0, 0, 0), rough=0.1, emit=(0.1, 0.8, 0.85), es=3.0), size=1)
    s.scale = (0.39, 0.84, 1); s.rotation_euler = (math.radians(90), 0, 0); s.location = (0, -0.0205, 0)
    o.location = (0, 0, 0.9); s.location = (0, -0.0415, 0.9)
    e = bpy.data.objects.new('piv', None); sc.collection.objects.link(e); e.location = (0, 0, 0.9)
    for q in (o, s): q.parent = e; q.location = q.location - e.location
    e.rotation_euler = (math.radians(4), math.radians(-10), math.radians(-18))
    tgt = 0.9
elif P == 'perfume':
    o = add('primitive_cube_add', mat('pglass', (1.0, 0.6, 0.2), rough=0.02, trans=0.85, ior=1.55, emit=(1.0, 0.5, 0.12), es=0.22), size=1); o.scale = (0.55, 0.3, 0.7); o.location = (0, 0, 0.35)
    bv = o.modifiers.new('b', 'BEVEL'); bv.width = 0.08; bv.segments = 1
    add('primitive_cylinder_add', mat('pcap', (0.85, 0.65, 0.3), metal=1, rough=0.15), radius=0.12, depth=0.28, location=(0, 0, 0.84))
    tgt = 0.5
elif P == 'burger':
    bun = mat('bun', (0.75, 0.42, 0.12), rough=0.5); meat = mat('meat', (0.2, 0.08, 0.03), rough=0.7)
    ch = mat('cheese', (1.0, 0.65, 0.05), rough=0.35); let = mat('let', (0.2, 0.55, 0.1), rough=0.5)
    lathe('bot', [(0, 0), (0.62, 0.0), (0.66, 0.08), (0.64, 0.18), (0, 0.18)], bun)
    lathe('pat', [(0, 0.18), (0.7, 0.18), (0.72, 0.3), (0.7, 0.36), (0, 0.36)], meat)
    c = add('primitive_cube_add', ch, size=1); c.scale = (1.35, 1.35, 0.03); c.location = (0, 0, 0.38); c.rotation_euler = (0, 0, 0.5)
    lathe('let', [(0, 0.4), (0.74, 0.4), (0.76, 0.45), (0, 0.45)], let)
    lathe('top', [(0, 0.45), (0.66, 0.45), (0.68, 0.55), (0.6, 0.78), (0.4, 0.92), (0.0, 0.97)], bun)
    tgt = 0.5
else:  # shoe: simple stylised sneaker
    up_ = mat('up', (0.9, 0.9, 0.88), rough=0.45); so = mat('sole', (0.75, 0.08, 0.05), rough=0.5)
    o = add('primitive_cube_add', up_, size=1); o.scale = (1.5, 0.5, 0.45); o.location = (0, 0, 0.35)
    sb = o.modifiers.new('s', 'SUBSURF'); sb.levels = 3; sb.render_levels = 3
    s = add('primitive_cube_add', so, size=1); s.scale = (1.6, 0.56, 0.14); s.location = (0, 0, 0.08)
    sb = s.modifiers.new('s', 'SUBSURF'); sb.levels = 2; sb.render_levels = 2
    o.rotation_euler = (0, math.radians(-8), math.radians(-25)); s.rotation_euler = o.rotation_euler
    tgt = 0.35

# studio lights: warm key, red rim from behind, cool kicker
def area(loc, e, col, size):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.color = col; l.size = size
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, tgt)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
area((-2.5, -3, 2.5), 500, (1.0, 0.8, 0.55), 2.0)
area((2.2, 2.5, 2.0), 700, (1.0, 0.25, 0.12), 1.2)
area((3.0, -1.5, 0.6), 250, (0.3, 0.9, 1.0), 0.8)
area((0, -2, 4.0), 150, (1, 1, 1), 3.0)
cd = bpy.data.cameras.new('c'); cd.lens = 70; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
d = {'bottle': 5.2, 'can': 4.0, 'phone': 5.0, 'perfume': 3.6, 'burger': 4.2, 'shoe': 6.0}[P]
cam.location = (0, -d, tgt + 0.35); cam.rotation_euler = (Vector((0, 0, tgt)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = OUT; os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.render.render(write_still=True)
