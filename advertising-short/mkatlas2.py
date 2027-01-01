# Times-Square style ad atlas: invented brands, big type, product shapes. Narrow palette (warm gold/red/cream + teal/blue accents).
import random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
random.seed(21)
A = 'Anton.ttf'; IB = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
BR = ['NOVA COLA', 'ZESTO', 'LUMA', 'KRISP', 'ORBIT', 'VELVET', 'SOLAR AIR', 'MINTO', 'AURA', 'BOLT', 'PEAK', 'HALO', 'RIO', 'FIZZ', 'ECHO', 'NEXA',
      'GOLDEN', 'TACO KING', 'SKYLINE', 'JOLT', 'PULSE', 'BLOOM', 'KOVA', 'MAXX']
TAG = ['NEW', 'SALE 50%', 'TASTE IT', 'NOW OPEN', 'BUY 1 GET 1', 'ONLY $9', 'LIMITED', 'TRY ME', 'THE NEW ONE', 'HUGE DEALS', '24/7', 'FEEL IT']
PAL = [((150, 20, 25), (240, 70, 40)), ((20, 30, 60), (40, 110, 170)), ((180, 110, 20), (250, 200, 80)), ((15, 15, 20), (60, 60, 70)),
       ((230, 215, 190), (250, 245, 230)), ((10, 80, 90), (30, 170, 170)), ((110, 30, 60), (220, 80, 90)), ((200, 60, 10), (250, 150, 40))]
def grad(d, w, h, c0, c1, vert=True):
    for i in range(h if vert else w):
        t = i / ((h if vert else w) - 1); c = tuple(int(a + (b - a) * t) for a, b in zip(c0, c1))
        d.line([(0, i), (w, i)] if vert else [(i, 0), (i, h)], fill=c)
def fit(d, text, font, maxw, maxh):
    s = maxh
    while s > 8:
        f = ImageFont.truetype(font, s); bb = d.textbbox((0, 0), text, font=f)
        if bb[2] - bb[0] <= maxw and bb[3] - bb[1] <= maxh: return f, bb
        s -= 2
    return ImageFont.truetype(font, 8), d.textbbox((0, 0), text, font=ImageFont.truetype(font, 8))
def product(d, kind, cx, cy, s, col, acc):
    if kind == 0:  # bottle
        d.rounded_rectangle([cx - s*0.22, cy - s*0.55, cx + s*0.22, cy + s*0.6], int(s*0.12), fill=col); d.rectangle([cx - s*0.08, cy - s*0.85, cx + s*0.08, cy - s*0.5], fill=col)
        d.rectangle([cx - s*0.22, cy - s*0.1, cx + s*0.22, cy + s*0.15], fill=acc)
    elif kind == 1:  # phone
        d.rounded_rectangle([cx - s*0.3, cy - s*0.6, cx + s*0.3, cy + s*0.6], int(s*0.1), fill=(15, 15, 20)); d.rounded_rectangle([cx - s*0.25, cy - s*0.52, cx + s*0.25, cy + s*0.52], int(s*0.07), fill=acc)
    elif kind == 2:  # burger
        d.pieslice([cx - s*0.6, cy - s*0.5, cx + s*0.6, cy + s*0.3], 180, 360, fill=(220, 150, 60)); d.rectangle([cx - s*0.6, cy - s*0.12, cx + s*0.6, cy + s*0.05], fill=(110, 50, 20))
        d.rectangle([cx - s*0.62, cy - s*0.02, cx + s*0.62, cy + s*0.06], fill=(90, 170, 60)); d.rounded_rectangle([cx - s*0.6, cy + s*0.05, cx + s*0.6, cy + s*0.25], 8, fill=(220, 150, 60))
    elif kind == 3:  # sneaker
        d.polygon([(cx - s*0.7, cy + s*0.2), (cx - s*0.5, cy - s*0.2), (cx, cy - s*0.15), (cx + s*0.3, cy - s*0.35), (cx + s*0.7, cy + s*0.1), (cx + s*0.7, cy + s*0.3), (cx - s*0.7, cy + s*0.3)], fill=col)
        d.rectangle([cx - s*0.7, cy + s*0.22, cx + s*0.7, cy + s*0.32], fill=(240, 240, 235))
    else:  # face / model silhouette
        d.ellipse([cx - s*0.25, cy - s*0.7, cx + s*0.25, cy - s*0.15], fill=col); d.rounded_rectangle([cx - s*0.5, cy - s*0.15, cx + s*0.5, cy + s*0.8], int(s*0.3), fill=col)
def poster(w, h, i):
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    c0, c1 = PAL[i % len(PAL)]; grad(d, w, h, c0, c1, vert=random.random() < 0.6)
    dark = sum(c1) < 380
    fg = (250, 245, 235) if dark or c0[0] < 120 else (25, 20, 20)
    acc = random.choice([(255, 200, 60), (240, 60, 40), (40, 190, 190), (250, 245, 235)])
    brand = BR[i % len(BR)]; tag = random.choice(TAG)
    tall = h > w
    if tall:
        product(d, random.randint(0, 4), w * 0.5, h * 0.58, w * 0.6, acc if acc != c1 else fg, fg)
        f, bb = fit(d, brand, A, w * 0.9, h * 0.16); d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], h * 0.05 - bb[1]), brand, font=f, fill=fg)
        f2, bb2 = fit(d, tag, IB, w * 0.8, h * 0.06); d.rectangle([0, h * 0.86, w, h * 0.95], fill=acc); d.text(((w - (bb2[2] - bb2[0])) / 2 - bb2[0], h * 0.875 - bb2[1]), tag, font=f2, fill=(20, 15, 15))
    else:
        product(d, random.randint(0, 4), w * 0.77, h * 0.52, h * 0.62, acc if acc != c1 else fg, fg)
        f, bb = fit(d, brand, A, w * 0.52, h * 0.42); d.text((w * 0.06 - bb[0], h * 0.12 - bb[1]), brand, font=f, fill=fg)
        f2, bb2 = fit(d, tag, IB, w * 0.45, h * 0.13); d.rectangle([w * 0.05, h * 0.66, w * 0.05 + (bb2[2] - bb2[0]) + 24, h * 0.66 + (bb2[3] - bb2[1]) + 20], fill=acc)
        d.text((w * 0.05 + 12 - bb2[0], h * 0.66 + 10 - bb2[1]), tag, font=f2, fill=(20, 15, 15))
    d.rectangle([0, 0, w - 1, h - 1], outline=(0, 0, 0), width=4)
    return im
# wide atlas 4x4 of 512x256, tall atlas 8x2 of 256x512  -> both 2048x1024
for name, (tw, th, nx, ny, off) in (('ads_wide.png', (512, 256, 4, 4, 0)), ('ads_tall.png', (256, 512, 8, 2, 7))):
    at = Image.new('RGB', (tw * nx, th * ny))
    for j in range(ny):
        for i in range(nx):
            at.paste(poster(tw, th, off + j * nx + i), (i * tw, j * th))
    at.save(name)
print('ok')
