# -*- coding: utf-8 -*-
import json, struct
import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v153_cuffruffle.vrm"
b = open(SRC, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]
j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8; bn = b[bo:]
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}; NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}
def acc(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
    n = NC[a['type']]; o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bn, dtype=CT[a['componentType']], count=a['count'] * n, offset=o).reshape(a['count'], n)

print("mesh7 prims:", len(j['meshes'][7]['primitives']))
for pi, p in enumerate(j['meshes'][7]['primitives']):
    at = p['attributes']
    P = acc(at['POSITION']).astype(float); U = acc(at['TEXCOORD_0']); I = acc(p['indices']).ravel().reshape(-1, 3).astype(int)
    cells = np.round(U[:, 0] * 16 - 0.5).astype(int)
    print(f"\nprim{pi}: mat{p.get('material')} n={len(P)} tri={len(I)} cells={dict(zip(*np.unique(cells, return_counts=True)))} bbox {P.min(0).round(3)} {P.max(0).round(3)}")
    # components
    E = np.vstack([I[:, [0, 1]], I[:, [1, 2]]])
    g = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(len(P), len(P)))
    nc, lab = connected_components(g, directed=False)
    print(" components:", nc)
    for ci in range(nc):
        k = lab == ci
        cc = dict(zip(*np.unique(cells[k], return_counts=True)))
        print(f"  comp{ci}: n={int(k.sum())} tri={int((lab[I[:,0]]==ci).sum())} bbox {P[k].min(0).round(3)} {P[k].max(0).round(3)} centroid {P[k].mean(0).round(3)} cells={cc}")
    # print color cells info of palette for cells present
    for c in np.unique(cells):
        k = cells == c
        print(f"  cell{c}: n={int(k.sum())} bbox {P[k].min(0).round(3)} {P[k].max(0).round(3)}")