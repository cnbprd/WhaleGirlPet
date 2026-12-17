# -*- coding: utf-8 -*-
"""v126: hair page-curl — add x-phased strand ripple so adjacent locks wave out of phase (plus v125 S-wave)."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v125_hairwave.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v126_haircurl.vrm"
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

tr = np.array([0, -0.0014426539521596544, 0]); t2 = tr + np.array([0, -0.0014426539521596544, 0])
pr = j["meshes"][5]["primitives"][0]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float) + t2; N = acc(at["NORMAL"]).astype(float)
YTOP = 1.52; Y0 = 1.055; T = 0.26; AMP = 0.050; AMP2 = 0.040
g = np.clip((YTOP - P[:, 1]) / (YTOP - 1.03), 0, 1) ** 1.25
wave = np.sin(2 * np.pi * (P[:, 1] - Y0) / T)
sgn = np.tanh(P[:, 0] / 0.045)
dx = AMP * g * wave * sgn + AMP2 * g * np.sin(2 * np.pi * (P[:, 1] - 1.06) / 0.27 + 6.0 * P[:, 0])
P2 = P.copy(); P2[:, 0] += dx
print("moved verts(>1mm):", int((np.abs(dx) > 0.001).sum()), "max dx %.3f" % np.abs(dx).max(), "bbox old", np.round(P.min(0), 3), "new", np.round(P2.min(0), 3), np.round(P2.max(0), 3))
at["POSITION"] = add_acc((P2 - t2).astype("<f4"), 5126, "VEC3", True)
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)


