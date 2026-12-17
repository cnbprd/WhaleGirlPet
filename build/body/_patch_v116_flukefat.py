# -*- coding: utf-8 -*-
"""v116: fatten the crescent fluke lobes (normal push + radial widen on y>1.12) so they read as thick whale fluke."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v115_tailthick.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v116_flukefat.vrm"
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
P = acc(at["POSITION"]).astype(float) + tr; N = acc(at["NORMAL"]).astype(float); I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
nl = np.linalg.norm(N, axis=1); nl[nl == 0] = 1; N = N / nl[:, None]
Y0 = 1.12
ramp = np.clip((P[:, 1] - Y0) / 0.15, 0, 1)
C = np.array([0.283, 0.0, -0.325])
P2 = P + N * (0.011 * ramp)[:, None]
dh = P2 - C; dh[:, 1] = 0; k = 1 + 0.18 * ramp
P2 = C + dh * k[:, None] + np.array([0, 1, 0]) * (P2[:, 1] - C[1])[:, None]
print("bbox before x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max(), P[:, 2].min(), P[:, 2].max()))
print("bbox after  x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (P2[:, 0].min(), P2[:, 0].max(), P2[:, 1].min(), P2[:, 1].max(), P2[:, 2].min(), P2[:, 2].max()))
N2 = np.zeros_like(P2); fn = np.cross(P2[I[:, 1]] - P2[I[:, 0]], P2[I[:, 2]] - P2[I[:, 0]])
for k_ in range(3): np.add.at(N2, I[:, k_], fn)
ln = np.linalg.norm(N2, axis=1); ln[ln == 0] = 1; N2 = N2 / ln[:, None]
at["POSITION"] = add_acc((P2 - tr).astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(N2.astype("<f4"), 5126, "VEC3")
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)