# Shop street 07a laptop share: global frames 868-959 at 20 spp. Queue line: street\street_q.py 868 959
import os, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ['SPP'] = '20'
os.environ['OUT'] = os.path.join(HERE, 'frames', '')
runpy.run_path(os.path.join(HERE, 'scene06_07.py'), run_name='__main__')
