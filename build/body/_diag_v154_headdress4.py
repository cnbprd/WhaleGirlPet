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
AX, YC, BY = 0.20, 1.70, 0.16
for ci in (5, 3, 4):
    q = P[lab == ci]
    nx = q[:, 0] / AX; ny = (q[:, 1] - YC) / BY
    nr = np.hypot(nx, ny); phi = np.degrees(np.arctan2(ny, nx))
    print(f"comp{ci}: nr {nr.min():.3f}..{nr.max():.3f} phi {phi.min():.0f}..{phi.max():.0f}")
    for a0 in range(-60, 241, 30):
        if a0 < -60: continue
        k = (phi >= a0) & (phi < a0 + 30)
        if k.sum(): print(f"   phi[{a0:+4d}) n={int(k.sum()):3d} nr {nr[k].min():.3f}..{nr[k].max():.3f} (mid {np.median(nr[k]):.3f})  z {q[k,2].min():.3f}..{q[k,2].max():.3f}")
# distribution of nr for comp5 to see inner/outer clusters
nr5 = np.hypot(q[:, 0] / AX, (q[:, 1] - YC) / BY)
print("\ncomp5 nr deciles", np.percentile(np.hypot(P[lab==5][:,0]/AX,(P[lab==5][:,1]-YC)/BY),[0,10,25,50,75,90,100]).round(3))
print("comp5 z deciles", np.percentile(P[lab==5][:,2],[0,10,50,90,100]).round(3))
# phi coverage
phi5 = np.degrees(np.arctan2((P[lab==5][:,1]-YC)/BY, P[lab==5][:,0]/AX))
print("comp5 phi hist", np.histogram(phi5, bins=np.arange(-180, 181, 30))[0].tolist())
# hair ellipse-normalized radius near head top to see hole needed
P5 = acc(j['meshes'][5]['primitives'][0]['attributes']['POSITION']).astype(float)
k = (P5[:, 1] > 1.60) & (np.abs(P5[:, 0]) < 0.25) & (P5[:, 2] > -0.05)
q5 = P5[k]; nr5h = np.hypot(q5[:, 0] / AX, (q5[:, 1] - YC) / BY)
phi5h = np.degrees(np.arctan2((q5[:, 1] - YC) / BY, q5[:, 0] / AX))
print("\nHair head nr max by phi:")
for a0 in range(-60, 241, 30):
    kk = (phi5h >= a0) & (phi5h < a0 + 30)
    if kk.sum(): print(f"   phi[{a0:+4d}) n={int(kk.sum()):4d} nr max {nr5h[kk].max():.3f} z range {q5[kk,2].min():.3f}..{q5[kk,2].max():.3f}")