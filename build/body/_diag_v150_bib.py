# -*- coding: utf-8 -*-
import json, struct, numpy as np
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v149_waistbow2.vrm"
b = open(SRC, "rb").read(); jl = struct.unpack_from("<I", b, 12)[0]; j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8; bn = b[bo:]
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NCc = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}


def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NCc[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bn, dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n)


p = j["meshes"][6]["primitives"][0]
P = acc(p["attributes"]["POSITION"]).astype(float); U = acc(p["attributes"]["TEXCOORD_0"]).astype(float); I = acc(p["indices"]).ravel().reshape(-1, 3)
cells = np.round(U[:, 0] * 16 - 0.5).astype(int)
print("prim0 cells", dict(zip(*np.unique(cells, return_counts=True))))
# front torso region: z > 0.06, y in 1.02..1.34
m = (P[:, 2] > 0.05) & (P[:, 1] > 1.00) & (P[:, 1] < 1.36)
sub = I[m[I].all(1)]
print("front-torso tris", len(sub), "verts", len(np.unique(sub)))
V = P[np.unique(sub)]
print("bbox", V.min(0).round(3), V.max(0).round(3))
cs = cells[np.unique(sub)]
print("cells", dict(zip(*np.unique(cs, return_counts=True))))
# by y band: extent in x, z for front-most shell (z > 0.10 maybe apron/bib)
for lo, hi in [(1.00, 1.06), (1.06, 1.10), (1.10, 1.14), (1.14, 1.18), (1.18, 1.22), (1.22, 1.26), (1.26, 1.30), (1.30, 1.36)]:
    mm = (P[:, 1] >= lo) & (P[:, 1] < hi) & (P[:, 2] > 0.05)
    if mm.any():
        print("y[%.2f,%.2f)" % (lo, hi), "n=%d" % mm.sum(), "x", P[mm, 0].min().round(3), P[mm, 0].max().round(3), "z", P[mm, 2].min().round(3), P[mm, 2].max().round(3))
# collar bow geometry
p10 = j["meshes"][10]["primitives"][0]
Q = acc(p10["attributes"]["POSITION"]).astype(float); Uq = acc(p10["attributes"]["TEXCOORD_0"]).astype(float); Iq = acc(p10["indices"]).ravel().reshape(-1, 3)
print("collar bow verts:"); print(Q.round(3))
print("uv", Uq.round(3).tolist())
print("tris", Iq.tolist())