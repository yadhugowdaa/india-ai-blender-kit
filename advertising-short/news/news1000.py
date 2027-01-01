# Newspaper page laptop share: global frames 1000-1079 at 24 spp. Queue line: news\news1000.py 1000 1079
import os, runpy
os.environ['SPP'] = '24'
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scene06_07.py'), run_name='__main__')
