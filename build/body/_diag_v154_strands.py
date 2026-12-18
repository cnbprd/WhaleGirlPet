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

lo = np.array([0.30, 1.22, 0.00]); hi = np.array([0.56, 1.38, 0.18])
print("== objects overlapping right-cuff box", lo, hi)
for mi, m in enumerate(j['meshes']):
    for pi, p in enumerate(m['primitives']):
        Q = acc(p['attributes']['POSITION']).astype(float)
        k = ((Q > lo) & (Q < hi)).all(1)
        if k.sum() > 5:
            qq = Q[k]
            Jn = acc(p['attributes']['JOINTS_0']).astype(int)[k][:, 0]
            U = acc(p['attributes']['TEXCOORD_0'])[k]
            cells = np.round(U[:, 0] * 16 - 0.5).astype(int)
            tris = len(acc(p['indices']).ravel()) // 3
            print(f"mesh{mi} prim{pi} mat{p.get('material')} primtris={tris}: n_in={int(k.sum())} bbox {qq.min(0).round(3)} {qq.max(0).round(3)} joints={dict(zip(*np.unique(Jn, return_counts=True)))} cells={dict(zip(*np.unique(cells, return_counts=True)))}")
            print("      mesh nodes:", [n.get('name') for n in j['nodes'] if n.get('mesh') == mi][:2])