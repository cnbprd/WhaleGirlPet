# -*- coding: utf-8 -*-
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v153_cuffruffle.vrm"
b = open(SRC, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]
j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8; bn = b[bo:]
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}; NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}
def acc(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
    n = NC[a['type']]; o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bn, dtype=CT[a['componentType']], count=a['count'] * n, offset=o).reshape(a['count'], n)

# all meshes: cells distribution of blue-ish cells (6,8,9,10,11,12,13) near right upper body
lo = np.array([0.15, 1.10, -0.10]); hi = np.array([0.50, 1.42, 0.25])
for mi, m in enumerate(j['meshes']):
    for pi, p in enumerate(m['primitives']):
        Q = acc(p['attributes']['POSITION']).astype(float); U = acc(p['attributes']['TEXCOORD_0'])
        cells = np.round(U[:, 0] * 16 - 0.5).astype(int)
        k = ((Q > lo) & (Q < hi)).all(1)
        if not k.sum(): continue
        cnt = dict(zip(*np.unique(cells[k], return_counts=True)))
        blue = {c: int(v) for c, v in cnt.items() if c in (6, 8, 9, 10, 11, 12, 13)}
        if blue:
            kb = k & np.isin(cells, [6, 8, 9, 10, 11, 12, 13])
            qb = Q[kb]
            Jn = acc(p['attributes']['JOINTS_0']).astype(int)[kb][:, 0]
            print(f"mesh{mi} prim{pi} mat{p.get('material')}: blue cells {blue} bbox {qb.min(0).round(3)} {qb.max(0).round(3)} joints={dict(zip(*np.unique(Jn, return_counts=True)))}")

# mesh6 prim0 detail: cells 6..13 verts anywhere (count, bbox)
pr = j['meshes'][6]['primitives'][0]; at = pr['attributes']
Q = acc(at['POSITION']).astype(float); U = acc(at['TEXCOORD_0']); cells = np.round(U[:, 0] * 16 - 0.5).astype(int)
Jn = acc(at['JOINTS_0']).astype(int)[:, 0]
print("\nmesh6 prim0 cell histogram:", dict(zip(*np.unique(cells, return_counts=True))))
for c in (6, 8, 9, 10, 11, 12, 13):
    k = cells == c
    if k.sum():
        q = Q[k]
        print(f"  cell{c}: n={int(k.sum())} bbox {q.min(0).round(3)} {q.max(0).round(3)} centroid {q.mean(0).round(3)} joints={dict(zip(*np.unique(Jn[k], return_counts=True)))}")