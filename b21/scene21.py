import bpy, math, sys, os, json
from mathutils import Vector, Euler
D=os.path.dirname(os.path.abspath(__file__)); RT=os.path.dirname(D)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'still'
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S=bpy.context.scene; FPS=30; S.render.fps=FPS
T=lambda s:1+round(s*FPS)
P=lambda n: os.path.join(D,n)
K=json.load(open(P(os.environ.get('KEYS','keys21.json'))))
_imgs={}
def img(n,nc=False):
    if n in _imgs: return _imgs[n]
    i=bpy.data.images.load(P(n)); _imgs[n]=i
    if nc: i.colorspace_settings.name='Non-Color'
    return i
exec(open(os.path.join(RT,'kit3d.py')).read())
R=S.render; R.engine='CYCLES'; R.resolution_x=1920; R.resolution_y=1080
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(0.004,0.004,0.006,1)
S.frame_start=T(K['start']); S.frame_end=T(K['end'])
exec(open(os.path.join(D,'hall21.py')).read())
# ---------------- camera ----------------
bpy.ops.object.camera_add(); cam=bpy.context.object; S.camera=cam; cam.data.sensor_width=36; cam.data.clip_start=0.005; cam.data.clip_end=200
prev=None
for k in K['cam']:
    t,x,y,z=k[:4]
    if k[4]=='E': e=Euler((math.radians(k[5]),math.radians(k[6]),math.radians(k[7])),'XYZ'); lens=k[8]
    else:
        d=Vector((k[4],k[5],k[6]))-Vector((x,y,z)); e=d.to_track_quat('-Z','Y').to_euler('XYZ',prev) if prev else d.to_track_quat('-Z','Y').to_euler('XYZ'); lens=k[7]
    if prev: e.make_compatible(prev)
    prev=e.copy()
    cam.location=(x,y,z); cam.rotation_euler=e; cam.data.lens=lens
    cam.keyframe_insert('location',frame=T(t)); cam.keyframe_insert('rotation_euler',frame=T(t)); cam.data.keyframe_insert('lens',frame=T(t))
cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=K['dof'][0]
for t,dist in K['dof'][1]: cam.data.dof.focus_distance=dist; cam.data.dof.keyframe_insert('focus_distance',frame=T(t))
S.cycles.samples=int(args[1]) if len(args)>1 else 16; S.cycles.use_denoising=True; S.cycles.max_bounces=6
R.use_motion_blur=True; R.motion_blur_shutter=0.25
if os.environ.get('GPU'):
    pr=bpy.context.preferences.addons['cycles'].preferences
    for dt in ('OPTIX','CUDA'):
        try: pr.compute_device_type=dt; pr.get_devices(); [setattr(d,'use',True) for d in pr.devices]; S.cycles.device='GPU'; S.cycles.denoiser='OPTIX' if dt=='OPTIX' else 'OPENIMAGEDENOISE'; break
        except Exception: pass
R.resolution_percentage=int(os.environ.get('PCT','100'))
R.image_settings.file_format='JPEG'; R.image_settings.quality=93
OUTD=os.environ.get('OUTD','fr')
if mode=='still':
    os.makedirs(P('st'),exist_ok=True)
    for t in [float(x) for x in args[2:]]:
        S.frame_set(T(t)); R.filepath=P(f'st/{t:05.2f}.jpg'); bpy.ops.render.render(write_still=True)
elif mode=='anim':
    S.frame_start=int(args[2]); S.frame_end=int(args[3]); R.filepath=P(OUTD+'/f'); bpy.ops.render.render(animation=True)
