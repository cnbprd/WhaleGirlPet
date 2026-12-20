import re, math, io
pat=re.compile(r"fingertrace: t=([\d.]+) wave_left=(-?[\d.]+) (\w+) k=(\d)\(([-\d.]+),([-\d.]+),([-\d.]+)\) m=(\d)\(([-\d.]+),([-\d.]+),([-\d.]+)\) tip=(\d)\(([-\d.]+),([-\d.]+),([-\d.]+)\)")
rows={}
for line in io.open(r"F:\WhaleGirlPet\build\route_b\v286_refade.log",encoding='utf-8',errors='ignore'):
    m=pat.search(line)
    if not m: continue
    t=float(m.group(1)); f=m.group(3)
    rows.setdefault(t,{})[f]=(tuple(map(float,m.group(5,6,7))),tuple(map(float,m.group(9,10,11))),tuple(map(float,m.group(13,14,15))))
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def norm(a): return math.sqrt(sum(x*x for x in a))
def ang(a,b):
    la,lb=norm(a),norm(b); c=sum(x*y for x,y in zip(a,b))/(la*lb); c=max(-1,min(1,c)); return math.degrees(math.acos(c))
for t in [0.0,1.97,2.97,3.97,4.97]:
    print('t=',t)
    for f in ['Index','Middle','Ring','Little']:
        k,mid,tip=rows[t][f]; a=ang(sub(k,mid),sub(tip,mid)); ch=norm(sub(tip,k))
        print(f'  {f}: bend={a:.1f} chord={ch*1000:.1f}mm')
