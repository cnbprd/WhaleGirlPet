from PIL import Image, ImageDraw
import os
base = r"F:\WhaleGirlPet\build\route_b"
def load(name): return Image.open(os.path.join(base, name)).convert("RGB")
def diff_count(a,b,thr=12):
    px=a.tobytes(); py=b.tobytes()
    return sum(1 for i in range(0,len(px),3) if abs(px[i]-py[i])+abs(px[i+1]-py[i+1])+abs(px[i+2]-py[i+2])>thr)
def bbox_diff(a,b,thr=12):
    w,h=a.size; pa=a.load(); pb=b.load(); xs=[];ys=[]
    for y in range(h):
        for x in range(w):
            c=pa[x,y]; d=pb[x,y]
            if abs(c[0]-d[0])+abs(c[1]-d[1])+abs(c[2]-d[2])>thr: xs.append(x); ys.append(y)
    return (min(xs),min(ys),max(xs),max(ys)) if xs else None
for key in ['adult60','chibi100','chibi205']:
    f1=load(f'v283_{key}_f1.ppm'); f20=load(f'v283_{key}_f20.ppm'); f58=load(f'v283_{key}_f58.ppm')
    print(key,'diff1_58',diff_count(f1,f58),'bbox',bbox_diff(f1,f58),'diff1_20',diff_count(f1,f20))
    # save pngs
    for suf,im in [('f1',f1),('f20',f20),('f58',f58)]: im.save(os.path.join(base,f'v283_{key}_{suf}.png'))
# build contact sheet 3 columns (models) x 2 rows (f1, f58), scaled to 50% base
cols=[('adult60','adult y=60'),('chibi100','chibi y=100'),('chibi205','chibi y=205')]
tw,th=210,310
sheet=Image.new('RGB',(tw*3*2+20,th*2+50),(30,30,30))
d=ImageDraw.Draw(sheet)
for ci,(key,label) in enumerate(cols):
    for ri,suf in enumerate(['f1','f58']):
        im=load(f'v283_{key}_{suf}.ppm').resize((tw,th))
        x=(ci*2+ri)*tw+ci*10; y=40
        sheet.paste(im,(x,y))
        d.text((x+5,y-16),f'{label} {suf}',fill=(255,255,255))
sheet.save(os.path.join(base,'v283_contact_sheet.png'))
# zoom hand/top area for adult60: crop around right hand on head roughly x 120..320, y 20..260 at f1/f58 + chibi100 head area
az=Image.new('RGB',(400*2+10,480+30),(30,30,30))
dz=ImageDraw.Draw(az)
a1=load('v283_adult60_f1.ppm'); a58=load('v283_adult60_f58.ppm')
for i,(im,suf) in enumerate([(a1,'f1'),(a58,'f58')]):
    cr=im.crop((110,20,310,260)).resize((400,480))
    az.paste(cr,(i*410,25)); dz.text((i*410+5,5),f'adult60 {suf} head/hand 2x',fill=(255,255,255))
az.save(os.path.join(base,'v283_adult60_zoom.png'))
cz=Image.new('RGB',(400*2+10,480+30),(30,30,30))
dz=ImageDraw.Draw(cz)
c1=load('v283_chibi100_f1.ppm'); c58=load('v283_chibi100_f58.ppm')
for i,(im,suf) in enumerate([(c1,'f1'),(c58,'f58')]):
    cr=im.crop((110,60,310,300)).resize((400,480))
    cz.paste(cr,(i*410,25)); dz.text((i*410+5,5),f'chibi100 {suf} head/arm 2x',fill=(255,255,255))
cz.save(os.path.join(base,'v283_chibi100_zoom.png'))
print('sheets saved')
