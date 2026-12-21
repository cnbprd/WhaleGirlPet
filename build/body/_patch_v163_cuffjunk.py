# -*- coding: utf-8 -*-
"""v163 cuffjunk -- delete three stray white pieces in mesh6 p3: two old T-pose cuff blocks at x=+-0.44..0.53,y1.21..1.33 and a straight white band across the shoulders behind the collar bow (x+-0.167,y1.413..1.438, z-0.039..0.104)."""
import json, struct
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v162_bowredo.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v163_cuffjunk.vrm"
b = open(SRC, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]; j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8
bl = struct.unpack_from("<I", b, 20 + jl)[0]; bn = bytearray(b[bo: bo + bl])
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NCc = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}


def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NCc[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bytes(bn), dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n).copy()


def add_acc(arr, ctype, atype, minmax=False):
    while len(bn) % 4: bn.append(0)
    o = len(bn); raw = arr.tobytes(); bn.extend(raw)
    j["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": len(raw)})
    a = {"bufferView": len(j["bufferViews"]) - 1, "componentType": ctype, "count": int(len(arr)), "type": atype}
    if minmax: a["min"] = arr.min(0).tolist(); a["max"] = arr.max(0).tolist()
    j["accessors"].append(a); return len(j["accessors"]) - 1


pr = j["meshes"][6]["primitives"][3]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float); I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
print("before: verts", len(P), "tris", len(I))
g = coo_matrix((np.ones(len(I) * 3), (np.concatenate([I[:, 0], I[:, 1], I[:, 2]]), np.concatenate([I[:, 1], I[:, 2], I[:, 0]]))), shape=(len(P), len(P)))
nc, lab = connected_components(g, directed=False)
kill_v = set()
for c in range(nc):
    q = np.where(lab == c)[0]; Q = P[q]
    if len(q) >= 4 and ((np.abs(Q[:, 0]).min() > 0.40 and Q[:, 1].min() > 1.2) or (np.abs(Q[:, 0]).max() > 0.15 and Q[:, 1].min() > 1.40 and Q[:, 1].max() < 1.45)):
        print("  delete comp v=%d bbox" % len(q), Q.min(0).round(3), Q.max(0).round(3)); kill_v.update(q.tolist())
kill = np.zeros(len(P), bool); kill[list(kill_v)] = True
keep_tri = ~kill[I].any(1); I2 = I[keep_tri]; used = np.unique(I2)
remap = -np.ones(len(P), int); remap[used] = np.arange(len(used))
print("kill verts", int(kill.sum()), "kill tris", int((~keep_tri).sum()), "after: verts", len(used), "tris", len(I2))
arrs = {}
for k in ("POSITION", "NORMAL", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0"):
    arrs[k] = acc(at[k])[used]
I2 = remap[I2].astype("<u2")
for k in ("POSITION", "NORMAL", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0"):
    a = j["accessors"][at[k]]; ct = a["componentType"]; tp = a["type"]
    arrs[k] = arrs[k].astype(CT[ct])
    at[k] = add_acc(arrs[k], ct, tp, minmax=(k == "POSITION"))
pr["indices"] = add_acc(I2.ravel(), 5123, "SCALAR")
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)