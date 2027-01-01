# Ad poster atlas: 8x6 tiles of invented ads (no real brands, no readable words)
import random
from PIL import Image, ImageDraw, ImageFilter
random.seed(3)
T = 192; NX, NY = 8, 6
im = Image.new('RGB', (T * NX, T * NY))
pal = [(255,60,90),(30,140,255),(255,190,40),(40,230,190),(250,250,245),(255,110,30),(150,70,255),(20,20,30),(255,230,200),(0,180,90)]
for j in range(NY):
    for i in range(NX):
        t = Image.new('RGB', (T, T)); d = ImageDraw.Draw(t)
        bg = random.choice(pal); fg = random.choice([c for c in pal if c != bg]); ac = random.choice([c for c in pal if c not in (bg, fg)])
        # background gradient
        for y in range(T):
            k = 0.75 + 0.35 * y / T
            d.line([(0, y), (T, y)], fill=tuple(min(255, int(c * k)) for c in bg))
        kind = random.randint(0, 4)
        if kind == 0:   # big product circle + headline bars
            r = random.randint(40, 70); cx, cy = random.randint(60, 130), random.randint(70, 120)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fg); d.ellipse([cx - r//2, cy - r//2, cx + r//3, cy + r//3], fill=ac)
        elif kind == 1:  # diagonal band + bottle shape
            d.polygon([(0, T*0.65), (T, T*0.35), (T, T*0.6), (0, T*0.9)], fill=fg)
            x0 = random.randint(50, 120); d.rounded_rectangle([x0, 40, x0 + 34, 150], 12, fill=ac); d.rectangle([x0 + 10, 22, x0 + 24, 42], fill=ac)
        elif kind == 2:  # price burst
            cx, cy = random.randint(70, 120), random.randint(80, 120); pts = []
            import math
            for a in range(24):
                rr = 66 if a % 2 == 0 else 46; ang = a * math.pi / 12
                pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
            d.polygon(pts, fill=fg); d.rectangle([cx - 30, cy - 8, cx + 30, cy + 10], fill=ac)
        elif kind == 3:  # face/person silhouette poster
            d.ellipse([70, 35, 120, 90], fill=fg); d.rounded_rectangle([50, 85, 140, 190], 30, fill=fg)
            d.rectangle([0, 150, T, 175], fill=ac)
        else:            # stripes + logo square
            for k in range(0, T, 28): d.rectangle([k, 0, k + 12, T], fill=fg)
            d.rounded_rectangle([55, 55, 135, 135], 18, fill=ac)
        # headline / body bars = fake text
        y0 = random.choice([14, 150]); d.rectangle([14, y0, random.randint(110, 175), y0 + 16], fill=(255, 255, 255) if sum(bg) < 500 else (20, 20, 30))
        for k in range(2):
            yy = y0 + 24 + k * 10 if y0 < 100 else y0 - 20 - k * 10
            d.rectangle([14, yy, random.randint(60, 140), yy + 5], fill=fg if fg != bg else ac)
        d.rectangle([0, 0, T - 1, T - 1], outline=(255, 255, 255), width=3)
        im.paste(t, (i * T, j * T))
im.save('ad_atlas.png')
print(im.size)
