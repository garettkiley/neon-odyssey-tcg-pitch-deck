# Neon Odyssey cards on Alex's full-art colour template (shared elements extracted by TCG Lead,
# cleaned + recoloured by alex_tpl_clean.py). Positions mapped from Alex's 1752x2336 Sentinel card to 1200x1680.
import html, re, sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
sys.path.insert(0, '/workspace/neon-odyssey-revamp/scripts')
R = Path('/workspace/neon-odyssey-revamp'); A = (R/'assets/art/revamp').as_uri(); F = (R/'fonts').as_uri()
TP = Path('/workspace/neon-odyssey-revamp-work/alex_tpl').as_uri()
OUT = R/'assets/cards/revamp'; OUT.mkdir(parents=True, exist_ok=True)
CARDS = json.loads((R/'scripts/revamp_cards.json').read_text())
src = (R/'scripts/render_cards_revamp.py').read_text()
ns = {}; exec(src[:src.index('def badge')], ns); rules = ns['rules']
BASE = open(R/'scripts/revamp_card.css').read().replace("url('F/", "url('" + F + "/")
S = 1200/1752
def at(x, y, w, h, bottom=False):
    yy = 1680 - (2336 - y)*S if bottom else y*S
    return f'left:{x*S:.0f}px;top:{yy:.0f}px;width:{w*S:.0f}px;height:{h*S:.0f}px'
PAL = {'ziggy-woog':('red',['#fff0ea','#ff6a55','#b3121c']),'pixel-pop':('green',['#f2ffe6','#8cf06a','#1f8f2c']),
 'ko-tetsutora':('blue',['#f2fbff','#8fd6ff','#1d6fd6']),'ophelia-kalos':('orange',['#fff4dc','#ffa646','#c2400c']),
 'rhapsody-crew':('purple',['#fff0ff','#ff7ae0','#8f22b8']),'pyke-starfall':('gold',['#fffbe0','#ffd04a','#b46e00'])}
TAG = {'standard':'STANDARD · UNCOMMON','foil':'HOLO FOIL · RARE','etched':'STARLIGHT ETCHED · RARE','chrome':'SYNTHWAVE CHROME · CHASE','cosmic':'COSMIC NEBULA · CHASE','gold':'24K GOLD · 001/100'}
CSS = BASE + '''
.card{border-radius:44px}
.art::after{height:260px;background:linear-gradient(0deg,rgba(5,3,15,.85) 0,rgba(5,3,15,.5) 90px,rgba(5,3,15,0) 260px)}
.art::before{content:'';position:absolute;left:0;right:0;top:0;height:330px;z-index:1;background:linear-gradient(180deg,rgba(6,3,18,.5),rgba(6,3,18,0))}
.ax{position:absolute;z-index:10}.ax img{width:100%;height:100%;display:block}
.ax-num{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;font-family:'Barlow';font-weight:900;color:#fff;
 -webkit-text-stroke:7px #0b1022;paint-order:stroke fill;text-shadow:0 5px 0 #0b1022,0 8px 10px rgba(0,0,0,.6);line-height:.9}
.ax-num i{font-style:normal;font-size:38px;letter-spacing:1px;-webkit-text-stroke:6px #0b1022;margin-top:2px}
.ax-name{position:absolute;z-index:9;left:252px;right:40px;top:58px;height:150px;display:flex;align-items:center;justify-content:center}
.ax-name h1{font-family:'Barlow';font-weight:900;font-style:italic;text-transform:uppercase;white-space:nowrap;line-height:1;transform:rotate(-3deg);position:relative;
 filter:drop-shadow(0 5px 0 #0b1022) drop-shadow(0 12px 14px rgba(0,0,0,.65))}
.ax-name h1 span{background:linear-gradient(180deg,var(--n1) 8%,var(--n2) 48%,var(--n3) 92%);-webkit-background-clip:text;background-clip:text;color:transparent;
 -webkit-text-stroke:3px rgba(255,255,255,.85);paint-order:stroke fill;position:relative;z-index:2;padding:0 10px}
.ax-name h1::before{content:attr(data-t);position:absolute;inset:0;padding:0 10px;color:#0b1022;-webkit-text-stroke:16px #0b1022;z-index:1}
.ax-name .sl{position:absolute;top:50%;height:6px;border-radius:6px;background:linear-gradient(90deg,rgba(255,255,255,0),var(--n2));transform:rotate(-3deg)}
.ax-name .sp{position:absolute;width:46px;height:46px;background:radial-gradient(circle,#fff 0 12%,rgba(255,255,255,0) 60%);clip-path:polygon(50% 0,58% 42%,100% 50%,58% 58%,50% 100%,42% 58%,0 50%,42% 42%)}
.ax-rib span,.ax-tag span{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;white-space:nowrap;font-family:'Barlow Semi Condensed';font-weight:800;font-style:italic;text-transform:uppercase}
.ax-rib span{color:#0d1a3a;font-size:26px;letter-spacing:.5px;transform:rotate(-3.2deg);padding:0 70px}
.ax-tag span{color:#fff;font-size:26px;text-shadow:0 2px 0 #2a0a4a;transform:rotate(-7deg);padding:0 60px}
.ax-fill{position:absolute;z-index:8;background:linear-gradient(180deg,rgba(12,16,30,.78),rgba(8,10,22,.84));clip-path:polygon(0 4%,3% 0,100% 0,100% 100%,0 100%)}
.ax-rules{position:absolute;z-index:11;left:150px;right:150px;top:1196px;height:262px;display:flex;align-items:center}
.ax-rules p{font-family:Int;font-weight:500;color:#f8f8fb;line-height:1.28;text-align:center;width:100%;text-shadow:0 2px 2px rgba(0,0,0,.6)}
.ax-rules .ln{display:block;margin:4px 0}
.ax-rules b.ab{font-weight:800;color:#fff}.ax-rules b.kw{font-weight:800;color:var(--n2)}
.ax-foot{position:absolute;z-index:11;left:0;right:0;top:1604px;text-align:center;font:700 21px/1 Int;letter-spacing:.3px;color:#f2f2f6;text-shadow:0 2px 3px #000}
.rim{position:absolute;inset:0;z-index:13;border-radius:44px;pointer-events:none}
.etched .rim{padding:11px;background:conic-gradient(from 210deg,#f4fbff,#9fd8ff,#ffd6f6,#c9f7ff,#ffffff,#b9c8ff,#f4fbff);-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;filter:drop-shadow(0 0 10px rgba(160,220,255,.9))}
.etched .fx1{mix-blend-mode:soft-light;opacity:.5;background:repeating-linear-gradient(62deg,rgba(255,255,255,.55) 0 1px,rgba(255,255,255,0) 1px 6px),repeating-linear-gradient(-62deg,rgba(190,225,255,.45) 0 1px,rgba(255,255,255,0) 1px 6px)}
.etched .fx2{mix-blend-mode:screen;opacity:.2;background:linear-gradient(128deg,rgba(255,255,255,0) 18%,rgba(170,220,255,.85) 32%,rgba(255,190,245,.6) 42%,rgba(255,255,255,0) 56%,rgba(150,255,235,.5) 72%,rgba(255,255,255,0) 84%)}
.etched .fx3{mix-blend-mode:screen;opacity:.9;background:radial-gradient(2px 2px at 12% 18%,#fff,transparent),radial-gradient(3px 3px at 78% 12%,#e6f6ff,transparent),radial-gradient(2px 2px at 64% 36%,#fff,transparent),radial-gradient(2.5px 2.5px at 22% 52%,#dff,transparent),radial-gradient(2px 2px at 88% 58%,#fff,transparent),radial-gradient(2px 2px at 40% 8%,#fff,transparent);background-size:300px 300px}
.etched .ax-name h1 span{background:linear-gradient(180deg,#ffffff 8%,#cfe6ff 40%,#7fa6d6 55%,#eaf6ff 80%,#ffffff)!important;-webkit-background-clip:text!important;background-clip:text!important}
.etched .ax-tag img{filter:grayscale(1) brightness(1.5) contrast(1.1) drop-shadow(0 0 8px rgba(160,220,255,.8))}.etched .ax-tag span{color:#0d1a3a;text-shadow:0 1px 0 #fff}
.gold .rim{padding:12px;background:linear-gradient(135deg,#5a3006,#ffe9a0 18%,#b8730f 34%,#fff6c8 50%,#8a4f08 66%,#ffd560 82%,#4a2604);-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude}
.gold .ax-tag img{filter:hue-rotate(125deg) saturate(1.6) brightness(1.15)}.gold .ax-tag span{color:#2a1500;text-shadow:0 1px 0 #fff3c0}
.gold .ax-fill{background:linear-gradient(180deg,rgba(40,22,3,.82),rgba(24,12,1,.88))}
.ax-foot b{display:inline-block;padding:9px 30px 8px;background:rgba(6,8,18,.72);clip-path:polygon(3% 0,97% 0,100% 100%,0 100%)}
'''
def card_html(c):
    pk, n = PAL[c['slug']]
    name = html.escape(c['name'])
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="card {c['tier']}" style="--n1:{n[0]};--n2:{n[1]};--n3:{n[2]}">
<div class="art"><img src="{A}/{c['art']}"></div>{''.join(f'<div class="fx fx{i}"></div>' for i in range(1,4))}
<div class="ax-fill" style="{at(140,1615,1475,455,True)}"></div>
<div class="ax" style="{at(98,1563,1547,633,True)}"><img src="{TP}/panel_{pk}.png"></div>
<div class="ax-name"><div class="sl" style="left:-10px;width:150px;margin-top:10px"></div><div class="sl" style="right:-20px;width:120px;margin-top:-26px;transform:rotate(-3deg) scaleX(-1)"></div>
 <h1 id="nm" data-t="{name}"><span>{name}</span></h1><div class="sp" style="left:30px;top:6px"></div><div class="sp" style="right:10px;top:-4px"></div></div>
<div class="ax ax-rib" style="{at(380,262,840,190)}"><img src="{TP}/subtitle-ribbon.png"><span id="rb">{html.escape(c['type'])}</span></div>
<div class="ax ax-tag" style="{at(1080,352,620,180)}"><img src="{TP}/tag_purple.png"><span id="tg">{TAG[c['tier']]}</span></div>
<div class="ax" style="{at(40,40,380,370)}"><img src="{TP}/cost_{pk}.png"><div class="ax-num" style="font-size:132px">{c['cost']}<i>NOTES</i></div></div>
<div class="ax-rules"><p id="rt">{rules(c['text'])}</p></div>
<div class="ax" style="{at(30,1940,370,360,True)}"><img src="{TP}/atk_orange.png"><div class="ax-num" style="font-size:118px;padding-top:8px">{c['atk']}<i>ATK</i></div></div>
<div class="ax" style="{at(1270,1925,340,315,True)}"><img src="{TP}/shield_{pk}.png"><div class="ax-num" style="font-size:112px;padding-bottom:6px">{c['hull']}<i>HULL</i></div></div>
<div class="rim"></div><div class="ax-foot"><b>NEON ODYSSEY TCG &middot; &copy; AVANTRIS &middot; {c['num']} &middot; {html.escape(c['rarity']).upper()}</b></div>
</div>
<script>
const h=document.getElementById('nm');let f=128;h.style.fontSize=f+'px';while(h.getBoundingClientRect().width>h.parentElement.clientWidth-20&&f>64){{f-=2;h.style.fontSize=f+'px'}}
for(const id of ['rb','tg']){{const e=document.getElementById(id);let z=parseFloat(getComputedStyle(e).fontSize);while(e.scrollWidth>e.clientWidth+1&&z>18){{z-=1;e.style.fontSize=z+'px'}}}}
const r=document.getElementById('rt');let g=38;r.style.fontSize=g+'px';while(r.scrollHeight>r.parentElement.clientHeight&&g>26){{g-=1;r.style.fontSize=g+'px'}}
</script></body></html>'''
only = set(sys.argv[1:])
tmp = Path('/tmp/no_alex'); tmp.mkdir(exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--allow-file-access-from-files'])
    pg = b.new_page(viewport={'width': 1200, 'height': 1680})
    for c in CARDS:
        if only and c['slug'] not in only: continue
        f = tmp/(c['slug'] + '.html'); f.write_text(card_html(c))
        pg.goto(f.as_uri()); pg.wait_for_timeout(700)
        png = tmp/(c['slug'] + '.png'); pg.screenshot(path=str(png), omit_background=True)
        im = Image.open(png).convert('RGBA')
        im.convert('RGB').save(OUT/(c['slug'] + '.jpg'), quality=93)
        im.resize((900, 1260), Image.LANCZOS).save(OUT/(c['slug'] + '.webp'), quality=90, method=6)
        im.resize((600, 840), Image.LANCZOS).save(OUT/(c['slug'] + '-sm.webp'), quality=88, method=6)
        print('rendered', c['slug'])
    b.close()
