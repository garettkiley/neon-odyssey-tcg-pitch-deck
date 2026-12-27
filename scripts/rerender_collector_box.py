# Re-renders only the Collector Launch Box (it shows the Pyke Starfall and Crew of the Rhapsody card faces)
# after the card alignment pass, then re-stages only that SKU. Other SKUs are left untouched. Dec 27, 2026.
import sys, shutil, threading
sys.path.insert(0, '/workspace/neon-odyssey-revamp/scripts')
import render_packaging_revamp as rp
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright
shutil.copy2(rp.REV / 'pyke-starfall.jpg', rp.FACES / 'card-gold.png')
shutil.copy2(rp.REV / 'rhapsody-crew.jpg', rp.FACES / 'card-solar.png')
(rp.FACES / 'studio.html').write_text(rp.STUDIO_HTML)
class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=str(rp.FACES), **k)
    def log_message(self, *a): pass
srv = ThreadingHTTPServer(('127.0.0.1', 0), H); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=shutil.which('google-chrome'), args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width':1200,'height':900}, device_scale_factor=1)
    pg.on('pageerror', lambda e: print('PAGEERROR:', e))
    pg.goto(f'http://127.0.0.1:{port}/studio.html', wait_until='networkidle')
    print(pg.evaluate(f"window.renderSKU('collector_box', 'http://127.0.0.1:{port}')"))
    pg.wait_for_timeout(150)
    pg.screenshot(path=str(rp.CUT / 'sku-collector-box.png'), omit_background=True)
    b.close()
srv.shutdown()
st = open('/workspace/neon-odyssey-revamp/scripts/stage_revamp.py').read()
k = 'for name, cfg in SKUS.items():'
assert st.count(k) == 1
st = st.replace(k, "for name, cfg in [(a, c) for a, c in SKUS.items() if a == 'sku-collector-box']:")
exec(compile(st, 'stage_revamp.py', 'exec'), {'__name__': '__main__'})
