# Rebuilds the cost / ATK / HULL badges as clean vector art (Dec 27, 2026).
# Same shapes and footprint as Alex's template badges (bounding boxes measured from alex_tpl), redrawn as
# clean geometric SVG (16-point cost burst, 12-point ATK burst, heater shield): dark keyline, bright rim, vivid gradient face, halftone dots, gloss. No old badge pixels are reused.
import cv2, numpy as np, json, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
T = Path('/workspace/neon-odyssey-revamp-work/alex_tpl'); O = Path('/workspace/neon-odyssey-revamp-work/badges_v2'); O.mkdir(exist_ok=True)
PAL = {'red':['#ffd9d2','#ff4b3a','#a50e1a'],'green':['#e6ffd9','#5fe04a','#137a24'],'blue':['#dff4ff','#4fb8ff','#0f55c4'],
       'orange':['#ffe9c7','#ff9a2e','#b8380a'],'purple':['#ffe0fb','#e463ff','#6f1aa8'],'gold':['#fff6c9','#ffc93a','#9a5c00']}
def contour(mask, eps, smooth=0):
    cs,_ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)[:,0,:].astype(float)
    if smooth:
        k = smooth; n = len(c); idx = np.arange(-k, k+1)
        w = np.exp(-(idx/(k/2))**2); w /= w.sum()
        c = np.stack([np.convolve(np.r_[c[-k:,i], c[:,i], c[:k,i]], w, 'valid') for i in range(2)], 1)
    a = cv2.approxPolyDP(c.astype(np.float32).reshape(-1,1,2), eps, True)[:,0,:]
    return 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x,y in a) + ' Z'
def shape(name):
    a = cv2.imread(str(T/name), cv2.IMREAD_UNCHANGED)[:,:,3]
    m = cv2.GaussianBlur(a, (0,0), 1.5) > 128
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5,5),np.uint8)).astype(bool)
    return a.shape[1], a.shape[0], m
def erode(m, px): return cv2.erode(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*px+1,2*px+1))).astype(bool)
DOTS = '<pattern id="dots" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="4.5" cy="4.5" r="1.9" fill="#fff"/></pattern>'
def svg(w, h, body, defs): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs>{DOTS}{defs}</defs>{body}</svg>'
def star_path(cx, cy, R, r, n, rot, jag):
    pts = []
    for i in range(2*n):
        a = np.radians(rot) + np.pi*i/n
        rr = (R*(1 if (i//2) % 2 == 0 else jag)) if i % 2 == 0 else r
        pts.append((cx + rr*np.sin(a), cy - rr*np.cos(a)))
    return 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x,y in pts) + ' Z'
def star_pts(cx, cy, R, r, n, rot, jag):
    pts = []
    for i in range(2*n):
        ang = np.radians(rot) + np.pi*i/n
        rr = (R*(1 if (i//2) % 2 == 0 else jag)) if i % 2 == 0 else r
        pts.append((cx + rr*np.sin(ang), cy - rr*np.cos(ang)))
    return np.array(pts)
def offset_path(pts, w, h, d, S=4):
    # true inward offset of the polygon (erosion at 4x keeps the spike tips sharp)
    m = np.zeros((h*S, w*S), np.uint8); cv2.fillPoly(m, [np.round(pts*S).astype(np.int32)], 255)
    if d > 0: m = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*d*S+1, 2*d*S+1)))
    cs,_ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea)
    q = cv2.approxPolyDP(c, 1.2*S, True)[:,0,:]/S
    return 'M' + ' L'.join(f'{x:.2f},{y:.2f}' for x,y in q) + ' Z'
def burst(src, rim_grad, face, n, inner_ratio, jag, rim=11, rot=0):
    w, h, m = shape(src); ys, xs = np.nonzero(m)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); cx, cy = (x0+x1)/2, (y0+y1)/2; R = min(x1-x0, y1-y0)/2 - 4
    pts = star_pts(cx, cy, R, R*inner_ratio, n, rot, jag)
    outer = 'M' + ' L'.join(f'{x:.2f},{y:.2f}' for x,y in pts) + ' Z'; inner = offset_path(pts, w, h, rim); core = offset_path(pts, w, h, rim+8)
    defs = rim_grad + f'''<radialGradient id="face" cx=".5" cy=".42" r=".6"><stop offset="0" stop-color="{face[1]}"/><stop offset=".5" stop-color="{face[1]}"/><stop offset="1" stop-color="{face[2]}"/></radialGradient>
<linearGradient id="gloss" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="cp"><path d="{inner}"/></clipPath>'''
    body = f'''<path d="{outer}" fill="url(#rim)" stroke="#0b1022" stroke-width="7" stroke-linejoin="miter" stroke-miterlimit="20"/>
<path d="{inner}" fill="url(#face)" stroke="#0b1022" stroke-width="3" stroke-linejoin="miter" stroke-miterlimit="20"/>
<g clip-path="url(#cp)"><rect width="{w}" height="{h}" fill="url(#dots)" opacity=".18"/><path d="{core}" fill="none" stroke="{face[0]}" stroke-opacity=".45" stroke-width="2.5" stroke-linejoin="miter" stroke-miterlimit="20"/>
<ellipse cx="{cx:.0f}" cy="{cy-R*.42:.0f}" rx="{R*.62:.0f}" ry="{R*.36:.0f}" fill="url(#gloss)"/></g>'''
    return svg(w, h, body, defs)
def shield_path(x0, y0, x1, y1):
    W, H = x1-x0, y1-y0; cx = (x0+x1)/2
    return (f'M{x0:.1f},{y0:.1f} Q{cx:.1f},{y0+0.13*H:.1f} {x1:.1f},{y0:.1f} L{x1:.1f},{y0+0.46*H:.1f} '
            f'C{x1:.1f},{y0+0.76*H:.1f} {cx+0.2*W:.1f},{y0+0.9*H:.1f} {cx:.1f},{y1:.1f} '
            f'C{cx-0.2*W:.1f},{y0+0.9*H:.1f} {x0:.1f},{y0+0.76*H:.1f} {x0:.1f},{y0+0.46*H:.1f} Z')
def shield(src, face):
    w, h, m = shape(src); ys, xs = np.nonzero(m); x0, x1, y0, y1 = xs.min()+3, xs.max()-3, ys.min()+3, ys.max()-3; cx = (x0+x1)/2
    outer = shield_path(x0, y0, x1, y1); bev = shield_path(x0+8, y0+9, x1-8, y1-13); inner = shield_path(x0+15, y0+17, x1-15, y1-25)
    defs = f'''<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".3" stop-color="#c3cad8"/><stop offset=".5" stop-color="#f4f7fb"/><stop offset=".75" stop-color="#8a93a8"/><stop offset="1" stop-color="#dfe4ee"/></linearGradient>
<linearGradient id="bev" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6c7488"/><stop offset="1" stop-color="#2c3244"/></linearGradient>
<linearGradient id="face" x1="0" y1="0" x2=".3" y2="1"><stop offset="0" stop-color="{face[1]}"/><stop offset=".55" stop-color="{face[1]}"/><stop offset="1" stop-color="{face[2]}"/></linearGradient>
<clipPath id="cp"><path d="{inner}"/></clipPath>'''
    body = f'''<path d="{outer}" fill="url(#rim)" stroke="#0b1022" stroke-width="7" stroke-linejoin="miter"/>
<path d="{bev}" fill="url(#bev)"/><path d="{inner}" fill="url(#face)" stroke="#0b1022" stroke-width="3" stroke-linejoin="miter"/>
<g clip-path="url(#cp)"><rect width="{w}" height="{h}" fill="url(#dots)" opacity=".13"/>
<path d="M{x0},{y0} L{cx:.0f},{y0} L{cx:.0f},{y1} L{x0},{y1} Z" fill="#fff" opacity=".1"/>
<ellipse cx="{cx:.0f}" cy="{y0+(y1-y0)*.16:.0f}" rx="{(x1-x0)*.42:.0f}" ry="{(y1-y0)*.15:.0f}" fill="#fff" opacity=".2"/></g>'''
    return svg(w, h, body, defs)
GOLD = '<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff4b8"/><stop offset=".35" stop-color="#f2be2e"/><stop offset=".6" stop-color="#ffe680"/><stop offset="1" stop-color="#a86a00"/></linearGradient>'
jobs = {}
for pk, c in PAL.items():
    rim = f'<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c[0]}"/><stop offset=".5" stop-color="{c[1]}"/><stop offset="1" stop-color="{c[0]}"/></linearGradient>'
    jobs[f'cost_{pk}.png'] = burst('cost_clean.png', GOLD if pk=='gold' else rim, c, 16, 0.69, 0.86, rot=6)
    jobs[f'shield_{pk}.png'] = shield('shield_clean.png', c)
jobs['atk_orange.png'] = burst('atk_clean.png', GOLD, PAL['orange'], 12, 0.6, 0.86, rim=13)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for name, s in jobs.items():
        w = int(s.split('width="')[1].split('"')[0]); h = int(s.split('height="')[1].split('"')[0])
        pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2)
        pg.set_content(f'<html><body style="margin:0;background:transparent">{s}</body></html>')
        pg.screenshot(path=str(O/name), omit_background=True); pg.close()
        (O/(name[:-4]+'.svg')).write_text(s)
    b.close()
print('built', len(jobs))
