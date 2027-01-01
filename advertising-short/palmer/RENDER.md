# Palmer street, scenes 08-09 + 10a (global frames 1105-1600)
Run from this folder (Blender 5.3):
  ANIM=1 FA=1105 FB=1500 RES=100 SPP=16 OUT=<frames dir>/ blender -b -P palmer25.py      (add GPU=OPTIX on the laptop)
Frames are written as <OUT>NNNN.jpg, global numbers, resumable (existing frames are skipped).
Split: laptop 1105-1500, cloud 1501-1600.
Needs: hbm_bodies.blend (CC0 Blender Studio human base meshes), page_tile.jpg, tex/interiors, fonts/OldStandard-Bold.ttf.
