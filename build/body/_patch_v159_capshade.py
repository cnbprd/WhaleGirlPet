"""v159 capshade — HairBack scalp cap (mesh0 prim1, mat HairBack) peeks through gaps of the outer Hair001 strands at the
crown-back and, because its up-facing dome normals hit the bright toon ramp, renders as jarring cyan patches.
Darken only the texels actually mapped by those crown tris (rasterised UV mask, 0.5% overlap with other tris) x0.45 RGB so
the exposed cap reads as shadowed navy hair depth instead of cyan.
"""
import json, struct, io
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v158_shoeclip.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v159_capshade.vrm"

b = open(SRC, "rb").read(); off = 12
jl = struct.unpack_from("<I", b, off)[0]; j = json.loads(b[off + 8: off + 8 + jl]); bo = off + 8 + jl
bl = struct.unpack_from("<I", b, bo)[0]; bn = bytearray(b[bo + 8: bo + 8 + bl])
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NCc = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}


def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NCc[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bytes(bn), dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n).copy()


pr = j["meshes"][0]["primitives"][1]
P = acc(pr["attributes"]["POSITION"]).astype(float); U = acc(pr["attributes"]["TEXCOORD_0"]).astype(float)
I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
W = H = 1024
cy = P[I][:, :, 1]; cz = P[I][:, :, 2]
crown = (cy.min(1) > 1.655) & (cz.max(1) < -0.005)
m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
for t in I[crown]:
    d.polygon([(float(U[i, 0]) * W, (1 - float(U[i, 1])) * H) for i in t], fill=255)
m = m.filter(ImageFilter.MaxFilter(5))  # ~2px dilation
M = np.asarray(m) > 0
im_idx = j["materials"][1]["pbrMetallicRoughness"]["baseColorTexture"]["index"]
tex = j["textures"][im_idx]; img = j["images"][tex["source"]]
bv = j["bufferViews"][img["bufferView"]]; o0 = bv.get("byteOffset", 0); raw = bytes(bn[o0: o0 + bv["byteLength"]])
pil = Image.open(io.BytesIO(raw))
assert pil.size == (W, H)
arr = np.array(pil.convert("RGBA")); print("image", tex["source"], img.get("mimeType"), "crown tris", int(crown.sum()), "mask px", int(M.sum()))
before = arr[M][:, :3].astype(float).mean(0)
f = np.array([0.45, 0.45, 0.45, 1.0])
arr[M] = np.clip(arr[M].astype(float) * f, 0, 255).astype(np.uint8)
print("masked mean rgb %.1f,%.1f,%.1f -> %.1f,%.1f,%.1f" % (*before, *arr[M][:, :3].astype(float).mean(0)))
buf = io.BytesIO(); Image.fromarray(arr, "RGBA").save(buf, format="PNG", optimize=True); png = buf.getvalue()
print("png bytes", len(png), "was", len(raw))
while len(bn) % 4: bn.append(0)
no = len(bn); bn.extend(png)
j["bufferViews"].append({"buffer": 0, "byteOffset": no, "byteLength": len(png)})
img["bufferView"] = len(j["bufferViews"]) - 1
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)