from PIL import Image, ImageDraw
import os
base=r"F:\WhaleGirlPet\build\route_b"
frames=[27,29,31,33]
cw,ch=380,380
sheet=Image.new('RGB',(cw*2,(ch+20)*2),(25,25,25)); d=ImageDraw.Draw(sheet)
for i,f in enumerate(frames):
    im=Image.open(os.path.join(base,f'v285_raise_f{f}.ppm')).convert('RGB')
    cr=im.crop((30,0,250,220)).resize((cw,ch),Image.LANCZOS)
    x=(i%2)*cw; y=(i//2)*(ch+20)+20
    sheet.paste(cr,(x,y)); d.text((x+6,y-16),f'frame {f} upper-left 2x',fill=(255,255,255))
sheet.save(os.path.join(base,'v285_raise_zoom.png'))
