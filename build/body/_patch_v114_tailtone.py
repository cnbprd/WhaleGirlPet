# -*- coding: utf-8 -*-
"""v114: give FinTail a deeper gray-blue dorsal (cell12) and lighter belly (cell13), by filling two unused palette cells."""
import json, struct, io
import numpy as np
from PIL import Image

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v113_fluke.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v114_tailtone.vrm"
b = open(SRC, "rb").read(); off = 12
jl = struct.unpack_from("<I", b, off)[0]; j = json.loads(b[off + 8: off + 8 + jl]); bo = off + 8 + jl
bl = struct.unpack_from("<I", b, bo)[0]; bn = bytearray(b[bo + 8: bo + 8 + bl])
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NC = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}

def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NC[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bytes(bn), dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n).copy()

# 1) palette image (texture 21 -> image 22)
src_img = j["textures"][21]["source"]; bv = j["bufferViews"][j["images"][src_img]["bufferView"]]
raw = bytes(bn[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]])
im = Image.open(io.BytesIO(raw)).convert("RGBA"); px = im.load()
print("before", [px[i, 0] for i in range(16)])
px[12, 0] = (58, 74, 112, 255)    # deep gray-blue dorsal
px[13, 0] = (150, 170, 208, 255)  # lighter periwinkle belly
buf = io.BytesIO(); im.save(buf, "PNG"); png = buf.getvalue()
while len(bn) % 4: bn.append(0)
o = len(bn); bn.extend(png)
j["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": len(png)})
j["images"][src_img]["bufferView"] = len(j["bufferViews"]) - 1
print("new palette bytes", len(png), "cells", px[12, 0], px[13, 0])

# 2) FinTail UV remap
pr = j["meshes"][4]["primitives"][0]; at = pr["attributes"]; U = acc(at["TEXCOORD_0"]); U2 = U.copy()
m8 = np.abs(U[:, 0] - 0.53125) < 0.01; m9 = np.abs(U[:, 0] - 0.59375) < 0.01
assert m8.sum() + m9.sum() == len(U)
U2[m8, 0] = 0.78125; U2[m9, 0] = 0.84375
o = len(bn); raw_u = U2.astype("<f4").tobytes(); bn.extend(raw_u)
j["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": len(raw_u)})
a = dict(j["accessors"][at["TEXCOORD_0"]]); a["bufferView"] = len(j["bufferViews"]) - 1; a.pop("byteOffset", None)
j["accessors"].append(a); at["TEXCOORD_0"] = len(j["accessors"]) - 1
print("remapped cell8->12", int(m8.sum()), "cell9->13", int(m9.sum()))

j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)