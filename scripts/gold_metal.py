
import numpy as np, cv2
from PIL import Image
R='/workspace/neon-odyssey-revamp/'
src=cv2.imread(R+'assets/art/revamp/pyke-gold.jpg'); h,w=src.shape[:2]
# find the seam of the old top extension and replace that band with a feathered flip of the scene just below it
col=src.astype(np.float32).mean(axis=(1,2)); dif=np.abs(np.diff(col[:200])); sy=int(np.argmax(dif[40:200]))+41; print('seam',sy)
band=src[sy:2*sy+30][::-1].copy(); band=band[-(sy+30):]
a=np.clip((np.arange(sy+30)-(sy-20))/50.,0,1)[:,None,None]
src[:sy+30]=(band*(1-a)+src[:sy+30]*a).astype(np.uint8)
L=cv2.cvtColor(src,cv2.COLOR_BGR2LAB)[:,:,0]
L=cv2.createCLAHE(clipLimit=2.2,tileGridSize=(8,8)).apply(L).astype(np.float32)/255.
# embossed relief from luminance
g=cv2.GaussianBlur(L,(0,0),1.6); gx=cv2.Sobel(g,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(g,cv2.CV_32F,0,1,ksize=3)
relief=np.clip(0.5+(-gx*0.9-gy*1.1)*2.2,0,1)
# fine engraved line texture (very subtle)
yy,xx=np.mgrid[0:h,0:w]; eng=0.5+0.5*np.sin((xx*0.6+yy)*0.9)
t=np.clip(L*0.9+(relief-0.5)*0.55,0,1); t=t**0.96
stops=np.array([0,.18,.38,.58,.78,.92,1.0])
cols=np.array([[22,9,2],[74,34,6],[140,72,12],[205,132,28],[245,194,62],[255,232,130],[255,250,215]],np.float32)
out=np.stack([np.interp(t,stops,cols[:,k]) for k in range(3)],-1)
out*= (0.97+0.03*eng)[...,None]
# specular sweep
d=(xx/w*0.9+yy/h*0.55); sweep=np.exp(-((d-0.62)/0.05)**2)*0.22
out=out+sweep[...,None]*np.array([255,240,190])
out=np.clip(out,0,255).astype(np.uint8)
# seam-line: soften any residual band edge
out[sy-25:sy+25]=cv2.GaussianBlur(out[sy-45:sy+45],(1,0) if False else (0,0),sigmaX=0.1,sigmaY=6)[20:70]
im=Image.fromarray(out); im.save(R+'assets/art/revamp/pyke-gold-metal.jpg',quality=94)
im.resize((w*600//w,h*600//w)).save('/workspace/neon-odyssey-revamp-work/goldchk.jpg',quality=85); print(w,h)
