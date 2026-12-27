
import numpy as np, cv2
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw, ImageFont
W='/workspace/neon-odyssey-revamp-work/'; R='/workspace/neon-odyssey-revamp/'
K=Image.open(W+'outrunners-keyart-clean.png').convert('RGB')
def fade_bottom(im, y0, y1, col=(16,8,34), a=0.96):
    arr=np.asarray(im).astype(float); h=arr.shape[0]
    t=np.clip((np.arange(h)-y0)/max(1,(y1-y0)),0,1)[:,None,None]*a
    arr=arr*(1-t)+np.array(col)*t; return Image.fromarray(arr.astype(np.uint8))
def crop(box,size,fy0=None,fy1=None):
    c=K.crop(box)
    if fy0 is not None: c=fade_bottom(c,fy0-box[1],fy1-box[1])
    return c.resize(size,Image.LANCZOS)
# hero: sky + crew, creature-free columns only (x>=1300), dark fade below the cliff top
hero=crop((1300,90,2832,1060),(2200,1393))
hero.save(R+'assets/bg/hero.jpg',quality=86)
crop((1300,90,2832,1060),(2200,1393)).save(R+'assets/bg/banner.jpg',quality=84)
crop((1300,0,2160,745),(1800,1560)).save(R+'assets/bg/left.jpg',quality=84)
crop((1900,0,2832,600),(1800,1157)).save(R+'assets/bg/nebula.jpg',quality=84)
crop((1300,0,2100,500),(1800,1125)).save(R+'assets/bg/ships.jpg',quality=84)
crop((2140,0,2832,720),(1800,1875)).save(R+'assets/bg/right.jpg',quality=84)
crop((1660,700,2832,1410),(1800,1092),1380,1420).save(R+'assets/bg/lower.jpg',quality=84)
# packaging crew art: no left purple slash / no lower creatures, Hank kept
pc=K.crop((1660,640,2800,1470)); pc=fade_bottom(pc,1452-640,1470-640,a=.6)
ImageEnhance.Contrast(pc).enhance(1.04).save(W+'pkg-crew.jpg',quality=93)
# creature-free sky plate for packaging staging backdrops
crop((1300,0,2832,960),(2400,1504)).save(W+'sky-plate.jpg',quality=90)
# share image
og=crop((1300,60,2832,864),(1200,630))
og=ImageEnhance.Brightness(og).enhance(.78)
logo=Image.open(R+'assets/official/logo-neon-odyssey-hd.png').convert('RGBA'); lw=560; logo=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS)
og=og.convert('RGBA'); og.alpha_composite(logo,((1200-lw)//2,150))
d=ImageDraw.Draw(og); f=ImageFont.truetype(R+'fonts/RussoOne-Regular.ttf',36)
t='TRADING CARD GAME PROPOSAL'; w=d.textlength(t,font=f); y=150+logo.height+30
d.text(((1200-w)/2+2,y+3),t,font=f,fill=(10,4,30)); d.text(((1200-w)/2,y),t,font=f,fill=(255,255,255))
og.convert('RGB').save(R+'assets/og-neon-odyssey-tcg.jpg',quality=88)
# crew card art: clear the dark creature at the right/bottom edge
cr=cv2.imread(R+'assets/art/revamp/crew.jpg'); h,w=cr.shape[:2]; print('crew',w,h)
lum=cv2.cvtColor(cr,cv2.COLOR_BGR2GRAY); m=np.zeros((h,w),np.uint8)
reg=np.zeros_like(m); reg[int(h*.66):, int(w*.84):]=255
m=cv2.bitwise_and(((lum<95)*255).astype(np.uint8),reg); m=cv2.dilate(m,np.ones((9,9),np.uint8),2)
cr=cv2.inpaint(cr,m,9,cv2.INPAINT_TELEA)
cv2.imwrite(W+'crew-fixed.jpg',cr,[cv2.IMWRITE_JPEG_QUALITY,95])
print('ok')
