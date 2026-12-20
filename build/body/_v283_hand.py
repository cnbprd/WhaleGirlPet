from PIL import Image, ImageDraw
import os
base=r"F:\WhaleGirlPet\build\route_b"
a58=Image.open(os.path.join(base,'v283_adult60_f58.ppm')).convert('RGB')
# locate hand near top-left: crop (45,35)-(165,155) upscale 4x
cr=a58.crop((45,35,165,155)).resize((480,480),Image.LANCZOS)
out=Image.new('RGB',(500,520),(30,30,30)); out.paste(cr,(10,30))
ImageDraw.Draw(out).text((10,8),'adult60 f58 right-hand 4x (source x45-165 y35-155)',fill=(255,255,255))
out.save(os.path.join(base,'v283_adult60_hand4x.png'))
print('saved')
