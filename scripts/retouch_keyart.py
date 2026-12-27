# Remove the dark clawed tentacle in the sky right of Zigg's bubble (lore check: hide the creatures).
# Background-only inpaint of the official key art; characters untouched.
import cv2, numpy as np
src = '/workspace/neon-odyssey-tcg-pitch-deck/_src/official/outrunners-keyart.png'
dst = '/workspace/neon-odyssey-revamp-work/outrunners-keyart-clean.png'
im = cv2.imread(src)
x0, y0, x1, y1 = 2540, 660, 2832, 920
roi = im[y0:y1, x0:x1]
lum = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)[:, :, 2]
m = (lum < 120).astype(np.uint8) * 255
m = cv2.dilate(m, np.ones((7, 7), np.uint8), iterations=1)
# protect Zigg and his shield bubble
yy, xx = np.mgrid[y0:y1, x0:x1]
m[((xx - 2512) ** 2 + (yy - 866) ** 2 < 132 ** 2) & ((xx < 2566) | (yy > 880))] = 0
mask = np.zeros(im.shape[:2], np.uint8); mask[y0:y1, x0:x1] = m
out = cv2.inpaint(im, mask, 9, cv2.INPAINT_TELEA)
cv2.imwrite(dst, out)
print('masked px', int((m > 0).sum()))
cv2.imwrite('/workspace/neon-odyssey-revamp-work/retouch_chk.jpg', np.hstack([im[600:1000, 2400:2832], out[600:1000, 2400:2832]]))
