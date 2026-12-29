# SEG11  66.60-71.16 s (f1998-2135)  "80 years later": the Short plays seg01's move BACKWARDS:
# out of the 1940 rooms, up over the cut edge, down the footpath to mom + kid. Last frame == frame 0 (loop).
import bpy, sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ['S006_BUILD_ONLY'] = '1'
_argv = sys.argv
exec(compile(open(os.path.join(HERE, 'seg01.py')).read(), os.path.join(HERE, 'seg01.py'), 'exec'))
os.environ.pop('S006_BUILD_ONLY', None)
from kit import *

G0, G1 = F(66.6), 2135        # 1998..2135
X0 = F(66.4)                  # 6 extra frames before the cut, for the cross-dissolve from seg10
T0, T1 = 66.6, 71.16
S_START = 5.5                 # seg01 time we start from (camera facing the lit rooms)

def s_of(fr):
    t = fr / FPS
    u = min(max((t - T0) / (T1 - T0), 0.0), 1.0)
    return S_START * (1 - u) ** 1.35     # ease out: the move settles exactly on frame 0

def ids_with_anim():
    seen = []
    pools = [bpy.data.objects, bpy.data.cameras, bpy.data.lights, bpy.data.materials, bpy.data.worlds, bpy.data.node_groups]
    for pool in pools:
        for idb in pool:
            seen.append(idb)
            nt = getattr(idb, 'node_tree', None)
            if nt is not None:
                seen.append(nt)
    return [i for i in seen if getattr(i, 'animation_data', None) and i.animation_data.action]

for idb in ids_with_anim():
    if idb == pc:            # the pulled carrot stays in the ground (as on frame 0)
        for fc in fcurves_of(idb.animation_data.action):
            v = fc.evaluate(0)
            fc.keyframe_points.clear()
            fc.keyframe_points.insert(0, v)
        continue
    for fc in fcurves_of(idb.animation_data.action):
        consts = all(k.interpolation == 'CONSTANT' for k in fc.keyframe_points)
        vals = [(fr, fc.evaluate(F(0) + s_of(fr) * FPS)) for fr in range(X0, G1 + 1)]
        fc.keyframe_points.clear()
        for fr, v in vals:
            k = fc.keyframe_points.insert(fr, v)
            k.interpolation = 'CONSTANT' if consts else 'LINEAR'

# "80 years later" printed in the sky: pinned to the camera, far away (sharp at f/2.8), upper third
tx, ink = text('80 years later', 2.9, (0, 0, 0), rot=(0, 0, 0), col=(1, 0.97, 0.9), es=0.0)
tx.parent = cam
tx.location = (0, 13.5, -60)
emis_fade(ink, 67.9, 68.4, 0.0, 2.2)
emis_fade(ink, 70.25, 70.7, 2.2, 0.0)
show(tx, 67.85, 70.75)

setup_render(X0, G1, spp=28)
OUT = os.path.join(HERE, '..', '..', 'renders', 'frames')
if True:
    sys.argv = _argv
    # frames before G0 go to a side folder; assemble.py blends them over seg10's last frames
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if (argv and argv[0] != 'render') or os.environ.get('FRANGE'):
        run(X0, G1, OUT)      # stills, or an explicit FRANGE (tests)
    else:
        os.environ['FRANGE'] = '%d-%d' % (G0, G1)
        run(G0, G1, OUT)
        os.environ['FRANGE'] = '%d-%d' % (X0, G0 - 1)
        os.environ['OUTDIR'] = os.path.join(HERE, '..', '..', 'renders', 'frames_x')
        run(X0, G0 - 1, OUT)
