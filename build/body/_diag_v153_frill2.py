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

pr = j['meshes'][6]['primitives'][3]; at = pr['attributes']
P = acc(at['POSITION']).astype(float); Jn = acc(at['JOINTS_0']).astype(int)
idx = np.nonzero((Jn[:, 0] == 50) & (P[:, 0] > 0.3))[0]
q = P[idx]
c = q.mean(0)
w, v = np.linalg.eigh(np.cov((q - c).T))
print("PCA eig std", np.sqrt(w).round(3), "\naxes(rows):\n", v.T.round(3))
a = v[:, 2]; t = (q - c) @ a
r = q - c - np.outer(t, a); rad = np.linalg.norm(r, axis=1)
print("t range", t.min().round(3), t.max().round(3))
for lo in np.arange(t.min(), t.max() + 0.005, 0.015):
    k = (t >= lo) & (t < lo + 0.015)
    if k.sum(): print("  t[%+.3f) n=%2d rad %.3f..%.3f med %.3f" % (lo, k.sum(), rad[k].min(), rad[k].max(), np.median(rad[k])))

# skin (mesh0 prim0) and any other mesh verts near frill center
for mi, m in enumerate(j['meshes']):
    for pi, p in enumerate(m['primitives']):
        a2 = p['attributes']
        if 'POSITION' not in a2: continue
        Q = acc(a2['POSITION']).astype(float)
        d = np.linalg.norm(Q - c, axis=1)
        k = d < 0.085
        if k.sum():
            qq = Q[k]
            print(f"mesh{mi} prim{pi} mat{p.get('material')} near<c±0.085: n={int(k.sum())} bbox {qq.min(0).round(3)} {qq.max(0).round(3)}")
            # PCA of those
            cc = qq.mean(0)
            if len(qq) > 10:
                ww, vv = np.linalg.eigh(np.cov((qq - cc).T))
                print("    std", np.sqrt(ww).round(3), "axis", vv[:, 2].round(3), "center", cc.round(3))