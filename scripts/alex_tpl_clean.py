# Clean + recolour the shared Alex template elements (TCG Lead extraction) for Neon Odyssey.
# Leftover text/number remnants are inpainted; blue accents are hue-shifted per card palette.
import cv2, numpy as np, os, sys
T='/workspace/tcg-venture/alex-shared-template/'
O='/workspace/neon-odyssey-revamp-work/alex_tpl/'; os.makedirs(O, exist_ok=True)
def load(n): return cv2.imread(T+n, cv2.IMREAD_UNCHANGED)
def inpaint(t, mask, r=9):
    bgr=t[:,:,:3].copy(); out=cv2.inpaint(bgr, mask, r, cv2.INPAINT_TELEA); t=t.copy(); t[:,:,:3]=out; return t
def circ(sh, c, r):
    m=np.zeros(sh[:2],np.uint8); cv2.circle(m,c,r,255,-1); return m
# ATK burst: dark '7' outline remnants, yellow smear and the old 'ATK' word inside the burst body
atk=load('atk-burst-blank.png'); hsv=cv2.cvtColor(atk[:,:,:3],cv2.COLOR_BGR2HSV)
body=circ(atk.shape,(189,172),112)
rem=((hsv[:,:,2]<95)|((hsv[:,:,0]>=8)&(hsv[:,:,0]<=40)&(hsv[:,:,1]>50))|(hsv[:,:,1]<60)).astype(np.uint8)*255
m=cv2.dilate(cv2.bitwise_and(rem,body),np.ones((5,5),np.uint8),2)
atk=inpaint(atk,m,13); cv2.imwrite(O+'atk_clean.png',atk)
# shield: 'DEF' word + dark remnants + smear inside the inner plate (silver rim kept)
sh=load('stat-shield-blank.png'); hsv=cv2.cvtColor(sh[:,:,:3],cv2.COLOR_BGR2HSV)
inner=np.zeros(sh.shape[:2],np.uint8)
cv2.fillPoly(inner,[np.array([[60,40],[146,20],[232,40],[226,170],[200,230],[146,268],[92,230],[66,170]],np.int32)],255)
rim=((hsv[:,:,1]<45)&(hsv[:,:,2]>150)).astype(np.uint8)*255
rem=((hsv[:,:,2]<110)|(hsv[:,:,1]<120)).astype(np.uint8)*255
m=cv2.bitwise_and(cv2.dilate(rem,np.ones((5,5),np.uint8),2),inner)
box=np.zeros(sh.shape[:2],np.uint8); box[150:300,55:240]=255
dark=((hsv[:,:,2]<120)&(sh[:,:,3]>40)).astype(np.uint8)*255
m=cv2.bitwise_or(m,cv2.bitwise_and(cv2.dilate(dark,np.ones((5,5),np.uint8),2),cv2.bitwise_and(box,cv2.bitwise_not(rim))))
sh=inpaint(sh,m,13); cv2.imwrite(O+'shield_clean.png',sh)
# cost burst: soften the leftover numeral smear
co=load('cost-burst-blank.png'); hsv=cv2.cvtColor(co[:,:,:3],cv2.COLOR_BGR2HSV)
m=cv2.bitwise_and(((hsv[:,:,1]<150)|(hsv[:,:,2]<120)).astype(np.uint8)*255, circ(co.shape,(195,190),95))
m=cv2.dilate(m,np.ones((5,5),np.uint8),2); co=inpaint(co,m,13); cv2.imwrite(O+'cost_clean.png',co)
# text panel: drop the art fragments (keep only silver/cyan frame strokes)
p=load('text-panel-frame.png'); hsv=cv2.cvtColor(p[:,:,:3],cv2.COLOR_BGR2HSV)
silver=(hsv[:,:,1]<50)&(hsv[:,:,2]>120); cyan=(hsv[:,:,0]>=80)&(hsv[:,:,0]<=110)&(hsv[:,:,1]>60)&(hsv[:,:,2]>110)
keep=(silver|cyan).astype(np.uint8)*255
# fragments sit outside the stroke bands; open to remove isolated specks
n,lab,stats,_=cv2.connectedComponentsWithStats(keep)
k2=np.zeros_like(keep)
for i in range(1,n):
    x,y,w,h,a=stats[i]
    if max(w,h)>60: k2[lab==i]=255
k2=cv2.dilate(k2,np.ones((3,3),np.uint8))
V=hsv[:,:,2].astype(np.int32)
yc=int(np.median([30+int(np.argmax(V[30:110,x]*(p[30:110,x,3]>0))) for x in range(500,1400)]))
print('top line y', yc)
k2[:yc-8,440:1490]=0; k2[yc+8:yc+40,440:1490]=0
p[:,:,3]=np.minimum(p[:,:,3],k2); cv2.imwrite(O+'panel_clean.png',p)
for n in ['rarity-tag-blank.png','subtitle-ribbon-blank.png']: cv2.imwrite(O+n.replace('-blank',''),load(n))
def shift(src,dst,hue,lo=78,hi=132,smin=45):
    t=cv2.imread(O+src,cv2.IMREAD_UNCHANGED); hsv=cv2.cvtColor(t[:,:,:3],cv2.COLOR_BGR2HSV).astype(np.int32)
    sel=(hsv[:,:,0]>=lo)&(hsv[:,:,0]<=hi)&(hsv[:,:,1]>=smin)
    d=hue-100; hsv[:,:,0]=np.where(sel,(hsv[:,:,0]+d)%180,hsv[:,:,0])
    t[:,:,:3]=cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2BGR); cv2.imwrite(O+dst,t)
PAL={'red':178,'gold':20,'blue':100,'green':62,'orange':10,'purple':148}
for k,h in PAL.items():
    shift('cost_clean.png',f'cost_{k}.png',h); shift('shield_clean.png',f'shield_{k}.png',h); shift('panel_clean.png',f'panel_{k}.png',h)
shift('atk_clean.png','atk_orange.png',12)
shift('rarity-tag.png','tag_purple.png',140)
print('ok')
