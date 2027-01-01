# Shared kit for the 30 s reel (our own scenes, Dhruv-style methods)
import bpy, math, os, random
from mathutils import Vector, Matrix

RES = int(os.environ.get('RES', '25'))
SPP = int(os.environ.get('SPP', '8'))
FPS = 30
AMB = float(os.environ.get('AMB', '0.3'))

def setup(nf):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    gpu = os.environ.get('GPU')  # 'OPTIX' or 'CUDA' on the laptop
    if gpu:
        pr = bpy.context.preferences.addons['cycles'].preferences
        pr.compute_device_type = gpu; pr.get_devices()
        for d in pr.devices: d.use = (d.type == gpu)
        sc.cycles.device = 'GPU'
    sc.cycles.samples = SPP; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 2; sc.cycles.volume_bounces = 0
    sc.render.resolution_x = 1920; sc.render.resolution_y = 1080; sc.render.resolution_percentage = RES
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = os.environ.get('LOOK', 'AgX - Punchy')
    sc.frame_start = 1; sc.frame_end = nf; sc.render.fps = FPS
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
    cam_d = bpy.data.cameras.new('cam'); cam_d.lens = 30; cam_d.sensor_width = 36
    cam_d.clip_end = 20000
    cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
    return sc, cam, cam_d

def node_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    return m, nt, out

def key(socket_or_obj, path, val, fr):
    setattr(socket_or_obj, path, val); socket_or_obj.keyframe_insert(path, frame=fr)

def keyv(sock, vals):
    """vals = [(frame, value)] on a node socket default_value"""
    for fr, v in vals:
        sock.default_value = v; sock.keyframe_insert('default_value', frame=fr)

def emis(name, col, strength):
    m, nt, out = node_mat(name)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*col, 1); e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], out.inputs[0])
    return m, e

def planet(R, cx=0.0, cy=0.0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=R, location=(cx, cy, -R), segments=256, ring_count=128)
    o = bpy.context.active_object; bpy.ops.object.shade_smooth()
    return o

def streak_grass(name, c_dark, c_light, sx=26, sy=0.45, warp=2.5, sheen=0.35, keys_dark=None, keys_light=None, SPEC=0.08, rough=0.9):
    """Painted streak grass: noise stretched along the slope (y), warped by slow noise.
    keys_* = [(frame, rgba)] to relight the colours over time."""
    m, nt, out = node_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    wp = nt.nodes.new('ShaderNodeTexNoise'); wp.inputs['Scale'].default_value = 0.12; wp.inputs['Detail'].default_value = 1
    nt.links.new(tc.outputs['Object'], wp.inputs['Vector'])
    ws = nt.nodes.new('ShaderNodeVectorMath'); ws.operation = 'SUBTRACT'; ws.inputs[1].default_value = (0.5, 0.5, 0.5)
    nt.links.new(wp.outputs['Color'], ws.inputs[0])
    wc = nt.nodes.new('ShaderNodeVectorMath'); wc.operation = 'SCALE'; wc.inputs['Scale'].default_value = warp
    nt.links.new(ws.outputs[0], wc.inputs[0])
    wa = nt.nodes.new('ShaderNodeVectorMath'); wa.operation = 'ADD'
    nt.links.new(tc.outputs['Object'], wa.inputs[0]); nt.links.new(wc.outputs[0], wa.inputs[1])
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (sx, sy, sx)
    nt.links.new(wa.outputs[0], mp.inputs['Vector'])
    s1 = nt.nodes.new('ShaderNodeTexNoise'); s1.inputs['Scale'].default_value = 1.0; s1.inputs['Detail'].default_value = 4
    s1.inputs['Roughness'].default_value = 0.6
    nt.links.new(mp.outputs[0], s1.inputs['Vector'])
    bg_ = nt.nodes.new('ShaderNodeTexNoise'); bg_.inputs['Scale'].default_value = 0.08
    nt.links.new(tc.outputs['Object'], bg_.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.inputs[0].default_value = 0.35
    nt.links.new(s1.outputs['Fac'], mx.inputs[1]); nt.links.new(bg_.outputs['Fac'], mx.inputs[2])
    # colour = mix(dark, light, smoothstep) via MapRange so colours can be keyed
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.36; mr.inputs['From Max'].default_value = 0.62
    nt.links.new(mx.outputs[0], mr.inputs['Value'])
    cm = nt.nodes.new('ShaderNodeMixRGB'); cm.blend_type = 'MIX'
    nt.links.new(mr.outputs[0], cm.inputs[0])
    cm.inputs[1].default_value = (*c_dark, 1); cm.inputs[2].default_value = (*c_light, 1)
    if keys_dark: keyv(cm.inputs[1], keys_dark)
    if keys_light: keyv(cm.inputs[2], keys_light)
    nt.links.new(cm.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = SPEC
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = 0.4
    nt.links.new(b.outputs[0], out.inputs[0])
    return m, cm

def sky(sc, sun_dir, grad_keys, glow_col_keys, glow_pow=16.0, clouds=0.8, cloud_col=(0.8, 0.6, 0.5), stars_keys=None, nf=300, zoff=0.0):
    """grad_keys: list of (frame, [c0 horizon, c1 mid, c2 top]); glow_col_keys: [(frame, rgb)]"""
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    wn = w.node_tree; wn.nodes.clear()
    wo = wn.nodes.new('ShaderNodeOutputWorld'); bg = wn.nodes.new('ShaderNodeBackground')
    wn.links.new(bg.outputs[0], wo.inputs[0])
    tc = wn.nodes.new('ShaderNodeTexCoord')
    sep = wn.nodes.new('ShaderNodeSeparateXYZ'); wn.links.new(tc.outputs['Generated'], sep.inputs[0])
    # height blend horizon->mid->top with keyable colours
    zo = wn.nodes.new('ShaderNodeMath'); zo.operation = 'ADD'; zo.inputs[1].default_value = zoff
    wn.links.new(sep.outputs['Z'], zo.inputs[0])
    zc = wn.nodes.new('ShaderNodeMath'); zc.operation = 'MAXIMUM'; zc.inputs[1].default_value = 0.0
    wn.links.new(zo.outputs[0], zc.inputs[0])
    m1 = wn.nodes.new('ShaderNodeMapRange'); m1.interpolation_type = 'SMOOTHERSTEP'; m1.inputs['From Max'].default_value = 0.20; wn.links.new(zc.outputs[0], m1.inputs['Value'])
    m2 = wn.nodes.new('ShaderNodeMapRange'); m2.interpolation_type = 'SMOOTHERSTEP'; m2.inputs['From Min'].default_value = 0.04; m2.inputs['From Max'].default_value = 0.55
    wn.links.new(zc.outputs[0], m2.inputs['Value'])
    a = wn.nodes.new('ShaderNodeMixRGB'); wn.links.new(m1.outputs[0], a.inputs[0])
    b_ = wn.nodes.new('ShaderNodeMixRGB'); wn.links.new(m2.outputs[0], b_.inputs[0]); wn.links.new(a.outputs[0], b_.inputs[1])
    for fr, (c0, c1, c2) in grad_keys:
        a.inputs[1].default_value = (*c0, 1); a.inputs[1].keyframe_insert('default_value', frame=fr)
        a.inputs[2].default_value = (*c1, 1); a.inputs[2].keyframe_insert('default_value', frame=fr)
        b_.inputs[2].default_value = (*c2, 1); b_.inputs[2].keyframe_insert('default_value', frame=fr)
    dot = wn.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    wn.links.new(tc.outputs['Generated'], dot.inputs[0]); dot.inputs[1].default_value = sun_dir
    pw = wn.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.use_clamp = True
    wn.links.new(dot.outputs['Value'], pw.inputs[0]); pw.inputs[1].default_value = glow_pow
    gl = wn.nodes.new('ShaderNodeMixRGB'); gl.blend_type = 'ADD'
    wn.links.new(pw.outputs[0], gl.inputs[0]); wn.links.new(b_.outputs[0], gl.inputs[1])
    keyv(gl.inputs[2], [(f, (*c, 1)) for f, c in glow_col_keys])
    # clouds: stretched noise in a band above the horizon, drifting
    mpc = wn.nodes.new('ShaderNodeMapping'); mpc.inputs['Scale'].default_value = (1.2, 1.2, 7.0)
    keyv(mpc.inputs['Location'], [(1, (0, 0, 0)), (nf, (0.06, 0, 0))])
    wn.links.new(tc.outputs['Generated'], mpc.inputs['Vector'])
    cn = wn.nodes.new('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value = 2.5; cn.inputs['Detail'].default_value = 6
    cn.inputs['Distortion'].default_value = 0.6
    wn.links.new(mpc.outputs[0], cn.inputs['Vector'])
    cc = wn.nodes.new('ShaderNodeMapRange'); cc.inputs['From Min'].default_value = 0.40; cc.inputs['From Max'].default_value = 0.60
    wn.links.new(cn.outputs['Fac'], cc.inputs['Value'])
    bd = wn.nodes.new('ShaderNodeValToRGB'); wn.links.new(zc.outputs[0], bd.inputs[0])
    bd.color_ramp.elements[0].position = 0.02; bd.color_ramp.elements[0].color = (0, 0, 0, 1)
    e1 = bd.color_ramp.elements.new(0.10); e1.color = (1, 1, 1, 1)
    bd.color_ramp.elements[1].position = 0.32; bd.color_ramp.elements[1].color = (0, 0, 0, 1)
    cm2 = wn.nodes.new('ShaderNodeMath'); cm2.operation = 'MULTIPLY'
    wn.links.new(cc.outputs[0], cm2.inputs[0]); wn.links.new(bd.outputs[0], cm2.inputs[1])
    cm3 = wn.nodes.new('ShaderNodeMath'); cm3.operation = 'MULTIPLY'; cm3.inputs[1].default_value = clouds
    wn.links.new(cm2.outputs[0], cm3.inputs[0])
    cmix = wn.nodes.new('ShaderNodeMixRGB'); wn.links.new(cm3.outputs[0], cmix.inputs[0])
    wn.links.new(gl.outputs[0], cmix.inputs[1])
    cmix.inputs[2].default_value = (*cloud_col, 1)
    cloud_sock = cmix.inputs[2]
    # stars
    vor = wn.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 260
    wn.links.new(tc.outputs['Generated'], vor.inputs['Vector'])
    st = wn.nodes.new('ShaderNodeMath'); st.operation = 'LESS_THAN'; st.inputs[1].default_value = 0.045
    wn.links.new(vor.outputs['Distance'], st.inputs[0])
    sth = wn.nodes.new('ShaderNodeMath'); sth.operation = 'MULTIPLY'
    wn.links.new(st.outputs[0], sth.inputs[0]); wn.links.new(zc.outputs[0], sth.inputs[1])
    stv = wn.nodes.new('ShaderNodeMath'); stv.operation = 'MULTIPLY'; stv.inputs[1].default_value = 3.0
    if stars_keys: keyv(stv.inputs[1], stars_keys)
    wn.links.new(sth.outputs[0], stv.inputs[0])
    ad = wn.nodes.new('ShaderNodeMixRGB'); ad.blend_type = 'ADD'; ad.inputs[2].default_value = (1, 1, 1, 1)
    wn.links.new(stv.outputs[0], ad.inputs[0]); wn.links.new(cmix.outputs[0], ad.inputs[1])
    wn.links.new(ad.outputs[0], bg.inputs['Color'])
    # camera sees the full sky; the scene is lit by a dimmer copy -> darker ground, light comes from the sun lamp
    lp = wn.nodes.new('ShaderNodeLightPath')
    ls = wn.nodes.new('ShaderNodeMath'); ls.operation = 'MULTIPLY_ADD'
    ls.inputs[1].default_value = 1.0 - AMB; ls.inputs[2].default_value = AMB
    wn.links.new(lp.outputs['Is Camera Ray'], ls.inputs[0]); wn.links.new(ls.outputs[0], bg.inputs['Strength'])
    return w, cloud_sock

def sun_disc(loc, r, cam_loc, c_in=(0.45, 0.20, 0.08), c_out=(1.0, 0.85, 0.6), strength=2.0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=96, ring_count=48)
    s = bpy.context.active_object
    m, nt, out = node_mat('sun')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 9.0 / r
    nz.inputs['Detail'].default_value = 6
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    keyv(nz.inputs['W'], [(1, 0.0), (400, 3.0)])
    cr = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(nz.outputs['Fac'], cr.inputs[0])
    cr.color_ramp.elements[0].position = 0.30; cr.color_ramp.elements[0].color = (*c_in, 1)
    cr.color_ramp.elements[1].position = 0.62; cr.color_ramp.elements[1].color = (*c_out, 1)
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    lm = nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(lw.outputs['Facing'], lm.inputs[0])
    nt.links.new(cr.outputs[0], lm.inputs[1]); lm.inputs[2].default_value = (*c_in, 1)
    e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(lm.outputs[0], e.inputs['Color'])
    e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], out.inputs[0])
    s.data.materials.append(m); s.visible_shadow = False
    return s, e

def halo(loc, r, cam_loc, col, strength):
    bpy.ops.mesh.primitive_plane_add(size=1); hp = bpy.context.active_object
    hp.location = loc + (loc - cam_loc).normalized() * r * 1.2
    hp.scale = (r * 3.0, r * 3.0, 1)
    hp.rotation_euler = (cam_loc - loc).to_track_quat('Z', 'Y').to_euler()
    m, nt, out = node_mat('halo')
    tc = nt.nodes.new('ShaderNodeTexCoord'); gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2, 2, 2)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], gr.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(gr.outputs['Fac'], cr.inputs[0])
    cr.color_ramp.elements[1].position = 0.8; cr.color_ramp.interpolation = 'EASE'
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*col, 1)
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = strength
    nt.links.new(cr.outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], e.inputs['Strength'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); ad = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(e.outputs[0], ad.inputs[0]); nt.links.new(tr.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], out.inputs[0])
    hp.data.materials.append(m)
    hp.visible_shadow = False; hp.visible_diffuse = False; hp.visible_glossy = False
    return hp, mu

def compositor(sc, barrel=0.05, glmix=-0.85, bloom=0.04, gain=(1.04, 1.0, 0.95)):
    if os.environ.get('NOCOMP'): return
    sc.use_nodes = True
    ct = sc.node_tree; ct.nodes.clear()
    rl = ct.nodes.new('CompositorNodeRLayers')
    gl = ct.nodes.new('CompositorNodeGlare'); gl.glare_type = 'FOG_GLOW'; gl.quality = 'HIGH'
    gl.threshold = 1.5; gl.size = 8; gl.mix = glmix
    ct.links.new(rl.outputs['Image'], gl.inputs['Image'])
    bl = ct.nodes.new('CompositorNodeBlur'); bl.filter_type = 'FAST_GAUSS'; bl.use_relative = True
    bl.factor_x = 9; bl.factor_y = 9
    ct.links.new(rl.outputs['Image'], bl.inputs['Image'])
    ad = ct.nodes.new('CompositorNodeMixRGB'); ad.blend_type = 'SCREEN'; ad.inputs[0].default_value = bloom
    ct.links.new(gl.outputs[0], ad.inputs[1]); ct.links.new(bl.outputs[0], ad.inputs[2])
    ld = ct.nodes.new('CompositorNodeLensdist'); ld.inputs['Dispersion'].default_value = 0.003
    ld.inputs['Distortion'].default_value = barrel; ld.use_fit = True
    ct.links.new(ad.outputs[0], ld.inputs['Image'])
    cb = ct.nodes.new('CompositorNodeColorBalance'); cb.correction_method = 'LIFT_GAMMA_GAIN'; cb.gain = gain
    ct.links.new(ld.outputs[0], cb.inputs['Image'])
    co = ct.nodes.new('CompositorNodeComposite'); ct.links.new(cb.outputs[0], co.inputs[0])

def silhouette_mat():
    m, nt, out = node_mat('sil')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (0.004, 0.004, 0.005, 1)
    b.inputs['Roughness'].default_value = 1.0; b.inputs['Specular IOR Level'].default_value = 0.0
    nt.links.new(b.outputs[0], out.inputs[0])
    return m

def look_at(cam, target, roll=0.0):
    d = (target - cam.location).normalized()
    q = d.to_track_quat('-Z', 'Y')
    if roll: q = q @ Matrix.Rotation(roll, 4, 'Z').to_quaternion()
    cam.rotation_euler = q.to_euler()

def smooth(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

def interp_keys(keys, t):
    """keys: [(t, v0, v1, ...)] piecewise smoothstep"""
    if t <= keys[0][0]: return list(keys[0][1:])
    for i in range(len(keys) - 1):
        a, b = keys[i], keys[i + 1]
        if a[0] <= t <= b[0]:
            f = smooth((t - a[0]) / (b[0] - a[0]))
            return [a[j] + (b[j] - a[j]) * f for j in range(1, len(a))]
    return list(keys[-1][1:])

def render(sc, outdir):
    if os.environ.get('NORENDER'): return
    os.makedirs(outdir, exist_ok=True)
    only = os.environ.get('ONLY')
    if only:
        frs = [int(x) for x in only.split(',')]
    else:
        a = int(os.environ.get('FA', sc.frame_start)); b = int(os.environ.get('FB', sc.frame_end))
        frs = [f for f in range(a, b + 1) if not os.path.exists(outdir + '%04d.jpg' % f)]  # resumable
    for f in frs:
        sc.frame_set(f); sc.render.filepath = outdir + '%04d.jpg' % f
        bpy.ops.render.render(write_still=True)
