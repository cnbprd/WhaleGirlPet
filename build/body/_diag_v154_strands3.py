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

names = [n.get('name') for n in j['nodes'] if 'mesh' in n]
lo = np.array([0.20, 1.10, -0.20]); hi = np.array([0.58, 1.42, 0.25])
for mi, m in enumerate(j['meshes']):
    for pi, p in enumerate(m['primitives']):
        Q = acc(p['attributes']['POSITION']).astype(float)
        k = ((Q > lo) & (Q < hi)).all(1)
        if k.sum():
            q = Q[k]; Jn = acc(p['attributes']['JOINTS_0']).astype(int)[k][:, 0]
            print(f"mesh{mi} ({names[mi] if mi < len(names) else '?'}) prim{pi} mat{p.get('material')}: n={int(k.sum())} bbox {q.min(0).round(3)} {q.max(0).round(3)} joints={dict(zip(*np.unique(Jn, return_counts=True)))}")
        else:
            pass