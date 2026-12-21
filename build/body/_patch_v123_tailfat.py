# -*- coding: utf-8 -*-
"""v123: thicken whale tail stalk (joints 185/186) along normals, fatten/widen fluke (187)."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v122_headdress.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v123_tailfat.vrm"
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

tr = np.array([0, -0.0014426539521596544, 0]); node = [n for n in j["nodes"] if n.get("mesh") == 4][0]; t2 = tr + np.array(node.get("translation", [0, 0, 0]))
pr = j["meshes"][4]["primitives"][0]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float); N = acc(at["NORMAL"]).astype(float); J = acc(at["JOINTS_0"]); W = acc(at["WEIGHTS_0"]).astype(float); I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
Pw = P + t2
def wj(jid):
    return np.where(J == jid, W, 0).sum(1)
w185, w186, w187, w0 = wj(185), wj(186), w187 if False else wj(187), wj(0)
print("weights check: mean sum %.3f" % W.sum(1).mean(), "verts 185>0.5:", (w185 > 0.5).sum(), "186:", (w186 > 0.5).sum(), "187:", (w187 > 0.5).sum(), "0:", (w0 > 0.5).sum())

# 1) normal push on stalk
d185, d186, d187 = 0.022, 0.019, 0.016
push = d185 * w185 + d186 * w186 + d187 * w187
Pw = Pw + N * push[:, None]
# 2) fluke radial widen (horizontal x/z about C) for y>1.15, weighted by w187
C = np.array([0.283, -0.325]); ramp = np.clip((Pw[:, 1] - 1.15) / 0.14, 0, 1) ** 1.2
k = 0.14 * ramp * w187
dx = Pw[:, 0] - C[0]; dz = Pw[:, 2] - C[1]
Pw[:, 0] += k * dx; Pw[:, 2] += k * dz
# 3) recompute vertex normals (area-weighted)
Nn = np.zeros_like(P)
v0, v1, v2 = Pw[I[:, 0]], Pw[I[:, 1]], Pw[I[:, 2]]
fn = np.cross(v1 - v0, v2 - v0)
for c in range(3): np.add.at(Nn, I[:, c], fn)
Nn /= np.linalg.norm(Nn, axis=1, keepdims=True) + 1e-12
# keep original orientation sign (point outward consistently)
if (np.einsum("ij,ij->i", Nn, N) < 0).mean() > 0.5: Nn *= -1
print("bbox old", np.round(Pw.min(0) + 0, 3), "-> new world bbox", np.round(Pw.min(0), 3), np.round(Pw.max(0), 3))
print("y range", Pw[:, 1].min().round(3), Pw[:, 1].max().round(3), "x", Pw[:, 0].min().round(3), Pw[:, 0].max().round(3), "z", Pw[:, 2].min().round(3), Pw[:, 2].max().round(3))

at["POSITION"] = add_acc((Pw - t2).astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(Nn.astype("<f4"), 5126, "VEC3")
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)
