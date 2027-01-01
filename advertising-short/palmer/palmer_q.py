# Palmer scenes 08-09 + 10a, laptop share 1105-1300 (clouds 1301-1500). Queue line: palmer\palmer_q.py 1105 1500
import os, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ['ANIM'] = '1'
os.environ['RES'] = '100'
os.environ['SPP'] = '16'
os.environ['OUT'] = os.path.join(HERE, 'frames', '')
runpy.run_path(os.path.join(HERE, 'palmer25.py'), run_name='__main__')
