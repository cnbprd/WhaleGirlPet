# -*- coding: utf-8 -*-
"""v100: enlarge maid headdress frill slightly (x1.14, y1.12 from y1.66, z1.10) for a fuller white frill."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v99_skirt_trim.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v100_headdress_full.vrm"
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

S = np.array([1.14, 1.12, 1.10]); C = np.array([0.0, 1.66, 0.0])
for pi in [0, 1]:
    pr = j["meshes"][7]["primitives"][pi]
    P = acc(pr["attributes"]["POSITION"]); N = acc(pr["attributes"]["NORMAL"])
    P = C + (P - C) * S
    N = N / S; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    write_acc(pr["attributes"]["POSITION"], P); write_acc(pr["attributes"]["NORMAL"], N)
    print("headdress prim", pi, "x", P[:, 0].min().round(3), P[:, 0].max().round(3), "y", P[:, 1].min().round(3), P[:, 1].max().round(3), "z", P[:, 2].min().round(3), P[:, 2].max().round(3))

out = bytearray(struct.pack("<4sII", b"glTF", 2, 0))
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
out += struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bn
struct.pack_into("<I", out, 8, len(out)); open(DST, "wb").write(out); print("wrote", DST, len(out))