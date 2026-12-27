# Removes the small dark claw fragments at the lower-left edge of the crew card art (crew-safe.jpg), Dec 27, 2026.
import cv2, numpy as np, sys
P='/workspace/neon-odyssey-revamp/assets/art/revamp/crew-safe.jpg'
cr=cv2.imread(P); h,w=cr.shape[:2]
lum=cv2.cvtColor(cr,cv2.COLOR_BGR2GRAY)
m=np.zeros((h,w),np.uint8)
# claw 1: dark hook with light rim, left of the boot
r1=np.zeros_like(m); r1[1176:1232, 0:46]=255
m|=cv2.bitwise_and(((lum<120)*255).astype(np.uint8),r1)
# claw 2: small black tip lower down
r2=np.zeros_like(m); r2[1246:1280, 0:24]=255
m|=cv2.bitwise_and(((lum<70)*255).astype(np.uint8),r2)
m=cv2.dilate(m,np.ones((5,5),np.uint8),2)
m=cv2.bitwise_and(m,cv2.bitwise_or(cv2.dilate(r1,np.ones((5,5),np.uint8)),cv2.dilate(r2,np.ones((5,5),np.uint8))))
print('masked px',int((m>0).sum()))
out=cv2.inpaint(cr,m,7,cv2.INPAINT_NS)
cv2.imwrite(sys.argv[1] if len(sys.argv)>1 else P,out,[cv2.IMWRITE_JPEG_QUALITY,95])
