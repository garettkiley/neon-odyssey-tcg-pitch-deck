# Packaging panel art: official Outrunners key art (tentacle retouched out), cropped to the crew with Hank;
# everything below the crew's feet (the clawed creatures) is excluded.
from PIL import Image, ImageEnhance
im = Image.open('/workspace/neon-odyssey-revamp-work/outrunners-keyart-clean.png').convert('RGB')
c = im.crop((1540, 640, 2780, 1440))
c = ImageEnhance.Contrast(c).enhance(1.04)
c.save('/workspace/neon-odyssey-revamp-work/pkg-crew.jpg', quality=93); print(c.size)
