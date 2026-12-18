"""v147 earfin — retint the sea-ear fins to match the 2D art: deep ocean-blue upper fin, cool white belly.

Base = v146 VRM. Palette image maid_palette16 (image 22, 16x1 PNG) cells 10 and 11 are used ONLY by
EarFinL / EarFinR (verified by _diag_v147_earfin.py), so recoloring them touches nothing else.
We append a new PNG bufferView and repoint images[22].bufferView (old 128-byte view is left in place).

  cell10 (upper fin, prim0): (40,56,116)  -> (90,108,172)  deep ocean blue, reads ~ (80,94,148) after shading
  cell11 (belly,     prim1): (252,252,255) -> (232,240,255)  cool periwinkle white (less neutral grey when shaded)

Also negates NORMAL on EarFinL/R prim1 (124 verts): the white belly layer stored inward-facing normals
(-0.67,0,-0.74), so it was lit from behind and rendered grey (159,162,173); flipping lifts it to
(201,205,220), close to the 2D art belly (~185,192,220).
"""
import io, json, struct
import numpy as np
from PIL import Image as PI

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v146_waistbow.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v147_earfin.vrm"

NEW_COLORS = {10: (90, 108, 172), 11: (232, 240, 255)}

b = open(SRC, "rb").read(); off = 12
jl = struct.unpack_from("<I", b, off)[0]; j = json.loads(b[off + 8: off + 8 + jl]); bo = off + 8 + jl
bl = struct.unpack_from("<I", b, bo)[0]; bn = bytearray(b[bo + 8: bo + 8 + bl])

img = j["images"][22]; bv = j["bufferViews"][img["bufferView"]]
o0 = bv.get("byteOffset", 0); o1 = o0 + bv["byteLength"]
p = PI.open(io.BytesIO(bytes(bn[o0:o1]))).convert("RGBA")
a = np.array(p); assert a.shape == (1, 16, 4), a.shape
for c, rgb in NEW_COLORS.items():
    print("cell", c, "old", tuple(int(v) for v in a[0, c, :3]), "->", rgb)
    a[0, c, :3] = rgb
out = io.BytesIO(); PI.fromarray(a, "RGBA").save(out, format="PNG", optimize=True); png = out.getvalue()

while len(bn) % 4: bn += b"\x00"
new_off = len(bn); bn += png
while len(bn) % 4: bn += b"\x00"
j["bufferViews"].append({"buffer": 0, "byteOffset": new_off, "byteLength": len(png)})
img["bufferView"] = len(j["bufferViews"]) - 1

# Normals fix: the belly prim (prim1) of both ear fins stores inward-facing normals (-0.67,0,-0.74 on the
# left fin), so the engine lit the white belly from behind and it rendered grey (~147,156,173 instead of
# ~201,205,220). Negate NORMAL on EarFinL/R prim1 so the belly faces outward like the navy prim0.
flipped = 0
for mi in (1, 2):
    pr = j["meshes"][mi]["primitives"][1]
    acc_ = j["accessors"][pr["attributes"]["NORMAL"]]
    bv_ = j["bufferViews"][acc_["bufferView"]]
    o = bv_.get("byteOffset", 0) + acc_.get("byteOffset", 0)
    n = acc_["count"] * 3
    arr = np.frombuffer(bytes(bn[o:o + n * 4]), dtype="<f4").copy()
    bn[o:o + n * 4] = (-arr).tobytes()
    flipped += acc_["count"]
print("flipped normals on belly prims:", flipped, "verts")
j["buffers"][0]["byteLength"] = len(bn)

js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js
                      + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST, "png bytes", len(png), "bufferView", img["bufferView"], "total", tot)