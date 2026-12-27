
import os, shutil
from PIL import Image
from playwright.sync_api import sync_playwright
Q='/workspace/tcg-venture/neon-odyssey/revamp-qa'; R='/workspace/neon-odyssey-revamp'
fs=['ziggy-woog','pixel-pop','ko-tetsutora','ophelia-kalos','rhapsody-crew','pyke-starfall']
s=Image.new('RGB',(3*560+80,2*784+60),(8,6,18))
for i,f in enumerate(fs): s.paste(Image.open(R+'/assets/cards/revamp/'+f+'.jpg').convert('RGB').resize((540,756),Image.LANCZOS),(20+(i%3)*560+10,20+(i//3)*784+10))
def save(im,p):
    q=88
    while True:
        im.save('/tmp/_q.jpg',quality=q,optimize=True)
        if os.path.getsize('/tmp/_q.jpg')<395000 or q<50: break
        q-=5
        if q<65: im=im.resize((int(im.width*.9),int(im.height*.9)),Image.LANCZOS)
    shutil.copyfile('/tmp/_q.jpg',p); print(os.path.basename(p),os.path.getsize(p)//1024,'KB')
save(s,Q+'/final-card-sheet.jpg'); save(s,Q+'/card-sheet-render.jpg')
save(Image.open(Q+'/mobile-cards.jpg').convert('RGB'),Q+'/mobile-cards.jpg')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1440,'height':900})
    pg.route('**/*',lambda r:r.abort() if any(k in r.request.url for k in ['ntfy','docs.google.com/forms','forms.gle','google-analytics','googletagmanager']) else r.continue_())
    pg.goto('http://localhost:8765/index.html',wait_until='networkidle')
    pg.evaluate("localStorage.setItem('no_email','qa-preview@royalauthoritygames.com');localStorage.setItem('no_email_at',String(Date.now()))")
    pg.reload(wait_until='networkidle'); pg.evaluate("document.querySelectorAll('.rv').forEach(e=>e.classList.add('in'));document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')"); pg.wait_for_timeout(2500)
    pg.screenshot(path='/tmp/full.png',full_page=True); b.close()
im=Image.open('/tmp/full.png').convert('RGB'); print(im.size)
sc=im.resize((im.width//4,im.height//4)); n=4; hh=sc.height//n+1
out=Image.new('RGB',(sc.width*n,hh))
for k in range(n): out.paste(sc.crop((0,k*hh,sc.width,(k+1)*hh)),(k*sc.width,0))
out.save('/workspace/neon-odyssey-revamp-work/fullscan.jpg',quality=80)
