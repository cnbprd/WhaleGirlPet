# -*- coding: utf-8 -*-
"""v159 probe5b: hide one candidate prim at a time by offsetting its POSITION accessor +50m in x (cook-safe)."""
import json, struct, sys
import numpy as np
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v158_shoeclip.vrm"
OUT = r"F:\WhaleGirlPet\3d\assets\models"
b = open(SRC, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]
j0 = json.loads(b[20:20 + jl]); bn = bytearray(b[20 + jl + 8:])
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NCc = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}
def acc(j, ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NCc[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bytes(bn), dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n).copy()
for tag, mi, pi in [("hairback", 0, 1), ("hair001", 5, 0), ("long1", 9, 0), ("long2", 14, 0), ("head", 7, 0), ("headp1", 7, 1), ("ahoge", 8, 0)]:
    j = json.loads(json.dumps(j0)); bb = bytearray(bn)
    pr = j["meshes"][mi]["primitives"][pi]; P = acc(j, pr["attributes"]["POSITION"]).astype("<f4"); P[:, 0] += 50.0
    while len(bb) % 4: bb.append(0)
    o = len(bb); bb.extend(P.tobytes()); j["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": len(P.tobytes())})
    j["accessors"].append({"bufferView": len(j["bufferViews"]) - 1, "componentType": 5126, "count": int(len(P)), "type": "VEC3", "min": P.min(0).tolist(), "max": P.max(0).tolist()})
    pr["attributes"]["POSITION"] = len(j["accessors"]) - 1
    j["buffers"][0]["byteLength"] = len(bb)
    js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode(); js += b" " * ((4 - len(js) % 4) % 4)
    tot = 12 + 8 + len(js) + 8 + len(bb)
    open(rf"{OUT}\_tmp_hide_{tag}.vrm", "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bb), b"BIN\x00") + bytes(bb))
print("ok")