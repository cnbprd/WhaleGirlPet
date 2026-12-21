import re, math, json, io
p=r"F:\WhaleGirlPet\build\route_b\v284_fingertrace_adult.log"
pat=re.compile(r"fingertrace: t=([\d.]+) wave_left=(-?[\d.]+) (\w+) k=(\d)\(([-\d.]+),([-\d.]+),([-\d.]+)\) m=(\d)\(([-\d.]+),([-\d.]+),([-\d.]+)\) tip=(\d)\(([-\d.]+),([-\d.]+),([-\d.]+)\)")
rows={}
for line in io.open(p,encoding='utf-8',errors='ignore'):
    m=pat.search(line)
    if not m: continue
    t=float(m.group(1)); f=m.group(3)
    k=tuple(map(float,m.group(5,6,7))); mid=tuple(map(float,m.group(9,10,11))); tip=tuple(map(float,m.group(13,14,15)))
    rows.setdefault(t,{})[f]=(k,mid,tip)
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def norm(a): return math.sqrt(sum(x*x for x in a))
def ang(a,b):
    la,lb=norm(a),norm(b)
    c=sum(x*y for x,y in zip(a,b))/(la*lb); c=max(-1,min(1,c))
    return math.degrees(math.acos(c))
phases={'rest':0.0,'pat':2.0,'release':4.0}
print('t samples:',sorted(rows))
summary={}
for name,t in phases.items():
    print('==',name,'t=',t)
    for f,(k,mid,tip) in rows[t].items():
        l1=norm(sub(mid,k)); l2=norm(sub(tip,mid)); chord=norm(sub(tip,k))
        a=ang(sub(k,mid),sub(tip,mid))
        print(f'{f}: l1={l1*1000:.1f}mm l2={l2*1000:.1f}mm chord={chord*1000:.1f}mm bend={a:.1f}deg')
        summary.setdefault(f,{})[name]={'l1':l1,'l2':l2,'chord':chord,'bend':a}
print('== deltas pat vs rest, release vs rest')
for f in summary:
    r=summary[f]['rest']; pa=summary[f]['pat']; re_=summary[f]['release']
    print(f"{f}: chord {r['chord']*1000:.1f}->{pa['chord']*1000:.1f}mm ({(pa['chord']/r['chord'])*100:.1f}%) bend {r['bend']:.1f}->{pa['bend']:.1f}deg (+{pa['bend']-r['bend']:.1f}) release_bend={re_['bend']:.1f} delta={re_['bend']-r['bend']:+.1f} release_chord={re_['chord']*1000:.1f}mm delta={(re_['chord']-r['chord'])*1000:+.1f}mm")
io.open(r"F:\WhaleGirlPet\build\route_b\v284_fingertrace_summary.json","w").write(json.dumps(summary,indent=2))

