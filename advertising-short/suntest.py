import sys, os, math
sys.path.insert(0, '/home/user/ad')
import bpy
from mathutils import Vector
import kit30 as K, adkit as A
sc, cam, cam_d = A.setup('01'); sc.frame_end = 1
P = A.Planet(60)
gm, _ = K.streak_grass('g', (0.03, 0.035, 0.015), (0.25, 0.22, 0.08)); P.obj.data.materials.append(gm)
cam.location = (0, -20, 2.0); cam.rotation_euler = (math.radians(94), 0, 0); cam_d.lens = 24
sun, e = A.molten_sun(Vector((-60, 300, 70)), 60)
coin, cem, txts, age = A.coin_sun(Vector((70, 300, 70)), 60, worn=0.45)
A.cloud_deck(160, 2400, Vector((0, 300, 70)), density=0.5, scale=5, stretch=3.5)
A.cloud_deck(70, 1400, Vector((0, 300, 70)), density=0.45, scale=9, stretch=4, lit_pow=9, center=(0, 250))
A.sun_lights(Vector((0, 300, 60)))
A.sky(sc, (0, 1, 0.1), [(1, A.DUSK_BLUE)], clouds=0.0, cloud_col=(0.05, 0.06, 0.11))
A.finish(sc, haze=0.5, haze_col=A.HAZE_DUSK, glow_thr=0.8, glow_mix=-0.55)
