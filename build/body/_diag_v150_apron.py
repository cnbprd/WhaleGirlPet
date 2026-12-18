# -*- coding: utf-8 -*-
import json, struct, numpy as np
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v149_waistbow2.vrm"
b = open(SRC, "rb").read(); jl = struct.unpack_from("<I", b, 12)[0]; j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8; bn = b[bo:]
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NCc = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}


def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NCc[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bn, dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n)


for mi, m in enumerate(j["meshes"]):
    out = []
    for pi, p in enumerate(m["primitives"]):
        a = j["accessors"][p["attributes"]["POSITION"]]; ia = j["accessors"][p["indices"]]
        out.append("p%d:%dv/%dtri mat%s" % (pi, a["count"], ia["count"] // 3, p.get("material")))
    print(mi, m.get("name"), " ".join(out))

# detailed geometry of ApronFrillMesh (mesh 13) and apron parts inside MaidOutfitMesh prim0
for mi in (13, 11, 10):
    m = j["meshes"][mi]
    for pi, p in enumerate(m["primitives"]):
        P = acc(p["attributes"]["POSITION"]); U = acc(p["attributes"]["TEXCOORD_0"]); J = acc(p["attributes"]["JOINTS_0"]); I = acc(p["indices"]).ravel().reshape(-1, 3)
        cells = np.round(U[:, 0] * 16 - 0.5).astype(int)
        print("mesh", mi, "prim", pi, "bbox", P.min(0).round(3), P.max(0).round(3), "uv cells", dict(zip(*np.unique(cells, return_counts=True))), "joints", dict(zip(*np.unique(J[:, 0], return_counts=True))))