# Builds scripts/render_packaging_revamp.py + stage_revamp.py from the v11 packaging renderer,
# carrying the revamp card language: oversized angled chrome lettering, angled set ribbon, sculpted neon rims,
# and the revamp card faces in the Collector Launch Box. Official art only.
from pathlib import Path
M = Path('/workspace/neon-odyssey-tcg-pitch-deck/scripts')
S = Path('/workspace/neon-odyssey-revamp/scripts')
src = (M/'render_packaging_no.py').read_text()
def rep(a, b, n=1):
    global src
    assert src.count(a) >= 1, a[:80]
    src = src.replace(a, b) if n == 0 else src.replace(a, b, n)
rep('FACES = ROOT / "_src/pkg_faces"', 'FACES = Path("/workspace/neon-odyssey-revamp-work/pkg_faces")')
rep('OUT = ROOT / "assets/packaging"', 'OUT = Path("/workspace/neon-odyssey-revamp/assets/packaging")')
rep('CUT = ROOT / "_src/pkg_cut"', 'CUT = Path("/workspace/neon-odyssey-revamp-work/pkg_cut")')
rep('FACES.mkdir(parents=True, exist_ok=True)', 'FACES.mkdir(parents=True, exist_ok=True)\nREV = Path("/workspace/neon-odyssey-revamp/assets/cards/revamp")')
EXTRA = '''
.chromet{font-family:'Exo 2',sans-serif;font-weight:900;font-style:italic;text-transform:uppercase;white-space:nowrap;line-height:1.05;display:inline-block;
 transform:skewX(-11deg) rotate(-4deg);filter:drop-shadow(0 3px 0 #12052b) drop-shadow(0 6px 0 #12052b) drop-shadow(0 9px 0 #ff4fc0) drop-shadow(0 12px 0 #12052b) drop-shadow(0 20px 18px rgba(0,0,0,.8))}
.chromet span{display:inline-block;padding:0 14px;background:linear-gradient(180deg,#fff 0%,#e8fbff 22%,#7fe9ff 46%,#1b6fd8 50%,#ff5ac8 53%,#ffb070 78%,#fff1c8 100%);
 -webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-stroke:4px #12052b}
.ribbon{display:inline-block;padding:8px 40px 7px;font-family:'Barlow Condensed',sans-serif;font-weight:800;letter-spacing:.2em;color:#fff;white-space:nowrap;text-transform:uppercase;
 transform:skewX(-11deg) rotate(-4deg);background:linear-gradient(90deg,#ff4fc0,#1d0d44 30%,#1d0d44 70%,#36e3ff);clip-path:polygon(4% 0,100% 0,96% 100%,0 100%)}
.rim{position:absolute;pointer-events:none;border-radius:14px;padding:10px;background:linear-gradient(155deg,#fff 0%,#ff4fc0 9%,#2a1150 18%,#36e3ff 30%,#fff 36%,#ff4fc0 48%,#1b0c3c 60%,#36e3ff 72%,#fff 80%,#ff4fc0 92%,#2a1150);
 -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude}
"""'''
rep('.age { padding:2px 9px; border-radius:4px; border:1.5px solid rgba(255,226,160,.7); color:#fff; }\n"""',
    '.age { padding:2px 9px; border-radius:4px; border:1.5px solid rgba(255,226,160,.7); color:#fff; }' + EXTRA)
def CH(t, fs): return f'<div class="chromet" style="font-size:{fs}px"><span>{t}</span></div>'
def RB(t, fs): return f'<div class="ribbon" style="font-size:{fs}px">{t}</div>'
SET = 'Outrunners of the Rhapsody'
# booster pack
rep('<div style="font-family:Orbitron,sans-serif;font-weight:900;font-size:40px;letter-spacing:.14em;color:#fff1cf;text-shadow:0 4px 12px rgba(0,0,0,.9)">BOOSTER PACK</div>',
    CH('Booster Pack', 66) + RB(SET, 20))
# starter decks
rep('<div style="padding:10px 34px;border-radius:999px;background:linear-gradient(90deg,#080a24,{acc},#080a24);border:2.5px solid #ffd15c;font-family:Orbitron,sans-serif;font-weight:900;font-size:28px;letter-spacing:.05em;color:#fff4d6;white-space:nowrap;text-shadow:0 3px 8px rgba(0,0,0,.8)">{title}</div>',
    '<div class="chromet" style="font-size:58px"><span>{title}</span></div>')
rep('<div style="position:absolute;left:0;right:0;bottom:98px;text-align:center;font-family:Orbitron,sans-serif;font-weight:700;font-size:22px;letter-spacing:.2em;color:#ffe6a3">STARTER DECK</div>',
    '<div style="position:absolute;left:0;right:0;bottom:96px;text-align:center">' + RB('Starter Deck', 22) + '</div>')
rep('<div style="position:absolute;inset:14px;border:3px solid rgba(217,164,65,.8);border-radius:10px"></div>', '<div class="rim" style="inset:12px"></div>')
# booster display
rep('<div style="position:absolute;left:0;right:0;bottom:64px;text-align:center;font-family:Orbitron,sans-serif;font-weight:900;font-size:54px;letter-spacing:.16em;color:#fff1cf;text-shadow:0 5px 16px rgba(0,0,0,.95)">BOOSTER DISPLAY</div>',
    '<div style="position:absolute;left:0;right:0;bottom:56px;display:flex;flex-direction:column;align-items:center;gap:6px">' + CH('Booster Display', 96) + RB(SET, 26) + '</div>')
src = src.replace('<div style="position:absolute;inset:18px;border:3px solid rgba(217,164,65,.85);border-radius:12px"></div>', '<div class="rim" style="inset:14px"></div>')
# collector box
rep('<div style="position:absolute;inset:16px;border:3px solid rgba(255,214,120,.9);border-radius:12px"></div>', '<div class="rim" style="inset:14px"></div>')
rep('<div style="position:absolute;left:0;right:0;bottom:118px;text-align:center;font-family:Orbitron,sans-serif;font-weight:900;font-size:62px;letter-spacing:.08em;color:#fff1cf;text-shadow:0 6px 18px rgba(0,0,0,.95)">COLLECTOR LAUNCH BOX</div>',
    '<div style="position:absolute;left:0;right:0;bottom:104px;text-align:center">' + CH('Collector Launch Box', 88) + '</div>')
rep('<span>COLLECTOR EDITION</span>', '<span>' + SET.upper() + ' &middot; COLLECTOR EDITION</span>')
# side panels: chrome lettering
src = src.replace("font-family:Orbitron,sans-serif;font-weight:900;font-size:30px;letter-spacing:.12em;color:#fff1cf", "font-family:'Exo 2',sans-serif;font-style:italic;font-weight:900;font-size:40px;letter-spacing:.06em;color:#7fe9ff;-webkit-text-stroke:2px #12052b")
src = src.replace("font-family:Orbitron,sans-serif;font-weight:900;font-size:34px;letter-spacing:.12em;color:#fff1cf", "font-family:'Exo 2',sans-serif;font-style:italic;font-weight:900;font-size:44px;letter-spacing:.06em;color:#7fe9ff;-webkit-text-stroke:2px #12052b")
# revamp card faces in the collector box
rep('shutil.copy2(ROOT / "assets/cards/pyke-starfall.jpg", FACES / "card-gold.png")', 'shutil.copy2(REV / "pyke-starfall.jpg", FACES / "card-gold.png")')
rep('shutil.copy2(ROOT / "assets/cards/rhapsody-crew.jpg", FACES / "card-solar.png")', 'shutil.copy2(REV / "rhapsody-crew.jpg", FACES / "card-solar.png")')
(S/'render_packaging_revamp.py').write_text(src)
st = (M/'stage_no.py').read_text()
st = st.replace("CUT = R/'_src/pkg_cut'", "CUT = Path('/workspace/neon-odyssey-revamp-work/pkg_cut')").replace("OUT = R/'assets/packaging'", "OUT = Path('/workspace/neon-odyssey-revamp/assets/packaging')").replace("'/workspace/neon-odyssey-tcg-pitch-deck/_src/pkg_sheet.jpg'", "'/workspace/neon-odyssey-revamp-work/pkg_sheet.jpg'")
(S/'stage_revamp.py').write_text(st)
print('ok')
