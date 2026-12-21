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

p = j['meshes'][7]['primitives'][0]; at = p['attributes']
P = acc(at['POSITION']).astype(float); I = acc(p['indices']).ravel().reshape(-1, 3).astype(int)
E = np.vstack([I[:, [0, 1]], I[:, [1, 2]]])
g = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(len(P), len(P)))
nc, lab = connected_components(g, directed=False)

for ci in range(6):
    q = P[lab == ci]
    # polar around (0, 1.72) in xy
    ang = np.degrees(np.arctan2(q[:, 1] - 1.72, q[:, 0])); r = np.hypot(q[:, 0], q[:, 1] - 1.72)
    print(f"comp{ci}: n={len(q)} ang {ang.min():.0f}..{ang.max():.0f} r {r.min():.3f}..{r.max():.3f} z {q[:,2].min():.3f}..{q[:,2].max():.3f}")
    for a0 in range(-180, 180, 30):
        k = (ang >= a0) & (ang < a0 + 30)
        if k.sum(): print(f"   ang[{a0:+4d},{a0+30:+4d}) n={int(k.sum()):3d} r {r[k].min():.3f}..{r[k].max():.3f} (mid {np.median(r[k]):.3f}) z {q[k,2].min():.3f}..{q[k,2].max():.3f} (mid {np.median(q[k,2]):.3f})")

# hair mesh5 radius near the head (y 1.55..1.85) for reference
P5 = acc(j['meshes'][5]['primitives'][0]['attributes']['POSITION']).astype(float)
k = (P5[:, 1] > 1.55) & (P5[:, 1] < 1.88) & (np.abs(P5[:, 0]) < 0.25)
q5 = P5[k]; ang5 = np.degrees(np.arctan2(q5[:, 1] - 1.72, q5[:, 0])); r5 = np.hypot(q5[:, 0], q5[:, 1] - 1.72)
print("\nHair mesh5 near head: n", len(q5), "r", r5.min().round(3), r5.max().round(3), "z", q5[:, 2].min().round(3), q5[:, 2].max().round(3))
for a0 in (-180, -150, -120, -90, -60, -30, 0, 30, 60, 90, 120, 150):
    kk = (ang5 >= a0) & (ang5 < a0 + 30)
    if kk.sum(): print(f"   ang[{a0:+4d}) r max {r5[kk].max():.3f} z max {q5[kk,2].max():.3f}")