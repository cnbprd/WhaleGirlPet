# -*- coding: utf-8 -*-
"""v120: turn the solid gold apron band (prim7, 0.800-0.836) into two thin gold lines by recoloring middle rings to white."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v119_jointsfix.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v120_apronband.vrm"
b = open(SRC, "rb").read(); off = 12
jl = struct.unpack_from("<I", b, off)[0]; j = json.loads(b[off + 8: off + 8 + jl]); bo = off + 8 + jl
bl = struct.unpack_from("<I", b, bo)[0]; bn = bytearray(b[bo + 8: bo + 8 + bl])
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NC = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}

def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NC[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bytes(bn), dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n).copy()

def add_acc(arr, ctype, atype):
    while len(bn) % 4: bn.append(0)
    o = len(bn); raw = arr.tobytes(); bn.extend(raw)
    j["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": len(raw)})
    j["accessors"].append({"bufferView": len(j["bufferViews"]) - 1, "componentType": ctype, "count": int(len(arr)), "type": atype})
    return len(j["accessors"]) - 1

tr = np.array([0, -0.0014426539521596544, 0]); pr = j["meshes"][6]["primitives"][7]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float) + tr; U = acc(at["TEXCOORD_0"]).copy()
gold = np.abs(U[:, 0] - 0.15625) < 0.01
mid = gold & ((np.abs(P[:, 1] - 0.808) < 0.0015) | (np.abs(P[:, 1] - 0.817) < 0.0015))
print("gold verts", int(gold.sum()), "recolored middle rings", int(mid.sum()), "-> white cell1")
U2 = U.copy(); U2[mid, 0] = 0.09375
at["TEXCOORD_0"] = add_acc(U2.astype("<f4"), 5126, "VEC2")
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)