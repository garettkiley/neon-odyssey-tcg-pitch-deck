# Stardust Companion Code insert art: official crew art (v5/crew.jpg) cropped to the crew with Hank.
# Everything below the crew's feet (clawed creatures) and the purple slash are cut off; the dark creature
# fragment at the upper-right edge, above Hank's bubble, is inpainted from the surrounding sky. Dec 27, 2026.
import cv2, numpy as np
im=cv2.imread('/workspace/neon-odyssey-tcg-pitch-deck/assets/art/v5/crew.jpg')
c=im[483:1273, 219:1094].copy()            # 875x790, same aspect as the insert's 908x820 art window
h,w=c.shape[:2]
lum=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY)
reg=np.zeros((h,w),np.uint8); reg[40:215, w-48:w]=255
m=cv2.bitwise_and(((lum<95)*255).astype(np.uint8),reg)
m=cv2.dilate(m,np.ones((5,5),np.uint8),2); m=cv2.bitwise_and(m,cv2.dilate(reg,np.ones((5,5),np.uint8)))
print('masked',int((m>0).sum()))
c=cv2.inpaint(c,m,9,cv2.INPAINT_TELEA)
cv2.imwrite('/workspace/neon-odyssey-revamp/assets/art/revamp/voucher-crew.jpg',c,[cv2.IMWRITE_JPEG_QUALITY,94])
