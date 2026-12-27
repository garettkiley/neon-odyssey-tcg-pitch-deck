# QA screenshots of the local revamp preview (no publishing). Blocks ntfy + Google Forms.
import threading, functools, io
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
R='/workspace/neon-odyssey-revamp'; Q=Path('/workspace/tcg-venture/neon-odyssey/revamp-qa'); Q.mkdir(parents=True, exist_ok=True)
class H(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=R)); port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{port}/index.html'
def save(png, name):
    im=Image.open(io.BytesIO(png)).convert('RGB'); q=82
    while True:
        b=io.BytesIO(); im.save(b,'JPEG',quality=q,optimize=True)
        if b.tell()<400_000 or q<40: break
        q-=6
        if q<60 and im.width>1000: im=im.resize((im.width*3//4,im.height*3//4))
    (Q/name).write_bytes(b.getvalue()); print(name, b.tell()//1024,'KB')
def block(route):
    u=route.request.url
    if 'ntfy' in u or 'docs.google.com/forms' in u or 'forms.gle' in u: return route.abort()
    return route.continue_()
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for tag,vp,mob in [('desktop',{'width':1440,'height':900},False),('mobile',{'width':390,'height':844},True)]:
        ctx=b.new_context(viewport=vp,device_scale_factor=1 if not mob else 2,is_mobile=mob,has_touch=mob)
        ctx.route('**/*',block)
        pg=ctx.new_page(); pg.on('pageerror',lambda e: errs.append(str(e)))
        pg.goto(URL,wait_until='networkidle'); pg.wait_for_timeout(1200)
        save(pg.screenshot(),f'{tag}-gate.jpg')
        pg.evaluate("localStorage.setItem('no_email','qa-preview@royalauthoritygames.com');localStorage.setItem('no_email_at',String(Date.now()))")
        pg.reload(wait_until='networkidle'); pg.wait_for_timeout(1500)
        save(pg.screenshot(),f'{tag}-hero.jpg')
        for sec in ['cards','products']:
            pg.evaluate(f"document.getElementById('{sec}').scrollIntoView()"); pg.wait_for_timeout(400)
            pg.evaluate("document.querySelectorAll('.rv').forEach(e=>e.classList.add('in'));document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')"); pg.wait_for_timeout(2500)
            el=pg.query_selector('#'+sec)
            save(el.screenshot(),f'{tag}-{sec}.jpg')
        hud=pg.evaluate("(document.body.innerText.match(/Sector 4[\\s\\S]{0,40}/)||[''])[0]")
        print(tag,'HUD:',repr(hud[:60]))
        pg.evaluate("document.querySelectorAll('.rv').forEach(e=>e.classList.add('in'))"); pg.wait_for_timeout(800)
        h=pg.evaluate('document.documentElement.scrollHeight'); print(tag,'page height',h)
        ctx.close()
    b.close()
srv.shutdown(); print('errors',errs[:5])
