# S006 assembly in Blender's VSE (laptop has no ffmpeg): frames + voice -> renders/S006-full.mp4
import bpy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(HERE))
FR = os.environ.get('S006_FRAMES', os.path.join(BASE, 'renders', 'frames'))
FX = os.environ.get('S006_FX', os.path.join(BASE, 'renders', 'frames_x'))
OUT = os.environ.get('S006_OUT', os.path.join(BASE, 'renders', 'S006-full.mp4'))
WAV = os.path.join(HERE, 'S006_voiceover_shubham_full.mp3')
LAST = 2135
X0, X1 = 1992, 1997
missing = [f for f in range(0, LAST + 1) if not os.path.exists(os.path.join(FR, 'f%04d.jpg' % f))]
if missing:
    print('ASSEMBLE ABORT missing frames', len(missing), missing[:20])
    sys.exit(1)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, int(os.environ.get('S006_PCT', 100))
sc.render.fps = 30
sc.frame_start, sc.frame_end = 0, LAST
sc.sequence_editor_create()
se = sc.sequence_editor
try:
    strips = se.strips
except AttributeError:
    strips = se.sequences
def img_strip(name, folder, first, last, ch):
    files = ['f%04d.jpg' % f for f in range(first, last + 1)]
    s = strips.new_image(name, os.path.join(folder, files[0]), ch, first)
    for fn in files[1:]:
        s.elements.append(fn)
    s.frame_final_duration = len(files)
    return s
main = img_strip('main', FR, 0, LAST, 1)
if all(os.path.exists(os.path.join(FX, 'f%04d.jpg' % f)) for f in range(X0, X1 + 1)):
    # cross-dissolve: seg10's last frames fade into seg11's run-up frames, then seg11 continues on 'main'
    x = img_strip('xfade', FX, X0, X1, 2)
    x.blend_type = 'ALPHA_OVER'
    for f, a in [(X0, 0.0), (X1 + 1, 1.0)]:
        x.blend_alpha = a
        x.keyframe_insert('blend_alpha', frame=f)
    print('XFADE on')
snd = strips.new_sound('voice', WAV, 3, 0)
r = sc.render
if hasattr(r.image_settings, 'media_type'):
    r.image_settings.media_type = 'VIDEO'
r.image_settings.file_format = 'FFMPEG'
r.ffmpeg.format = 'MPEG4'
r.ffmpeg.codec = 'H264'
r.ffmpeg.constant_rate_factor = 'HIGH'
r.ffmpeg.ffmpeg_preset = 'GOOD'
r.ffmpeg.audio_codec = 'AAC'
r.ffmpeg.audio_bitrate = 320
r.ffmpeg.audio_channels = 'STEREO'
r.use_sequencer = True
r.filepath = OUT
bpy.ops.render.render(animation=True)
print('ASSEMBLE DONE', OUT)
