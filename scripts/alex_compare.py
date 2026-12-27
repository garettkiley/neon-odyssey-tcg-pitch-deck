from PIL import Image, ImageDraw, ImageFont
D='/workspace/alex-whatsapp-dec27-delivery/'; C='/workspace/neon-odyssey-revamp/assets/cards/revamp/'
names=['ziggy-woog','pixel-pop','ko-tetsutora','ophelia-kalos','rhapsody-crew','pyke-starfall']
W=2400
def lab(im,t):
    d=ImageDraw.Draw(im); f=ImageFont.truetype('/workspace/neon-odyssey-tcg-pitch-deck/fonts/BarlowCondensed-ExtraBold.ttf',40); d.text((20,8),t,fill=(255,230,160),font=f)
a=Image.open(D+'batch4-2.jpg').convert('RGB'); a=a.resize((W,round(a.height*W/a.width)))
b=Image.open(D+'nacelle-batch3.jpg').convert('RGB'); b=b.crop((0,0,b.width,b.height//2)); b=b.resize((W,round(b.height*W/b.width)))
cw=380; ch=532; ours=Image.new('RGB',(W,ch+20),(12,8,28))
for k,n in enumerate(names):
    im=Image.open(C+n+'.webp').convert('RGBA').resize((cw,ch)); ours.paste(im,(10+k*(cw+18),10),im)
rows=[('ALEX REFERENCE  batch4-2 (full-art color)',a),('ALEX REFERENCE  nacelle-batch3 (top row)',b),('NEON ODYSSEY REVAMP  our six cards, official art',ours)]
H=sum(60+r.height for _,r in rows); out=Image.new('RGB',(W,H),(6,4,16)); y=0
for t,r in rows:
    band=Image.new('RGB',(W,60),(6,4,16)); lab(band,t); out.paste(band,(0,y)); y+=60; out.paste(r,(0,y)); y+=r.height
out.save('/workspace/tcg-venture/neon-odyssey/revamp-qa/alex-comparison.jpg',quality=80,optimize=True)
print(out.size)
