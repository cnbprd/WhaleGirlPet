# -*- coding: utf-8 -*-
"""v135: ear-fin palette recolor to match the reference sheet (dark slate-navy upper fin / cool white underside).
Base: v134. Only MaidPalette 16x1 image (material 6 baseColorTexture) cells 10 and 11 are changed;
those two cells are used exclusively by EarFinL/R prim0 (cell10) and prim1 (cell11)."""
import json, struct, io
from PIL import Image

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v134_headdress_trim.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v135_earpal.vrm"
NEW = {10: (40, 56, 116, 255), 11: (252, 252, 255, 255)}

FB = open(SRC, "rb").read(); off = 12
jl = struct.unpack_from("<I", FB, off)[0]; j = json.loads(FB[off + 8: off + 8 + jl]); bo = off + 8 + jl
bl = struct.unpack_from("<I", FB, bo)[0]; bn = bytearray(FB[bo + 8: bo + 8 + bl])

# locate MaidPalette texture image
mat = next(m for m in j["materials"] if m.get("name") == "MaidPalette")
ti = mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]
src = j["textures"][ti]["source"]; img = j["images"][src]
bv = j["bufferViews"][img["bufferView"]]; o = bv.get("byteOffset", 0)
raw = bytes(bn[o:o + bv["byteLength"]])
im = Image.open(io.BytesIO(raw)); print("palette", im.size, im.mode, img.get("mimeType"))
assert im.size == (16, 1)
im = im.convert("RGBA")
px = im.load()
print("before", [px[x, 0] for x in range(16)])
for x, c in NEW.items(): px[x, 0] = c
print("after ", [px[x, 0] for x in range(16)])
buf = io.BytesIO(); im.save(buf, format="PNG", optimize=True); newraw = buf.getvalue()
print("png bytes", len(raw), "->", len(newraw))
while len(bn) % 4: bn.append(0)
no = len(bn); bn.extend(newraw)
j["bufferViews"].append({"buffer": 0, "byteOffset": no, "byteLength": len(newraw)})
img["bufferView"] = len(j["bufferViews"]) - 1
if "name" not in img: img["name"] = "maid_palette16"
jb = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
while len(jb) % 4: jb += b" "
out = FB[:12] + struct.pack("<I", len(jb)) + b"JSON" + jb + struct.pack("<I", len(bn)) + b"BIN\x00" + bytes(bn)
open(DST, "wb").write(out); print("wrote", DST, len(out))
