# -*- coding: utf-8 -*-
"""v113: reshape FinTail (mesh4) tip prongs into a wider, shorter crescent fluke."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v112_hem_beads.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v113_fluke.vrm"
b = open(SRC, "rb").read(); off = 12
jl = struct.unpack_from("<I", b, off)[0]; j = json.loads(b[off + 8: off + 8 + jl]); bo = off + 8 + jl
bl = struct.unpack_from("<I", b, bo)[0]; bn = bytearray(b[bo + 8: bo + 8 + bl])
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NC = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}

def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NC[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bytes(bn), dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n).copy()

def add_acc(arr, ctype, atype, minmax=False):
    while len(bn) % 4: bn.append(0)
    o = len(bn); raw = arr.tobytes(); bn.extend(raw)
    j["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": len(raw)})
    a = {"bufferView": len(j["bufferViews"]) - 1, "componentType": ctype, "count": int(len(arr)), "type": atype}
    if minmax: a["min"] = arr.min(0).tolist(); a["max"] = arr.max(0).tolist()
    j["accessors"].append(a); return len(j["accessors"]) - 1

tr = np.array([0, -0.0014426539521596544, 0]); pr = j["meshes"][4]["primitives"][0]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float) + tr; I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
Y0, Y1 = 1.16, 1.358
C = np.array([0.283, 0.0, -0.325])
OUT, SQ = 0.80, 0.40
P2 = P.copy()
m = P[:, 1] > Y0
ramp = np.clip((P[m, 1] - Y0) / (Y1 - Y0), 0, 1)
dh = P2[m, :] - C; dh[:, 1] = 0; P2[m, :] = C + dh * (1 + OUT * ramp[:, None]) + np.array([0, 1, 0]) * (P[m, 1] - Y0)[:, None] * (1 - SQ * ramp[:, None])
P2[m, 1] = Y0 + (P[m, 1] - Y0) * (1 - SQ * ramp)
print("touched", int(m.sum()), "x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (P2[:, 0].min(), P2[:, 0].max(), P2[:, 1].min(), P2[:, 1].max(), P2[:, 2].min(), P2[:, 2].max()))
N = np.zeros_like(P2); fn = np.cross(P2[I[:, 1]] - P2[I[:, 0]], P2[I[:, 2]] - P2[I[:, 0]])
for k in range(3): np.add.at(N, I[:, k], fn)
ln = np.linalg.norm(N, axis=1); ln[ln == 0] = 1; N = N / ln[:, None]
at["POSITION"] = add_acc((P2 - tr).astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(N.astype("<f4"), 5126, "VEC3")
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)