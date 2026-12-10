# Join tests J1 (dive) and J2 (red flash) with v1 placeholder images.
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'joins_head.py')).read().replace("__file__", repr(os.path.join(HERE,'build_c1v3.py'))))
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['stills']
MODE = args[0]
sc.frame_end = 176
C, cd = camera('Cam'); sc.camera = C
cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.0
# layers
iplane('clearing', '04-clearing.png', 28.0, (0, 40, 6.0))
iplane('crowd', '05-crowd.png', 13.0, (0, 14, -1.6))
hands, _ = iplane('hands', '06-heads.png', 3.4, (0.05, 4.0, -1.05))
lamp, mL = iplane('lamp', '07-lamps.png', 1.1, (-0.32, 1.2, -0.42), mode='add', strength=1.1)
B, mB = iplane('treeB', '08-tree-soft.png', 3.2, (0, 11.0, 0.05))
boy, mBoy = iplane('boy', '09-boy-seated.png', 0.95, (0.02, 10.95, -0.52))
glow, mG = iplane('glow', 'glow.png', 1.2, (0.02, 10.9, -0.05), mode='add', strength=1.6)
N, _ = iplane('treeN', '10-tree-night-soft.png', 3.2, (0, 11.0, 0.05))
kn, _ = iplane('kneel', '11-boy-kneel-g.png', 0.95, (0.02, 10.95, -0.55))
pL, _ = iplane('polL', '12-police-torch-g.png', 1.25, (-0.62, 10.7, -0.35))
pR, _ = iplane('polR', '13-police-belt-g.png', 1.25, (0.64, 10.65, -0.38))
red, mR = iplane('red', 'glow-red.png', 2.6, (-1.4, 10.5, 0.3), mode='add', strength=1.5)
blu, mBl = iplane('blue', 'glow-blue.png', 2.6, (1.4, 10.5, 0.3), mode='add', strength=1.5)
for m, a, b in [(mB, 40, 49), (mBoy, 40, 49), (mG, 82, 88)]:
    opacity(m, 1, 0.0); opacity(m, a, 0.0); opacity(m, b, 1.0)
opacity(mG, 96, 0.5); opacity(mG, 137, 0.45)
SW = 139
vis(B, [(1, SW - 1)]); vis(boy, [(1, SW - 1)]); vis(glow, [(1, SW - 1)])
vis(N, [(SW, 176)]); vis(kn, [(SW, 176)]); vis(pL, [(SW, 176)]); vis(pR, [(SW, 176)])
# police light sweeps (from f103)
for m in (mR, mBl):
    opacity(m, 1, 0.0); opacity(m, 102, 0.0)
for i, f in enumerate(range(104, 177, 7)):
    opacity(mR, f, 1.0 if i % 2 == 0 else 0.25); opacity(mBl, f, 0.25 if i % 2 == 0 else 1.0)
red.location.x = -1.8; red.keyframe_insert('location', index=0, frame=102)
red.location.x = -0.7; red.keyframe_insert('location', index=0, frame=176)
# camera path
def K(f, loc, rot_deg, foc):
    C.location = loc; C.keyframe_insert('location', frame=f)
    C.rotation_euler = (math.radians(90 + rot_deg[0]), math.radians(rot_deg[1]), 0); C.keyframe_insert('rotation_euler', frame=f)
    cd.dof.focus_distance = foc; cd.dof.keyframe_insert('focus_distance', frame=f)
K(1,  (-0.30, 0.55, -0.30), (-2, -12), 0.7)
K(27, (0.0, -1.2, 0.05), (0, 0), 15.0)
K(31, (0.0, -1.0, 0.05), (0, 0), 15.0)
K(45, (0.05, 3.2, -0.25), (0, 0), 6.0)
K(57, (0.02, 7.4, -0.10), (0, 4), 3.6)
K(69, (0.02, 7.55, -0.10), (0, 0), 3.45)
K(137, (0.02, 7.85, -0.10), (0, 0), 3.15)
K(141, (0.02, 8.15, -0.12), (0, 0), 2.85)
K(176, (0.02, 8.3, -0.12), (0, 0), 2.7)
set_interp(C)
# red flash f138-141 (camera child)
fl, = [plane('flash', 2.5, 4, make_mat('M_fl', None, 'add', color=(1.0, 0.05, 0.03), grain=0), (0, 0, -0.3), cam_space=True, parent=C)]
mF = bpy.data.materials['M_fl']
for f, v in [(1, 0), (137, 0), (138, 0.6), (139, 2.2), (140, 1.2), (141, 0.15), (143, 0)]:
    opacity(mF, f, v)
set_interp(mF.node_tree, 'LINEAR', False)
sc.render.motion_blur_shutter = 0.7
if bpy.context.window: bpy.context.window.scene = sc
out = os.path.join(HERE, 'joins'); os.makedirs(out, exist_ok=True)
if MODE == 'stills':
    sc.render.image_settings.file_format = 'JPEG'; sc.render.resolution_percentage = 40
    for f in [1, 14, 27, 38, 44, 48, 52, 57, 80, 120, 138, 139, 141, 160]:
        sc.frame_set(f); sc.render.filepath = os.path.join(out, 'j%03d.jpg' % f)
        bpy.ops.render.render(write_still=True, scene=sc.name)
else:
    sc.render.resolution_percentage = 100
    try: sc.render.image_settings.media_type = 'VIDEO'
    except Exception: pass
    sc.render.image_settings.file_format = 'FFMPEG'
    sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'; sc.render.ffmpeg.constant_rate_factor = 'HIGH'
    se = sc.sequence_editor_create()
    v = se.strips.new_sound('voice', VOICE, 1, 1)
    sc.render.ffmpeg.audio_codec = 'AAC'
    sc.render.filepath = os.path.join(out, 'S005-joins-J1-J2-test.mp4')
    bpy.ops.render.render(animation=True, scene=sc.name)
