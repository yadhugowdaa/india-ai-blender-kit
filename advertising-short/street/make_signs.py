# wrought-iron trade signs (1840s street): scrolled bracket + hanging emblem, RGBA (alpha = iron)
# wall side is on the RIGHT of the image; mirror UV for the other side of the street.
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex')
os.makedirs(OUT, exist_ok=True)
W, H = 1024, 900
K = 255

def arc(d, cx, cy, r, a0, a1, w):
    d.arc([cx - r, cy - r, cx + r, cy + r], a0, a1, fill=K, width=w)

def scroll(d, cx, cy, r0, turns=1.6, w=14, sgn=1):
    pts = []
    for i in range(140):
        t = i / 139 * turns * 2 * math.pi
        r = r0 * (1 - 0.82 * t / (turns * 2 * math.pi))
        pts.append((cx + sgn * r * math.cos(t), cy + r * math.sin(t)))
    d.line(pts, fill=K, width=w, joint='curve')

def bracket(d):
    # main bar from the wall (right) out to the left, brace + scrolls, wall plate
    d.rectangle([W - 40, 20, W - 12, 250], fill=K)
    d.rectangle([40, 40, W - 30, 62], fill=K)
    d.ellipse([22, 30, 62, 72], fill=K)                       # finial
    # curved brace under the bar
    pts = [(W - 30, 230)] + [(W - 30 - 620 * math.sin(t * math.pi / 2), 230 - 180 * (1 - math.cos(t * math.pi / 2)) ** 0.9) for t in [i / 40 for i in range(41)]]
    d.line(pts, fill=K, width=14, joint='curve')
    scroll(d, W - 250, 130, 70, 1.5, 12, 1)
    scroll(d, W - 470, 105, 45, 1.4, 10, -1)
    scroll(d, 330, 100, 32, 1.3, 9, 1)
    # two chains/hooks down to the emblem
    for x in (230, 560):
        for k in range(4):
            y = 70 + k * 30
            d.ellipse([x - 9, y, x + 9, y + 34], outline=K, width=6)

def boot(d, ox, oy):
    # riding boot in profile: shaft with a turned-down cuff, curved ankle, rounded toe, block heel
    def bez(p0, p1, p2, n=16):
        return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]
    P = lambda x, y: (ox + x, oy + y)
    pts = [P(70, 30), P(250, 30)]
    pts += bez(P(250, 30), P(238, 200), P(262, 300))          # front of shaft down to the instep
    pts += bez(P(262, 300), P(300, 352), P(400, 372))         # curved instep
    pts += bez(P(400, 372), P(470, 385), P(462, 440))         # rounded toe
    pts += bez(P(462, 440), P(455, 470), P(400, 470))
    pts += [P(215, 470), P(205, 450), P(165, 450)]             # sole to the heel breast
    pts += [P(160, 505), P(62, 505), P(60, 450)]              # block heel
    pts += bez(P(60, 450), P(40, 360), P(62, 250))            # back of the ankle (curved)
    pts += bez(P(62, 250), P(80, 140), P(70, 30))
    d.polygon(pts, fill=K)
    d.rounded_rectangle([ox + 55, oy - 10, ox + 265, oy + 45], radius=14, fill=K)   # cuff
def key(d, ox, oy):
    d.ellipse([ox, oy + 90, ox + 220, oy + 310], fill=K); d.ellipse([ox + 60, oy + 150, ox + 160, oy + 250], fill=0)
    d.rectangle([ox + 210, oy + 180, ox + 560, oy + 222], fill=K)
    d.rectangle([ox + 470, oy + 222, ox + 510, oy + 330], fill=K); d.rectangle([ox + 520, oy + 222, ox + 560, oy + 300], fill=K)
    d.rectangle([ox + 240, oy + 160, ox + 262, oy + 242], fill=K)

def scissors(d, ox, oy):
    cx = ox + 260
    for s in (-1, 1):
        d.ellipse([cx + s * 95 - 70, oy + 340, cx + s * 95 + 70, oy + 480], fill=K)
        d.ellipse([cx + s * 95 - 40, oy + 370, cx + s * 95 + 40, oy + 450], fill=0)
        d.polygon([(cx + s * 60, oy + 345), (cx + s * 105, oy + 345), (cx - s * 40, oy), (cx - s * 70, oy + 20)], fill=K)
    d.ellipse([cx - 16, oy + 190, cx + 16, oy + 222], fill=0)

def hat(d, ox, oy):
    d.polygon([(ox + 140, oy + 20), (ox + 400, oy + 20), (ox + 380, oy + 380), (ox + 160, oy + 380)], fill=K)
    d.ellipse([ox + 20, oy + 360, ox + 520, oy + 450], fill=K)
    d.rectangle([ox + 158, oy + 300, ox + 382, oy + 330], fill=0)      # hat band cut

def teapot(d, ox, oy):
    d.ellipse([ox + 110, oy + 120, ox + 450, oy + 440], fill=K)
    d.polygon([(ox + 130, oy + 300), (ox + 20, oy + 120), (ox + 0, oy + 110), (ox + 40, oy + 160), (ox + 140, oy + 380)], fill=K)
    d.arc([ox + 400, oy + 180, ox + 560, oy + 380], -90, 90, fill=K, width=34)
    d.ellipse([ox + 220, oy + 70, ox + 340, oy + 150], fill=K); d.ellipse([ox + 262, oy + 30, ox + 298, oy + 76], fill=K)

def pretzel(d, ox, oy):
    cx, cy = ox + 280, oy + 250
    d.arc([cx - 250, cy - 200, cx + 30, cy + 200], 0, 360, fill=K, width=48)
    d.arc([cx - 30, cy - 200, cx + 250, cy + 200], 0, 360, fill=K, width=48)
    d.line([(cx - 160, cy + 190), (cx, cy + 20), (cx + 160, cy + 190)], fill=K, width=48)

def specs(d, ox, oy):
    for s in (-1, 1):
        cx = ox + 280 + s * 150
        d.ellipse([cx - 120, oy + 150, cx + 120, oy + 390], fill=K); d.ellipse([cx - 92, oy + 178, cx + 92, oy + 362], fill=0)
    d.arc([ox + 250, oy + 200, ox + 310, oy + 280], 180, 360, fill=K, width=22)
    d.line([(ox + 20, oy + 250), (ox - 20, oy + 230)], fill=K, width=20); d.line([(ox + 540, oy + 250), (ox + 580, oy + 230)], fill=K, width=20)

def anvil(d, ox, oy):
    d.polygon([(ox, oy + 120), (ox + 520, oy + 120), (ox + 520, oy + 210), (ox + 420, oy + 230), (ox + 350, oy + 330), (ox + 420, oy + 330),
               (ox + 440, oy + 420), (ox + 100, oy + 420), (ox + 120, oy + 330), (ox + 190, oy + 330), (ox + 140, oy + 230), (ox + 60, oy + 200)], fill=K)

def umbrella(d, ox, oy):
    d.pieslice([ox, oy + 40, ox + 560, oy + 500], 180, 360, fill=K)
    for k in range(4):
        x = ox + 70 + k * 140
        d.ellipse([x - 70, oy + 230, x + 70, oy + 310], fill=0)
    d.rectangle([ox + 268, oy + 240, ox + 292, oy + 470], fill=K)
    d.arc([ox + 200, oy + 420, ox + 290, oy + 510], 0, 180, fill=K, width=22)

KINDS = dict(boot=boot, key=key, scissors=scissors, hat=hat, teapot=teapot, pretzel=pretzel, specs=specs, anvil=anvil, umbrella=umbrella)

import numpy as _np
def _draw(name, fn, S=2):
    global W, H
    W0, H0 = W, H
    im = Image.new('L', (W0, H0), 0); d = ImageDraw.Draw(im)
    bracket(d); d.rectangle([200, 185, 590, 200], fill=K)
    fn(d, 120, 250 if name not in ('key', 'anvil') else 220)
    d.line([(395, 195), (395, 262)], fill=K, width=12)
    return im
for name, fn in KINDS.items():
    m = _draw(name, fn)
    er = m.filter(ImageFilter.MinFilter(9))
    trim = _np.clip(_np.asarray(m).astype(_np.float32) - _np.asarray(er).astype(_np.float32), 0, 255) / 255
    a = _np.asarray(m.filter(ImageFilter.GaussianBlur(0.8))).astype(_np.float32)
    a = _np.where(a > 110, 255, 0).astype(_np.uint8)
    rgb = _np.zeros((H, W, 3), _np.float32); rgb[...] = (14, 12, 11)
    g = _np.array((200, 140, 50), _np.float32)
    rgb = rgb * (1 - trim[..., None]) + g * trim[..., None]
    Image.fromarray(_np.dstack([rgb.astype(_np.uint8), a])).save(os.path.join(OUT, 'sign_%s.png' % name))
print('ok', list(KINDS))
import sys as _s; _s.exit(0)
for name, fn in KINDS.items():
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    bracket(d)
    # hanging ring frame joining the two chains
    d.rectangle([200, 185, 590, 200], fill=K)
    fn(d, 120, 250 if name not in ('key', 'anvil') else 220)
    d.line([(395, 195), (395, 262)], fill=K, width=12)
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    im.save(os.path.join(OUT, 'sign_%s.png' % name))
print('ok', list(KINDS))
