# Newspaper page 1000-1035 re-render with the new street shops (street pack 17:50 UTC), 24 spp like news1000.
# Writes to street\frames_page\ ; at the join these replace news frames 1000-1035.
import os, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ['SPP'] = '24'
os.environ['OUT'] = os.path.join(HERE, 'frames_page', '')
runpy.run_path(os.path.join(HERE, 'scene06_07.py'), run_name='__main__')
