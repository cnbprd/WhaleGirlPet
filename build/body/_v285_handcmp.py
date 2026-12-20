from PIL import Image, ImageDraw
import os
base=r"F:\WhaleGirlPet\build\route_b"
out=Image.new('RGB',(490*2,520),(25,25,25)); d=ImageDraw.Draw(out)
# use crop around hand in f33 (x50-170,y60-180?) and f50 (x45-165,y35-155)
crops=[('v285_raise_f33.ppm',(50,60,170,180),'f33 open (before finger IK)'),('v285_raise_f50.ppm',(45,35,165,155),'f50 pat (after finger IK)')]
for i,(fn,box,label) in enumerate(crops):
    im=Image.open(os.path.join(base,fn)).convert('RGB').crop(box).resize((480,480),Image.LANCZOS)
    out.paste(im,(i*490+5,30)); d.text((i*490+8,8),label,fill=(255,255,255))
out.save(os.path.join(base,'v285_f33_vs_f50_hand.png'))
