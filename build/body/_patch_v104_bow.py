# -*- coding: utf-8 -*-
"""v104: enlarge the collar bow and bring it slightly forward."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v103_skirt_flare.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v104_bow.vrm"
b = open(SRC, "rb").read(); off = 12
jl, jt = struct.unpack_from("<I4s", b, off); j = json.loads(b[off + 8: off + 8 + jl]); bo = off + 8 + jl
bl, bt = struct.unpack_from("<I4s", b, bo); bn = bytearray(b[bo + 8: bo + 8 + bl])
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NC = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}

def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NC[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bytes(bn), dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n).copy()

def write_acc(ai, arr):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    raw = arr.astype(CT[a["componentType"]]).tobytes(); bn[o:o + len(raw)] = raw
    if "min" in a and a["type"] == "VEC3":
        a["min"] = arr.min(0).tolist(); a["max"] = arr.max(0).tolist()

mi = 10
node = [n for n in j["nodes"] if n.get("mesh") == mi][0]
tr = np.array(node.get("translation", [0, 0, 0]), float)
pr = j["meshes"][mi]["primitives"][0]
P = acc(pr["attributes"]["POSITION"]).astype(float) + tr
N = acc(pr["attributes"]["NORMAL"]).astype(float)
C = np.array([0.0, 1.392, 0.105])
S = np.array([1.60, 1.38, 1.25]); DZ = 0.004
P = C + (P - C) * S; P[:, 2] += DZ
N = N / S; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
write_acc(pr["attributes"]["POSITION"], (P - tr).astype("<f4"))
write_acc(pr["attributes"]["NORMAL"], N.astype("<f4"))
print("bow x", P[:, 0].min().round(3), P[:, 0].max().round(3), "y", P[:, 1].min().round(3), P[:, 1].max().round(3), "z", P[:, 2].min().round(3), P[:, 2].max().round(3))

j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
out = struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn)
open(DST, "wb").write(out)
print("wrote", DST, len(out))
