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
P = acc(at['POSITION']).astype(float); U = acc(at['TEXCOORD_0']).astype(float); I = acc(p['indices']).ravel().reshape(-1, 3).astype(int)
E = np.vstack([I[:, [0, 1]], I[:, [1, 2]]])
g = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(len(P), len(P)))
nc, lab = connected_components(g, directed=False)
for ci in range(nc):
    k = lab == ci
    u = U[k, 0] * 16 - 0.5; v = U[k, 1]
    print(f"comp{ci}: n={int(k.sum())} u_cell min {u.min():.2f} max {u.max():.2f} mean {u.mean():.2f} | v min {v.min():.3f} max {v.max():.3f} mean {v.mean():.3f} | uniq u~int {sorted(set(np.round(u).astype(int).tolist()))}")
# sample pattern: for comp3 print sorted by angle around center
ci = 3; k = lab == ci
q = P[k]; u = U[k, 0] * 16 - 0.5
cx, cy = q[:, 0].mean(), q[:, 1].mean()
ang = np.degrees(np.arctan2(q[:, 1] - 1.70, q[:, 0]))
o = np.argsort(ang)
print("\ncomp3 sample (ang, x, y, z, ucell, v):")
for i in o[::max(1, len(o)//30)]:
    print(f"  {ang[i]:+7.1f}  x{q[i,0]:+.3f} y{q[i,1]:.3f} z{q[i,2]:+.3f}  u{u[i]:5.2f} v{U[k][i,1]:.2f}")
# check palette atlas colors
im = j['images']; print("\nimages:", len(im), im[22] if len(im) > 22 else '')