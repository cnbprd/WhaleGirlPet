# -*- coding: utf-8 -*-
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v154_headtier.vrm"
b = open(SRC, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]
j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8; bn = b[bo:]
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}; NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}
def acc(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
    n = NC[a['type']]; o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bn, dtype=CT[a['componentType']], count=a['count'] * n, offset=o).reshape(a['count'], n)

names = [n.get('name') for n in j['nodes'] if 'mesh' in n]
for mi in (1, 2):
    m = j['meshes'][mi]
    print(f"\n== mesh{mi} ({names[mi]}) prims={len(m['primitives'])}")
    for pi, p in enumerate(m['primitives']):
        at = p['attributes']
        P = acc(at['POSITION']).astype(float); N = acc(at['NORMAL']).astype(float); U = acc(at['TEXCOORD_0']).astype(float)
        cells = np.round(U[:, 0] * 16 - 0.5).astype(int)
        I = acc(p['indices']).ravel().reshape(-1, 3).astype(int)
        print(f" prim{pi}: mat{p.get('material')} n={len(P)} tri={len(I)} cells={dict(zip(*np.unique(cells, return_counts=True)))} bbox {P.min(0).round(3)} {P.max(0).round(3)}")
        print("   normals mean", N.mean(0).round(2), "z mean", N[:, 2].mean().round(2))
        # PCA
        w, v = np.linalg.eigh(np.cov((P - P.mean(0)).T))
        print("   PCA std", np.sqrt(w).round(3), "axes", v.T.round(2).tolist())
        # split by cell: centroid & normal direction
        for c in np.unique(cells):
            k = cells == c
            print(f"   cell{c}: n={int(k.sum())} centroid {P[k].mean(0).round(3)} normal_mean {N[k].mean(0).round(2)} y range {P[k,1].min():.3f}..{P[k,1].max():.3f} z {P[k,2].min():.3f}..{P[k,2].max():.3f}")
        # triangle normal faces: +z vs -z
        fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
        print("   tri normal z: +%d -%d" % (int((fn[:, 2] > 0).sum()), int((fn[:, 2] < 0).sum())))
        if pi == 0:
            for i in range(0, len(P), max(1, len(P) // 16)):
                print(f"     v{i}: p {P[i].round(3)} n {N[i].round(2)} cell {cells[i]} uv ({U[i,0]:.3f},{U[i,1]:.2f})")