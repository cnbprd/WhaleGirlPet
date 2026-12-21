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
    m = np.isin(J[:, 0], [49, 50]) & (P[:, 0] > 0.15)
    print("== prim%d joint49/50 right: n=%d" % (pi, m.sum()))
    if m.sum():
        idx = np.nonzero(m)[0]
        # cluster by y
        ys = P[idx, 1]
        print("  y range %.3f..%.3f, x %.3f..%.3f, z %.3f..%.3f" % (ys.min(), ys.max(), P[idx, 0].min(), P[idx, 0].max(), P[idx, 2].min(), P[idx, 2].max()))
        o = np.argsort(ys)
        for k in o[:80]:
            i = idx[k]
            print("   %s cell%d j%d w%s" % (np.round(P[i], 3).tolist(), cells[i], J[i, 0], np.round(acc(p["attributes"]["WEIGHTS_0"])[i], 2).tolist()))
# arm joint world positions from skins
sk = j["skins"][0]
print("skin joints 2,3,49,50 names:", [j["nodes"][sk["joints"][k]].get("name") for k in (2, 3, 49, 50)])
for k in (0, 1, 2, 3, 49, 50):
    nd = j["nodes"][sk["joints"][k]]
    print(k, nd.get("name"), "t", np.round(nd.get("translation", [0, 0, 0]), 3).tolist())