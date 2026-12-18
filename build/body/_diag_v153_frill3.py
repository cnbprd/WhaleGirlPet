# -*- coding: utf-8 -*-
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v152_cuff.vrm"
b = open(SRC, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]
j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8; bn = b[bo:]
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}
NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}

def acc(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
    n = NC[a['type']]; o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bn, dtype=CT[a['componentType']], count=a['count'] * n, offset=o).reshape(a['count'], n)

m0 = j['meshes'][0]['primitives'][0]; P = acc(m0['attributes']['POSITION']).astype(float); Jn = acc(m0['attributes']['JOINTS_0']).astype(int)
sel = (P[:, 0] > 0.40) & (P[:, 1] > 1.15) & (P[:, 1] < 1.45) & (P[:, 2] > -0.1) & (P[:, 2] < 0.25)
q = P[sel]; jj = Jn[sel][:, 0]
print("mesh0p0 arm zone verts", len(q), "bbox", q.min(0).round(3), q.max(0).round(3))
print("joints", dict(zip(*np.unique(jj, return_counts=True))))
for jid in np.unique(jj):
    qq = q[jj == jid]
    print(f"  joint {jid}: n={len(qq)} bbox {qq.min(0).round(3)} {qq.max(0).round(3)} center {qq.mean(0).round(3)}")

# for each mesh/prims, what lies in x>0.44 box (beyond sleeve)
print("\n-- objects in outer arm box x 0.42..0.60, y1.15..1.42, z -0.05..0.25 --")
for mi, m in enumerate(j['meshes']):
    for pi, p in enumerate(m['primitives']):
        Q = acc(p['attributes']['POSITION']).astype(float)
        k = (Q[:, 0] > 0.42) & (Q[:, 0] < 0.60) & (Q[:, 1] > 1.15) & (Q[:, 1] < 1.42) & (Q[:, 2] > -0.05) & (Q[:, 2] < 0.25)
        if k.sum():
            qq = Q[k]
            print(f"mesh{mi} prim{pi} mat{p.get('material')}: n={int(k.sum())} bbox {qq.min(0).round(3)} {qq.max(0).round(3)} center {qq.mean(0).round(3)}")

# radial profile of sleeve navy prim0 around candidate axis a0 = (0.85,-0.32,0.42) through frill center
pr = j['meshes'][6]['primitives'][0]; at = pr['attributes']
P0 = acc(at['POSITION']).astype(float); J0 = acc(at['JOINTS_0']).astype(int)
k = (J0[:, 0] == 50) & (P0[:, 0] > 0.25)
q0 = P0[k]
print("\nsleeve navy j50 n", len(q0), "bbox", q0.min(0).round(3), q0.max(0).round(3))
w, v = np.linalg.eigh(np.cov((q0 - q0.mean(0)).T))
print("sleeve PCA std", np.sqrt(w).round(3), "\naxes:\n", v.T.round(3))
for col in (0, 1, 2):
    a = v[:, col]; t = (q0 - q0.mean(0)) @ a
    r = q0 - q0.mean(0) - np.outer(t, a); rad = np.linalg.norm(r, axis=1)
    print(" axis", col, a.round(3), "t", t.min().round(3), t.max().round(3), "rad p10/50/90", np.percentile(rad, [10, 50, 90]).round(3))