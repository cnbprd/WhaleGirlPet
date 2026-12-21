# -*- coding: utf-8 -*-
"""v124: inflate whale fluke lobes along their thin axes (2x thickness), blended by x between lobe A / lobe B."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v123_tailfat.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v124_flukethick.vrm"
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
w187 = np.where(J == 187, W, 0).sum(1)
a = np.array([-0.20, -0.41, 0.89]); a /= np.linalg.norm(a)
bb = np.array([-0.63, -0.75, 0.21]); bb /= np.linalg.norm(bb)
selA = (Pw[:, 0] > 0.40) & (w187 > 0.5); selB = (Pw[:, 0] < 0.16) & (w187 > 0.5)
midA = (Pw[selA] @ a).mean(); midB = (Pw[selB] @ bb).mean()
print("midA %.4f midB %.4f  thickA %.3f thickB %.3f" % (midA, midB, np.ptp(Pw[selA] @ a), np.ptp(Pw[selB] @ bb)))
t = np.clip((Pw[:, 0] - 0.17) / (0.38 - 0.17), 0, 1)[:, None]      # 0 = lobe B, 1 = lobe A
k = w187 * np.clip((Pw[:, 1] - 1.14) / 0.08, 0, 1)
SCALE = 2.0
disp = (1 - t) * ((Pw @ bb - midB)[:, None] * bb[None, :]) + t * ((Pw @ a - midA)[:, None] * a[None, :])
Pw = Pw + disp * (SCALE - 1) * k[:, None]
Nn = np.zeros_like(Pw)
v0, v1, v2 = Pw[I[:, 0]], Pw[I[:, 1]], Pw[I[:, 2]]
fn = np.cross(v1 - v0, v2 - v0)
for c in range(3): np.add.at(Nn, I[:, c], fn)
Nn /= np.linalg.norm(Nn, axis=1, keepdims=True) + 1e-12
if (np.einsum("ij,ij->i", Nn, N) < 0).mean() > 0.5: Nn *= -1
print("new thickness A %.3f B %.3f" % (np.ptp(Pw[selA] @ a), np.ptp(Pw[selB] @ bb)))
print("bbox", np.round(Pw.min(0), 3), np.round(Pw.max(0), 3))

at["POSITION"] = add_acc((Pw - t2).astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(Nn.astype("<f4"), 5126, "VEC3")
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)