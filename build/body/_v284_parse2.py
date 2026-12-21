import re, math, json, io
pat=re.compile(r"fingertrace: t=([\d.]+) wave_left=(-?[\d.]+) (\w+) k=(\d)\(([-\d.]+),([-\d.]+),([-\d.]+)\) m=(\d)\(([-\d.]+),([-\d.]+),([-\d.]+)\) tip=(\d)\(([-\d.]+),([-\d.]+),([-\d.]+)\)")
def load(p):
    rows={}
    for line in io.open(p,encoding='utf-8',errors='ignore'):
        m=pat.search(line)
        if not m: continue
        t=float(m.group(1)); f=m.group(3)
        rows.setdefault(t,{})[f]=(tuple(map(float,m.group(5,6,7))),tuple(map(float,m.group(9,10,11))),tuple(map(float,m.group(13,14,15))))
    return rows
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def norm(a): return math.sqrt(sum(x*x for x in a))
def ang(a,b):
    la,lb=norm(a),norm(b); c=sum(x*y for x,y in zip(a,b))/(la*lb); c=max(-1,min(1,c)); return math.degrees(math.acos(c))
def measure(trip):
    k,mid,tip=trip
    return {'l1':norm(sub(mid,k)),'l2':norm(sub(tip,mid)),'chord':norm(sub(tip,k)),'bend':ang(sub(k,mid),sub(tip,mid))}
def summarize(path,rest,held,rel):
    rows=load(path); out={}
    print('FILE',path)
    for f in ['Index','Middle','Ring','Little']:
        r=measure(rows[rest][f]); pa=measure(rows[held][f]); re_=measure(rows[rel][f])
        out[f]={'rest':r,'pat':pa,'release':re_}
        print(f"{f}: rest bend={r['bend']:.1f} chord={r['chord']*1000:.1f}mm | pat bend={pa['bend']:.1f} (delta {pa['bend']-r['bend']:+.1f}) chord={pa['chord']*1000:.1f}mm ({pa['chord']/r['chord']*100:.1f}%) | release bend={re_['bend']:.1f} (delta {re_['bend']-r['bend']:+.1f}) chord={re_['chord']*1000:.1f}mm ({(re_['chord']-r['chord'])*1000:+.1f})")
    return out
s1=summarize(r"F:\WhaleGirlPet\build\route_b\v284_fingertrace_adult.log",0.0,2.0,4.0)
s2=summarize(r"F:\WhaleGirlPet\build\route_b\v284_fingertrace_burst.log",0.0,2.47,5.97)
io.open(r"F:\WhaleGirlPet\build\route_b\v284_fingertrace_summary.json","w").write(json.dumps({'single':s1,'burst':s2},indent=2))
