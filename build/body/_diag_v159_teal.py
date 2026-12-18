# -*- coding: utf-8 -*-
"""v159 probe: find geometry behind the crown (dark teal jagged patches under headdress)."""
import json, struct, sys
import numpy as np
SRC = sys.argv[1] if len(sys.argv) > 1 else r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v158_shoeclip.vrm"
b = open(SRC, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]
j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8; bn = b[bo:]
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}; NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}
def acc(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
    n = NC[a['type']]; o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bn, dtype=CT[a['componentType']], count=a['count'] * n, offset=o).reshape(a['count'], n)
for mi, m in enumerate(j['meshes']):
    for pi, pr in enumerate(m['primitives']):
        P = acc(pr['attributes']['POSITION']).astype(float)
        s = (np.abs(P[:, 0]) < 0.14) & (P[:, 1] > 1.66) & (P[:, 1] < 1.82) & (P[:, 2] > -0.22) & (P[:, 2] < -0.02)
        if s.sum() > 5:
            mat = j['materials'][pr['material']]['name']
            print('mesh%d %s p%d mat=%d(%s) n=%d bbox %s..%s' % (mi, m['name'], pi, pr['material'], mat, int(s.sum()), P[s].min(0).round(3), P[s].max(0).round(3)))
# sample the hair texture colour near the crown: use material 5 baseColorTexture image
mats = j['materials']
for k, m in enumerate(mats):
    print(k, m['name'], {kk: (vv if not isinstance(vv, dict) else vv) for kk, vv in m.items() if kk in ('alphaMode', 'doubleSided')}, 'tex', m.get('pbrMetallicRoughness', {}).get('baseColorTexture'))