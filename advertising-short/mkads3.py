# Realistic-looking ad screens from our own 3D product renders + big type. Same atlas layout as mkatlas2 (wide 4x4 512x256, tall 8x2 256x512).
import random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
random.seed(31)
A = 'Anton.ttf'; IB = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
PROD = {p: Image.open('prod/%s.png' % p).convert('RGBA') for p in ('bottle', 'can', 'phone', 'perfume', 'burger')}
for k, im in PROD.items(): PROD[k] = im.crop(im.getbbox())
ADS = [('NOVA COLA', 'TASTE THE NIGHT', 'bottle'), ('JOLT', 'STAY AWAKE', 'can'), ('ORBIT X', 'SEE MORE', 'phone'), ('VELVET', 'THE NEW SCENT', 'perfume'),
       ('TACO KING', 'ONLY $9', 'burger'), ('FIZZ', 'ICE COLD', 'bottle'), ('PEAK', 'POWER UP', 'can'), ('NEXA', 'THE NEW ONE', 'phone'),
       ('AURA', 'FOR HER', 'perfume'), ('BIG BITE', '2 FOR $5', 'burger'), ('RIO', 'SUMMER IN A BOTTLE', 'bottle'), ('PULSE', 'ZERO SUGAR', 'can'),
       ('KOVA', 'PRE-ORDER NOW', 'phone'), ('HALO', 'WINTER GOLD', 'perfume'), ('GRILL 24', 'OPEN ALL NIGHT', 'burger'), ('ZESTO', 'FEEL IT', 'bottle')]
BG = [((60, 6, 8), (170, 30, 20)), ((8, 10, 22), (40, 60, 90)), ((30, 14, 4), (150, 90, 20)), ((6, 30, 34), (20, 110, 110)), ((20, 8, 14), (110, 30, 50))]
def bg(w, h, i):
    c0, c1 = BG[i % len(BG)]
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    cx, cy = random.uniform(0.3, 0.7) * w, random.uniform(0.3, 0.7) * h; R = max(w, h) * 0.8
    for k in range(60, 0, -1):  # radial glow
        t = k / 60; c = tuple(int(a + (b - a) * (1 - t)) for a, b in zip(c0, c1))
        d.ellipse([cx - R * t, cy - R * t, cx + R * t, cy + R * t], fill=c)
    bok = Image.new('RGB', (w, h)); bd = ImageDraw.Draw(bok)
    for k in range(18):  # bokeh dots
        r = random.uniform(6, 26); x, y = random.uniform(0, w), random.uniform(0, h)
        col = random.choice([(255, 180, 80), (255, 90, 60), (120, 220, 220)])
        bd.ellipse([x - r, y - r, x + r, y + r], fill=tuple(int(c * 0.35) for c in col))
    bok = bok.filter(ImageFilter.GaussianBlur(6)); im = ImageChops.add(im, bok)
    return im
def fit(d, text, font, maxw, maxh):
    s = int(maxh)
    while s > 8:
        f = ImageFont.truetype(font, s); bb = d.textbbox((0, 0), text, font=f)
        if bb[2] - bb[0] <= maxw and bb[3] - bb[1] <= maxh: return f, bb
        s -= 2
    f = ImageFont.truetype(font, 8); return f, d.textbbox((0, 0), text, font=f)
def place(im, prod, box):
    x0, y0, x1, y1 = box; pw, ph = prod.size; s = min((x1 - x0) / pw, (y1 - y0) / ph)
    p = prod.resize((max(1, int(pw * s)), max(1, int(ph * s))), Image.LANCZOS)
    # glow behind product
    gl = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; r = max(p.size) * 0.55
    gd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 170, 80, 90)); gl = gl.filter(ImageFilter.GaussianBlur(r * 0.35))
    im.paste(gl, (0, 0), gl)
    im.paste(p, (int(cx - p.size[0] / 2), int(cy - p.size[1] / 2)), p)
def ad(w, h, i):
    brand, tag, prod = ADS[i % len(ADS)]
    im = bg(w, h, i).convert('RGB'); d = ImageDraw.Draw(im)
    acc = random.choice([(255, 196, 60), (235, 60, 40), (60, 200, 200)])
    if h > w:
        place(im, PROD[prod], (w * 0.12, h * 0.28, w * 0.88, h * 0.82))
        f, bb = fit(d, brand, A, w * 0.88, h * 0.17); d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], h * 0.05 - bb[1]), brand, font=f, fill=(250, 244, 232))
        f2, bb2 = fit(d, tag, IB, w * 0.8, h * 0.045); tw = bb2[2] - bb2[0]
        d.rectangle([(w - tw) / 2 - 10, h * 0.86, (w + tw) / 2 + 10, h * 0.86 + (bb2[3] - bb2[1]) + 16], fill=acc)
        d.text(((w - tw) / 2 - bb2[0], h * 0.86 + 8 - bb2[1]), tag, font=f2, fill=(20, 14, 12))
    else:
        place(im, PROD[prod], (w * 0.58, h * 0.06, w * 0.97, h * 0.94))
        f, bb = fit(d, brand, A, w * 0.55, h * 0.44); d.text((w * 0.05 - bb[0], h * 0.12 - bb[1]), brand, font=f, fill=(250, 244, 232))
        f2, bb2 = fit(d, tag, IB, w * 0.5, h * 0.12); tw, th = bb2[2] - bb2[0], bb2[3] - bb2[1]
        d.rectangle([w * 0.05, h * 0.68, w * 0.05 + tw + 24, h * 0.68 + th + 18], fill=acc)
        d.text((w * 0.05 + 12 - bb2[0], h * 0.68 + 9 - bb2[1]), tag, font=f2, fill=(20, 14, 12))
    return im
for name, (tw, th, nx, ny, off) in (('ads_wide.png', (512, 256, 4, 4, 0)), ('ads_tall.png', (256, 512, 8, 2, 5))):
    at = Image.new('RGB', (tw * nx, th * ny))
    for j in range(ny):
        for i in range(nx): at.paste(ad(tw, th, off + j * nx + i), (i * tw, j * th))
    at.save(name)
a = Image.open('ads_wide.png'); b = Image.open('ads_tall.png')
o = Image.new('RGB', (2048, 2048)); o.paste(a, (0, 0)); o.paste(b, (0, 1024)); o.resize((1024, 1024)).save('/tmp/atl3.jpg')
