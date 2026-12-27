
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw
import numpy as np
from pathlib import Path
R = Path('/workspace/neon-odyssey-tcg-pitch-deck')
CUT = Path('/workspace/neon-odyssey-revamp-work/pkg_cut')
OUT = Path('/workspace/neon-odyssey-revamp/assets/packaging')
W, H = 1200, 900

def cover(im, w, h, fy=0.5, fx=0.5):
    s = max(w/im.width, h/im.height)
    im = im.resize((int(im.width*s)+1, int(im.height*s)+1), Image.LANCZOS)
    x = int((im.width-w)*fx); y = int((im.height-h)*fy)
    return im.crop((x, y, x+w, y+h))

def radial(cx, cy, rx, ry, color, strength):
    yy, xx = np.mgrid[0:H, 0:W]
    d = ((xx-cx)/rx)**2 + ((yy-cy)/ry)**2
    a = np.clip(1-d, 0, 1)**1.6 * strength
    return a, np.array(color, float)

SKUS = {
 'sku-booster-pack':   dict(bg='/workspace/neon-odyssey-revamp-work/sky-plate.jpg', fy=0.35, fx=0.45, tint=(255,46,147), rim=(36,229,255), horizon=0.70),
 'sku-booster-box':    dict(bg='/workspace/neon-odyssey-revamp-work/sky-plate.jpg', fy=0.25, fx=0.7, tint=(139,92,246), rim=(255,46,147), horizon=0.66),
 'sku-starter-decks':  dict(bg='/workspace/neon-odyssey-revamp-work/sky-plate.jpg', fy=0.5, fx=0.2, tint=(36,229,255), rim=(255,46,147), horizon=0.70),
 'sku-collector-box':  dict(bg='/workspace/neon-odyssey-revamp-work/sky-plate.jpg', fy=0.4, fx=0.5, tint=(255,46,147), rim=(139,92,246), horizon=0.68),
}

for name, cfg in SKUS.items():
    src = Image.open(R/cfg['bg']).convert('RGB')
    if 'shot' in cfg['bg']:
        src = src.crop((0, 60, src.width, int(src.height*0.62)))  # drop HUD rows
    bg = cover(src, W, H, cfg['fy'], cfg['fx'])
    bg = bg.filter(ImageFilter.GaussianBlur(7))
    bg = ImageEnhance.Color(bg).enhance(1.35)
    bg = ImageEnhance.Contrast(bg).enhance(1.12)
    arr = np.asarray(bg).astype(float)
    # darken backdrop moderately but keep it luminous
    arr = arr*0.66 + np.array([6, 7, 20])*0.34
    # ember glow behind product
    a, c = radial(W*0.5, H*0.42, W*0.55, H*0.55, cfg['tint'], 0.55)
    arr = arr + (c-arr)*a[...,None]*0.55 + c*a[...,None]*0.25
    # rim color glow from side
    a, c = radial(W*0.08, H*0.75, W*0.45, H*0.5, cfg['rim'], 0.5)
    arr = arr + c*a[...,None]*0.35
    a, c = radial(W*0.95, H*0.3, W*0.4, H*0.5, (181,107,255), 0.45)
    arr = arr + c*a[...,None]*0.28
    # vignette
    yy, xx = np.mgrid[0:H, 0:W]
    vd = ((xx-W/2)/(W*0.62))**2 + ((yy-H/2)/(H*0.66))**2
    vig = np.clip(1 - np.clip(vd-0.55, 0, 1)*0.75, 0.35, 1)
    arr = arr*vig[...,None]
    hy = int(H*cfg['horizon'])
    # floor: glossy obsidian with ember reflection pool
    floor_top = arr[hy-1].copy()
    for y in range(hy, H):
        t = (y-hy)/(H-hy)
        base = np.array([30, 18, 62])*(1-t) + np.array([8, 6, 24])*t
        arr[y] = floor_top*0.35*(1-t) + base*0.65 + floor_top*0.25
    stage = Image.fromarray(np.clip(arr, 0, 255).astype('uint8'))
    # horizon glow line
    glow = Image.new('RGB', (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((W*0.12, hy-26, W*0.88, hy+26), fill=(255, 70, 180))
    glow = glow.filter(ImageFilter.GaussianBlur(22))
    stage = Image.fromarray(np.clip(np.asarray(stage).astype(float) + np.asarray(glow).astype(float)*0.55, 0, 255).astype('uint8'))

    cut = Image.open(CUT/(name+'.png')).convert('RGBA')
    alpha = np.asarray(cut.getchannel('A')).astype(float)/255
    rgb = np.asarray(cut.convert('RGB')).astype(float)
    # shadow = dark semi-transparent pixels
    lum = rgb.mean(axis=2)
    shadow_mask = (alpha > 0.02) & (lum < 28)
    obj_alpha = alpha.copy(); obj_alpha[shadow_mask] = 0
    shadow_alpha = np.where(shadow_mask, alpha*0.85, 0)
    # find object bottom
    rows = np.where((obj_alpha > 0.5).any(axis=1))[0]
    bottom = rows.max()
    stage_rgba = stage.convert('RGBA')
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh.putalpha(Image.fromarray((shadow_alpha*255).astype('uint8')).filter(ImageFilter.GaussianBlur(3)))
    stage_rgba.alpha_composite(sh)
    # reflection
    obj = cut.copy(); obj.putalpha(Image.fromarray((obj_alpha*255).astype('uint8')))
    refl = obj.transpose(Image.FLIP_TOP_BOTTOM)
    # align: reflected bottom -> bottom
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    canvas.paste(refl, (0, int(2*bottom - H) + 2))
    ra = np.asarray(canvas.getchannel('A')).astype(float)/255
    yy2 = np.arange(H)[:, None]
    fade = np.clip(1 - (yy2 - bottom)/150.0, 0, 1)**1.4 * 0.42
    fade = np.where(yy2 >= bottom, fade, 0)
    ra = ra*fade
    canvas.putalpha(Image.fromarray((ra*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.6)))
    stage_rgba.alpha_composite(canvas)
    # contact ember glow under product
    eg = Image.new('RGB', (W, H), (0, 0, 0))
    ed = ImageDraw.Draw(eg)
    cols = np.where((obj_alpha > 0.5).any(axis=0))[0]
    ed.ellipse((cols.min()-30, bottom-18, cols.max()+30, bottom+40), fill=(120, 200, 255))
    eg = eg.filter(ImageFilter.GaussianBlur(26))
    stage_rgba = Image.fromarray(np.clip(np.asarray(stage_rgba.convert('RGB')).astype(float) + np.asarray(eg).astype(float)*0.35, 0, 255).astype('uint8')).convert('RGBA')
    stage_rgba.alpha_composite(obj)
    final = stage_rgba.convert('RGB')
    final.save(OUT/(name+'.png'), optimize=True)
    final.save(OUT/(name+'.webp'), quality=86, method=6)
    print(name, 'bottom', bottom, 'cols', cols.min(), cols.max())

sheet = Image.new('RGB', (1200, 900))
for i, n in enumerate(SKUS):
    sheet.paste(Image.open(OUT/(n+'.png')).resize((600, 450)), ((i % 2)*600, (i//2)*450))
sheet.save('/workspace/neon-odyssey-revamp-work/pkg_sheet.jpg', quality=86)
