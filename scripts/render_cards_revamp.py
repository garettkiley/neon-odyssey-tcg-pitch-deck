# Neon Odyssey revamp card renderer: 2.5x3.5 (1200x1680), official art only, Alex-inspired sculpted full-art language
import html, re, sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
R = Path('/workspace/neon-odyssey-revamp'); A = (R/'assets/art/revamp').as_uri(); F = (R/'fonts').as_uri()
OUT = R/'assets/cards/revamp'; OUT.mkdir(parents=True, exist_ok=True)
CARDS = json.loads((R/'scripts/revamp_cards.json').read_text())
KW = ['Hypercoder','Holostar','Harmony','Dock','Starfighters','Starfighter','Renegade','Overdrive 2','Overdrive','Mech','Operative','Bounty','All Hands on Deck','Ace Bounty Hunter','Schematic','Resonance Dial','Exhaust','Galactic Note','Notes']
def rules(t):
    t = html.escape(t)
    out = []
    for part in re.split(r'(?<=\.)\s+(?=[A-Z][A-Za-z ()0-9,]+(?:\[[A-Za-z]+\])?:)', t):
        part = re.sub(r'^([A-Z][A-Za-z\' ()0-9,]*(?:\[[A-Za-z]+\])?(?:: [A-Z][A-Za-z0-9 ]*(?=:))?):', r'<b class="ab">\1:</b>', part)
        for kw in sorted(KW, key=len, reverse=True):
            part = re.sub(r'(?<![>\w\[])' + re.escape(kw) + r'(?![\w<\]])', '<b class="kw">' + kw + '</b>', part)
        out.append('<span class="ln">' + part + '</span>')
    return ' '.join(out)
STAR8 = ' '.join(f'{100+ (92 if i%2==0 else 70)*__import__("math").cos(__import__("math").pi*i/8 - __import__("math").pi/2):.1f},{100+(92 if i%2==0 else 70)*__import__("math").sin(__import__("math").pi*i/8-__import__("math").pi/2):.1f}' for i in range(16))
import math
BURST = ' '.join(f'{100+(94 if i%2==0 else 72)*math.cos(math.pi*i/12-math.pi/2):.1f},{100+(94 if i%2==0 else 72)*math.sin(math.pi*i/12-math.pi/2):.1f}' for i in range(24))
def badge(kind, val, pal, gold=False):
    a, b, c, d = pal
    defs = f'''<defs><linearGradient id="m{kind}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".35" stop-color="{a}"/><stop offset=".55" stop-color="{b}"/><stop offset=".8" stop-color="#ffffff"/><stop offset="1" stop-color="{b}"/></linearGradient>
<radialGradient id="g{kind}" cx=".4" cy=".32" r=".75"><stop offset="0" stop-color="{c}"/><stop offset=".55" stop-color="{d}"/><stop offset="1" stop-color="#0b0420"/></radialGradient></defs>'''
    if kind == 'cost':
        shape = f'<polygon points="{STAR8}" fill="url(#m{kind})" stroke="#0c0624" stroke-width="5"/><circle cx="100" cy="100" r="58" fill="url(#g{kind})" stroke="#0c0624" stroke-width="5"/><circle cx="100" cy="100" r="50" fill="none" stroke="rgba(255,255,255,.45)" stroke-width="3"/><path d="M62 70 A46 46 0 0 1 128 58" stroke="rgba(255,255,255,.7)" stroke-width="7" fill="none" stroke-linecap="round"/>'
        lab = 'NOTES'
    elif kind == 'atk':
        shape = f'<polygon points="{BURST}" fill="url(#m{kind})" stroke="#0c0624" stroke-width="5"/><polygon points="{BURST}" transform="translate(100 100) scale(.74) translate(-100 -100)" fill="url(#g{kind})" stroke="#0c0624" stroke-width="5"/>'
        lab = 'ATK'
    else:
        shape = f'<path d="M100 6 L182 34 L174 112 Q160 160 100 194 Q40 160 26 112 L18 34 Z" fill="url(#m{kind})" stroke="#0c0624" stroke-width="5"/><path d="M100 26 L164 47 L158 108 Q147 146 100 172 Q53 146 42 108 L36 47 Z" fill="url(#g{kind})" stroke="#0c0624" stroke-width="5"/><path d="M48 54 L100 37 L152 54" stroke="rgba(255,255,255,.6)" stroke-width="6" fill="none"/>'
        lab = 'HULL'
    return f'<div class="bd {kind}"><svg viewBox="0 0 200 200">{defs}{shape}</svg><b>{val}</b><i>{lab}</i></div>'
PAL = {'cost': ('#ffb8ec', '#7b3cff', '#ff7ad9', '#c2187a'), 'atk': ('#ffe1a6', '#ff6a1f', '#ffd36b', '#e0390f'), 'hull': ('#d4fbff', '#1a8fd6', '#7cf0ff', '#0a63b8')}
GOLD = {k: ('#fff6d0', '#b47a1e', '#ffe39a', '#9a6412') for k in PAL}
CSS = open(R/'scripts/revamp_card.css').read().replace("url('F/", "url('" + F + "/")
def card_html(c):
    pal = GOLD if c['tier'] == 'gold' else PAL
    serial = '<div class="serial"><small>SERIAL</small>001/100</div>' if c['tier'] == 'gold' else ''
    fx = ''.join(f'<div class="fx fx{i}"></div>' for i in range(1, 4))
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="card {c['tier']}">
<div class="art"><img src="{A}/{c['art']}"></div>{fx}
<div class="frame"></div>
<div class="top"></div>
<div class="head"><h1 id="nm"><span>{html.escape(c['name'])}</span></h1><div class="type">{html.escape(c['type'])}</div></div>
<div class="lower"><div class="grid"></div>
 <div class="rules"><p id="rt">{rules(c['text'])}</p></div>
 <div class="foot"><span>{c['num']} &middot; {html.escape(c['rarity'])}</span><span>NEON ODYSSEY TCG &middot; &copy; AVANTRIS</span></div>
</div>
<div class="pill">{c['pill']}</div>{serial}
{badge('cost', c['cost'], pal['cost'])}{badge('atk', c['atk'], pal['atk'])}{badge('hull', c['hull'], pal['hull'])}
<div class="edge"></div>
</div>
<script>
const h=document.getElementById('nm'),s=h.querySelector('span');let f=168;h.style.fontSize=f+'px';while(s.getBoundingClientRect().width>h.parentElement.clientWidth-40&&f>70){{f-=2;h.style.fontSize=f+'px'}}
const r=document.getElementById('rt');let g=37;r.style.fontSize=g+'px';while(r.scrollHeight>r.parentElement.clientHeight-30&&g>28){{g-=1;r.style.fontSize=g+'px'}}
</script></body></html>'''
only = set(a for a in sys.argv[1:])
tmp = Path('/tmp/no_revamp'); tmp.mkdir(exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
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
