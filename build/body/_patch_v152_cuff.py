# -*- coding: utf-8 -*-
"""v152 cuff — remove the jagged gold zigzag trim on both puff sleeves (recolor to navy).

v151 arm close-up: the sleeve end's gold trim (prim0 cell2, |x|>0.30, 1.20<y<1.40) was 150/162
scattered vertices rendering as a gold sawtooth crown + thin blue wisps. A torus gold cuff was
tried and rejected (sleeve cloud too noisy to fit a ring: R=0.060 floated, R=0.047 sank into body).
Final: recolor those vertices to cell0 navy and re-UV to cell0 centre. No new geometry.
"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v151_collarbow.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v152_cuff.vrm"
UV_CELL = lambda c: ((c + 0.5) / 16.0, 0.5)

b = open(SRC, "rb").read(); off = 12
jl = struct.unpack_from("<I", b, off)[0]; j = json.loads(b[off + 8: off + 8 + jl]); bo = off + 8 + jl
bl = struct.unpack_from("<I", b, bo)[0]; bn = bytearray(b[bo + 8: bo + 8 + bl])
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


pr = j["meshes"][6]["primitives"][0]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float); N = acc(at["NORMAL"]).astype(float); U = acc(at["TEXCOORD_0"]).astype(float)
J = acc(at["JOINTS_0"]).astype(np.uint8); W = acc(at["WEIGHTS_0"]).astype("<f4"); I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
cells = np.round(U[:, 0] * 16 - 0.5).astype(int)

# A) recolor zigzag gold in sleeve zone to navy
zone = (cells == 2) & (np.abs(P[:, 0]) > 0.30) & (P[:, 1] > 1.20) & (P[:, 1] < 1.40)
print("recolor gold verts:", int(zone.sum()), "right", int((zone & (P[:, 0] > 0)).sum()), "left", int((zone & (P[:, 0] < 0)).sum()))
U[zone] = UV_CELL(0)

# B) no new geometry: recolor only
at["TEXCOORD_0"] = add_acc(U.astype("<f4"), 5126, "VEC2")
jj = j
js = json.dumps(jj, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST, "verts", len(P), "tris", len(I))
