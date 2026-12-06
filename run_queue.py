# run inside: blender --background --factory-startup --python run_queue.py -- 1 2 3
import sys,os,subprocess,shutil,bpy
D=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(os.path.expanduser('~'),'OneDrive','Desktop','Sokratesgonemad','Why india is behind in AI race 102','blocks')
frames={1:300,2:427,3:329}
blocks=[int(x) for x in sys.argv[sys.argv.index('--')+1:]]
env=dict(os.environ); env['KIT_DIR']=D
for b in blocks:
    fr=os.path.join(D,f'frB{b}')
    if os.path.isdir(fr): shutil.rmtree(fr)
    with open(os.path.join(D,f'render_b{b}.log'),'w') as lg:
        subprocess.run([bpy.app.binary_path,'--background','--factory-startup','--python',os.path.join(D,f'scene_b{b}.py'),'--','anim','32','100','1',str(frames[b])],cwd=D,env=env,stdout=lg,stderr=subprocess.STDOUT)
    src=os.path.join(D,f'102-block{b:02d}.mp4')
    if os.path.exists(src): os.makedirs(OUT,exist_ok=True); shutil.copy2(src,os.path.join(OUT,f'102-block{b:02d}.mp4'))
    open(os.path.join(D,'queue_status.txt'),'a').write(f'block{b} done {os.path.exists(src)}\n')
