# -*- coding: utf-8 -*-
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v152_cuff.vrm"
b = open(SRC, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]
j = json.loads(b[20:20 + jl])
bo = 20 + jl + 8
bn = b[bo:]
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}
NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}

def acc(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
    n = NC[a['type']]; o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bn, dtype=CT[a['componentType']], count=a['count'] * n, offset=o).reshape(a['count'], n)

m = j['meshes'][6]
print("mesh6 prims:", len(m['primitives']))
for pi, pr in enumerate(m['primitives']):
    at = pr['attributes']; P = acc(at['POSITION']).astype(float); U = acc(at['TEXCOORD_0']); Jn = acc(at['JOINTS_0']).astype(int)
    I = acc(pr['indices']).ravel().astype(int)
    z = (Jn[:, 0] == 50) if 'JOINTS_0' in at else np.zeros(len(P), bool)
    if z.sum():
        q = P[z]; c = np.round(U[z, 0] * 16 - 0.5).astype(int)
        print(f"prim{pi}: n={len(P)} tri={len(I)//3} joint50 verts={int(z.sum())} bbox x{q[:,0].min():.3f}..{q[:,0].max():.3f} y{q[:,1].min():.3f}..{q[:,1].max():.3f} z{q[:,2].min():.3f}..{q[:,2].max():.3f} cells={dict(zip(*np.unique(c, return_counts=True)))}")

# detail on prim3
pr = m['primitives'][3]; at = pr['attributes']; P = acc(at['POSITION']).astype(float); U = acc(at['TEXCOORD_0']); Jn = acc(at['JOINTS_0']).astype(int)
I = acc(pr['indices']).ravel().astype(int).reshape(-1, 3)
sel = (Jn[:, 0] == 50) & (P[:, 0] > 0.3)
idx = np.nonzero(sel)[0]
q = P[idx]
print("\nprim3 right-cuff verts", len(idx), "cells", dict(zip(*np.unique(np.round(U[idx, 0] * 16 - 0.5).astype(int), return_counts=True))))
print("xyz min", q.min(0).round(3), "max", q.max(0).round(3), "centroid", q.mean(0).round(3))
# components
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
tri = I[np.isin(I[:, 0], idx) & np.isin(I[:, 1], idx) & np.isin(I[:, 2], idx)]
print("tris fully inside", len(tri))
map_ = -np.ones(len(P), int); map_[idx] = np.arange(len(idx))
E = np.vstack([tri[:, [0, 1]], tri[:, [1, 2]]]); E = map_[E]
g = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(len(idx), len(idx)))
nc, lab = connected_components(g, directed=False)
print("components", nc, np.bincount(lab).tolist())
for ci in range(min(nc, 8)):
    k = idx[lab == ci]
    print(f"  comp{ci} n={len(k)} bbox {P[k].min(0).round(3)} {P[k].max(0).round(3)}")
# print vertex coordinates sorted by angle about cuff center guess
c0 = q.mean(0)
r = q - c0
ang = np.degrees(np.arctan2(r[:, 1], r[:, 0]))
order = np.argsort(ang)
for o in order[::max(1, len(order)//24)]:
    print(f"  ang {ang[o]:+6.1f}  p {q[o].round(3)}  r_xy {np.hypot(r[o,0], r[o,1]):.3f}  cell {int(round(U[idx[o],0]*16-0.5))}")