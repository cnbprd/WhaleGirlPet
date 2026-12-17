# -*- coding: utf-8 -*-
"""v99: slight trim of white ApronFrill (narrower x + a bit lower) so its flare reads as a petticoat under the navy skirt."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v98_apron_narrow.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v99_skirt_trim.vrm"

b = open(SRC, "rb").read(); off = 12
jl, jt = struct.unpack_from("<I4s", b, off)
j = json.loads(b[off + 8: off + 8 + jl])
bo = off + 8 + jl
bl, bt = struct.unpack_from("<I4s", b, bo)
bn = bytearray(b[bo + 8: bo + 8 + bl])
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}
NC = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}


def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]
    n = NC[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bytes(bn), dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n).copy()


def write_acc(ai, arr):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]
    o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    raw = arr.astype(CT[a["componentType"]]).tobytes(); bn[o:o + len(raw)] = raw
    if "min" in a and a["type"] == "VEC3":
        a["min"] = arr.min(0).tolist(); a["max"] = arr.max(0).tolist()


n13 = [n for n in j["nodes"] if n.get("mesh") == 13][0]
tr13 = np.array(n13.get("translation", [0, 0, 0]), float)
pr13 = j["meshes"][13]["primitives"][0]
P13 = acc(pr13["attributes"]["POSITION"]) + tr13
N13 = acc(pr13["attributes"]["NORMAL"])
SX, SZ, ZC, DY = 0.90, 0.95, 0.18, -0.012
P13[:, 0] *= SX
P13[:, 2] = ZC + (P13[:, 2] - ZC) * SZ
P13[:, 1] += DY
N13 = N13 / np.array([SX, 1.0, SZ]); N13 /= np.maximum(np.linalg.norm(N13, axis=1, keepdims=True), 1e-9)
write_acc(pr13["attributes"]["POSITION"], P13 - tr13)
write_acc(pr13["attributes"]["NORMAL"], N13)
print("ApronFrill x", P13[:, 0].min().round(3), P13[:, 0].max().round(3), "y", P13[:, 1].min().round(3), P13[:, 1].max().round(3))

out = bytearray(struct.pack("<4sII", b"glTF", 2, 0))
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
out += struct.pack("<I4s", len(js), b"JSON") + js
out += struct.pack("<I4s", len(bn), b"BIN\x00") + bn
struct.pack_into("<I", out, 8, len(out))
open(DST, "wb").write(out)
print("wrote", DST, len(out))