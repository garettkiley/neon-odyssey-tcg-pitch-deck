# Revamp copy of the live deck's render_voucher_no.py (Dec 27, 2026): crew-only art with Hank (voucher_crew_crop.py), writes only to the revamp preview.

import shutil, base64
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
R=Path('/workspace/neon-odyssey-revamp'); O=R/'assets/official'
def du(p): return 'data:image/%s;base64,%s'%('png' if p.suffix=='.png' else 'jpeg', base64.b64encode(p.read_bytes()).decode())
ART=du(R/'assets/art/revamp/voucher-crew.jpg'); RAG=du(R/'assets/rag/royal-authority-logo.png')
# deterministic QR-style matrix (sample only, encodes nothing)
import random; random.seed(7); N=25; cells=[]
def finder(x,y):
    out=[]
    for i in range(7):
        for j in range(7):
            if i in(0,6) or j in(0,6) or (2<=i<=4 and 2<=j<=4): out.append((x+i,y+j))
    return out
fixed=set(finder(0,0)+finder(N-7,0)+finder(0,N-7)); reserved=set()
for (a,b) in [(0,0),(N-7,0),(0,N-7)]:
    for i in range(-1,8):
        for j in range(-1,8): reserved.add((a+i,b+j))
for i in range(N):
    for j in range(N):
        if (i,j) in fixed or ((i,j) not in reserved and random.random()<.48): cells.append((i,j))
QR='<svg viewBox="-2 -2 %d %d" width="230" height="230" shape-rendering="crispEdges"><rect x="-2" y="-2" width="%d" height="%d" fill="#fff"/>%s</svg>'%(N+4,N+4,N+4,N+4,''.join('<rect x="%d" y="%d" width="1" height="1" fill="#141016"/>'%c for c in cells))
H=f'''<!doctype html><html><head><meta charset="utf-8"><style>@font-face{{font-family:Orbitron;src:url('file:///workspace/neon-odyssey-revamp/fonts/Orbitron-VariableFont_wght.ttf');font-weight:400 900}}
*{{box-sizing:border-box;margin:0;padding:0}} html,body{{width:1160px;height:1560px;background:transparent}}
.wrap{{position:absolute;left:80px;top:60px;width:1000px;height:1400px;border-radius:44px;overflow:hidden;background:#141016;box-shadow:0 30px 60px rgba(0,0,0,.55),0 8px 18px rgba(0,0,0,.45),0 0 0 2px rgba(255,255,255,.08)}}
.bleed{{position:absolute;inset:0;background:linear-gradient(160deg,#2a1d6e,#120d3e 60%,#060714)}}
.border{{position:absolute;inset:16px;border-radius:32px;border:8px solid #24e5ff;box-shadow:inset 0 0 0 3px #2a1d0e,0 0 0 2px #2a1d0e}}
.art{{position:absolute;left:46px;top:46px;width:908px;height:820px;border-radius:20px;overflow:hidden;box-shadow:0 0 0 5px #120d09,0 0 0 8px #ff8fd0}}
.art img{{width:100%;height:100%;object-fit:cover;object-position:50% 50%}}
.title{{position:absolute;left:46px;right:46px;top:884px;height:84px;border-radius:16px;display:flex;align-items:center;justify-content:center;background:linear-gradient(180deg,#1b1650,#080a24);border:3px solid #ff8fd0;font-family:Orbitron,sans-serif;font-weight:900;font-size:48px;color:#fff1cf;letter-spacing:.05em}}
.sub{{position:absolute;left:0;right:0;top:982px;text-align:center;font-family:'Barlow Condensed',sans-serif;font-weight:800;font-size:24px;letter-spacing:.24em;color:#ff8fd0}}
.strip{{position:absolute;left:46px;right:46px;top:1030px;height:300px;border-radius:18px;background:#f3ecdd;border:3px solid #6b4a24;display:flex;align-items:center;gap:34px;padding:0 34px}}
.strip .qr{{flex:none;border:3px solid #141016;border-radius:6px;overflow:hidden;line-height:0}}
.strip .txt{{font-family:'Barlow Condensed',sans-serif;color:#1f160e}}
.strip small{{display:block;font-weight:800;font-size:22px;letter-spacing:.2em;color:#c4227e}}
.strip .code{{margin:10px 0 12px;padding:10px 18px;border:3px dashed #1f160e;border-radius:10px;font-family:'Courier New',monospace;font-weight:700;font-size:44px;letter-spacing:.08em;background:#fff}}
.strip p{{font-family:Alegreya,serif;font-size:24px;line-height:1.3}}
.foot{{position:absolute;left:0;right:0;bottom:30px;display:flex;justify-content:center;align-items:center;gap:14px;font-family:'Barlow Condensed',sans-serif;font-weight:700;font-size:19px;letter-spacing:.2em;color:#ff8fd0}}
.foot img{{height:34px}}
.sheen{{position:absolute;inset:0;pointer-events:none;mix-blend-mode:soft-light;opacity:.45;background:linear-gradient(120deg,rgba(255,255,255,0) 30%,rgba(255,255,255,.9) 45%,rgba(255,255,255,0) 60%)}}
</style></head><body><div class="wrap"><div class="bleed"></div><div class="border"></div>
<div class="art"><img src="{ART}"></div>
<div class="title">Stardust Companion Code</div>
<div class="sub">OPTIONAL DIGITAL COSMETIC INSERT</div>
<div class="strip"><div class="qr">{QR}</div><div class="txt"><small>SCAN OR ENTER CODE</small><div class="code">NEO-0000-SAMPLE</div><p>Unlock an optional Neon Odyssey cosmetic, such as a virtual tabletop token or profile badge. Cosmetic only. Subject to Avantris Entertainment approval.</p></div></div>
<div class="foot"><img src="{RAG}">ROYAL AUTHORITY GAMES · SAMPLE ONLY</div><div class="sheen"></div></div></body></html>'''
f=Path('/tmp/voucher_revamp.html'); f.write_text(H)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=shutil.which('google-chrome'),args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1160,'height':1560}); pg.goto(f.as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(400)
    pg.screenshot(path=str(R/'assets/cards/voucher-card.png'), omit_background=True); b.close()
im=Image.open(R/'assets/cards/voucher-card.png'); im.save(R/'assets/cards/web/voucher-card.webp',quality=90,method=6)
im.resize((580,780),Image.LANCZOS).save(R/'assets/cards/web/voucher-card-sm.webp',quality=88,method=6); print(im.size)
