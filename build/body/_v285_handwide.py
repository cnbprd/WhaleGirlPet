from PIL import Image, ImageDraw
import os
base=r"F:\WhaleGirlPet\build\route_b"
out=Image.new('RGB',(500*2,450),(25,25,25)); d=ImageDraw.Draw(out)
for i,(fn,label) in enumerate([('v285_raise_f33.ppm','f33 (before finger IK)'),('v285_raise_f50.ppm','f50 (pat, finger IK)')]):
    im=Image.open(os.path.join(base,fn)).convert('RGB').crop((110,0,360,225)).resize((500,450),Image.LANCZOS)
    out.paste(im,(i*500,25)); d.text((i*500+6,7),label+' crop x110-360 y0-225 2x',fill=(255,255,255))
out.save(os.path.join(base,'v285_hand_wide_cmp.png'))
