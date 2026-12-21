# -*- coding: utf-8 -*-
"""v155 earcolor — ear fins: upper sheet recolor from slate blue-gray cell10 (90,108,172) to deep blue cell12 (58,74,112);
lower sheet stays pale cell11 (232,240,255) -> 'deep blue top / white belly' like the reference art.

EarFinL/R (mesh1/mesh2) each = two 62v/60tri planar sheets (prim0 cell10, prim1 cell11), all joint ~ ear bones.
Only UV of prim0 changes: U -> ((12+0.5)/16, 0.5). Base = v154 VRM.
"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v154_headtier.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v155_earcolor.vrm"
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


for mi in (1, 2):
    pr = j["meshes"][mi]["primitives"][0]; at = pr["attributes"]
    U = acc(at["TEXCOORD_0"]).astype("<f4")
    U[:] = np.array(UV_CELL(12), "<f4")
    at["TEXCOORD_0"] = add_acc(U, 5126, "VEC2")
    U2 = acc(j["meshes"][mi]["primitives"][1]["attributes"]["TEXCOORD_0"])
    print("mesh", mi, "prim0 -> cell12, prim1 stays", int(round(U2[0, 0] * 16 - 0.5)))

js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)