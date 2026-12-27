# Neon Odyssey revamp: 5:7 card art crops from official animation frames / key art (no generated art)
# Any strip the official frame cannot fill is a mirrored, blurred, darkened continuation that sits fully under
# the opaque top name header (<=10% of height) or the opaque bottom stat strip (>=88%).
import sys, json
from PIL import Image, ImageEnhance, ImageFilter, ImageOps, ImageChops
from pathlib import Path
R = Path('/workspace/neon-odyssey-tcg-pitch-deck')
FR = R/'_src/frames'; OF = R/'_src/official'
OUT = Path('/workspace/neon-odyssey-revamp/assets/art/revamp'); OUT.mkdir(parents=True, exist_ok=True)
W, H = 1200, 1680
def strip(im, box, flip=True):
    s = im.crop(box)
    if flip: s = s.transpose(Image.FLIP_TOP_BOTTOM)
    return ImageEnhance.Brightness(s.filter(ImageFilter.GaussianBlur(18))).enhance(0.45)
def crop(src, x, y, w, et=0):
    im = Image.open(src).convert('RGB')
    h = round(w * 7 / 5)
    assert x >= 0 and y >= 0 and x + w <= im.width, (src, x, y, w, im.size)
    c = Image.new('RGB', (w, h))
    avail = min(h - et, im.height - y)
    c.paste(im.crop((x, y, x + w, y + avail)), (0, et))
    if et:
        c.paste(strip(im, (x, y, x + w, y + et)), (0, 0)); print('  top extension', et, 'of', h, '%.1f%%' % (100 * et / h))
    eb = h - et - avail
    if eb > 0:
        c.paste(strip(im, (x, y + avail - eb, x + w, y + avail)), (0, et + avail)); print('  bottom extension', eb, 'starts at %.1f%%' % (100 * (et + avail) / h))
    s = W / w
    c = c.resize((W, H), Image.LANCZOS)
    if s > 1.1:
        c = c.filter(ImageFilter.UnsharpMask(radius=2.0, percent=60, threshold=2))
    c = ImageEnhance.Contrast(c).enhance(1.05)
    return ImageEnhance.Color(c).enhance(1.05), s
def gold(c):
    # 24K gold: CLAHE local contrast + gamma on luminance, gradient-mapped to a deep gold ramp,
    # with a light soft-light pass of the original colours so hair, jacket and pants stay separated
    import cv2, numpy as np
    L = Image.fromarray(cv2.createCLAHE(clipLimit=2.2, tileGridSize=(8, 8)).apply(np.array(c.convert('L'))))
    L = L.point(lambda i: round(255 * ((i / 255) ** 1.25))).filter(ImageFilter.UnsharpMask(radius=2.5, percent=80, threshold=1))
    stops = [(0, (12, 6, 0)), (45, (52, 28, 4)), (100, (122, 76, 14)), (155, (190, 134, 38)), (200, (234, 188, 86)), (232, (252, 224, 150)), (255, (255, 246, 214))]
    lut = []
    for ch in range(3):
        for i in range(256):
            for (a, ca), (b, cb) in zip(stops, stops[1:]):
                if a <= i <= b:
                    t = (i - a) / (b - a); lut.append(round(ca[ch] + (cb[ch] - ca[ch]) * t)); break
    g = Image.merge('RGB', (L, L, L)).point(lut)
    g = Image.blend(g, ImageChops.soft_light(g, ImageEnhance.Color(c).enhance(0.6)), 0.35)
    return ImageEnhance.Contrast(g).enhance(1.08)
if __name__ == '__main__':
    CROPS = json.loads(Path(sys.argv[1]).read_text())
    for k, v in CROPS.items():
        src, x, y, w, et = v[0], v[1], v[2], v[3], v[4]
        p = (FR/src) if (FR/src).exists() else (OF/src)
        c, s = crop(p, x, y, w, et)
        c.save(OUT/f'{k}.jpg', quality=94)
        print(k, src, (x, y, w, et), 'scale %.2f' % s)
        if 'gold' in v[5:]:
            gold(c).save(OUT/f'{k}-gold.jpg', quality=94); print('  gold variant', k)
