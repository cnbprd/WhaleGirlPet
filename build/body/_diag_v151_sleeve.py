# -*- coding: utf-8 -*-
import json, struct, numpy as np
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v150_bibruffle.vrm"
b = open(SRC, "rb").read(); jl = struct.unpack_from("<I", b, 12)[0]; j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8; bn = b[bo:]
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NCc = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}


def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NCc[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bn, dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n)


for pi in (0, 3, 5):
    p = j["meshes"][6]["primitives"][pi]
    P = acc(p["attributes"]["POSITION"]).astype(float); U = acc(p["attributes"]["TEXCOORD_0"]).astype(float); J = acc(p["attributes"]["JOINTS_0"]).astype(int); I = acc(p["indices"]).ravel().reshape(-1, 3)
    cells = np.round(U[:, 0] * 16 - 0.5).astype(int)
    print("== prim%d %dv/%dtri" % (pi, len(P), len(I)))
    # right arm wrist region: x 0.16..0.42, y 0.95..1.25, z -0.05..0.35
    m = (P[:, 0] > 0.14) & (P[:, 0] < 0.45) & (P[:, 1] > 0.85) & (P[:, 1] < 1.30) & (P[:, 2] > -0.10) & (P[:, 2] < 0.35)
    print("  right-arm verts", int(m.sum()), "cells", dict(zip(*np.unique(cells[m], return_counts=True))))
    for c in np.unique(cells[m]):
        mm = m & (cells == c)
        print("   cell%d n=%d bbox %s -> %s joints %s" % (c, mm.sum(), P[mm].min(0).round(3).tolist(), P[mm].max(0).round(3).tolist(), dict(zip(*np.unique(J[mm, 0], return_counts=True)))))