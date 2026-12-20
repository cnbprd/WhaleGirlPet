import re,io
rows=[]
for line in io.open(r"F:\WhaleGirlPet\build\route_b\v289_chibi_grid.txt",encoding='utf-8',errors='ignore'):
    m=re.match(r"\s*(\d+)\s+(\d+)\s+(\S.*)$", line.rstrip())
    if not m: continue
    x=int(m.group(1)); y=int(m.group(2)); res=m.group(3).strip()
    rows.append((x,y,res))
xs=sorted(set(r[0] for r in rows)); ys=sorted(set(r[1] for r in rows))
mp={(x,y):r for x,y,r in rows}
def sym(res):
    if res=='none': return '.'
    joint,kind=res.rsplit('|',1)
    if 'proximity' in joint: return 'P'
    return 'H' if kind=='head' else 'B'
out=[]
out.append('chibi_v47 2D click hit map (420x620, x across, y down); P=Head(proximity) head, H=joint head, B=body, .=no pick')
out.append('     '+' '.join(f'{x:>4}' for x in xs))
for y in ys:
    out.append(f'{y:>4} '+' '.join(f'{sym(mp[(x,y)]):>4}' for x in xs))
out.append('')
out.append('Counts: '+', '.join(f"{k}={sum(1 for r in rows if sym(r[2])==k)}" for k in ['P','H','B','.']))
txt='\n'.join(out)
io.open(r"F:\WhaleGirlPet\build\route_b\v289_chibi_grid_map.txt",'w',encoding='utf-8').write(txt+'\n')
print(txt)
