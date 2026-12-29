# S006 overnight render queue (run with: blender -b -P runq.py). Resumable; keeps the laptop awake.
import os, sys, time, subprocess, ctypes, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
BASE = os.path.dirname(KIT)
LOG = os.path.join(BASE, 'renders', 'runq.log')
os.makedirs(os.path.dirname(LOG), exist_ok=True)
EXE = sys.executable if sys.executable.lower().endswith('blender.exe') else r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
try:
    import bpy
    EXE = bpy.app.binary_path
except Exception:
    pass
def log(*a):
    with open(LOG, 'a') as f:
        f.write(datetime.datetime.now().strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
try:
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)  # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
except Exception:
    pass
env = {**os.environ, 'GIT_TERMINAL_PROMPT': '0'}
def pull():
    try:
        subprocess.run(['git', '-C', KIT, 'pull', '-q'], capture_output=True, timeout=120, env=env, stdin=subprocess.DEVNULL)
    except Exception as e:
        log('pull failed', e)
def ready():
    p = os.path.join(HERE, 'ready.txt')
    if not os.path.exists(p):
        return []
    return [l.strip() for l in open(p) if l.strip() and not l.startswith('#')]
done = set()
fails = {}
log('RUNQ START', EXE)
idle = 0
while True:
    if os.path.exists(os.path.join(BASE, 'renders', 'STOP')):
        log('STOP file found'); break
    pull()
    todo = [s for s in ready() if s not in done and not s.startswith('assemble')]
    if todo:
        idle = 0
        seg = todo[0]
        log('SEG START', seg)
        with open(os.path.join(BASE, 'renders', seg + '.log'), 'a') as lf:
            r = subprocess.run([EXE, '-b', '-noaudio', '-P', os.path.join(HERE, seg + '.py'), '--', 'render'], stdout=lf, stderr=subprocess.STDOUT)
        log('SEG END', seg, 'code', r.returncode)
        if r.returncode == 0:
            done.add(seg)
        else:
            fails[seg] = fails.get(seg, 0) + 1
            if fails[seg] >= 3:
                log('GIVING UP on', seg, '(3 failures) - moving on'); done.add(seg)
            time.sleep(30)
        continue
    if 'assemble' in ready() and 'assemble' not in done:
        log('ASSEMBLE START')
        with open(os.path.join(BASE, 'renders', 'assemble.log'), 'a') as lf:
            r = subprocess.run([EXE, '-b', '-noaudio', '-P', os.path.join(HERE, 'assemble.py')], stdout=lf, stderr=subprocess.STDOUT)
        log('ASSEMBLE END', r.returncode)
        done.add('assemble')
        continue
    idle += 1
    if idle % 10 == 1:
        log('idle, waiting for ready scenes')
    time.sleep(60)
log('RUNQ END')
