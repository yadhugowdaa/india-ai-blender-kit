# Scene 10 part B (frames 1601-1701): runs scene01_02.py in ending mode. Queue line: scene10b.py 1601 1701
import os, runpy
os.environ['S10'] = '1'
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scene01_02.py'), run_name='__main__')
