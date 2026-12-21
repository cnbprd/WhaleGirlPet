# -*- coding: utf-8 -*-
import json, struct, numpy as np
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v151_collarbow.vrm"
b = open(SRC, "rb").read(); jl = struct.unpack_from("<I", b, 12)[0]; j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8; bn = b[bo:]
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NCc = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}


def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NCc[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bn, dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n)


sk = j["skins"][0]
# print hierarchy and world translations for arm joints
nodes = j["nodes"]
parent = {}
for i, n in enumerate(nodes):
    for c in n.get("children", []):
        parent[c] = i
name2idx = {n.get("name"): i for i, n in enumerate(nodes)}
armnames = [n.get("name") for n in nodes if any(k in (n.get("name") or "") for k in ("Left", "Right"))]
print("arm-ish nodes:", armnames[:60])
for i in sk["joints"]:
    nm = nodes[i].get("name", "")
    if any(k in nm for k in ("Left", "Right")):
        print(i, nm, "t", np.round(nodes[i].get("translation", [0, 0, 0]), 3).tolist())

# prim0 & prim3 & prim5: verts with joint 49/50 (and mirrored counterparts) - group stats
for pi in (0, 3, 5):
    p = j["meshes"][6]["primitives"][pi]
    P = acc(p["attributes"]["POSITION"]).astype(float); U = acc(p["attributes"]["TEXCOORD_0"]).astype(float); J = acc(p["attributes"]["JOINTS_0"]).astype(int); W = acc(p["attributes"]["WEIGHTS_0"])
    cells = np.round(U[:, 0] * 16 - 0.5).astype(int)
    for side, sgn in (("R", 1), ("L", -1)):
        m = (J[:, 0] == 50) & (sgn * P[:, 0] > 0) if side == "R" else (J[:, 0] == 50) & (P[:, 0] < 0)
        if m.sum():
            print("prim%d %s j50 n=%d cells=%s bbox %s -> %s" % (pi, side, m.sum(), dict(zip(*np.unique(cells[m], return_counts=True))), P[m].min(0).round(3).tolist(), P[m].max(0).round(3).tolist()))
    # list unique y of j50 verts
    m = J[:, 0] == 50
    if m.sum():
        ys = np.unique(np.round(P[m, 1], 3))
        print("  prim%d j50 y values:" % pi, ys.tolist())