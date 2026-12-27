import cv2, numpy as np, glob, json
T='/workspace/tcg-venture/alex-shared-template/'
cards=sorted(glob.glob('/workspace/alex-whatsapp-dec27-batch4/*.jpeg'))[5:]
els=['cost-burst-blank.png','atk-burst-blank.png','stat-shield-blank.png','rarity-tag-blank.png','subtitle-ribbon-blank.png','text-panel-frame-raw.png']
res={}
for e in els:
    t=cv2.imread(T+e,cv2.IMREAD_UNCHANGED); rgb=t[:,:,:3]; a=t[:,:,3]
    m=(a>200).astype(np.uint8)
    best=None
    for c in cards:
        im=cv2.imread(c)
        r=cv2.matchTemplate(im,rgb,cv2.TM_SQDIFF,mask=m) if m.min()==0 else cv2.matchTemplate(im,rgb,cv2.TM_SQDIFF)
        mn,_,loc,_=cv2.minMaxLoc(r); sc=mn/max(1,m.sum())
        if best is None or sc<best[0]: best=(sc,c.split('/')[-1],loc,t.shape[1],t.shape[0])
    res[e]=best; print(e,best)
json.dump(res,open('/workspace/neon-odyssey-revamp-work/alex_pos.json','w'))
