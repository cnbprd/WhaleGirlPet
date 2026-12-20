from PIL import Image, ImageDraw
import os
base=r"F:\WhaleGirlPet\build\route_b"
frames=[23,25,27,29,31,33,35,37,39,42,46,50,54,58,64,70]
# crop upper body region (40,0)-(380,400), resize to 170x200
cw,ch=170,200
sheet=Image.new('RGB',(cw*4, (ch+18)*4),(25,25,25)); d=ImageDraw.Draw(sheet)
for i,f in enumerate(frames):
    im=Image.open(os.path.join(base,f'v285_raise_f{f}.ppm')).convert('RGB')
    cr=im.crop((40,0,380,400)).resize((cw,ch),Image.LANCZOS)
    x=(i%4)*cw; y=(i//4)*(ch+18)+18
    sheet.paste(cr,(x,y)); d.text((x+4,y-15),f'frame {f} (t~{(f-1)/30:.2f}s)',fill=(255,255,255))
sheet.save(os.path.join(base,'v285_raise_montage.png'))
print('saved',sheet.size)
