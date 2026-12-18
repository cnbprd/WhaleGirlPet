# -*- coding: utf-8 -*-
import json, struct, numpy as np
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v149_waistbow2.vrm"
b = open(SRC, "rb").read(); jl = struct.unpack_from("<I", b, 12)[0]; j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8; bn = b[bo:]
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NCc = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}


def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NCc[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bn, dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n)


for mi in (6, 13, 11):
    m = j["meshes"][mi]
    for pi, p in enumerate(m["primitives"]):
        P = acc(p["attributes"]["POSITION"]).astype(float); U = acc(p["attributes"]["TEXCOORD_0"]).astype(float); I = acc(p["indices"]).ravel().reshape(-1, 3)
        cells = np.round(U[:, 0] * 16 - 0.5).astype(int)
        for c in np.unique(cells):
            msk = cells == c
            print("mesh%d p%d cell%d n=%d bbox %s -> %s" % (mi, pi, c, msk.sum(), P[msk].min(0).round(3).tolist(), P[msk].max(0).round(3).tolist()))

# apron panel: prim0 cell1 (white) triangles spatially: print front (z>0.05) white region stats
p = j["meshes"][6]["primitives"][0]
P = acc(p["attributes"]["POSITION"]).astype(float); U = acc(p["attributes"]["TEXCOORD_0"]).astype(float); I = acc(p["indices"]).ravel().reshape(-1, 3)
cells = np.round(U[:, 0] * 16 - 0.5).astype(int)
for pi in range(1, 8):
    p = j["meshes"][6]["primitives"][pi]
    P2 = acc(p["attributes"]["POSITION"]).astype(float)
    print("prim%d bbox %s -> %s" % (pi, P2.min(0).round(3).tolist(), P2.max(0).round(3).tolist()))