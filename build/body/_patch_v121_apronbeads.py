# -*- coding: utf-8 -*-
"""v121: add a row of 9 small gold beads inside the white gap of the apron band (prim7, gold cell2)."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v120_apronband.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v121_apronbeads.vrm"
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

tr = np.array([0, -0.0014426539521596544, 0]); pr = j["meshes"][6]["primitives"][7]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float) + tr; U = acc(at["TEXCOORD_0"]); N = acc(at["NORMAL"]).astype(float)
J = acc(at["JOINTS_0"]); W = acc(at["WEIGHTS_0"]).astype("<f4"); I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
jd = j["accessors"][at["JOINTS_0"]]["componentType"]; idd = j["accessors"][pr["indices"]]["componentType"]
assert jd == 5123 and idd == 5123

ring = np.abs(P[:, 1] - 0.817) < 0.0015; Q = P[ring]
# fit z = z0 - k x^2
A = np.stack([np.ones(len(Q)), Q[:, 0] ** 2], 1); coef, *_ = np.linalg.lstsq(A[:, [0, 1]] * np.array([1, -1]), Q[:, 2], rcond=None)
z0 = coef[0]; k = coef[1]; print("parabola z0 %.4f k %.3f" % (z0, k))
Y = 0.8165; R = 0.0048; SEG = 10
xs = np.linspace(-0.132, 0.132, 9)
newP = []; newN = []; newJ = []; newW = []; newI = []; base = len(P)
for xc in xs:
    zc = z0 - k * xc ** 2
    O = np.array([xc, Y, zc]) + np.array([2 * k * xc, 0, 1]) / np.hypot(2 * k * xc, 1) * 0.0090
    n = np.array([2 * k * xc, 0, 1.0]); n /= np.linalg.norm(n)
    t = np.array([1.0, 0, -2 * k * xc]); t /= np.linalg.norm(t)   # tangent along x on surface
    yv = np.array([0, 1.0, 0])
    ringp = [O + R * (np.cos(2 * np.pi * s / SEG) * t + np.sin(2 * np.pi * s / SEG) * yv) for s in range(SEG)]
    flip = np.cross(ringp[0] - O, ringp[1] - O) @ n < 0
    cidx = base + len(newP); newP.append(O); newN.append(n); newJ.append([0, 0, 0, 0]); newW.append([1.0, 0, 0, 0])
    ridx = base + len(newP)
    for s in range(SEG):
        newP.append(ringp[s]); newN.append(n); newJ.append([0, 0, 0, 0]); newW.append([1.0, 0, 0, 0])
    for s in range(SEG):
        a = ridx + s; b2 = ridx + (s + 1) % SEG; newI.append([cidx, b2, a] if flip else [cidx, a, b2])
newP = np.array(newP); newN = np.array(newN); newJ = np.array(newJ, "<u2"); newW = np.array(newW, "<f4"); newI = np.array(newI, int)
print("beads verts", len(newP), "tris", len(newI), "x %.3f..%.3f z %.3f..%.3f" % (newP[:, 0].min(), newP[:, 0].max(), newP[:, 2].min(), newP[:, 2].max()))

Pv = np.concatenate([P, newP]).astype("<f4"); Nv = np.concatenate([N, newN]).astype("<f4")
Uv = np.concatenate([U, np.tile(np.array([[0.15625, 0.5]], "<f4"), (len(newP), 1))]).astype("<f4")
Jv = np.concatenate([J, newJ]).astype("<u2"); Wv = np.concatenate([W, newW]).astype("<f4"); Iv = np.concatenate([I.ravel(), newI.ravel()]).astype("<u2")
at["POSITION"] = add_acc((Pv - tr).astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(Nv, 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(Uv, 5126, "VEC2")
at["JOINTS_0"] = add_acc(Jv, 5123, "VEC4")
at["WEIGHTS_0"] = add_acc(Wv, 5126, "VEC4")
pr["indices"] = add_acc(Iv, 5123, "SCALAR")
print("prim7 after:", len(Pv), "v", len(Iv) // 3, "tri")
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)

