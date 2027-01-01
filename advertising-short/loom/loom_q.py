# Loom scene 06 laptop share: global frames 751-830 at 20 spp. Queue line: loom\loom_q.py 751 830
import os, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ['SPP'] = '20'
os.environ['OUT'] = os.path.join(HERE, 'frames', '')
runpy.run_path(os.path.join(HERE, 'scene06.py'), run_name='__main__')
