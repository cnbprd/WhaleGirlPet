# -*- coding: utf-8 -*-
"""v157 chest probe: per-prim bbox + palette cell histograms for outfit, collar bow, badge."""
import json, struct, sys
import numpy as np
SRC = sys.argv[1] if len(sys.argv) > 1 else r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v156_cuffslim.vrm"
b = open(SRC, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]
j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8; bn = b[bo:]
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}; NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}
def acc(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
    n = NC[a['type']]; o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bn, dtype=CT[a['componentType']], count=a['count'] * n, offset=o).reshape(a['count'], n)
for mi, m in enumerate(j['meshes']):
    if mi not in (6, 10, 11): continue
    for pi, p in enumerate(m['primitives']):
        P = acc(p['attributes']['POSITION']).astype(float); U = acc(p['attributes']['TEXCOORD_0']).astype(float)
        mat = j['materials'][p['material']]['name']
        print(f"mesh{mi} {m['name']} p{pi} mat={p['material']}({mat}) nv={len(P)} bbox=({P.min(0).round(3)} .. {P.max(0).round(3)})")
        if 'MaidPalette' in mat or 'Palette' in mat:
            cell = np.floor(U[:, 0] * 16).astype(int)
            for c in sorted(set(cell)):
                s = cell == c
                print(f"   cell{c} n={s.sum()} y {P[s,1].min():.3f}..{P[s,1].max():.3f} x {P[s,0].min():.3f}..{P[s,0].max():.3f} z {P[s,2].min():.3f}..{P[s,2].max():.3f}")